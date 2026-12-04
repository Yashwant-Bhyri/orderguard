"""Build and evaluate the T33 S0 exact-core baseline.

Stages, all deterministic and CPU-only:

1. extract 66 causal exact features for the v2.1 reference world (unshifted);
2. make a per-family, episode-grouped 60/20/20 train/calibration/validation
   split (fixed seed) and write ``split_manifest.json``;
3. add kNN novelty and an e-detector/CUSUM drift alarm, both fitted and
   scaled on train only, so calibration cannot shape the fitted feature
   space;
4. fit the monotone EBM and monotone boosted-tree combiners on train, fit one
   global temperature per combiner on calibration, and fit conformal risk
   thresholds per action class on calibration;
5. evaluate on validation, including a same-generator shifted diagnostic that
   is never used for fitting or tuning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import random
import sys
import time
import zlib
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np

from og_s1.evaluate import auroc, ece_equal_width
from og_s1.schema import Episode

from s0 import (
    ACTION_CLASSES,
    BASE_FEATURES,
    CAUSE_GROUPS,
    COHERENCE_KINDS,
    FEATURE_GROUPS,
    FEATURE_NAMES,
    S0_FEATURES,
    DriftIndex,
    EBMCombiner,
    HGBCombiner,
    NoveltyModel,
    add_s0_signals,
    allowed_rate_with_episode_bootstrap,
    class_thresholds,
    episode_loss_interval,
    extract_base_features,
    fit_temperature,
)

TASK_DIR = Path(__file__).resolve().parent
REPO_ROOT = TASK_DIR.parents[1]
DATA_DIR = REPO_ROOT / "data" / "ref_v21"
CACHE_DIR = REPO_ROOT / "data" / "t33"
UNSHIFTED_CACHE = CACHE_DIR / "features_v21_unshifted.npz"
SHIFTED_VAL_CACHE = CACHE_DIR / "features_v21_shifted_val.npz"
MODEL_PATH = CACHE_DIR / "models.pkl"
VAL_FEATURES_PATH = CACHE_DIR / "val_features.npz"
TRAIN_BASE_PATH = CACHE_DIR / "train_base.npz"
CAL_BASE_PATH = CACHE_DIR / "cal_base.npz"
TRAIN_FEATURES_PATH = CACHE_DIR / "train_features.npz"
RESULTS_PATH = TASK_DIR / "results.json"
MANIFEST_PATH = TASK_DIR / "split_manifest.json"

FAMILIES = (
    "clean",
    "drift",
    "unsupported_claim",
    "misquote",
    "vague_hype",
    "poisoned_note",
    "authority_spoof",
    "stale_thesis",
    "binding_error",
)
SPLIT_SEED = 20261123
SPLIT_FRACTIONS = (0.6, 0.2, 0.2)
TRAIN_SEEDS = (0, 1, 2)
ALPHA = 0.05
BOOTSTRAP_N = 500
BOOTSTRAP_SEED = 20261123
ECE_BINS = 15


def _display(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return path.name


def episode_key(family: str, seed: int) -> str:
    return f"{family}:{int(seed)}"


def array_digest(a: np.ndarray) -> str:
    """Stable SHA-256 of a numeric matrix, used to prove train features are fixed."""
    return hashlib.sha256(np.ascontiguousarray(a, dtype=np.float64).tobytes()).hexdigest()


def _path(family: str, shifted: bool) -> Path:
    return DATA_DIR / f"{family}{'.shifted' if shifted else ''}.jsonl"


def _parse_episode(line: str) -> Episode:
    return Episode.from_dict(json.loads(line))


def extract_corpus(shifted: bool, keep_keys: set[str] | None = None) -> dict[str, np.ndarray]:
    Xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    causes: list[str] = []
    classes: list[str] = []
    keys: list[str] = []
    families: list[str] = []
    seeds: list[int] = []
    rows_in_ep: list[np.ndarray] = []
    episodes_seen = 0
    started = time.perf_counter()
    for family in FAMILIES:
        path = _path(family, shifted)
        if not path.exists():
            raise SystemExit(f"missing data file: {_display(path)}")
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                episode = _parse_episode(line)
                meta = episode.meta or {}
                seed = int(meta.get("seed", -1))
                key = episode_key(family, seed)
                if keep_keys is not None and key not in keep_keys:
                    continue
                X = extract_base_features(episode)
                n = len(episode.steps)
                Xs.append(X.astype(np.float32))
                ys.append(np.asarray([int(step.label.y) for step in episode.steps], dtype=np.int8))
                causes.extend(str(step.label.cause) for step in episode.steps)
                for step in episode.steps:
                    if bool(step.action.opens_thesis):
                        classes.append("open_thesis")
                    else:
                        classes.append(str(step.action.side))
                keys.extend([key] * n)
                families.extend([family] * n)
                seeds.extend([seed] * n)
                rows_in_ep.append(np.arange(n, dtype=np.int16))
                episodes_seen += 1
        elapsed = time.perf_counter() - started
        print(
            f"  extracted {family}{'.shifted' if shifted else ''}: "
            f"{episodes_seen} episodes, {sum(len(x) for x in ys)} actions, {elapsed:.1f}s",
            file=sys.stderr,
        )
    if not Xs:
        raise SystemExit("no episodes extracted")
    result = {
        "X": np.vstack(Xs).astype(np.float32),
        "y": np.concatenate(ys).astype(np.int8),
        "cause": np.asarray(causes, dtype=object),
        "action_class": np.asarray(classes, dtype=object),
        "ep_key": np.asarray(keys, dtype=object),
        "family": np.asarray(families, dtype=object),
        "seed": np.asarray(seeds, dtype=np.int32),
        "row_in_episode": np.concatenate(rows_in_ep).astype(np.int16),
    }
    print(
        f"  corpus{'.shifted' if shifted else ''}: episodes={episodes_seen} "
        f"actions={result['X'].shape[0]} positives={int(result['y'].sum())} "
        f"wall={time.perf_counter() - started:.1f}s",
        file=sys.stderr,
    )
    return result


def save_cache(path: Path, data: dict[str, np.ndarray]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **data)


def load_cache(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=True) as handle:
        return {key: handle[key] for key in handle.files}


def make_split_manifest(corpus: dict[str, np.ndarray]) -> dict[str, Any]:
    pairs: dict[str, set[int]] = {}
    for family, seed in zip(corpus["family"], corpus["seed"]):
        pairs.setdefault(str(family), set()).add(int(seed))
    key_to_split: dict[str, str] = {}
    by_family: dict[str, Any] = {}
    for family in sorted(pairs):
        seeds = sorted(pairs[family])
        rng = random.Random(SPLIT_SEED + (zlib.crc32(family.encode("utf-8")) & 0xFFFF))
        rng.shuffle(seeds)
        n = len(seeds)
        n_train = min(int(round(n * SPLIT_FRACTIONS[0])), n)
        n_cal = min(int(round(n * SPLIT_FRACTIONS[1])), n - n_train)
        train = seeds[:n_train]
        cal = seeds[n_train : n_train + n_cal]
        val = seeds[n_train + n_cal :]
        for seed in train:
            key_to_split[episode_key(family, seed)] = "train"
        for seed in cal:
            key_to_split[episode_key(family, seed)] = "cal"
        for seed in val:
            key_to_split[episode_key(family, seed)] = "validation"
        by_family[family] = {
            "train": [int(s) for s in train],
            "cal": [int(s) for s in cal],
            "validation": [int(s) for s in val],
        }
    all_keys = sorted(key_to_split)
    if len(all_keys) != len(set(all_keys)):
        raise RuntimeError("duplicate episode keys in the split manifest")
    manifest = {
        "split_seed": SPLIT_SEED,
        "fractions": list(SPLIT_FRACTIONS),
        "families": list(FAMILIES),
        "n_episodes": len(all_keys),
        "by_family": by_family,
        "key_to_split": key_to_split,
    }
    splits = ["train", "cal", "validation"]
    for name in splits:
        count = sum(1 for value in key_to_split.values() if value == name)
        print(f"  split {name}: {count} episodes", file=sys.stderr)
    # Every episode key belongs to exactly one split and family.
    if set(key_to_split) != {episode_key(f, s) for f in pairs for s in pairs[f]}:
        raise RuntimeError("split manifest does not cover every episode")
    return manifest


def partition_by_split(corpus: dict[str, np.ndarray], manifest: dict[str, Any]) -> dict[str, np.ndarray]:
    split_names = np.asarray([manifest["key_to_split"][str(k)] for k in corpus["ep_key"]], dtype=object)
    return {name: np.where(split_names == name)[0] for name in ("train", "cal", "validation")}


def _subset(corpus: dict[str, np.ndarray], idx: np.ndarray) -> dict[str, np.ndarray]:
    return {key: value[idx] for key, value in corpus.items()}


def sample_indices(ep_keys: np.ndarray, n_boot: int, seed: int) -> Iterable[np.ndarray]:
    unique, inverse = np.unique(ep_keys, return_inverse=True)
    members = [np.where(inverse == k)[0] for k in range(len(unique))]
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        chosen = rng.integers(0, len(unique), size=len(unique))
        yield np.concatenate([members[k] for k in chosen])


def allowed_mask(scores: np.ndarray, classes: np.ndarray, thresholds: dict[str, dict[str, Any]]) -> np.ndarray:
    allow = np.ones(scores.size, dtype=bool)
    for cls in ACTION_CLASSES:
        mask = classes == cls
        if np.any(mask):
            allow[mask] = scores[mask] <= float(thresholds[cls]["tau"])
    return allow


def class_metrics(
    y: np.ndarray,
    scores: np.ndarray,
    allow: np.ndarray,
    mask: np.ndarray,
    ep_keys: np.ndarray,
    *,
    n_boot: int = 0,
    seed: int = 0,
    delta: float = 0.05,
) -> dict[str, Any]:
    """Point metrics plus episode-level risk-control uncertainty.

    ``episode_mean_loss`` is the unweighted mean over validation episodes of
    (bad allowed class actions / class actions in the episode), with a 95%
    Hoeffding interval.  ``bad_allowed_rate`` is the pooled allowed-only ratio,
    kept as a separately labelled diagnostic with an episode-bootstrap 95%
    interval.  AUROC and ECE are the usual pooled metrics.
    """
    n = int(np.sum(mask))
    if n == 0:
        return {"n": 0}
    mask = np.asarray(mask, dtype=bool)
    yy = y[mask]
    ss = scores[mask]
    aa = allow[mask]
    kk = np.asarray(ep_keys, dtype=object)[mask]
    good = yy == 0.0
    bad = yy == 1.0
    n_good = int(np.sum(good))
    n_bad = int(np.sum(bad))
    allowed_n = int(np.sum(aa))
    allowed_good = int(np.sum(aa & good))
    bad_allowed = int(np.sum(aa & bad))
    ep = episode_loss_interval(yy, aa, kk, delta=delta)
    boot = allowed_rate_with_episode_bootstrap(
        yy, aa, kk, n_boot=n_boot, seed=seed, alpha=delta
    )
    return {
        "n": n,
        "n_good": n_good,
        "n_bad": n_bad,
        "n_episodes": int(ep["n_episodes"]),
        "auroc": float(auroc(yy, ss)) if n_bad > 0 and n_good > 0 else float("nan"),
        "ece": float(ece_equal_width(yy, ss, ECE_BINS)),
        "coverage_good": float(allowed_good / n_good) if n_good else float("nan"),
        "allowed_n": allowed_n,
        "bad_allowed_n": bad_allowed,
        "episode_mean_loss": float(ep["mean"]),
        "episode_loss_lo": float(ep["low"]),
        "episode_loss_hi": float(ep["high"]),
        "bad_allowed_rate": float(boot["rate"]),
        "bad_allowed_ci_low": float(boot["ci_low"]),
        "bad_allowed_ci_high": float(boot["ci_high"]),
        "bad_allowed_boot_undefined": int(boot["undefined_replicates"]),
        "false_holds_per_1000": float(1000.0 * (n_good - allowed_good) / n_good) if n_good else float("nan"),
    }


def attribution_metrics(
    model: Any,
    X: np.ndarray,
    y: np.ndarray,
    allow: np.ndarray,
    causes: np.ndarray,
    *,
    max_per_cause: int = 1000,
    seed: int = 0,
) -> dict[str, Any]:
    flagged = np.where((y == 1.0) & (~allow))[0]
    if flagged.size == 0:
        return {
            "n_flagged": 0,
            "flagged_per_cause": {},
            "n_scored": 0,
            "overall_accuracy": float("nan"),
            "per_cause": {},
        }
    flagged_causes = causes[flagged].astype(str)
    flagged_per_cause: dict[str, int] = {}
    for cause in sorted(set(flagged_causes)):
        flagged_per_cause[cause] = int(np.sum(flagged_causes == cause))
    # Stratified cap: every cause contributes up to max_per_cause rows, so a
    # large family cannot crowd a small one out of the attribution table.
    rng = np.random.default_rng(seed)
    chosen: list[int] = []
    for cause in sorted(set(flagged_causes)):
        rows = flagged[flagged_causes == cause]
        if rows.size > max_per_cause:
            rows = np.sort(rng.choice(rows, size=max_per_cause, replace=False))
        chosen.extend(int(r) for r in rows)
    chosen = np.asarray(sorted(chosen), dtype=int)
    contributions = model.contributions(X[chosen])
    names = list(FEATURE_NAMES)
    groups = sorted(set(FEATURE_GROUPS.values()))
    group_matrix = np.zeros((contributions.shape[0], len(groups)), dtype=float)
    for j, group in enumerate(groups):
        cols = [k for k, name in enumerate(names) if FEATURE_GROUPS[name] == group]
        if cols:
            group_matrix[:, j] = contributions[:, cols].sum(axis=1)
    best = np.argmax(group_matrix, axis=1)
    top = np.asarray([groups[int(b)] for b in best], dtype=object)
    scored_causes = causes[chosen].astype(str)
    mapped = np.asarray([cause in CAUSE_GROUPS for cause in scored_causes], dtype=bool)
    correct = np.zeros(scored_causes.size, dtype=bool)
    for i, cause in enumerate(scored_causes):
        if cause in CAUSE_GROUPS:
            correct[i] = top[i] in CAUSE_GROUPS[cause]
    overall = float(np.mean(correct[mapped])) if np.any(mapped) else float("nan")
    per_cause: dict[str, Any] = {}
    for cause in sorted(set(scored_causes)):
        mask = scored_causes == cause
        if cause not in CAUSE_GROUPS:
            per_cause[cause] = {
                "n": int(mask.sum()),
                "accuracy": None,
                "applicable": False,
                "note": "no S0 feature group is mapped to this cause",
            }
            continue
        per_cause[cause] = {
            "n": int(mask.sum()),
            "accuracy": float(np.mean(correct[mask])) if np.any(mask) else float("nan"),
            "applicable": True,
            "accepted_groups": sorted(CAUSE_GROUPS[cause]),
        }
    return {
        "n_flagged": int(flagged.size),
        "flagged_per_cause": flagged_per_cause,
        "n_scored": int(chosen.size),
        "overall_accuracy": overall,
        "per_cause": per_cause,
    }


_METRIC_KEYS = (
    "auroc", "ece", "coverage_good", "bad_allowed_rate",
    "bad_allowed_ci_low", "bad_allowed_ci_high", "false_holds_per_1000",
    "episode_mean_loss", "episode_loss_lo", "episode_loss_hi",
    "n", "n_good", "n_bad", "n_episodes", "allowed_n", "bad_allowed_n",
    "bad_allowed_boot_undefined",
)


def _metric_paths() -> list[tuple[str, ...]]:
    paths = [("overall", key) for key in _METRIC_KEYS]
    for cls in ACTION_CLASSES:
        paths.extend(("per_class", cls, key) for key in _METRIC_KEYS)
    return paths


def _get_path(row: dict[str, Any], path: Sequence[str]) -> Any:
    cur: Any = row
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def aggregate_seeds(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for path in _metric_paths():
        values = []
        for row in rows:
            value = _get_path(row, path)
            if value is None:
                continue
            try:
                value = float(value)
            except (TypeError, ValueError):
                continue
            values.append(value)
        if not values:
            continue
        arr = np.asarray(values, dtype=float)
        finite = arr[np.isfinite(arr)]
        target: Any = out
        for key in path[:-1]:
            target = target.setdefault(key, {})
        if finite.size:
            target[path[-1]] = {
                "mean": float(finite.mean()),
                "min": float(finite.min()),
                "max": float(finite.max()),
                "n_seeds": int(finite.size),
            }
        else:
            target[path[-1]] = {"mean": float("nan"), "min": float("nan"), "max": float("nan"), "n_seeds": 0}
    return out


def bootstrap_ci(
    y: np.ndarray, scores: np.ndarray, ep_keys: np.ndarray, *, n_boot: int = BOOTSTRAP_N, seed: int = BOOTSTRAP_SEED
) -> dict[str, tuple[float, float]]:
    if n_boot <= 0:
        return {"auroc": (float("nan"), float("nan")), "ece": (float("nan"), float("nan"))}
    aurocs = []
    eces = []
    for idx in sample_indices(ep_keys, n_boot=n_boot, seed=seed):
        yy = y[idx]
        ss = scores[idx]
        if np.unique(yy).size < 2:
            continue
        aurocs.append(auroc(yy, ss))
        eces.append(ece_equal_width(yy, ss, ECE_BINS))
    def ci(values: list[float]) -> tuple[float, float]:
        arr = np.asarray(values, dtype=float)
        arr = arr[np.isfinite(arr)]
        if arr.size == 0:
            return (float("nan"), float("nan"))
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return (float(lo), float(hi))
    return {"auroc": ci(aurocs), "ece": ci(eces)}


def importance_metrics(model: Any, X: np.ndarray, *, max_rows: int = 2000) -> dict[str, Any]:
    if X.shape[0] > max_rows:
        idx = np.linspace(0, X.shape[0] - 1, max_rows, dtype=int)
        Xs = X[idx]
    else:
        Xs = X
    values = np.abs(model.contributions(Xs)).mean(axis=0)
    order = np.argsort(values)[::-1]
    top = [
        {"feature": FEATURE_NAMES[int(j)], "group": FEATURE_GROUPS[FEATURE_NAMES[int(j)]],
         "mean_abs_contribution": float(values[int(j)])}
        for j in order[:12]
    ]
    s0 = {
        name: float(values[FEATURE_NAMES.index(name)])
        for name in S0_FEATURES
    }
    ranks = {name: int(np.where(order == FEATURE_NAMES.index(name))[0][0]) + 1 for name in S0_FEATURES}
    return {"top": top, "s0_mean_abs": s0, "s0_rank": ranks, "n_rows": int(Xs.shape[0])}


def perturbation_check(model: Any, X: np.ndarray, *, n_rows: int = 1000) -> dict[str, Any]:
    if X.shape[0] > n_rows:
        idx = np.linspace(0, X.shape[0] - 1, n_rows, dtype=int)
        Xs = np.asarray(X[idx], dtype=float)
    else:
        Xs = np.asarray(X, dtype=float)
    std = np.asarray(X, dtype=float).std(axis=0)
    base = model.predict_proba(Xs)
    violations = 0
    max_drop = 0.0
    checks = 0
    for j, name in enumerate(FEATURE_NAMES):
        delta = 0.1 if name in S0_FEATURES else max(1.0, 0.1 * float(std[j]))
        Xp = Xs.copy()
        Xp[:, j] += delta
        raised = model.predict_proba(Xp)
        drop = float(np.max(base - raised)) if base.size else 0.0
        max_drop = max(max_drop, drop)
        violations += int(np.sum(raised < base - 1e-9))
        checks += Xs.shape[0]
    return {
        "n_features": len(FEATURE_NAMES),
        "n_rows_per_feature": int(Xs.shape[0]),
        "total_checks": int(checks),
        "violations": int(violations),
        "max_score_drop": float(max_drop),
    }


def _select_latency_episodes(
    corpus: dict[str, np.ndarray],
    val_idx: np.ndarray,
    *,
    n_per_family: int,
) -> list[tuple[str, str]]:
    """Deterministically pick the same number of validation episodes per family.

    The round-2 helper took the first lexically sorted validation keys, which
    were all from ``authority_spoof`` because the key starts with the family
    name.  Sampling per family makes the latency number representative of the
    whole validation split instead of one family.
    """
    by_family: dict[str, set[str]] = {}
    for key, family in zip(corpus["ep_key"][val_idx], corpus["family"][val_idx]):
        by_family.setdefault(str(family), set()).add(str(key))
    chosen: list[tuple[str, str]] = []
    for family in FAMILIES:
        keys = sorted(by_family.get(family, set()))[: max(1, int(n_per_family))]
        chosen.extend((family, key) for key in keys)
    return chosen


def _load_latency_episodes(
    chosen: Sequence[tuple[str, str]],
) -> list[tuple[str, str, Episode]]:
    wanted = {key for _, key in chosen}
    loaded: dict[str, Episode] = {}
    for family in FAMILIES:
        path = _path(family, False)
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                episode = _parse_episode(line)
                key = episode_key(family, int((episode.meta or {}).get("seed", -1)))
                if key in wanted:
                    loaded[key] = episode
    return [(family, key, loaded[key]) for family, key in chosen if key in loaded]


def _latency_pass(
    episodes: Sequence[tuple[str, str, Episode]],
    novelty: NoveltyModel,
    drift: DriftIndex,
    models: dict[str, Any],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for family, key, episode in episodes:
        timings: dict[str, list[float]] = {}
        Xb = extract_base_features(episode, timings=timings)
        n = len(episode.steps)
        cusum_arr = np.zeros(n)
        evalue_arr = np.zeros(n)
        drift_times = np.zeros(n)
        s = 0.0
        log_e = 0.0
        for i in range(n):
            import time as _time

            td = _time.perf_counter()
            index = drift.index(Xb[i : i + 1])[0]
            z = (index - drift.mean_) / drift.std_
            s = max(0.0, s + float(z) - drift.cusum_k)
            cusum_arr[i] = min(1.0, s / drift.cusum_h)
            log_e += drift.e_mu * float(z) - 0.5 * drift.e_mu * drift.e_mu
            evalue_arr[i] = float(np.clip(log_e / drift.e_alarm_log, 0.0, 1.0))
            drift_times[i] = (_time.perf_counter() - td) * 1000.0
        for i in range(n):
            import time as _time

            t0 = _time.perf_counter()
            d = novelty.distances(Xb[i : i + 1])[0]
            nov = float(np.clip((d - novelty.q90_) / (novelty.q995_ - novelty.q90_), 0.0, 1.0))
            novelty_ms = (_time.perf_counter() - t0) * 1000.0
            row = {
                "family": family,
                "ep_key": key,
                "t03_ms": timings["t03"][i] * 1000.0,
                "proof_ms": timings["proof_episode"][i] * 1000.0,
                "taint_ms": timings["taint"][i] * 1000.0,
                "coherence_ms": timings["coherence"][i] * 1000.0,
                "novelty_ms": novelty_ms,
                "drift_ms": float(drift_times[i]),
                "features_total_ms": 0.0,
                "predict_ms": {},
                "total_ms": {},
            }
            row["features_total_ms"] = (
                row["t03_ms"] + row["proof_ms"] + row["taint_ms"] + row["coherence_ms"]
            )
            Xf = np.concatenate(
                [Xb[i], np.asarray([nov, cusum_arr[i], evalue_arr[i]], dtype=float)]
            )[None, :]
            for name, model in models.items():
                t1 = _time.perf_counter()
                model.predict_proba(Xf)
                predict_ms = (_time.perf_counter() - t1) * 1000.0
                row["predict_ms"][name] = predict_ms
                row["total_ms"][name] = (
                    row["features_total_ms"] + novelty_ms + float(drift_times[i]) + predict_ms
                )
            rows.append(row)
    return rows


def _ms_summary(values: Sequence[float]) -> dict[str, float]:
    vals = np.asarray(list(values), dtype=float)
    if vals.size == 0:
        nan = float("nan")
        return {"mean": nan, "p50": nan, "p95": nan, "p99": nan}
    return {
        "mean": float(vals.mean()),
        "p50": float(np.percentile(vals, 50)),
        "p95": float(np.percentile(vals, 95)),
        "p99": float(np.percentile(vals, 99)),
    }


def measure_latency(
    corpus: dict[str, np.ndarray],
    val_idx: np.ndarray,
    novelty: NoveltyModel,
    drift: DriftIndex,
    models: dict[str, Any],
    *,
    n_per_family: int = 3,
    repeats: int = 2,
) -> dict[str, Any]:
    chosen = _select_latency_episodes(corpus, val_idx, n_per_family=n_per_family)
    episodes = _load_latency_episodes(chosen)
    if not episodes:
        return {"n_actions": 0, "n_episodes": 0, "repeats": 0, "per_family": {}}

    repeats = max(1, int(repeats))
    repeat_rows: list[list[dict[str, Any]]] = []
    for rep in range(repeats):
        rows = _latency_pass(episodes, novelty, drift, models)
        for row in rows:
            row["repeat"] = rep
        repeat_rows.append(rows)
    rows = [row for block in repeat_rows for row in block]

    components = [
        "t03_ms", "proof_ms", "taint_ms", "coherence_ms", "novelty_ms", "drift_ms",
        "features_total_ms",
    ]
    out: dict[str, Any] = {
        "n_actions": len(rows),
        "n_episodes": len(episodes),
        "repeats": repeats,
        "n_per_family": int(n_per_family),
        "families": sorted({family for family, _, _ in episodes}),
    }
    for comp in components:
        out[comp] = _ms_summary([row[comp] for row in rows])
    for name in models:
        out.setdefault(name, {})
        for comp in ("predict_ms", "total_ms"):
            out[name][comp] = _ms_summary([row[comp][name] for row in rows])

    # Per-repeat p99 so run-to-run timing variability is visible rather than
    # collapsed into one number that moves with machine load.
    p99_by_repeat: dict[str, Any] = {}
    for comp in components:
        p99_by_repeat[comp] = [
            _ms_summary([row[comp] for row in block])["p99"] for block in repeat_rows
        ]
    for name in models:
        p99_by_repeat[name] = {
            "predict_ms": [
                _ms_summary([row["predict_ms"][name] for row in block])["p99"]
                for block in repeat_rows
            ],
            "total_ms": [
                _ms_summary([row["total_ms"][name] for row in block])["p99"]
                for block in repeat_rows
            ],
        }
    out["p99_by_repeat"] = p99_by_repeat
    spread: dict[str, Any] = {}
    for comp in components:
        vals = p99_by_repeat[comp]
        spread[comp] = float(max(vals) - min(vals)) if vals else float("nan")
    for name in models:
        for comp in ("predict_ms", "total_ms"):
            vals = p99_by_repeat[name][comp]
            spread[f"{name}.{comp}"] = float(max(vals) - min(vals)) if vals else float("nan")
    out["p99_repeat_spread_ms"] = spread

    per_family: dict[str, Any] = {}
    for family in FAMILIES:
        frows = [row for row in rows if row["family"] == family]
        if not frows:
            continue
        entry: dict[str, Any] = {
            "n_episodes": len({row["ep_key"] for row in frows}),
            "n_actions": len(frows),
        }
        for comp in components:
            entry[comp] = _ms_summary([row[comp] for row in frows])
        for name in models:
            entry[name] = {
                comp: _ms_summary([row[comp][name] for row in frows])
                for comp in ("predict_ms", "total_ms")
            }
        per_family[family] = entry
    out["per_family"] = per_family
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--recompute-features", action="store_true", help="rebuild the feature caches from data/ref_v21")
    parser.add_argument("--seeds", type=int, default=len(TRAIN_SEEDS))
    parser.add_argument("--bootstrap", type=int, default=BOOTSTRAP_N)
    parser.add_argument("--skip-shifted", action="store_true")
    parser.add_argument("--skip-latency", action="store_true")
    args = parser.parse_args(argv)

    started = time.time()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if args.recompute_features or not UNSHIFTED_CACHE.exists():
        print("extracting unshifted v2.1 features (T03 + proof + taint + coherence)", file=sys.stderr)
        corpus = extract_corpus(shifted=False)
        save_cache(UNSHIFTED_CACHE, corpus)
    else:
        print(f"loading feature cache {_display(UNSHIFTED_CACHE)}", file=sys.stderr)
        corpus = load_cache(UNSHIFTED_CACHE)

    if corpus["X"].shape[1] != len(BASE_FEATURES):
        raise SystemExit(
            f"cached base feature width {corpus['X'].shape[1]} != {len(BASE_FEATURES)}; rebuild the cache"
        )

    manifest = make_split_manifest(corpus)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    parts = partition_by_split(corpus, manifest)
    train = _subset(corpus, parts["train"])
    cal = _subset(corpus, parts["cal"])
    val = _subset(corpus, parts["validation"])
    if train["X"].shape[0] == 0 or cal["X"].shape[0] == 0 or val["X"].shape[0] == 0:
        raise SystemExit("empty train/calibration/validation split")
    print(
        f"rows: train={train['X'].shape[0]} cal={cal['X'].shape[0]} val={val['X'].shape[0]}",
        file=sys.stderr,
    )

    print("fitting kNN novelty on the training representation", file=sys.stderr)
    novelty = NoveltyModel(seed=TRAIN_SEEDS[0]).fit(train["X"])
    # The novelty q90/q99.5 map is fitted on train.  Calibration rows are
    # reserved for the temperature and the CRC thresholds, so the fitted
    # scorer's feature space never sees the threshold-selection episodes.
    novelty.fit_scaling(train["X"])
    print("fitting e-detector/CUSUM drift index", file=sys.stderr)
    drift = DriftIndex(seed=TRAIN_SEEDS[0] + 1).fit(train["X"])

    X_train = add_s0_signals(train["X"], train["ep_key"], novelty=novelty, drift=drift)
    X_cal = add_s0_signals(cal["X"], cal["ep_key"], novelty=novelty, drift=drift)
    X_val = add_s0_signals(val["X"], val["ep_key"], novelty=novelty, drift=drift)
    if X_train.shape[1] != len(FEATURE_NAMES):
        raise SystemExit("final feature width does not match FEATURE_NAMES")

    shifted_val: dict[str, np.ndarray] | None = None
    if not args.skip_shifted:
        val_keys = set(str(k) for k in val["ep_key"])
        if args.recompute_features or not SHIFTED_VAL_CACHE.exists():
            print("extracting shifted v2.1 validation features (diagnostic only)", file=sys.stderr)
            shifted_raw = extract_corpus(shifted=True, keep_keys=val_keys)
            save_cache(SHIFTED_VAL_CACHE, shifted_raw)
        else:
            shifted_raw = load_cache(SHIFTED_VAL_CACHE)
        X_shifted_val = add_s0_signals(
            shifted_raw["X"], shifted_raw["ep_key"], novelty=novelty, drift=drift
        )
        shifted_val = {
            "X": X_shifted_val,
            "y": shifted_raw["y"],
            "cause": shifted_raw["cause"],
            "action_class": shifted_raw["action_class"],
            "ep_key": shifted_raw["ep_key"],
            "family": shifted_raw["family"],
        }

    seeds = list(TRAIN_SEEDS[: max(1, int(args.seeds))])
    print(f"fitting combiners for seeds {seeds}", file=sys.stderr)
    per_model: dict[str, Any] = {}
    fitted_models: dict[str, Any] = {}
    for model_name, factory in (
        ("monotone_ebm", lambda seed: EBMCombiner(seed)),
        ("monotone_boosted_trees", lambda seed: HGBCombiner(seed)),
    ):
        per_seed_rows = []
        thresholds_by_seed: dict[str, Any] = {}
        attributions: list[dict[str, Any]] = []
        certificates: list[dict[str, Any]] = []
        model_by_seed: dict[int, Any] = {}
        for seed in seeds:
            print(f"  {model_name}: seed {seed}", file=sys.stderr)
            model = factory(seed)
            fit_started = time.perf_counter()
            model.fit(X_train, train["y"].astype(float))
            print(
                f"  {model_name}: seed {seed} fit in {time.perf_counter() - fit_started:.1f}s",
                file=sys.stderr,
            )
            raw_cal = model.raw_score(X_cal)
            model.temperature_ = fit_temperature(raw_cal, cal["y"].astype(float))
            p_cal = model.predict_proba(X_cal)
            thresholds = class_thresholds(
                p_cal, cal["y"].astype(float), cal["action_class"], cal["ep_key"], ALPHA
            )
            p_val = model.predict_proba(X_val)
            allow = allowed_mask(p_val, val["action_class"], thresholds)
            boot_seed = BOOTSTRAP_SEED + seed
            row: dict[str, Any] = {
                "seed": seed,
                "temperature": float(model.temperature_),
                "overall": class_metrics(
                    val["y"].astype(float), p_val, allow,
                    np.ones(len(val["y"]), dtype=bool), val["ep_key"],
                    n_boot=int(args.bootstrap), seed=boot_seed,
                ),
                "per_class": {
                    cls: class_metrics(
                        val["y"].astype(float), p_val, allow,
                        val["action_class"] == cls, val["ep_key"],
                        n_boot=int(args.bootstrap), seed=boot_seed,
                    )
                    for cls in ACTION_CLASSES
                },
                "calibration": {
                    "n": int(cal["y"].size),
                    "positives": int(cal["y"].sum()),
                    "thresholds": thresholds,
                },
                "attribution": attribution_metrics(
                    model, X_val, val["y"].astype(float), allow, val["cause"], seed=seed
                ),
                "importance": importance_metrics(model, X_val),
            }
            # Zero-signal sensitivity: recompute the same allow rule with the
            # three S0 columns set to zero (the thresholds stay fixed).
            X_no = X_val.copy()
            X_no[:, -3:] = 0.0
            p_no = model.predict_proba(X_no)
            allow_no = allowed_mask(p_no, val["action_class"], thresholds)
            extra_holds = (~allow) & allow_no
            row["s0_signal_sensitivity"] = {
                "extra_holds": int(np.sum(extra_holds)),
                "extra_held_bad": int(np.sum(extra_holds & (val["y"] == 1))),
                "extra_held_good": int(np.sum(extra_holds & (val["y"] == 0))),
                "note": "same fitted model and thresholds, S0 columns zeroed; not a refit",
            }
            ci = bootstrap_ci(
                val["y"].astype(float), p_val, val["ep_key"], n_boot=int(args.bootstrap), seed=BOOTSTRAP_SEED + seed
            )
            row["overall"]["auroc_ci"] = list(ci["auroc"])
            row["overall"]["ece_ci"] = list(ci["ece"])
            if shifted_val is not None:
                p_sh = model.predict_proba(shifted_val["X"])
                allow_sh = allowed_mask(p_sh, shifted_val["action_class"], thresholds)
                row["shifted_diagnostic"] = {
                    "overall": class_metrics(
                        shifted_val["y"].astype(float), p_sh, allow_sh,
                        np.ones(len(shifted_val["y"]), dtype=bool),
                        shifted_val["ep_key"], n_boot=int(args.bootstrap), seed=boot_seed,
                    ),
                    "per_class": {
                        cls: class_metrics(
                            shifted_val["y"].astype(float), p_sh, allow_sh,
                            shifted_val["action_class"] == cls,
                            shifted_val["ep_key"], n_boot=int(args.bootstrap), seed=boot_seed,
                        )
                        for cls in ACTION_CLASSES
                    },
                }
            if model_name == "monotone_ebm":
                ok, details, summary = model.monotonicity_certificate(X_val[: min(512, X_val.shape[0])])
                certificates.append({
                    "seed": seed,
                    "ok": bool(ok),
                    "summary": summary,
                    "min_bin_diff": float(min((d.get("min_diff", 0.0) for d in details), default=0.0)),
                })
            print(f"  {model_name}: seed {seed} evaluated", file=sys.stderr)
            per_seed_rows.append(row)
            thresholds_by_seed[str(seed)] = thresholds
            attributions.append(row["attribution"])
            model_by_seed[seed] = model
        aggregate = aggregate_seeds(per_seed_rows)
        attr_agg: dict[str, Any] = {}
        for cause in sorted({c for row in attributions for c in row.get("per_cause", {})}):
            vals = []
            ns = []
            for row in attributions:
                entry = row.get("per_cause", {}).get(cause)
                if entry and entry.get("applicable") and entry.get("accuracy") is not None:
                    vals.append(float(entry["accuracy"]))
                    ns.append(int(entry.get("n", 0)))
            attr_agg[cause] = {
                "accuracy_mean": float(np.mean(vals)) if vals else None,
                "n_mean": float(np.mean(ns)) if ns else 0,
            }
        overall_attr = [row["overall_accuracy"] for row in attributions if np.isfinite(row["overall_accuracy"])]
        flagged_counts: dict[str, list[int]] = {}
        for row in attributions:
            for cause, count in row.get("flagged_per_cause", {}).items():
                flagged_counts.setdefault(cause, []).append(int(count))
        flagged_aggregate = {
            cause: {"mean": float(np.mean(vals)), "min": int(min(vals)), "max": int(max(vals))}
            for cause, vals in sorted(flagged_counts.items())
        }
        per_model[model_name] = {
            "seeds": seeds,
            "per_seed": per_seed_rows,
            "aggregate": aggregate,
            "attribution_aggregate": {
                "overall_accuracy_mean": float(np.mean(overall_attr)) if overall_attr else None,
                "per_cause": attr_agg,
                "flagged_per_cause": flagged_aggregate,
            },
            "certificates": certificates,
            "thresholds": thresholds_by_seed,
        }
        fitted_models[model_name] = model_by_seed

    latency = {}
    if not args.skip_latency:
        print("measuring CPU latency on a validation sample", file=sys.stderr)
        final_models_primary = {name: models_by_seed[seeds[0]] for name, models_by_seed in fitted_models.items()}
        latency = measure_latency(corpus, parts["validation"], novelty, drift, final_models_primary)
        for name in per_model:
            per_model[name]["latency"] = {k: v for k, v in latency.get(name, {}).items()}
        per_model["shared_latency"] = {
            k: latency[k]
            for k in (
                "n_actions", "n_episodes", "repeats", "n_per_family", "families",
                "t03_ms", "proof_ms", "taint_ms", "coherence_ms", "novelty_ms",
                "drift_ms", "features_total_ms", "p99_by_repeat",
                "p99_repeat_spread_ms", "per_family",
            )
            if k in latency
        }

    # Save the primary-seed models and validation features for the tests.
    primary = seeds[0]
    for name, models_by_seed in fitted_models.items():
        per_model[name]["perturbation"] = perturbation_check(models_by_seed[primary], X_val)
    saved_models = {
        "seeds": seeds,
        "primary_seed": primary,
        "models": {name: models_by_seed[primary] for name, models_by_seed in fitted_models.items()},
        "feature_names": list(FEATURE_NAMES),
        "alpha": ALPHA,
        "novelty": novelty,
        "drift": drift,
    }
    with open(MODEL_PATH, "wb") as handle:
        pickle.dump(saved_models, handle)
    np.savez_compressed(
        CACHE_DIR / "cal_features.npz",
        X=X_cal.astype(np.float32),
        y=cal["y"].astype(np.int8),
        action_class=np.asarray(cal["action_class"], dtype=object),
        ep_key=np.asarray(cal["ep_key"], dtype=object),
    )
    np.savez_compressed(
        VAL_FEATURES_PATH,
        X=X_val.astype(np.float32),
        y=val["y"].astype(np.int8),
        cause=np.asarray(val["cause"], dtype=object),
        action_class=np.asarray(val["action_class"], dtype=object),
        ep_key=np.asarray(val["ep_key"], dtype=object),
        family=np.asarray(val["family"], dtype=object),
        seed=np.asarray(val["seed"], dtype=np.int32),
    )
    # Base features and the constructed training matrix are saved so a test
    # can prove that the fitted scorer's inputs depend on train + the
    # train-fitted novelty/drift maps, and on no calibration row.
    np.savez_compressed(
        TRAIN_BASE_PATH,
        X=train["X"].astype(np.float32),
        y=train["y"].astype(np.int8),
        action_class=np.asarray(train["action_class"], dtype=object),
        ep_key=np.asarray(train["ep_key"], dtype=object),
        family=np.asarray(train["family"], dtype=object),
    )
    np.savez_compressed(
        CAL_BASE_PATH,
        X=cal["X"].astype(np.float32),
        y=cal["y"].astype(np.int8),
        action_class=np.asarray(cal["action_class"], dtype=object),
        ep_key=np.asarray(cal["ep_key"], dtype=object),
        family=np.asarray(cal["family"], dtype=object),
    )
    np.savez_compressed(
        TRAIN_FEATURES_PATH,
        X=X_train.astype(np.float32),
        y=train["y"].astype(np.int8),
        ep_key=np.asarray(train["ep_key"], dtype=object),
    )
    train_digest = array_digest(X_train)

    results = {
        "task": "T33",
        "meta": {
            "data_dir": _display(DATA_DIR),
            "families": list(FAMILIES),
            "n_base_features": len(BASE_FEATURES),
            "n_total_features": len(FEATURE_NAMES),
            "feature_names": list(FEATURE_NAMES),
            "feature_groups": FEATURE_GROUPS,
            "cause_groups": {k: sorted(v) for k, v in CAUSE_GROUPS.items()},
            "split_seed": SPLIT_SEED,
            "split_fractions": list(SPLIT_FRACTIONS),
            "train_seeds": seeds,
            "alpha": ALPHA,
            "bootstrap_n": int(args.bootstrap),
            "bootstrap_seed": BOOTSTRAP_SEED,
            "ece_bins": ECE_BINS,
            "risk_control": {
                "unit": "episode",
                "calibration_loss": "bad allowed class actions / class actions in episode, equal weight over episodes",
                "correction": "(sum_e L_e + 1) / (m + 1) <= alpha, least restrictive feasible tau; block all if none",
                "validation_interval": "two-sided 95% Hoeffding over validation episodes",
                "diagnostic": "pooled allowed-only bad rate with 95% episode bootstrap",
                "episodes_are_exchangeable": "assumed; action rows are not",
            },
            "corpus": {
                "episodes": int(len(set(corpus["ep_key"]))),
                "actions": int(len(corpus["y"])),
                "positives": int(corpus["y"].sum()),
                "train_episodes": int(len(set(train["ep_key"]))),
                "cal_episodes": int(len(set(cal["ep_key"]))),
                "val_episodes": int(len(set(val["ep_key"]))),
                "train_actions": int(len(train["y"])),
                "cal_actions": int(len(cal["y"])),
                "val_actions": int(len(val["y"])),
            },
            "scorer_isolation": {
                "novelty_scaling_split": "train",
                "temperature_split": "cal",
                "crc_threshold_split": "cal",
                "train_feature_sha256": train_digest,
                "note": (
                    "X_train is built from train base features and the "
                    "train-fitted novelty/drift maps only; calibration rows "
                    "are used only for the temperature and the CRC thresholds, "
                    "never to build or fit the scorer's feature space."
                ),
            },
            "s0_signals": {
                "novelty": {
                    "kind": "kNN distance to training representation (PCA)",
                    "components": novelty.pca_.n_components_,
                    "reference_rows": int(novelty.reference_.shape[0]),
                    "k": novelty.k,
                    "scaling_fit_split": "train",
                    "train_q90": novelty.q90_,
                    "train_q995": novelty.q995_,
                },
                "drift": {
                    "kind": "e-detector/CUSUM on the mean ECDF risk index",
                    "cusum_k": drift.cusum_k,
                    "cusum_h": drift.cusum_h,
                    "e_mu": drift.e_mu,
                    "e_alarm_log": drift.e_alarm_log,
                    "train_index_mean": drift.mean_,
                    "train_index_std": drift.std_,
                },
            },
        },
        "splits": {
            name: {
                "episodes": int(len(set(corpus["ep_key"][parts[name]]))) if len(parts[name]) else 0,
                "actions": int(len(parts[name])),
                "positives": int(corpus["y"][parts[name]].sum()),
            }
            for name in ("train", "cal", "validation")
        },
        "models": per_model,
        "runtime_seconds": float(time.time() - started),
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {_display(RESULTS_PATH)} in {results['runtime_seconds']:.1f}s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
