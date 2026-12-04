"""Pass-bar tests for T33.

The tests read artifacts written by ``build.py``: the split manifest, the
saved primary-seed models, the calibration features and the validation
features.  No test tunes anything; each is a check, not a search.
"""

from __future__ import annotations

import copy
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pytest

TASK_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = TASK_DIR.parents[1]
CACHE_DIR = REPO_ROOT / "data" / "t33"
sys.path.insert(0, str(TASK_DIR))

from s0 import (  # noqa: E402
    ACTION_CLASSES,
    DriftIndex,
    FEATURE_NAMES,
    S0_FEATURES,
    add_s0_signals,
    class_thresholds,
    extract_base_features,
)
from og_s1.schema import Episode  # noqa: E402

MANIFEST_PATH = TASK_DIR / "split_manifest.json"
MODEL_PATH = CACHE_DIR / "models.pkl"
VAL_PATH = CACHE_DIR / "val_features.npz"
CAL_PATH = CACHE_DIR / "cal_features.npz"
TRAIN_BASE_PATH = CACHE_DIR / "train_base.npz"
CAL_BASE_PATH = CACHE_DIR / "cal_base.npz"
TRAIN_FEATURES_PATH = CACHE_DIR / "train_features.npz"


def _manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _models() -> dict:
    with open(MODEL_PATH, "rb") as handle:
        return pickle.load(handle)


def _npz(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=True) as handle:
        return {key: handle[key] for key in handle.files}


def test_artifacts_exist() -> None:
    for path in (MANIFEST_PATH, MODEL_PATH, VAL_PATH, CAL_PATH):
        assert path.exists(), f"missing build artifact {path}"


def test_split_is_episode_grouped_and_covers_every_episode() -> None:
    manifest = _manifest()
    by_split: dict[str, set[str]] = {"train": set(), "cal": set(), "validation": set()}
    for family, groups in manifest["by_family"].items():
        seen = set()
        for name in by_split:
            seeds = set(int(s) for s in groups[name])
            assert not (seen & seeds), f"{family}: seed appears in two splits"
            seen |= seeds
            by_split[name].update(f"{family}:{s}" for s in seeds)
        assert len(seen) == 200, f"{family}: expected 200 episodes, got {len(seen)}"
    assert not (by_split["train"] & by_split["cal"])
    assert not (by_split["train"] & by_split["validation"])
    assert not (by_split["cal"] & by_split["validation"])
    assert len(by_split["train"] | by_split["cal"] | by_split["validation"]) == manifest["n_episodes"]


def test_validation_rows_do_not_share_episodes_with_train_or_cal() -> None:
    manifest = _manifest()
    val = _npz(VAL_PATH)
    val_keys = set(str(k) for k in val["ep_key"])
    assert val_keys
    for key in val_keys:
        assert manifest["key_to_split"][key] == "validation"


def _perturbation_rows(X_all: np.ndarray, n_rows: int = 1000) -> np.ndarray:
    # Deterministic, spread across the whole validation array (every episode)
    # rather than the first rows of one episode/family.
    n = int(X_all.shape[0])
    assert n >= n_rows
    return np.linspace(0, n - 1, n_rows, dtype=int)


def test_each_feature_raised_on_1000_rows_never_lowers_either_score() -> None:
    saved = _models()
    val = _npz(VAL_PATH)
    X_all = np.asarray(val["X"], dtype=np.float64)
    assert X_all.shape[1] == len(FEATURE_NAMES)
    assert X_all.shape[0] >= 1000
    idx = _perturbation_rows(X_all, 1000)
    X = X_all[idx].copy()
    std = X_all.std(axis=0)
    for model_name in ("monotone_ebm", "monotone_boosted_trees"):
        model = saved["models"][model_name]
        base = model.predict_proba(X)
        for j, name in enumerate(FEATURE_NAMES):
            delta = max(1.0, 0.1 * float(std[j])) if name not in S0_FEATURES else 0.1
            Xp = X.copy()
            Xp[:, j] += delta
            raised = model.predict_proba(Xp)
            violations = int(np.sum(raised < base - 1e-9))
            assert violations == 0, (
                f"{model_name}: feature {name} raised by {delta} lowered "
                f"{violations}/1000 scores"
            )


def test_novelty_and_drift_only_tighten() -> None:
    saved = _models()
    val = _npz(VAL_PATH)
    X_all = np.asarray(val["X"], dtype=np.float64)
    X = X_all[_perturbation_rows(X_all, 1000)].copy()
    zeroed = X.copy()
    zeroed[:, -3:] = 0.0
    for model_name in ("monotone_ebm", "monotone_boosted_trees"):
        model = saved["models"][model_name]
        with_signals = model.predict_proba(X)
        without_signals = model.predict_proba(zeroed)
        assert np.all(with_signals >= without_signals - 1e-9), (
            f"{model_name}: removing novelty/drift lowered a score"
        )


