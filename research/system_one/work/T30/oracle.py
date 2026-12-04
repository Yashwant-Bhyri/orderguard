"""Independent implementation of the S0 finite-sample risk-control rule.

This module deliberately does not import the production evaluator or any of
its private helpers.  It implements the frozen specification's section 7.1
rule directly: fixed grid, one-sided Clopper-Pearson upper bound, Bonferroni
selection correction, largest feasible threshold, and explicit hold-all.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from typing import Any, Sequence

import numpy as np
from scipy import special

GRID = tuple(i / 100.0 for i in range(101))


def cp_upper(bad: int, allowed: int, delta: float) -> float:
    if allowed <= 0 or bad >= allowed:
        return 1.0
    return float(special.betaincinv(bad + 1.0, allowed - bad, 1.0 - delta))


def _valid(y: Sequence[Any], scores: Sequence[Any]) -> tuple[np.ndarray, np.ndarray]:
    y_arr = np.asarray(list(y) if not isinstance(y, np.ndarray) else y, dtype=float).ravel()
    s_arr = np.asarray(list(scores) if not isinstance(scores, np.ndarray) else scores, dtype=float).ravel()
    if y_arr.size != s_arr.size:
        raise ValueError("y and scores must have the same length")
    keep = np.isfinite(s_arr) & np.isin(y_arr, (0.0, 1.0))
    return y_arr[keep], s_arr[keep]


def select(
    y: Sequence[Any],
    scores: Sequence[Any],
    *,
    alpha: float = 0.05,
    delta: float = 0.05,
    grid: Sequence[float] = GRID,
) -> dict[str, Any]:
    y_arr, s_arr = _valid(y, scores)
    n = int(s_arr.size)
    thresholds = [float(g) for g in grid]
    m = len(thresholds)
    if n == 0 or m == 0:
        return {
            "tau": -math.inf,
            "upper": 1.0,
            "allowed": 0,
            "bad": 0,
            "n": n,
            "alpha": alpha,
            "delta": delta,
            "candidates": 0,
            "hold_all": True,
        }
    order = sorted(range(n), key=lambda i: (float(s_arr[i]), i))
    sorted_s = [float(s_arr[i]) for i in order]
    sorted_bad = [1 if y_arr[i] == 1.0 else 0 for i in order]
    cumulative_bad = []
    running = 0
    for flag in sorted_bad:
        running += flag
        cumulative_bad.append(running)
    delta_adj = delta / float(m)
    best: dict[str, Any] | None = None
    for tau in sorted(thresholds):
        allowed = bisect_right(sorted_s, tau)
        bad = cumulative_bad[allowed - 1] if allowed else 0
        upper = cp_upper(bad, allowed, delta_adj)
        if upper <= alpha:
            best = {
                "tau": tau,
                "upper": upper,
                "allowed": int(allowed),
                "bad": int(bad),
                "n": n,
                "alpha": alpha,
                "delta": delta,
                "candidates": m,
                "hold_all": False,
            }
    if best is None:
        return {
            "tau": -math.inf,
            "upper": 1.0,
            "allowed": 0,
            "bad": 0,
            "n": n,
            "alpha": alpha,
            "delta": delta,
            "candidates": m,
            "hold_all": True,
        }
    return best


def coverage_point(y_test: Sequence[Any], s_test: Sequence[Any], tau: float) -> dict[str, Any]:
    yt = np.asarray(list(y_test) if not isinstance(y_test, np.ndarray) else y_test, dtype=float).ravel()
    st = np.asarray(list(s_test) if not isinstance(s_test, np.ndarray) else s_test, dtype=float).ravel()
    if yt.size != st.size:
        raise ValueError("y_test and s_test must have the same length")
    finite = np.isfinite(st)
    if math.isinf(tau) and tau > 0:
        allowed = finite
    elif math.isinf(tau) and tau < 0:
        allowed = np.zeros(st.size, dtype=bool)
    else:
        allowed = finite & (st <= tau)
    good = yt == 0.0
    n_good = int(good.sum())
    value = float((allowed & good).sum()) / n_good if n_good else float("nan")
    return {
        "value": value,
        "n_good_test": n_good,
        "good_allowed_test": int((allowed & good).sum()),
        "bad_allowed_test": int((allowed & (yt == 1.0)).sum()),
        "n_abstained_clean_test": int((~finite & good).sum()),
        "n_allowed_test": int(allowed.sum()),
    }
