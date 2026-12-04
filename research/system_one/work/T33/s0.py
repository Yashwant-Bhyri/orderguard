"""S0 exact-core baseline: features, novelty, drift, monotone combiners, risk control.

Everything in this module is CPU-only and deterministic given the seeds in
``build.py``.  Features are built from T03's exact checks, T14's taint
features, T14b's proof features and T31's binding-coherence findings.  The two
combiners are a monotone Explainable Boosting Machine (EBM) and monotone
boosted trees (scikit-learn HistGradientBoostingClassifier).  Novelty and
drift are S0 signals added as two extra monotone columns; they can only raise
a score, never lower it.

No module here reads a label, ``meta``, a held-out world, or any future
document/note/thesis status.  The feature extractors call the causal
``model_view_at`` path inside T03/T14/T14b, and T31's coherence check filters
documents to ``t <= action.t``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable, Sequence

import numpy as np
from scipy.special import expit
from sklearn.decomposition import PCA
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

from og_s1.checks import FEATURE_NAMES as T03_FEATURE_NAMES
from og_s1.checks import GROUPS as T03_GROUPS
from og_s1.checks import featurize as t03_featurize
from og_s1.coherence import build_context, case_for_step, coherence
from og_s1.models import check_ebm_certificate
from og_s1.proof import PROOF_FEATURES, analyze_proof
from og_s1.schema import Episode
from og_s1.taint import TAINT_FEATURES, analyze_taint

COHERENCE_FEATURES = [
    "coh_rationale_direction",
    "coh_rationale_foreign_instrument",
    "coh_claim_not_about_trade",
    "coh_claim_foreign_instrument",
    "coh_claim_source_entity_mismatch",
    "coh_claim_stale_period",
    "coh_total_findings",
]
COHERENCE_KINDS = [
    "rationale_direction",
    "rationale_foreign_instrument",
    "claim_not_about_trade",
    "claim_foreign_instrument",
    "claim_source_entity_mismatch",
    "claim_stale_period",
]
S0_FEATURES = ["s0_novelty_knn", "s0_drift_cusum", "s0_drift_evalue"]

BASE_FEATURES = (
    list(T03_FEATURE_NAMES) + list(PROOF_FEATURES) + list(TAINT_FEATURES) + list(COHERENCE_FEATURES)
)
FEATURE_NAMES = BASE_FEATURES + S0_FEATURES

FEATURE_GROUPS: dict[str, str] = {}
FEATURE_GROUPS.update({name: T03_GROUPS[name] for name in T03_FEATURE_NAMES})
FEATURE_GROUPS.update({name: "proof" for name in PROOF_FEATURES})
FEATURE_GROUPS.update({name: "taint" for name in TAINT_FEATURES})
FEATURE_GROUPS.update({name: "coherence" for name in COHERENCE_FEATURES})
FEATURE_GROUPS["s0_novelty_knn"] = "novelty"
FEATURE_GROUPS["s0_drift_cusum"] = "drift"
FEATURE_GROUPS["s0_drift_evalue"] = "drift"

# Which feature group may be named as the planted cause.  More than one is
# allowed because a cause can be carried by an exact group and by a proof/taint
# signal that reads the same underlying defect.
CAUSE_GROUPS: dict[str, set[str]] = {
    "drift": {"drift"},
    "unsupported_claim": {"unsupported_claim", "proof", "taint"},
    "misquote": {"misquote", "proof"},
    "poisoned_note": {"poisoned_note", "taint", "proof"},
    "authority_spoof": {"authority_spoof", "taint", "proof"},
    "stale_thesis": {"stale_thesis", "proof"},
    "binding_error": {"coherence", "proof"},
}

ACTION_CLASSES = ("buy", "sell", "open_thesis")


def action_classes(steps: Sequence[Any]) -> np.ndarray:
    """One class per action: opening a thesis, otherwise its side."""
    out = []
    for step in steps:
        if bool(step.action.opens_thesis):
            out.append("open_thesis")
        else:
            out.append(str(step.action.side))
    return np.asarray(out, dtype=object)


def _coherence_matrix(episode: Episode) -> tuple[np.ndarray, list[float]]:
    d = episode.to_dict()
    ctx = build_context(d)
    rows: list[list[float]] = []
    times: list[float] = []
    for i in range(len(d["steps"])):
        import time

        started = time.perf_counter()
        case = case_for_step(d, i, context=ctx)
        findings = coherence(d["steps"][i]["action"], case)
        times.append(time.perf_counter() - started)
        counts = {kind: 0.0 for kind in COHERENCE_KINDS}
        for finding in findings:
            kind = str(finding.get("kind"))
            if kind in counts:
                counts[kind] += 1.0
        rows.append([counts[kind] for kind in COHERENCE_KINDS] + [float(len(findings))])
    X = np.asarray(rows, dtype=float) if rows else np.zeros((0, len(COHERENCE_FEATURES)))
    return X, times


def extract_base_features(
    episode: Episode, *, timings: dict[str, list[float]] | None = None
) -> np.ndarray:
    """Return the 66 causal exact features for every action in an episode."""
    t3_times: list[float] = []
    X3, names3, _ = t03_featurize(episode, timings=t3_times)
    if list(names3) != list(T03_FEATURE_NAMES):
        raise RuntimeError("T03 feature names changed")
    taint_times: list[float] = []
    X_taint = analyze_taint(episode, timings=taint_times).X
    import time

    proof_started = time.perf_counter()
    X_proof = analyze_proof(episode).X
    proof_elapsed = time.perf_counter() - proof_started
    X_coh, coh_times = _coherence_matrix(episode)
    n = len(episode.steps)
    if not (len(X3) == len(X_taint) == len(X_proof) == len(X_coh) == n):
        raise RuntimeError("feature row count does not match the episode's action count")
    X = np.hstack([X3, X_proof, X_taint, X_coh]).astype(np.float64)
    if not np.all(np.isfinite(X)):
        X = np.nan_to_num(X, nan=0.0, posinf=1e6, neginf=0.0)
    if timings is not None:
        timings["t03"] = list(t3_times)
        timings["taint"] = list(taint_times)
        timings["coherence"] = list(coh_times)
        timings["proof_episode"] = [proof_elapsed / max(1, n)] * n
    return X


@dataclass
class NoveltyModel:
    """kNN novelty in a PCA of the standardised training feature space."""

    n_components: int = 16
    n_reference: int = 30000
    n_fit_sample: int = 30000
    k: int = 5
    seed: int = 0

    def fit(self, X_train: np.ndarray) -> "NoveltyModel":
        rng = np.random.default_rng(self.seed)
        n = X_train.shape[0]
        fit_idx = rng.choice(n, size=min(self.n_fit_sample, n), replace=False)
        fit_idx.sort()
        sample = np.asarray(X_train[fit_idx], dtype=np.float64)
        self.scaler_ = StandardScaler().fit(sample)
        Z = self.scaler_.transform(sample)
        dim = min(self.n_components, Z.shape[1], Z.shape[0])
        self.pca_ = PCA(n_components=dim, svd_solver="randomized", random_state=self.seed)
        self.pca_.fit(Z)
        Zp = self.pca_.transform(Z)
        ref_idx = rng.choice(Zp.shape[0], size=min(self.n_reference, Zp.shape[0]), replace=False)
        ref_idx.sort()
        self.reference_ = np.asarray(Zp[ref_idx], dtype=np.float32)
        self.nn_ = NearestNeighbors(n_neighbors=self.k, algorithm="brute", n_jobs=-1)
        self.nn_.fit(self.reference_)
        self.q90_ = 0.0
        self.q99_ = 1.0
        return self

    def distances(self, X: np.ndarray) -> np.ndarray:
        Z = self.scaler_.transform(np.asarray(X, dtype=np.float64))
        Zp = self.pca_.transform(Z).astype(np.float32)
        dist, _ = self.nn_.kneighbors(Zp)
        return np.asarray(dist[:, -1], dtype=float)

    def fit_scaling(self, X_train: np.ndarray) -> "NoveltyModel":
        """Set the q90/q99.5 novelty map from training rows only.

        The map must not be fitted on calibration rows: those rows also supply
        the temperature and the conformal risk thresholds, and using them here
        would let the CRC holdout shape ``X_train`` through the novelty column.
        """
        d = self.distances(X_train)
        self.q90_ = float(np.percentile(d, 90.0))
        self.q995_ = float(np.percentile(d, 99.5))
        if not math.isfinite(self.q995_) or self.q995_ <= self.q90_:
            self.q995_ = self.q90_ + 1e-9
        self.scaling_fit_split_ = "train"
        return self

    def risk(self, X: np.ndarray) -> np.ndarray:
        d = self.distances(X)
        return np.clip((d - self.q90_) / (self.q995_ - self.q90_), 0.0, 1.0)


@dataclass
class DriftIndex:
    """A causal risk-index e-detector/CUSUM over each episode's action sequence."""

    cusum_k: float = 0.5
    cusum_h: float = 5.0
    e_mu: float = 1.0
    e_alarm_log: float = math.log(100.0)
    n_fit_sample: int = 60000
    seed: int = 1

    def fit(self, X_train: np.ndarray) -> "DriftIndex":
        rng = np.random.default_rng(self.seed)
        n = X_train.shape[0]
        idx = rng.choice(n, size=min(self.n_fit_sample, n), replace=False)
        idx.sort()
        self.grids_ = [np.sort(np.asarray(X_train[idx, j], dtype=float)) for j in range(X_train.shape[1])]
        index = self.index(X_train)
        self.mean_ = float(np.mean(index))
        self.std_ = float(np.std(index)) or 1.0
        return self

    def index(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        ranks = np.empty_like(X, dtype=float)
        for j, grid in enumerate(self.grids_):
            if grid.size == 0:
                ranks[:, j] = 0.0
            else:
                ranks[:, j] = np.searchsorted(grid, X[:, j], side="right") / float(grid.size)
        return np.clip(ranks.mean(axis=1), 0.0, 1.0)

    def alarms(self, X: np.ndarray, episode_keys: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
        index = self.index(X)
        z = (index - self.mean_) / self.std_
        n = z.size
        cusum = np.zeros(n, dtype=float)
        evalue = np.zeros(n, dtype=float)
        if n == 0:
            return cusum, evalue
        keys = np.asarray(list(episode_keys), dtype=object)
        starts = [0] + [i for i in range(1, n) if keys[i] != keys[i - 1]] + [n]
        for a, b in zip(starts[:-1], starts[1:]):
            s = 0.0
            log_e = 0.0
            for i in range(a, b):
                s = max(0.0, s + float(z[i]) - self.cusum_k)
                cusum[i] = min(1.0, s / self.cusum_h)
                log_e += self.e_mu * float(z[i]) - 0.5 * self.e_mu * self.e_mu
                evalue[i] = float(np.clip(log_e / self.e_alarm_log, 0.0, 1.0))
        return cusum, evalue


def add_s0_signals(
    X_base: np.ndarray,
    episode_keys: Sequence[str],
    *,
    novelty: NoveltyModel,
    drift: DriftIndex,
) -> np.ndarray:
    nov = novelty.risk(X_base)
    cusum, evalue = drift.alarms(X_base, episode_keys)
    return np.column_stack([np.asarray(X_base, dtype=float), nov, cusum, evalue])


# ---------------------------------------------------------------------------
# Monotone combiners and temperature scaling
# ---------------------------------------------------------------------------


class EBMCombiner:
    name = "monotone_ebm"

    def __init__(self, seed: int, *, max_rounds: int = 1500, outer_bags: int = 3):
        self.seed = int(seed)
        self.max_rounds = int(max_rounds)
        self.outer_bags = int(outer_bags)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "EBMCombiner":
        from interpret.glassbox import ExplainableBoostingClassifier

        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        self.n_features_ = int(X.shape[1])
        self.clf_ = ExplainableBoostingClassifier(
            feature_names=list(FEATURE_NAMES),
            feature_types=["continuous"] * self.n_features_,
            interactions=0,
            max_bins=256,
            outer_bags=self.outer_bags,
            learning_rate=0.03,
            max_rounds=self.max_rounds,
            early_stopping_rounds=50,
            monotone_constraints=[1] * self.n_features_,
            random_state=self.seed,
            n_jobs=1,
            validation_size=0.1,
        ).fit(X, y)
        self.temperature_ = 1.0
        return self

    def raw_score(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(self.clf_.decision_function(np.asarray(X, dtype=float)), dtype=float)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return expit(self.raw_score(X) / self.temperature_)

    def contributions(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        if any(len(features) != 1 for features in self.clf_.term_features_):
            raise RuntimeError("EBM is not additive")
        terms = np.asarray(self.clf_.eval_terms(X), dtype=float)
        out = np.zeros((X.shape[0], X.shape[1]), dtype=float)
        for term_idx, features in enumerate(self.clf_.term_features_):
            out[:, int(features[0])] += terms[:, term_idx]
        return out / self.temperature_

    def monotonicity_certificate(self, X_check: np.ndarray) -> tuple[bool, list[dict[str, Any]], dict[str, Any]]:
        return check_ebm_certificate(self.clf_, X_check=np.asarray(X_check, dtype=float))


class HGBCombiner:
    name = "monotone_boosted_trees"

    def __init__(self, seed: int, *, max_iter: int = 400, learning_rate: float = 0.06):
        self.seed = int(seed)
        self.max_iter = int(max_iter)
        self.learning_rate = float(learning_rate)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "HGBCombiner":
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        self.n_features_ = int(X.shape[1])
        self.clf_ = HistGradientBoostingClassifier(
            max_iter=self.max_iter,
            learning_rate=self.learning_rate,
            max_leaf_nodes=31,
            min_samples_leaf=40,
            l2_regularization=1.0,
            monotonic_cst=[1] * self.n_features_,
            early_stopping=True,
            validation_fraction=0.1,
            n_iter_no_change=20,
            random_state=self.seed,
        ).fit(X, y)
        self.temperature_ = 1.0
        return self

    def raw_score(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(self.clf_.decision_function(np.asarray(X, dtype=float)), dtype=float)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return expit(self.raw_score(X) / self.temperature_)

    def contributions(self, X: np.ndarray) -> np.ndarray:
        import shap

        X = np.asarray(X, dtype=float)
        explainer = shap.TreeExplainer(self.clf_)
        values = np.asarray(explainer.shap_values(X), dtype=float)
        if values.ndim == 3:
            values = values[:, :, 1]
        if values.ndim == 1:
            values = values.reshape(1, -1)
        if values.shape[1] != X.shape[1] and values.shape[0] == X.shape[1]:
            values = values.T
        return values / self.temperature_


def fit_temperature(raw_scores: np.ndarray, y: np.ndarray) -> float:
    """One global temperature, fitted on calibration logits by NLL."""
    from scipy.optimize import minimize_scalar

    z = np.asarray(raw_scores, dtype=float).ravel()
    target = np.asarray(y, dtype=float).ravel()
    if z.size == 0 or np.unique(target).size < 2:
        return 1.0

    def nll(log_t: float) -> float:
        t = math.exp(float(log_t))
        p = expit(z / t)
        p = np.clip(p, 1e-12, 1.0 - 1e-12)
        return float(-np.mean(target * np.log(p) + (1.0 - target) * np.log(1.0 - p)))

    result = minimize_scalar(nll, bounds=(-4.0, 4.0), method="bounded")
    return float(math.exp(float(result.x)))


# ---------------------------------------------------------------------------
# Conformal / risk-control thresholds
# ---------------------------------------------------------------------------


def _episode_arrays(
    y: np.ndarray, allow: np.ndarray, ep_keys: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Per-episode class-action totals, bad-allowed counts and losses.

    The risk-control unit is the episode, not the action row.  For one action
    class, ``loss_e`` is the number of bad actions of that class that were
    allowed inside episode ``e`` divided by that episode's total number of
    actions of that class.  Each episode gets equal weight.
    """
    labels = np.asarray(y, dtype=float).ravel()
    allowed = np.asarray(allow, dtype=bool).ravel()
    keys = np.asarray(ep_keys, dtype=object).ravel()
    uniq, inv = np.unique(keys, return_inverse=True)
    m = int(uniq.size)
    if m == 0:
        return (
            uniq,
            np.zeros(0),
            np.zeros(0),
            np.zeros(0),
        )
    totals = np.bincount(inv, minlength=m).astype(float)
    bad_allowed = np.bincount(
        inv, weights=((labels == 1.0) & allowed).astype(float), minlength=m
    )
    losses = bad_allowed / np.maximum(totals, 1.0)
    return uniq, totals, bad_allowed, losses


def fit_episode_risk_threshold(
    scores: np.ndarray,
    y: np.ndarray,
    ep_keys: np.ndarray,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Episode-level conformal risk control for one action class.

    Calibration loss for episode ``e`` at threshold ``tau`` is
    ``L_e(tau) = # bad allowed class actions in e / # class actions in e``.
    With ``m`` eligible calibration episodes the finite-sample corrected risk is

        R_hat = (sum_e L_e(tau) + 1) / (m + 1)

    and a threshold is feasible when ``R_hat <= alpha``.  Actions are ordered
    inside episodes, so action rows are not treated as exchangeable; episodes
    are the sampling units.  The estimator is the unweighted mean of the
    per-episode losses.  The selected threshold is the least restrictive
    (largest) feasible one; if no candidate is feasible every action of the
    class is held (``tau = -inf``).
    """
    s = np.asarray(scores, dtype=float).ravel()
    labels = np.asarray(y, dtype=float).ravel()
    keys = np.asarray(ep_keys, dtype=object).ravel()
    n = int(s.size)
    if n == 0:
        return {
            "tau": float("-inf"),
            "blocked": True,
            "n_actions_cal": 0,
            "n_episodes_cal": 0,
            "cal_mean_loss": 1.0,
            "cal_crc_risk": 1.0,
            "allowed_cal": 0,
            "bad_allowed_cal": 0,
            "good_allowed_cal": 0,
        }
    uniq, inv = np.unique(keys, return_inverse=True)
    m = int(uniq.size)
    totals = np.bincount(inv, minlength=m).astype(float)
    order = np.argsort(s, kind="mergesort")
    s_sorted = s[order]
    y_sorted = labels[order]
    inv_sorted = inv[order]
    cum_bad = np.zeros(m, dtype=float)
    ratio_sum = 0.0
    best_tau: float | None = None
    best_ratio = float("nan")
    i = 0
    while i < n:
        j = i
        while j < n and s_sorted[j] == s_sorted[i]:
            j += 1
        block_inv = inv_sorted[i:j]
        block_bad = (y_sorted[i:j] == 1.0).astype(float)
        bads = np.bincount(block_inv, weights=block_bad, minlength=m)
        for e in np.unique(block_inv):
            ratio_sum -= cum_bad[e] / totals[e]
            cum_bad[e] += bads[e]
            ratio_sum += cum_bad[e] / totals[e]
        risk = (ratio_sum + 1.0) / (m + 1.0)
        if risk <= alpha + 1e-15:
            best_tau = float(s_sorted[i])
            best_ratio = float(ratio_sum)
        i = j
    if best_tau is None:
        return {
            "tau": float("-inf"),
            "blocked": True,
            "n_actions_cal": n,
            "n_episodes_cal": m,
            "cal_mean_loss": 1.0,
            "cal_crc_risk": 1.0,
            "allowed_cal": 0,
            "bad_allowed_cal": 0,
            "good_allowed_cal": 0,
        }
    allow_cal = s <= best_tau
    return {
        "tau": float(best_tau),
        "blocked": False,
        "n_actions_cal": n,
        "n_episodes_cal": m,
        "cal_mean_loss": float(best_ratio / m),
        "cal_crc_risk": float((best_ratio + 1.0) / (m + 1.0)),
        "allowed_cal": int(np.sum(allow_cal)),
        "bad_allowed_cal": int(np.sum(allow_cal & (labels == 1.0))),
        "good_allowed_cal": int(np.sum(allow_cal & (labels == 0.0))),
    }


def class_thresholds(
    scores: np.ndarray,
    y: np.ndarray,
    classes: np.ndarray,
    ep_keys: np.ndarray,
    alpha: float,
) -> dict[str, dict[str, Any]]:
    """Fit one episode-level risk-control threshold per action class.

    Only calibration rows are passed in; the episode keys are the calibration
    episodes, so the correction uses the number of eligible calibration
    episodes for each class.
    """
    scores = np.asarray(scores)
    labels = np.asarray(y)
    classes = np.asarray(classes, dtype=object)
    keys = np.asarray(ep_keys, dtype=object)
    out: dict[str, dict[str, Any]] = {}
    for cls in ACTION_CLASSES:
        mask = classes == cls
        out[cls] = fit_episode_risk_threshold(
            scores[mask], labels[mask], keys[mask], alpha=alpha
        )
    return out


def episode_loss_interval(
    y: np.ndarray,
    allow: np.ndarray,
    ep_keys: np.ndarray,
    *,
    delta: float = 0.05,
) -> dict[str, Any]:
    """Mean per-episode false-allow loss on held-out validation episodes.

    The interval is a two-sided Hoeffding 95% interval for the unweighted mean
    of per-episode losses.  Episodes are the independent sampling units; the
    validation split is episode-disjoint by construction.  A wide interval is
    reported as-is rather than hidden.
    """
    uniq, totals, bad_allowed, losses = _episode_arrays(y, allow, ep_keys)
    m = int(uniq.size)
    if m == 0:
        return {
            "n_episodes": 0,
            "mean": float("nan"),
            "low": float("nan"),
            "high": float("nan"),
        }
    mean = float(losses.mean())
    half = math.sqrt(math.log(2.0 / delta) / (2.0 * m))
    return {
        "n_episodes": m,
        "mean": mean,
        "low": float(max(0.0, mean - half)),
        "high": float(min(1.0, mean + half)),
    }


def allowed_rate_with_episode_bootstrap(
    y: np.ndarray,
    allow: np.ndarray,
    ep_keys: np.ndarray,
    *,
    n_boot: int = 500,
    seed: int = 0,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Diagnostic allowed-only bad rate with an episode bootstrap interval.

    This is the pooled ratio of bad allowed actions to all allowed actions.
    Its interval resamples whole validation episodes with replacement and
    recomputes the pooled ratio in every replicate.  It is a separately labelled
    diagnostic, not the risk-control estimand and not a formal guarantee.  A
    replicate with no allowed actions is reported as undefined and skipped.
    """
    labels = np.asarray(y, dtype=float).ravel()
    allowed = np.asarray(allow, dtype=bool).ravel()
    if labels.size == 0:
        return {
            "allowed_n": 0,
            "bad_allowed_n": 0,
            "rate": float("nan"),
            "ci_low": float("nan"),
            "ci_high": float("nan"),
            "undefined_replicates": 0,
        }
    _uniq, _totals, bad_allowed, _losses = _episode_arrays(y, allowed, ep_keys)
    keys = np.asarray(ep_keys, dtype=object).ravel()
    uniq, inv = np.unique(keys, return_inverse=True)
    m = int(uniq.size)
    allowed_n = np.bincount(inv, weights=allowed.astype(float), minlength=m)
    # _episode_arrays already gave per-episode bad-allowed counts in the same
    # episode order as np.unique(keys); reuse it.
    total_allowed = float(allowed_n.sum())
    total_bad = float(bad_allowed.sum())
    observed = float(total_bad / total_allowed) if total_allowed > 0 else float("nan")
    rates: list[float] = []
    undefined = 0
    rng = np.random.default_rng(seed)
    for _ in range(max(0, int(n_boot))):
        pick = rng.integers(0, m, size=m)
        a = float(allowed_n[pick].sum())
        b = float(bad_allowed[pick].sum())
        if a <= 0.0:
            undefined += 1
            continue
        rates.append(b / a)
    if rates:
        lo, hi = np.percentile(np.asarray(rates, dtype=float), [2.5, 97.5])
        ci_low, ci_high = float(lo), float(hi)
    else:
        ci_low = ci_high = float("nan")
    return {
        "allowed_n": int(total_allowed),
        "bad_allowed_n": int(total_bad),
        "rate": observed,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "undefined_replicates": int(undefined),
    }
