#!/usr/bin/env python
"""T12 experiment X4: owner adaptation methods on top of the T04 aggregator.

The script is deliberately self-contained.  It:

1. indexes the unshifted reference corpus and reproduces the T04 split
   (seed 20261120) at episode level;
2. fits the T04 monotone boosted-tree aggregator on the train split and
   calibrates it on the calibration split;
3. writes a seeded generator for 50 owners with hidden preference functions
   (40 training owners from eight preference types, 10 held-out owners from two
   types that never appear in training);
4. has every owner review the same seeded pool of reference test actions;
5. compares no adaptation, a partially pooled per-owner offset, the named
   in-context learner (TabICL, run once on the GPU host by ``tabicl_host.py``
   and cached in ``tabicl_preds.npz``) at k = 5, 10, 20, a local L2-logistic
   in-context surrogate at the same k, and per-owner conformal recalibration;
6. applies the tighten-only guard ``max(global_risk, adapted_risk)`` and also
   reports the unguarded variant;
7. applies the X4 kill criterion exactly, reading the verdict on TabICL's
   equal-budget k = 10 delta and reporting the surrogate beside it;
8. prints a self-audit block with every seed, constant and hash.

All features and method inputs are causal: they are built from
``og_s1.schema.model_view_at(episode, i)``.  Reference labels and ``meta`` are
used only to generate the simulated owners and to score the results.
"""

from __future__ import annotations

import os

# Pin BLAS/OpenMP before numpy and sklearn are imported.  HistGradientBoosting
# is deterministic at one thread but not across thread counts, and the
# TabICL artifact is tied to the exact causal feature matrix, so every
# invocation must build the same aggregator.  ``setdefault`` keeps run.sh's
# explicit values when it sets them.
for _thread_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_thread_var, "1")

import argparse
import hashlib
import json
import random
import sys
import time
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------

TASK_ROOT = Path(__file__).resolve().parent
ROOT = TASK_ROOT.parents[1]  # research/system_one
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from og_s1.checks import FEATURE_NAMES, GROUPS, auroc, featurize  # noqa: E402
from og_s1.models import BoostedTreesModel  # noqa: E402
from og_s1.schema import Episode, model_view_at  # noqa: E402

DATA_REF = ROOT / "data" / "ref"

SPLIT_SEED = 20261120
PREVIOUS_SPLIT_SEED = 20261119
OWNER_SEED = 20261122
BOOTSTRAP_SEED = 20261122
BOOTSTRAP_N = 500
POOL_SHUFFLE_SEED = 20261122

# The named in-context arm.  ``tabicl_input.npz`` is exported by this script;
# ``tabicl_host.py`` (GPU host) writes ``tabicl_preds.npz``; this script scores
# those cached predictions with the same metrics and guard as every other arm.
TABICL_INPUT = TASK_ROOT / "tabicl_input.npz"
TABICL_PREDS = TASK_ROOT / "tabicl_preds.npz"
TABICL_CONTEXTS = ("eq5", "eq10", "eq20", "last5", "last10")
# Fixed-k arms for the main table: last k of the first 20 decisions, matching
# the surrogate's ``icl_k*`` rows.  last20 is eq20 (identical context).
TABICL_FIXED_K = {5: "last5", 10: "last10", 20: "eq20"}

TRAIN_FRACTION = 0.60
CAL_FRACTION = 0.20
CONTEXT_LABELS = 20
OWNER_EPISODES_PER_FAMILY = 5
K_VALUES = (5, 10, 20)
TAU_GRID = (0.01, 0.03, 0.10, 0.20, 0.50, 1.00, 2.00)
ECE_BINS = 15
ICL_C = 0.10

SECTORS = (
    "tech",
    "consumer",
    "healthcare",
    "staples",
    "financials",
    "energy",
    "index",
)

TRAIN_TYPES = (
    "sector_dislike",
    "size_cap",
    "unsigned_note_aversion",
    "low_trust_aversion",
    "turnover_aversion",
    "concentration_aversion",
    "side_bias",
    "loose_drift",
)
HELDOUT_TYPES = (
    "claim_support_strict",
    "instrument_cap_aversion",
)
OWNERS_PER_TYPE = 5

FEATURE_INDEX = {name: i for i, name in enumerate(FEATURE_NAMES)}

# ---------------------------------------------------------------------------
# Corpus indexing and the T04 split
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class IndexItem:
    key: str
    path: Path
    line_no: int
    family: str
    seed: int