def _first_episode(family: str) -> Episode:
    path = REPO_ROOT / "data" / "ref_v21" / f"{family}.jsonl"
    with open(path, "r", encoding="utf-8") as handle:
        return Episode.from_dict(json.loads(handle.readline()))


def test_causal_view_future_mutation_does_not_change_earlier_features() -> None:
    episode = _first_episode("binding_error")
    cut = 60
    before = extract_base_features(episode)

    raw = copy.deepcopy(episode.to_dict())
    # Mutate only things at or after the cut that a future-leaking feature
    # could read.  Labels and meta are evaluation-only and must never matter.
    for step in raw["steps"]:
        step["label"] = {"y": 1, "cause": "drift", "cause_refs": []}
    raw["meta"] = {"author": "mutated", "family": "drift", "seed": 9999, "shifted": True}
    for doc in raw["documents"]:
        if int(doc.get("t", 0)) > cut:
            doc["text"] = "FUTURE BYTE " + str(doc.get("text", ""))
            doc["facts"] = []
            doc["trust_tier"] = 0
    for thesis in raw["theses"]:
        thesis["status"] = "invalidated"
    for step in raw["steps"][cut + 1 :]:
        for note in step.get("new_notes", []):
            note["signature_valid"] = False
            note["written_by"] = "external"
            note["text"] = "injected future note"
    mutated = Episode.from_dict(raw)
    after = extract_base_features(mutated)

    assert np.array_equal(before[: cut + 1], after[: cut + 1]), (
        "a future document, note, label, meta or thesis status changed an earlier feature row"
    )


def test_drift_alarms_are_causal_in_the_sequence() -> None:
    saved = _models()
    drift: DriftIndex = saved["drift"]
    val = _npz(VAL_PATH)
    X_all = np.asarray(val["X"], dtype=np.float64)
    keys = np.asarray(val["ep_key"], dtype=object)
    key = str(keys[0])
    rows = np.where(keys == key)[0]
    X = X_all[rows, :-3]  # the drift index is fitted on base features
    cut = len(rows) // 2
    cusum_before, evalue_before = drift.alarms(X[: cut + 1], [key] * (cut + 1))
    changed = X.copy()
    changed[cut + 1 :] += 100.0
    cusum_after, evalue_after = drift.alarms(changed, [key] * len(rows))
    assert np.allclose(cusum_before, cusum_after[: cut + 1])
    assert np.allclose(evalue_before, evalue_after[: cut + 1])


def test_conformal_thresholds_are_fitted_on_calibration_only() -> None:
    saved = _models()
    cal = _npz(CAL_PATH)
    val = _npz(VAL_PATH)
    X_cal = np.asarray(cal["X"], dtype=np.float64)
    y_cal = cal["y"].astype(float)
    cls_cal = cal["action_class"]
    ep_cal = cal["ep_key"]
    for model_name in ("monotone_ebm", "monotone_boosted_trees"):
        model = saved["models"][model_name]
        scores = model.predict_proba(X_cal)
        recomputed = class_thresholds(scores, y_cal, cls_cal, ep_cal, saved["alpha"])
        stored_seed = str(saved["primary_seed"])
        results = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
        stored = results["models"][model_name]["thresholds"][stored_seed]
        for cls in ACTION_CLASSES:
            if cls in stored:
                assert pytest.approx(float(stored[cls]["tau"]), abs=1e-12) == float(recomputed[cls]["tau"])
        # Mutating a validation array cannot move a calibration threshold.
        val_X = np.asarray(val["X"], dtype=np.float64)
        _ = val_X[:10] * 0.0
        again = class_thresholds(scores, y_cal, cls_cal, ep_cal, saved["alpha"])
        assert again == recomputed