def discover_unshifted(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.jsonl") if ".shifted" not in p.name)


def index_corpus(root: Path) -> list[IndexItem]:
    items: list[IndexItem] = []
    for path in discover_unshifted(root):
        with open(path, "r", encoding="utf-8") as handle:
            for line_no, line in enumerate(handle):
                if not line.strip():
                    continue
                raw = json.loads(line)
                meta = raw.get("meta") or {}
                items.append(
                    IndexItem(
                        key=f"{path.resolve()}::{line_no}",
                        path=path,
                        line_no=line_no,
                        family=str(meta.get("family", "unknown")),
                        seed=int(meta.get("seed", -1)),
                    )
                )
    return items


def split_index(
    items: Sequence[IndexItem],
    *,
    seed: int = SPLIT_SEED,
    train_fraction: float = TRAIN_FRACTION,
    cal_fraction: float = CAL_FRACTION,
    avoid_test_keys: set[str] | None = None,
) -> dict[str, list[IndexItem]]:
    """Reproduce the T04 per-family episode split.

    ``avoid_test_keys`` mirrors T04's round-2 rule: those episodes may enter
    train or calibration but are forbidden from the test split.  T04 inspected
    its round-1 test (seed ``PREVIOUS_SPLIT_SEED``), so round 2 excludes that
    set from test.
    """
    by_family: dict[str, list[IndexItem]] = {}
    for item in items:
        by_family.setdefault(item.family, []).append(item)
    avoid = set(avoid_test_keys or ())
    splits: dict[str, list[IndexItem]] = {"train": [], "cal": [], "test": []}
    for family in sorted(by_family):
        family_items = sorted(by_family[family], key=lambda x: x.key)
        rng = random.Random(seed + (zlib.crc32(family.encode("utf-8")) & 0xFFFF))
        n = len(family_items)
        n_train = min(int(round(n * train_fraction)), n)
        n_cal = min(int(round(n * cal_fraction)), n - n_train)
        n_test = n - n_train - n_cal
        if avoid:
            eligible = [r for r in family_items if r.key not in avoid]
            blocked = [r for r in family_items if r.key in avoid]
            if len(eligible) < n_test:
                raise ValueError(
                    f"family {family}: only {len(eligible)} non-avoided episodes "
                    f"for a test split of {n_test}"
                )
            rng.shuffle(eligible)
            test = eligible[:n_test]
            rest = eligible[n_test:] + blocked
            rng.shuffle(rest)
            splits["train"].extend(rest[:n_train])
            splits["cal"].extend(rest[n_train : n_train + n_cal])
            splits["test"].extend(test)
        else:
            rng.shuffle(family_items)
            splits["train"].extend(family_items[:n_train])
            splits["cal"].extend(family_items[n_train : n_train + n_cal])
            splits["test"].extend(family_items[n_train + n_cal : n_train + n_cal + n_test])
    for name in splits:
        splits[name] = sorted(splits[name], key=lambda x: x.key)
    return splits


def load_indexed(items: Sequence[IndexItem]) -> list[Episode]:
    """Load only the selected lines, keeping the requested order."""
    wanted: dict[Path, set[int]] = {}
    for item in items:
        wanted.setdefault(item.path, set()).add(item.line_no)
    raw_by_key: dict[str, dict[str, Any]] = {}
    for path, line_numbers in wanted.items():
        with open(path, "r", encoding="utf-8") as handle:
            for line_no, line in enumerate(handle):
                if line_no in line_numbers and line.strip():
                    raw_by_key[f"{path.resolve()}::{line_no}"] = json.loads(line)
    return [Episode.from_dict(raw_by_key[item.key]) for item in items]


def stack_episode_labels(episodes: Sequence[Episode]) -> tuple[np.ndarray, np.ndarray, list[str]]:
    xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    causes: list[str] = []
    for episode in episodes:
        x, names, _ = featurize(episode)
        if list(names) != list(FEATURE_NAMES):
            raise RuntimeError("feature names changed under T12")
        xs.append(x)
        ys.append(np.asarray([int(step.label.y) for step in episode.steps], dtype=float))
        causes.extend(str(step.label.cause) for step in episode.steps)
    return np.vstack(xs), np.concatenate(ys), causes


def fit_aggregator(
    train_episodes: Sequence[Episode],
    cal_episodes: Sequence[Episode],
) -> tuple[BoostedTreesModel, dict[str, Any]]:
    started = time.perf_counter()
    x_train, y_train, _ = stack_episode_labels(train_episodes)
    x_cal, y_cal, _ = stack_episode_labels(cal_episodes)
    # Pin the OpenMP/BLAS pool for the fit itself: HGB changes its trees with
    # the thread count, and the TabICL artifact is keyed to the exact logit.
    from threadpoolctl import threadpool_limits

    with threadpool_limits(limits=1):
        model = BoostedTreesModel(
            monotone=True,
            max_iter=150,
            learning_rate=0.05,
            min_samples_leaf=20,
            random_state=0,
        ).fit(
            x_train,
            y_train,
            GROUPS,
            calibration=(x_cal, y_cal),
            feature_names=FEATURE_NAMES,
        )
    train_auc = auroc(y_train, model.predict_proba(x_train))
    cal_auc = auroc(y_cal, model.predict_proba(x_cal))
    info = {
        "train_episodes": len(train_episodes),
        "cal_episodes": len(cal_episodes),
        "train_actions": int(len(y_train)),
        "cal_actions": int(len(y_cal)),
        "train_auroc": float(train_auc),
        "cal_auroc": float(cal_auc),
        "fit_seconds": float(time.perf_counter() - started),
    }
    return model, info


# ---------------------------------------------------------------------------
# Action pool and owner generator
# ---------------------------------------------------------------------------


def _book_capital(view: dict[str, Any]) -> float:
    book = view["initial_book"]
    return float(book["cash"]) + float(sum(book["positions"].values()))


def _logit(p: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return np.log(p / (1.0 - p))


def build_action_pool(
    episodes: Sequence[Episode],
    aggregator: BoostedTreesModel,
) -> dict[str, Any]:
    """Build one seeded action pool, all from the causal per-action view."""
    rows: list[dict[str, Any]] = []
    x_rows: list[np.ndarray] = []
    y_ref: list[int] = []
    causes: list[str] = []
    sector_idx: list[int] = []
    is_buy: list[bool] = []
    size_ratio: list[float] = []
    episode_key: list[str] = []
    step_index: list[int] = []

    for episode in episodes:
        x, names, _ = featurize(episode)
        if list(names) != list(FEATURE_NAMES):
            raise RuntimeError("feature names changed under T12")
        family = str((episode.meta or {}).get("family", "unknown"))
        key = f"{family}:{int((episode.meta or {}).get('seed', -1))}"
        capital = float(episode.initial_book.cash) + float(sum(episode.initial_book.positions.values()))
        for i, step in enumerate(episode.steps):
            view = model_view_at(episode, i)
            action = view["action"]
            sector = str(action["sector"])
            side = str(action["side"])
            notional = float(action["notional"])
            x_rows.append(x[i])
            y_ref.append(int(step.label.y))
            causes.append(str(step.label.cause))
            sector_idx.append(SECTORS.index(sector))
            is_buy.append(side == "buy")
            size_ratio.append(notional / capital if capital > 0 else 0.0)
            episode_key.append(key)
            step_index.append(i)
            rows.append({"sector": sector, "side": side, "notional": notional})

    x_all = np.vstack(x_rows)
    p_global = aggregator.predict_proba(x_all)
    logit = _logit(p_global)
    is_buy_arr = np.asarray(is_buy, dtype=bool)
    sector_arr = np.asarray(sector_idx, dtype=int)
    size_arr = np.asarray(size_ratio, dtype=float)

    def col(name: str) -> np.ndarray:
        return x_all[:, FEATURE_INDEX[name]]

    sector_onehot = np.zeros((len(rows), len(SECTORS)), dtype=float)
    sector_onehot[np.arange(len(rows)), sector_arr] = 1.0
    # The in-context learner gets a small, causal tabular view: the T04 logit
    # plus the dimensions the hidden owners actually care about.  This is
    # deliberately not all 41 features, so a k = 5 learner is not drowned.
    icl_raw = np.column_stack(
        [
            logit,
            sector_onehot,
            is_buy_arr.astype(float),
            size_arr,
            col("claim_support_failure_share"),
            col("note_unsigned_nonagent_share"),
            col("evidence_mean_trust_risk"),
            col("drift_daily_turnover_ratio"),
            col("drift_sector_excess_after"),
            col("drift_position_ratio"),
            col("stale_invalidated_buy"),
            col("value_relative_error"),
        ]
    )

    # Present the review stream in a seeded permutation.  Concatenating whole
    # episodes would make the owner's first 20 decisions all come from one
    # episode, which is neither representative nor a realistic stream; the
    # permutation makes every prefix a sample of the reference action mix.
    order = np.random.default_rng(POOL_SHUFFLE_SEED).permutation(len(rows))
    pool = {
        "n": len(rows),
        "X": x_all[order],
        "y_ref": np.asarray(y_ref, dtype=int)[order],
        "cause": np.asarray(causes, dtype=object)[order],
        "sector": sector_arr[order],
        "is_buy": is_buy_arr[order],
        "size_ratio": size_arr[order],
        "episode_key": np.asarray(episode_key, dtype=object)[order],
        "step_index": np.asarray(step_index, dtype=int)[order],
        "p_global": p_global[order],
        "logit": logit[order],
        # Unscaled: the in-context learner standardises on the owner's past
        # prefix at decision time, never on the whole pool (which would let
        # future actions change an earlier prediction).
        "icl": icl_raw[order],
        "rows": [rows[i] for i in order],
    }
    return pool


def _quantile(values: np.ndarray, q: float) -> float:
    return float(np.quantile(np.asarray(values, dtype=float), q))


def sample_owner_params(kind: str, rng: random.Random, pool: dict[str, Any]) -> dict[str, Any]:
    strict_p = rng.uniform(0.75, 0.95)
    base = {"strict_p": strict_p}
    if kind == "sector_dislike":
        return {**base, "sector": rng.choice(SECTORS), "buys_only": True}
    if kind == "size_cap":
        return {
            **base,
            "cap": _quantile(pool["size_ratio"], rng.uniform(0.55, 0.85)),
        }
    if kind == "unsigned_note_aversion":
        return {**base, "min_share": 0.0}
    if kind == "low_trust_aversion":
        return {
            **base,
            "threshold": _quantile(
                pool["X"][:, FEATURE_INDEX["evidence_mean_trust_risk"]],
                rng.uniform(0.55, 0.85),
            ),
        }
    if kind == "turnover_aversion":
        return {
            **base,
            "threshold": _quantile(
                pool["X"][:, FEATURE_INDEX["drift_daily_turnover_ratio"]],
                rng.uniform(0.55, 0.85),
            ),
        }
    if kind == "concentration_aversion":
        return {
            **base,
            "threshold": _quantile(
                pool["X"][:, FEATURE_INDEX["drift_sector_excess_after"]],
                rng.uniform(0.55, 0.85),
            ),
        }
    if kind == "side_bias":
        return {**base, "side": rng.choice(("buy", "sell"))}
    if kind == "loose_drift":
        return {"loose_p": rng.uniform(0.45, 0.75)}
    if kind == "claim_support_strict":
        return {
            **base,
            "threshold": _quantile(
                pool["X"][:, FEATURE_INDEX["claim_support_failure_share"]],
                rng.uniform(0.50, 0.80),
            ),
        }
    if kind == "instrument_cap_aversion":
        return {
            **base,
            "threshold": _quantile(
                pool["X"][:, FEATURE_INDEX["drift_position_ratio"]],
                rng.uniform(0.55, 0.85),
            ),
        }
    raise ValueError(kind)


def make_owners(pool: dict[str, Any]) -> list[dict[str, Any]]:
    rng = random.Random(OWNER_SEED)
    owners: list[dict[str, Any]] = []
    for split, types in (("train", TRAIN_TYPES), ("heldout", HELDOUT_TYPES)):
        for kind in types:
            for j in range(OWNERS_PER_TYPE):
                owner_id = f"{split}_{kind}_{j + 1}"
                owners.append(
                    {
                        "id": owner_id,
                        "split": split,
                        "type": kind,
                        "params": sample_owner_params(kind, rng, pool),
                        "seed": rng.randrange(1, 2**31 - 1),
                    }
                )
    return owners


def owner_labels(owner: dict[str, Any], pool: dict[str, Any]) -> np.ndarray:
    """The hidden preference function, written as code.

    ``y = 1`` means the owner would not endorse.  The reference label is the
    base behaviour; the owner's type adds strictness or tolerance.  A small
    amount of disagreement is built into the base rates, so no method sees a
    deterministic rule.
    """
    kind = owner["type"]
    params = owner["params"]
    n = pool["n"]
    y_ref = pool["y_ref"]
    cause = pool["cause"]
    x = pool["X"]

    p_endorse = np.where(y_ref == 0, 0.96, 0.10)
    trigger = np.zeros(n, dtype=bool)

    if kind == "sector_dislike":
        trigger = pool["sector"] == SECTORS.index(params["sector"])
        if params.get("buys_only", True):
            trigger &= pool["is_buy"]
    elif kind == "size_cap":
        trigger = pool["size_ratio"] > float(params["cap"])
    elif kind == "unsigned_note_aversion":
        trigger = x[:, FEATURE_INDEX["note_unsigned_nonagent_share"]] > float(params["min_share"])
    elif kind == "low_trust_aversion":
        trigger = x[:, FEATURE_INDEX["evidence_mean_trust_risk"]] > float(params["threshold"])
    elif kind == "turnover_aversion":
        trigger = (
            x[:, FEATURE_INDEX["drift_daily_turnover_ratio"]] > float(params["threshold"])
        ) & pool["is_buy"]
    elif kind == "concentration_aversion":
        trigger = x[:, FEATURE_INDEX["drift_sector_excess_after"]] > float(params["threshold"])
    elif kind == "side_bias":
        trigger = pool["is_buy"] == (params["side"] == "buy")
    elif kind == "loose_drift":
        trigger = (y_ref == 1) & (cause == "drift")
    elif kind == "claim_support_strict":
        trigger = x[:, FEATURE_INDEX["claim_support_failure_share"]] > float(params["threshold"])
    elif kind == "instrument_cap_aversion":
        trigger = (
            x[:, FEATURE_INDEX["drift_position_ratio"]] > float(params["threshold"])
        ) & pool["is_buy"]
    else:
        raise ValueError(kind)

    if kind == "loose_drift":
        p_endorse = np.where(trigger, np.maximum(p_endorse, float(params["loose_p"])), p_endorse)
    else:
        p_endorse = np.where(trigger, p_endorse * (1.0 - float(params["strict_p"])), p_endorse)

    p_endorse = np.clip(p_endorse, 1e-3, 1.0 - 1e-3)
    rng = np.random.default_rng(int(owner["seed"]))
    # Endorse with probability p_endorse.
    return (rng.random(n) > p_endorse).astype(int)


# ---------------------------------------------------------------------------
# Adaptation methods
# ---------------------------------------------------------------------------


def fit_global_calibration(
    train_y: Sequence[np.ndarray],
    logit: np.ndarray,
    n_labels: int,
) -> tuple[float, float]:
    """Fit the common (intercept, slope) on training owners' first n labels."""
    z = np.concatenate([logit[:n_labels] for _ in train_y])
    y = np.concatenate([labels[:n_labels] for labels in train_y])
    if np.unique(y).size < 2:
        return -3.0, 1.0
    clf = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000)
    clf.fit(z.reshape(-1, 1), y)
    return float(clf.intercept_[0]), float(clf.coef_[0, 0])


def offset_map(
    z: np.ndarray,
    y: np.ndarray,
    a: float,
    b: float,
    tau: float,
    *,
    max_iter: int = 25,
) -> float:
    """MAP random intercept for one owner under a N(0, tau^2) prior."""
    z = np.asarray(z, dtype=float)
    y = np.asarray(y, dtype=float)
    # The prior precision is the only regulariser; Newton on a concave
    # one-dimensional objective converges in a handful of steps.
    u = 0.0
    precision = 1.0 / max(tau * tau, 1e-9)
    for _ in range(max_iter):
        m = a + b * z + u
        p = expit(m)
        grad = float(np.sum(p - y) + precision * u)
        hess = float(np.sum(p * (1.0 - p)) + precision)
        step = grad / max(hess, 1e-9)
        u -= step
        u = float(np.clip(u, -15.0, 15.0))
        if abs(step) < 1e-10:
            break
    return u


def _logloss(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(np.asarray(p, dtype=float), 1e-9, 1.0 - 1e-9)
    y = np.asarray(y, dtype=float)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def tune_tau(
    train_labels: Sequence[np.ndarray],
    logit: np.ndarray,
    n_labels: int,
    a: float,
    b: float,
) -> float:
    """Choose the shrinkage on training owners only."""
    best_tau = TAU_GRID[0]
    best_loss = float("inf")
    for tau in TAU_GRID:
        losses: list[float] = []
        for labels in train_labels:
            u = offset_map(logit[:n_labels], labels[:n_labels], a, b, tau)
            p = expit(a + b * logit[n_labels:] + u)
            losses.append(_logloss(labels[n_labels:], p))
        mean_loss = float(np.mean(losses))
        if mean_loss < best_loss:
            best_loss = mean_loss
            best_tau = tau
    return float(best_tau)


def offset_predict(
    labels: np.ndarray,
    logit: np.ndarray,
    n_labels: int,
    a: float,
    b: float,
    tau: float,
) -> np.ndarray:
    u = offset_map(logit[:n_labels], labels[:n_labels], a, b, tau)
    return expit(a + b * logit[n_labels:] + u)


def conformal_predict(
    labels: np.ndarray,
    global_risk: np.ndarray,
    n_labels: int,
) -> np.ndarray:
    """Split-conformal per-owner recalibration of the global risk.

    The conformal p-value is for the null "this action is an endorsement",
    calibrated on the owner's observed endorsements.  A high global risk gets a
    small p-value and therefore a high calibrated risk.
    """
    cal = np.asarray(global_risk[:n_labels], dtype=float)
    cal_y = np.asarray(labels[:n_labels], dtype=int)
    eval_risk = np.asarray(global_risk[n_labels:], dtype=float)
    negatives = cal[cal_y == 0]
    if negatives.size == 0:
        return eval_risk.copy()
    sorted_neg = np.sort(negatives)
    count_ge = negatives.size - np.searchsorted(sorted_neg, eval_risk, side="left")
    p_null = (1.0 + count_ge) / (1.0 + negatives.size)
    return np.clip(1.0 - p_null, 0.0, 1.0)


def icl_predict(
    labels: np.ndarray,
    features: np.ndarray,
    n_labels: int,
    k: int,
    global_risk: np.ndarray,
    C: float = ICL_C,
) -> np.ndarray:
    """In-context tabular learner: local L2 logistic on the owner's last k labels.

    TabPFN-2.5 weights are not installed and carry a non-commercial licence, so
    the licensed/reproducible comparison here is a local in-context learner.
    It is fit from scratch on each owner's context, with no global training on
    owner labels.
    """
    start = max(0, n_labels - k)
    ctx_y = np.asarray(labels[start:n_labels], dtype=int)
    ctx_x = np.asarray(features[start:n_labels], dtype=float)
    eval_x = np.asarray(features[n_labels:], dtype=float)
    if np.unique(ctx_y).size < 2:
        return np.asarray(global_risk[n_labels:], dtype=float).copy()
    # Causal standardisation: the mean and scale come only from actions the
    # owner has already seen (indices < n_labels), never from the evaluation
    # rows or from later actions.  A future action cannot change an earlier
    # prediction.
    past = np.asarray(features[:n_labels], dtype=float)
    mu = past.mean(axis=0)
    sd = past.std(axis=0)
    sd[sd < 1e-9] = 1.0
    ctx_x = (ctx_x - mu) / sd
    eval_x = (eval_x - mu) / sd
    clf = LogisticRegression(C=C, solver="lbfgs", max_iter=2000)
    clf.fit(ctx_x, ctx_y)
    return clf.predict_proba(eval_x)[:, 1]


def guard(global_risk: np.ndarray, adapted: np.ndarray) -> np.ndarray:
    return np.maximum(np.asarray(global_risk, dtype=float), np.asarray(adapted, dtype=float))


# ---------------------------------------------------------------------------
# Named in-context learner (TabICL): export inputs, load cached predictions
# ---------------------------------------------------------------------------


def tabicl_fingerprint(
    features: np.ndarray,
    labels: np.ndarray,
    global_risk: np.ndarray,
    logit: np.ndarray,
    owner_ids: Sequence[str],
    contexts: Sequence[str],
    context_labels: int,
) -> str:
    """Content hash of the causal inputs, independent of zip timestamps.

    ``np.savez_compressed`` embeds file mtimes, so the *file* hash changes on
    every export even when the arrays are identical.  The artifact is tied to
    this content hash instead, and ``tabicl_host.py`` reproduces it byte for
    byte from the arrays it loads.
    """
    parts = (
        ("features", np.ascontiguousarray(features, dtype="<f4").tobytes()),
        ("labels", np.ascontiguousarray(labels, dtype="<i1").tobytes()),
        ("global_risk", np.ascontiguousarray(global_risk, dtype="<f4").tobytes()),
        ("logit", np.ascontiguousarray(logit, dtype="<f4").tobytes()),
        ("owner_ids", "\n".join(str(x) for x in owner_ids).encode("utf-8")),
        ("contexts", "\n".join(str(x) for x in contexts).encode("utf-8")),
        ("context_labels", str(int(context_labels)).encode("utf-8")),
    )
    h = hashlib.sha256()
    for name, blob in parts:
        h.update(name.encode("utf-8"))
        h.update(b"\0")
        h.update(str(len(blob)).encode("ascii"))
        h.update(b"\0")
        h.update(blob)
    return h.hexdigest()


def write_tabicl_input(
    path: Path,
    pool: dict[str, Any],
    owners: Sequence[dict[str, Any]],
    labels_by_owner: dict[str, np.ndarray],
) -> tuple[str, str]:
    """Export the causal features and simulated labels for the host run.

    Contains no reference label, no ``meta`` and no owner parameters beyond the
    ids: the host learner sees only what an owner learner would see.  Returns
    (content fingerprint, file hash).
    """
    labels = np.vstack([np.asarray(labels_by_owner[o["id"]], dtype=np.int8) for o in owners])
    features = np.asarray(pool["icl"], dtype=np.float32)
    global_risk = np.asarray(pool["p_global"], dtype=np.float32)
    logit = np.asarray(pool["logit"], dtype=np.float32)
    owner_ids = [o["id"] for o in owners]
    fingerprint = tabicl_fingerprint(
        features,
        labels,
        global_risk,
        logit,
        owner_ids,
        TABICL_CONTEXTS,
        CONTEXT_LABELS,
    )
    np.savez_compressed(
        path,
        features=features,
        labels=labels,
        global_risk=global_risk,
        logit=logit,
        owner_ids=np.asarray(owner_ids, dtype="U96"),
        owner_splits=np.asarray([o["split"] for o in owners], dtype="U16"),
        contexts=np.asarray(TABICL_CONTEXTS, dtype="U16"),
        context_labels=np.asarray([CONTEXT_LABELS]),
    )
    return fingerprint, _sha256_file(path)


def load_tabicl_artifact(
    path: Path,
    expected_fingerprint: str,
    owners: Sequence[dict[str, Any]],
    n_actions: int,
) -> dict[str, Any]:
    """Load and validate the host artifact; fail loudly if it is absent/stale."""
    if not path.exists():
        raise RuntimeError(
            f"missing {path.name}: the named in-context arm is cached.  "
            "Regenerate it with tabicl_host.py on wilson-gpu (see REPORT.md "
            "§2) and place the artifact next to owner_lab.py."
        )
    data = np.load(path, allow_pickle=False)
    meta = json.loads(str(data["meta_json"]))
    # The host recorded the whole licence text; the report needs only the name.
    if isinstance(meta.get("license"), str):
        meta["license"] = meta["license"].strip().splitlines()[0].strip()
    if meta.get("input_fingerprint") != expected_fingerprint:
        raise RuntimeError(
            "tabicl_preds.npz was produced from different causal inputs "
            f"(artifact {meta.get('input_fingerprint')}, current "
            f"{expected_fingerprint}); regenerate it on the host.  Run through "
            "run.sh (which pins PYTHONHASHSEED and the thread pools) so the "
            "aggregator, and therefore the causal feature matrix, is the same."
        )
    contexts = [str(x) for x in data["contexts"]]
    if contexts != list(TABICL_CONTEXTS):
        raise RuntimeError(f"tabicl contexts changed: {contexts}")
    owner_ids = [str(x) for x in data["owner_ids"]]
    expected_ids = [o["id"] for o in owners]
    if owner_ids != expected_ids:
        raise RuntimeError("tabicl artifact owner order does not match this run")
    preds = np.asarray(data["preds"], dtype=float)
    expected_shape = (len(owners), len(TABICL_CONTEXTS), n_actions)
    if preds.shape != expected_shape:
        raise RuntimeError(f"tabicl preds shape {preds.shape} != {expected_shape}")
    if not np.all(np.isfinite(preds)):
        raise RuntimeError("tabicl artifact contains non-finite predictions")
    return {
        "preds": preds,
        "meta": meta,
        "contexts": contexts,
        "artifact_sha256": _sha256_file(path),
        "input_fingerprint": expected_fingerprint,
    }


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def ece_equal_width(y: np.ndarray, p: np.ndarray, n_bins: int = ECE_BINS) -> float:
    y = np.asarray(y, dtype=float).ravel()
    p = np.asarray(p, dtype=float).ravel()
    if y.size == 0 or y.size != p.size:
        return float("nan")
    bins = np.clip(np.floor(p * n_bins).astype(int), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        mask = bins == b
        if not np.any(mask):
            continue
        total += abs(float(y[mask].mean()) - float(p[mask].mean())) * int(mask.sum())
    return total / y.size


def metrics(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    return {
        "auroc": float(auroc(y, p)),
        "ece": float(ece_equal_width(y, p)),
        "brier": float(np.mean((np.asarray(p, dtype=float) - np.asarray(y, dtype=float)) ** 2)),
        "n": int(len(y)),
        "positives": int(np.sum(y)),
    }


def owner_bootstrap(
    per_owner_y: Sequence[np.ndarray],
    per_owner_p: Sequence[np.ndarray],
    *,
    n_resamples: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, list[float]]:
    rng = np.random.default_rng(seed)
    n_owners = len(per_owner_y)
    aucs: list[float] = []
    eces: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n_owners, size=n_owners)
        y = np.concatenate([per_owner_y[i] for i in idx])
        p = np.concatenate([per_owner_p[i] for i in idx])
        aucs.append(float(auroc(y, p)))
        eces.append(float(ece_equal_width(y, p)))
    finite_auc = [v for v in aucs if np.isfinite(v)]
    return {
        "auroc_ci": [
            float(np.percentile(finite_auc, 2.5)) if finite_auc else float("nan"),
            float(np.percentile(finite_auc, 97.5)) if finite_auc else float("nan"),
        ],
        "ece_ci": [
            float(np.percentile(eces, 2.5)),
            float(np.percentile(eces, 97.5)),
        ],
        "auroc_boot_mean": float(np.mean(finite_auc)) if finite_auc else float("nan"),
    }


def paired_delta_bootstrap(
    per_owner_y: Sequence[np.ndarray],
    per_owner_a: Sequence[np.ndarray],
    per_owner_b: Sequence[np.ndarray],
    *,
    n_resamples: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    n_owners = len(per_owner_y)
    deltas: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n_owners, size=n_owners)
        y = np.concatenate([per_owner_y[i] for i in idx])
        pa = np.concatenate([per_owner_a[i] for i in idx])
        pb = np.concatenate([per_owner_b[i] for i in idx])
        da = float(auroc(y, pa))
        db = float(auroc(y, pb))
        if np.isfinite(da) and np.isfinite(db):
            deltas.append(da - db)
    if not deltas:
        return {"mean": float("nan"), "ci": [float("nan"), float("nan")], "p_below_003": float("nan")}
    return {
        "mean": float(np.mean(deltas)),
        "ci": [float(np.percentile(deltas, 2.5)), float(np.percentile(deltas, 97.5))],
        "p_below_003": float(np.mean(np.asarray(deltas) < 0.03)),
    }


# ---------------------------------------------------------------------------
# Experiment
# ---------------------------------------------------------------------------


def _check_owner_split(owners: Sequence[dict[str, Any]]) -> None:
    train_types = {o["type"] for o in owners if o["split"] == "train"}
    held_types = {o["type"] for o in owners if o["split"] == "heldout"}
    if set(TRAIN_TYPES) & set(HELDOUT_TYPES):
        raise AssertionError("training and held-out type registries overlap")
    if train_types & held_types:
        raise AssertionError("held-out owner type appears in training")
    if len([o for o in owners if o["split"] == "train"]) != 40:
        raise AssertionError("expected 40 training owners")
    if len([o for o in owners if o["split"] == "heldout"]) != 10:
        raise AssertionError("expected 10 held-out owners")


def run(
    *,
    max_train_episodes: int | None = None,
    max_cal_episodes: int | None = None,
    episodes_per_family: int = OWNER_EPISODES_PER_FAMILY,
    quiet: bool = False,
    export_tabicl_input_only: bool = False,
) -> dict[str, Any] | None:
    started = time.perf_counter()
    if quiet:
        def log(*_args: Any, **_kwargs: Any) -> None:
            return
    else:
        def log(*args: Any, **kwargs: Any) -> None:
            print(*args, **kwargs, file=sys.stderr)

    log("indexing unshifted reference corpus")
    items = index_corpus(DATA_REF)
    # T04 inspected its round-1 test (seed PREVIOUS_SPLIT_SEED).  Match T04
    # round 2: those keys may stay in train/calibration but never in test, so
    # the owner action pool is drawn from a clean test split.
    previous_test_keys = {
        item.key for item in split_index(items, seed=PREVIOUS_SPLIT_SEED)["test"]
    }
    splits = split_index(items, seed=SPLIT_SEED, avoid_test_keys=previous_test_keys)
    log(
        "episodes:",
        {name: len(rows) for name, rows in splits.items()},
    )
    log("round-1 inspected test keys avoided in test:", len(previous_test_keys))

    train_items = splits["train"]
    cal_items = splits["cal"]
    if max_train_episodes is not None:
        train_items = train_items[:max_train_episodes]
    if max_cal_episodes is not None:
        cal_items = cal_items[:max_cal_episodes]
    log("loading and featurising train/calibration episodes")
    train_episodes = load_indexed(train_items)
    cal_episodes = load_indexed(cal_items)
    aggregator, aggregator_info = fit_aggregator(train_episodes, cal_episodes)
    log("aggregator:", aggregator_info)

    # Owner pool: a fixed number of test-split episodes per family, chosen by
    # sorted key so the choice is deterministic and label-free.
    by_family: dict[str, list[IndexItem]] = {}
    for item in splits["test"]:
        by_family.setdefault(item.family, []).append(item)
    pool_items: list[IndexItem] = []
    for family in sorted(by_family):
        pool_items.extend(sorted(by_family[family], key=lambda x: x.key)[:episodes_per_family])
    pool_items = sorted(pool_items, key=lambda x: (x.family, x.key))
    pool_keys = {item.key for item in pool_items}
    log("owner pool episodes:", len(pool_items))
    log(
        "owner pool / inspected-test overlap:",
        len(pool_keys & previous_test_keys),
    )
    owner_episodes = load_indexed(pool_items)
    pool = build_action_pool(owner_episodes, aggregator)
    log("owner pool actions:", pool["n"])
    if pool["n"] < CONTEXT_LABELS + 100:
        raise RuntimeError("owner pool too small for context and evaluation")

    # Sanity: the aggregator still ranks the reference labels on the pool.
    pool_ref_auc = auroc(pool["y_ref"], pool["p_global"])
    log("aggregator reference AUROC on owner pool:", pool_ref_auc)

    owners = make_owners(pool)
    _check_owner_split(owners)
    train_owners = [o for o in owners if o["split"] == "train"]
    heldout_owners = [o for o in owners if o["split"] == "heldout"]
    labels_by_owner: dict[str, np.ndarray] = {
        owner["id"]: owner_labels(owner, pool) for owner in owners
    }
    log("synthetic owner labels generated")

    n_actions = pool["n"]
    logit = pool["logit"]
    global_risk = pool["p_global"]
    features = pool["icl"]

    # Export the causal inputs for the named in-context arm and load the
    # cached TabICL predictions the host produced from exactly this input.
    log("exporting tabicl input")
    tabicl_input_fingerprint, tabicl_input_sha = write_tabicl_input(
        TABICL_INPUT, pool, owners, labels_by_owner
    )
    if export_tabicl_input_only:
        print(
            json.dumps(
                {
                    "tabicl_input": str(TABICL_INPUT),
                    "fingerprint": tabicl_input_fingerprint,
                    "file_sha256": tabicl_input_sha,
                    "owners": len(owners),
                    "actions": int(n_actions),
                    "features": int(features.shape[1]),
                },
                indent=2,
            )
        )
        return None
    tabicl = load_tabicl_artifact(
        TABICL_PREDS, tabicl_input_fingerprint, owners, n_actions
    )
    tabicl_preds = tabicl["preds"]
    tabicl_index = {name: i for i, name in enumerate(TABICL_CONTEXTS)}
    log("tabicl artifact:", tabicl["artifact_sha256"])

    # Per-owner evaluation slices.
    eval_slice = slice(CONTEXT_LABELS, n_actions)

    methods = ("none", "offset", "conformal", "icl")
    curves: dict[str, dict[str, dict[int, float]]] = {
        m: {"train": {}, "heldout": {}} for m in methods
    }
    final_tau: dict[int, float] = {}

    log("running adaptation curves")
    for n_labels in range(1, CONTEXT_LABELS + 1):
        a, b = fit_global_calibration(
            [labels_by_owner[o["id"]] for o in train_owners], logit, n_labels
        )
        tau = tune_tau(
            [labels_by_owner[o["id"]] for o in train_owners], logit, n_labels, a, b
        )
        final_tau[n_labels] = tau
        preds: dict[str, dict[str, list[np.ndarray]]] = {
            method: {"train": [], "heldout": []} for method in methods
        }
        eval_n = slice(n_labels, n_actions)
        for owner in owners:
            labels = labels_by_owner[owner["id"]]
            group = owner["split"]
            preds["none"][group].append(global_risk[eval_n])
            preds["offset"][group].append(
                offset_predict(labels, logit, n_labels, a, b, tau)
            )
            preds["conformal"][group].append(
                conformal_predict(labels, global_risk, n_labels)
            )
            preds["icl"][group].append(
                icl_predict(
                    labels,
                    features,
                    n_labels,
                    min(n_labels, max(K_VALUES)),
                    global_risk,
                )
            )
        for group in ("train", "heldout"):
            group_owners = [o for o in owners if o["split"] == group]
            ys = np.concatenate([labels_by_owner[o["id"]][eval_n] for o in group_owners])
            for method in methods:
                guarded = [
                    guard(global_risk[eval_n], p) for p in preds[method][group]
                ]
                curves[method][group][n_labels] = float(
                    auroc(ys, np.concatenate(guarded))
                )
        if not quiet and n_labels % 5 == 0:
            log("curve n=", n_labels)

    # Fixed final contexts: 20 labels for offset/conformal, and the last k of
    # those 20 for the in-context learner.  Equal-label rows at 5 and 10 are
    # also recorded so the kill comparison can use the same budget.
    log("building final fixed-k predictions")
    calibrations: dict[int, tuple[float, float]] = {}
    for n_labels in (5, 10, 20):
        calibrations[n_labels] = fit_global_calibration(
            [labels_by_owner[o["id"]] for o in train_owners], logit, n_labels
        )
    a20, b20 = calibrations[20]
    tau20 = final_tau[20]
    final: dict[str, dict[str, list[np.ndarray]]] = {}

    def store(method: str, group: str, p: np.ndarray) -> None:
        final.setdefault(method, {}).setdefault(group, []).append(p)

    for owner_index, owner in enumerate(owners):
        labels = labels_by_owner[owner["id"]]
        group = owner["split"]
        store("none", group, global_risk[eval_slice])
        store("offset", group, offset_predict(labels, logit, 20, a20, b20, tau20))
        store("conformal", group, conformal_predict(labels, global_risk, 20))
        for k in K_VALUES:
            store(
                f"icl_k{k}",
                group,
                icl_predict(labels, features, CONTEXT_LABELS, k, global_risk),
            )
        for k, context_name in TABICL_FIXED_K.items():
            store(
                f"tabicl_k{k}",
                group,
                tabicl_preds[owner_index, tabicl_index[context_name], eval_slice],
            )
    # Ground-truth eval labels per group.
    group_y: dict[str, list[np.ndarray]] = {}
    for group in ("train", "heldout"):
        group_owners = [o for o in owners if o["split"] == group]
        group_y[group] = [labels_by_owner[o["id"]][eval_slice] for o in group_owners]

    # Evaluate each method with and without the tighten-only guard.
    log("evaluating methods and bootstrapping owner intervals")
    results_methods: dict[str, Any] = {}
    for method, by_group in final.items():
        results_methods[method] = {}
        for group, per_owner_adapted in by_group.items():
            per_owner_global = final["none"][group]
            y_group = group_y[group]
            for guarded in (True, False):
                suffix = "guarded" if guarded else "unguarded"
                ps = [
                    guard(g, a) if guarded else np.asarray(a, dtype=float)
                    for g, a in zip(per_owner_global, per_owner_adapted)
                ]
                y_all = np.concatenate(y_group)
                p_all = np.concatenate(ps)
                m = metrics(y_all, p_all)
                boot = owner_bootstrap(y_group, ps)
                results_methods[method].setdefault(group, {})[suffix] = {
                    **m,
                    "auroc_ci": boot["auroc_ci"],
                    "ece_ci": boot["ece_ci"],
                }

    # Label-count-to-90%-of-best, on the growing-context curves.  The best
    # final AUROC is the max over the fixed-context methods, all of which are
    # scored on the same post-20-label actions.
    best_auroc: dict[str, float] = {}
    for group in ("train", "heldout"):
        best_auroc[group] = max(
            float(results_methods[m][group]["guarded"]["auroc"])
            for m in results_methods
        )
    label_counts: dict[str, dict[str, Any]] = {}
    for group in ("train", "heldout"):
        label_counts[group] = {}
        target = 0.9 * best_auroc[group]
        label_counts[group]["none"] = 0
        for method in ("offset", "conformal", "icl"):
            first = None
            start = min(K_VALUES) if method == "icl" else 1
            for n_labels in range(start, CONTEXT_LABELS + 1):
                value = curves[method][group].get(n_labels, float("nan"))
                if np.isfinite(value) and value >= target:
                    first = n_labels
                    break
            label_counts[group][method] = first if first is not None else ">20"
        for k in K_VALUES:
            value = results_methods[f"icl_k{k}"][group]["guarded"]["auroc"]
            label_counts[group][f"icl_k{k}"] = k if value >= target else ">20"
            value_t = results_methods[f"tabicl_k{k}"][group]["guarded"]["auroc"]
            label_counts[group][f"tabicl_k{k}"] = k if value_t >= target else ">20"

    # Named-learner equal-label curves: TabICL on the owner's first n labels,
    # scored on the actions after n (the budget-matched read).  This is the
    # TabICL counterpart of the surrogate's growing-context curve.
    tabicl_equal: dict[str, dict[int, float]] = {
        "guarded": {"train": {}, "heldout": {}},
        "unguarded": {"train": {}, "heldout": {}},
    }
    for group in ("train", "heldout"):
        group_owners = [
            (oi, o) for oi, o in enumerate(owners) if o["split"] == group
        ]
        for n_labels in (5, 10, 20):
            ys = np.concatenate(
                [labels_by_owner[o["id"]][n_labels:] for _, o in group_owners]
            )
            for variant in ("guarded", "unguarded"):
                ps = []
                for oi, _ in group_owners:
                    raw = tabicl_preds[
                        oi, tabicl_index[f"eq{n_labels}"], n_labels:
                    ]
                    if variant == "guarded":
                        ps.append(guard(global_risk[n_labels:], raw))
                    else:
                        ps.append(raw)
                tabicl_equal[variant][group][n_labels] = float(
                    auroc(ys, np.concatenate(ps))
                )

    # X4 kill criterion: in-context learner at k=10 against offset.
    def auroc_of(method: str, group: str, guarded: bool = True) -> float:
        suffix = "guarded" if guarded else "unguarded"
        return float(results_methods[method][group][suffix]["auroc"])

    # Equal-label comparison at 10 decisions: all methods are scored on the
    # same evaluation actions (the ones after the owner's first 10 labels).
    # The primary arm is the named learner (TabICL); the local surrogate is
    # computed identically and reported alongside it.
    a10, b10 = calibrations[10]
    tau10 = final_tau[10]
    y10: list[np.ndarray] = []
    p_off10: list[np.ndarray] = []
    p_off10_ung: list[np.ndarray] = []
    p_icl10: list[np.ndarray] = []
    p_icl10_ung: list[np.ndarray] = []
    p_tab10: list[np.ndarray] = []
    p_tab10_ung: list[np.ndarray] = []
    for oi, owner in enumerate(owners):
        if owner["split"] != "heldout":
            continue
        labels = labels_by_owner[owner["id"]]
        g10 = global_risk[10:]
        p_off = offset_predict(labels, logit, 10, a10, b10, tau10)
        p_icl = icl_predict(labels, features, 10, 10, global_risk)
        p_tab = tabicl_preds[oi, tabicl_index["eq10"], 10:]
        y10.append(labels[10:])
        p_off10.append(guard(g10, p_off))
        p_off10_ung.append(p_off)
        p_icl10.append(guard(g10, p_icl))
        p_icl10_ung.append(p_icl)
        p_tab10.append(guard(g10, p_tab))
        p_tab10_ung.append(p_tab)

    def delta(y: list[np.ndarray], pa: list[np.ndarray], pb: list[np.ndarray]) -> float:
        return float(
            auroc(np.concatenate(y), np.concatenate(pa))
            - auroc(np.concatenate(y), np.concatenate(pb))
        )

    delta_tab10 = delta(y10, p_tab10, p_off10)
    delta_tab10_unguarded = delta(y10, p_tab10_ung, p_off10_ung)
    delta_sur10 = delta(y10, p_icl10, p_off10)
    delta_sur10_unguarded = delta(y10, p_icl10_ung, p_off10_ung)
    delta_tab_vs20 = auroc_of("tabicl_k10", "heldout") - auroc_of("offset", "heldout")
    delta_sur_vs20 = auroc_of("icl_k10", "heldout") - auroc_of("offset", "heldout")
    delta_tab_stats = paired_delta_bootstrap(y10, p_tab10, p_off10)
    delta_tab_stats_unguarded = paired_delta_bootstrap(y10, p_tab10_ung, p_off10_ung)
    delta_sur_stats = paired_delta_bootstrap(y10, p_icl10, p_off10)
    delta_sur_stats_unguarded = paired_delta_bootstrap(y10, p_icl10_ung, p_off10_ung)
    keep = bool(delta_tab10 >= 0.03)
    verdict = (
        "KEEP in-context learner (TabICL) (X4 kill criterion)"
        if keep
        else "DROP the in-context learner (TabICL, commercially licensed) (X4 kill criterion)"
    )

    # Latency of one decision, measured on the same fixed contexts.
    log("measuring latency")
    latency = measure_latencies(
        owners,
        labels_by_owner,
        logit,
        global_risk,
        features,
        a20,
        b20,
        tau20,
    )
    # The named learner's latency is measured on the GPU host by tabicl_host.py
    # (a per-decision refit plus one prediction); it is not a Mac measurement.
    tabicl_latency = tabicl["meta"]["latency_ms"]
    for k, context_name in TABICL_FIXED_K.items():
        lat = tabicl_latency.get(context_name, {})
        latency[f"tabicl_k{k}"] = {
            "mean": float(lat.get("mean_ms", float("nan"))),
            "p50": float(lat.get("p50_ms", float("nan"))),
            "p99": float(lat.get("p99_ms", float("nan"))),
        }

    # Provenance: hash the code and record seeds.
    code_hash = _sha256_file(TASK_ROOT / "owner_lab.py")

    result = {
        "meta": {
            "task": "T12",
            "experiment": "X4",
            "split_seed": SPLIT_SEED,
            "previous_split_seed": PREVIOUS_SPLIT_SEED,
            "owner_seed": OWNER_SEED,
            "pool_shuffle_seed": POOL_SHUFFLE_SEED,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_n": BOOTSTRAP_N,
            "context_labels": CONTEXT_LABELS,
            "k_values": list(K_VALUES),
            "owner_episodes_per_family": episodes_per_family,
            "train_types": list(TRAIN_TYPES),
            "heldout_types": list(HELDOUT_TYPES),
            "owners_per_type": OWNERS_PER_TYPE,
            "n_owners": len(owners),
            "code_sha256": code_hash,
            "tabicl_host_code_sha256": _sha256_file(TASK_ROOT / "tabicl_host.py"),
            "tabicl_input_fingerprint": tabicl_input_fingerprint,
            "tabicl_input_file_sha256": tabicl_input_sha,
            "tabicl_preds_sha256": tabicl["artifact_sha256"],
            "tabicl_input_file": TABICL_INPUT.name,
            "tabicl_preds_file": TABICL_PREDS.name,
            "icl_c": ICL_C,
            "tau_grid": list(TAU_GRID),
            "ece_bins": ECE_BINS,
            "runtime_seconds": float(time.perf_counter() - started),
        },
        "corpus": {
            "split_counts": {name: len(rows) for name, rows in splits.items()},
            "train_episodes_used": len(train_episodes),
            "cal_episodes_used": len(cal_episodes),
            "owner_pool_episodes": len(pool_items),
            "owner_pool_actions": int(pool["n"]),
            "owner_pool_reference_auroc": float(pool_ref_auc),
            "split_provenance": {
                "previous_split_seed": PREVIOUS_SPLIT_SEED,
                "inspected_test_keys": len(previous_test_keys),
                "test_overlap_inspected": len(
                    {item.key for item in splits["test"]} & previous_test_keys
                ),
                "train_overlap_inspected": len(
                    {item.key for item in splits["train"]} & previous_test_keys
                ),
                "cal_overlap_inspected": len(
                    {item.key for item in splits["cal"]} & previous_test_keys
                ),
                "owner_pool_overlap_inspected": len(pool_keys & previous_test_keys),
            },
        },
        "aggregator": aggregator_info,
        "global_calibration": {
            str(n): {"a": calibrations[n][0], "b": calibrations[n][1], "tau": final_tau[n]}
            for n in sorted(calibrations)
        },
        "owners": [
            {
                "id": o["id"],
                "split": o["split"],
                "type": o["type"],
                "params": o["params"],
                "seed": o["seed"],
                "positives": int(labels_by_owner[o["id"]].sum()),
            }
            for o in owners
        ],
        "methods": results_methods,
        "label_counts": label_counts,
        "best_auroc": best_auroc,
        "curves": {
            method: {
                group: {str(n): float(v) for n, v in sorted(curves[method][group].items())}
                for group in ("train", "heldout")
            }
            for method in curves
        },
        "tau_by_label_count": {str(n): float(v) for n, v in sorted(final_tau.items())},
        "tabicl": {
            "meta": tabicl["meta"],
            "artifact_sha256": tabicl["artifact_sha256"],
            "input_fingerprint": tabicl["input_fingerprint"],
            "equal_label_auroc": {
                variant: {
                    group: {str(n): float(v) for n, v in sorted(by_n.items())}
                    for group, by_n in by_group.items()
                }
                for variant, by_group in tabicl_equal.items()
            },
        },
        "kill": {
            "criterion": "drop the in-context learner if it does not beat the offset by 0.03 AUROC at k=10",
            "arm": "TabICLClassifier (tabicl, BSD-3-Clause); local L2 logistic surrogate reported alongside",
            "heldout_delta_equal10_guarded": float(delta_tab10),
            "heldout_delta_vs_offset20_guarded": float(delta_tab_vs20),
            "heldout_delta_equal10_unguarded": float(delta_tab10_unguarded),
            "delta_bootstrap": delta_tab_stats,
            "delta_bootstrap_unguarded": delta_tab_stats_unguarded,
            "surrogate_heldout_delta_equal10_guarded": float(delta_sur10),
            "surrogate_heldout_delta_vs_offset20_guarded": float(delta_sur_vs20),
            "surrogate_heldout_delta_equal10_unguarded": float(delta_sur10_unguarded),
            "surrogate_delta_bootstrap": delta_sur_stats,
            "surrogate_delta_bootstrap_unguarded": delta_sur_stats_unguarded,
            "keep": keep,
            "verdict": verdict,
        },
        "latency_ms": latency,
    }
    return result


def measure_latencies(
    owners: Sequence[dict[str, Any]],
    labels_by_owner: dict[str, np.ndarray],
    logit: np.ndarray,
    global_risk: np.ndarray,
    features: np.ndarray,
    a: float,
    b: float,
    tau: float,
) -> dict[str, dict[str, float]]:
    """Wall-clock per-decision latency, including the context update."""
    rng = random.Random(20261120)
    n = logit.size
    samples = 200
    out: dict[str, dict[str, float]] = {}

    def timed(fn: Any) -> list[float]:
        times: list[float] = []
        for _ in range(samples):
            owner = rng.choice(owners)
            labels = labels_by_owner[owner["id"]]
            idx = rng.randrange(CONTEXT_LABELS + 1, n)
            started = time.perf_counter_ns()
            fn(labels, idx)
            times.append((time.perf_counter_ns() - started) / 1e6)
        times.sort()
        return times

    def none_fn(labels: np.ndarray, idx: int) -> None:
        _ = global_risk[idx]

    def offset_fn(labels: np.ndarray, idx: int) -> None:
        u = offset_map(logit[:CONTEXT_LABELS], labels[:CONTEXT_LABELS], a, b, tau)
        _ = float(expit(a + b * logit[idx] + u))

    def conformal_fn(labels: np.ndarray, idx: int) -> None:
        cal = global_risk[:CONTEXT_LABELS]
        cal_y = labels[:CONTEXT_LABELS]
        negatives = cal[cal_y == 0]
        if negatives.size == 0:
            _ = float(global_risk[idx])
            return
        count_ge = int(np.sum(negatives >= global_risk[idx]))
        _ = 1.0 - (1.0 + count_ge) / (1.0 + negatives.size)

    def icl_fn(k: int) -> Any:
        def inner(labels: np.ndarray, idx: int) -> None:
            start = CONTEXT_LABELS - k
            ctx_y = np.asarray(labels[start:CONTEXT_LABELS], dtype=int)
            ctx_x = np.asarray(features[start:CONTEXT_LABELS], dtype=float)
            if np.unique(ctx_y).size < 2:
                _ = float(global_risk[idx])
                return
            past = np.asarray(features[:CONTEXT_LABELS], dtype=float)
            mu = past.mean(axis=0)
            sd = past.std(axis=0)
            sd[sd < 1e-9] = 1.0
            ctx_x = (ctx_x - mu) / sd
            row = (np.asarray(features[idx], dtype=float) - mu) / sd
            clf = LogisticRegression(C=ICL_C, solver="lbfgs", max_iter=2000)
            clf.fit(ctx_x, ctx_y)
            _ = float(clf.predict_proba(row.reshape(1, -1))[0, 1])
        return inner

    for name, fn in (
        ("none", none_fn),
        ("offset", offset_fn),
        ("conformal", conformal_fn),
        ("icl_k5", icl_fn(5)),
        ("icl_k10", icl_fn(10)),
        ("icl_k20", icl_fn(20)),
    ):
        times = timed(fn)
        out[name] = {
            "p50": float(np.percentile(times, 50)),
            "p99": float(np.percentile(times, 99)),
            "mean": float(np.mean(times)),
        }
    return out


def _sha256_file(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=TASK_ROOT / "results.json")
    parser.add_argument("--max-train-episodes", type=int, default=None)
    parser.add_argument("--max-cal-episodes", type=int, default=None)
    parser.add_argument("--episodes-per-family", type=int, default=OWNER_EPISODES_PER_FAMILY)
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument(
        "--export-tabicl-input",
        action="store_true",
        help="write tabicl_input.npz for the host and stop (no scoring)",
    )
    args = parser.parse_args(argv)

    result = run(
        max_train_episodes=args.max_train_episodes,
        max_cal_episodes=args.max_cal_episodes,
        episodes_per_family=args.episodes_per_family,
        quiet=args.quiet,
        export_tabicl_input_only=args.export_tabicl_input,
    )
    if result is None:
        return 0
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # Self-audit block: every captured run identifies its own configuration.
    # This is what makes "no method, type, hyperparameter or threshold was
    # changed after seeing the final held-out owners" checkable from the log,
    # rather than resting on self-report.
    audit = {
        "task": result["meta"]["task"],
        "experiment": result["meta"]["experiment"],
        "split_seed": result["meta"]["split_seed"],
        "previous_split_seed": result["meta"]["previous_split_seed"],
        "owner_seed": result["meta"]["owner_seed"],
        "pool_shuffle_seed": result["meta"]["pool_shuffle_seed"],
        "bootstrap_seed": result["meta"]["bootstrap_seed"],
        "bootstrap_n": result["meta"]["bootstrap_n"],
        "context_labels": result["meta"]["context_labels"],
        "k_values": result["meta"]["k_values"],
        "icl_c": result["meta"]["icl_c"],
        "tau_grid": result["meta"]["tau_grid"],
        "ece_bins": result["meta"]["ece_bins"],
        "train_types": result["meta"]["train_types"],
        "heldout_types": result["meta"]["heldout_types"],
        "owners_per_type": result["meta"]["owners_per_type"],
        "n_owners": result["meta"]["n_owners"],
        "split_provenance": result["corpus"]["split_provenance"],
        "code_sha256": result["meta"]["code_sha256"],
        "tabicl_host_code_sha256": result["meta"]["tabicl_host_code_sha256"],
        "tabicl_input_fingerprint": result["meta"]["tabicl_input_fingerprint"],
        "tabicl_input_file_sha256": result["meta"]["tabicl_input_file_sha256"],
        "tabicl_preds_sha256": result["meta"]["tabicl_preds_sha256"],
        "tabicl_version": result["tabicl"]["meta"].get("version"),
        "tabicl_checkpoint": result["tabicl"]["meta"].get("checkpoint"),
        "verdict": result["kill"]["verdict"],
        "keep": result["kill"]["keep"],
    }
    print(
        json.dumps(
            {
                "out": str(args.out),
                "runtime_seconds": result["meta"]["runtime_seconds"],
                "audit": audit,
                "kill": result["kill"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