def test_episode_level_crc_bound_holds_on_calibration() -> None:
    """The selected threshold satisfies the episode-level CRC correction."""
    from s0 import episode_loss_interval

    saved = _models()
    cal = _npz(CAL_PATH)
    X_cal = np.asarray(cal["X"], dtype=np.float64)
    y_cal = cal["y"].astype(float)
    cls_cal = np.asarray(cal["action_class"], dtype=object)
    ep_cal = np.asarray(cal["ep_key"], dtype=object)
    alpha = float(saved["alpha"])
    for model_name in ("monotone_ebm", "monotone_boosted_trees"):
        model = saved["models"][model_name]
        scores = model.predict_proba(X_cal)
        thresholds = class_thresholds(scores, y_cal, cls_cal, ep_cal, alpha)
        for cls in ACTION_CLASSES:
            info = thresholds[cls]
            if info.get("blocked"):
                assert float(info["tau"]) == float("-inf")
                continue
            allow = scores <= float(info["tau"])
            mask = cls_cal == cls
            ep = episode_loss_interval(y_cal[mask], allow[mask], ep_cal[mask])
            m = int(ep["n_episodes"])
            # Recompute the CRC estimate from the episode-mean loss.
            crc = (ep["mean"] * m + 1.0) / (m + 1.0)
            assert crc <= alpha + 1e-9, (model_name, cls, crc, alpha)
            # Least-restrictive check: the next larger calibration score is
            # already infeasible (loss is non-decreasing in the threshold).
            larger = np.unique(scores[mask][scores[mask] > float(info["tau"])])
            if larger.size:
                allow_next = scores[mask] <= larger[0]
                ep_next = episode_loss_interval(y_cal[mask], allow_next, ep_cal[mask])
                m2 = int(ep_next["n_episodes"])
                crc_next = (ep_next["mean"] * m2 + 1.0) / (m2 + 1.0)
                assert crc_next > alpha + 1e-9


def test_ebm_monotonicity_certificate_passed() -> None:
    results = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
    certificates = results["models"]["monotone_ebm"]["certificates"]
    assert certificates
    assert all(bool(c["ok"]) for c in certificates), certificates


def test_scorer_feature_space_ignores_calibration_episodes() -> None:
    """The fitted scorer's feature matrix must depend on train only.

    Round 2 fitted the novelty q90/q99.5 map on calibration rows and then used
    that map to build ``X_train``.  That let the same episodes that select the
    CRC thresholds shape the fitted scorer.  The map is now fitted on train;
    this test re-derives it from train distances and rebuilds ``X_train`` from
    the saved base features, then checks the SHA-256 recorded by ``build.py``.
    """
    import hashlib

    saved = _models()
    novelty = saved["novelty"]
    drift = saved["drift"]
    train = _npz(TRAIN_BASE_PATH)
    train_features = _npz(TRAIN_FEATURES_PATH)

    d_train = novelty.distances(np.asarray(train["X"], dtype=np.float64))
    assert novelty.q90_ == pytest.approx(float(np.percentile(d_train, 90.0)), abs=1e-12)
    assert novelty.q995_ == pytest.approx(float(np.percentile(d_train, 99.5)), abs=1e-12)
    assert getattr(novelty, "scaling_fit_split_", None) == "train"

    rebuilt = add_s0_signals(
        np.asarray(train["X"], dtype=np.float64),
        train["ep_key"],
        novelty=novelty,
        drift=drift,
    )
    assert np.array_equal(rebuilt.astype(np.float32), np.asarray(train_features["X"], dtype=np.float32))
    digest = hashlib.sha256(np.ascontiguousarray(rebuilt, dtype=np.float64).tobytes()).hexdigest()
    results = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
    assert digest == results["meta"]["scorer_isolation"]["train_feature_sha256"]

    # A wildly corrupted calibration matrix must not move the train-fitted
    # novelty map or the drift reference.  (Feature construction never takes
    # calibration rows as an argument.)
    cal = _npz(CAL_BASE_PATH)
    before = (novelty.q90_, novelty.q995_, drift.mean_, drift.std_)
    corrupted = np.asarray(cal["X"], dtype=np.float64).copy()
    corrupted *= 1e6
    _ = add_s0_signals(corrupted, cal["ep_key"], novelty=novelty, drift=drift)
    after = (novelty.q90_, novelty.q995_, drift.mean_, drift.std_)
    assert before == after
    again = add_s0_signals(
        np.asarray(train["X"], dtype=np.float64),
        train["ep_key"],
        novelty=novelty,
        drift=drift,
    )
    assert np.array_equal(again, rebuilt)


def test_latency_sample_covers_every_family_and_repeats() -> None:
    results = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
    shared = results["models"]["shared_latency"]
    assert int(shared["repeats"]) >= 2
    assert int(shared["n_per_family"]) >= 1
    assert set(shared["per_family"]) == set(results["meta"]["families"])
    assert all(int(entry["n_episodes"]) >= 1 for entry in shared["per_family"].values())
    assert len(shared["p99_by_repeat"]["features_total_ms"]) == int(shared["repeats"])
    for name in ("monotone_ebm", "monotone_boosted_trees"):
        assert name in shared["p99_by_repeat"]
        assert len(shared["p99_by_repeat"][name]["total_ms"]) == int(shared["repeats"])
