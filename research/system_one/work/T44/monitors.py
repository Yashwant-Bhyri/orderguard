#!/usr/bin/env python3
"""Task-local drift monitors.

Every public monitoring function takes only the observed binary action array
and scalar parameters.  Nothing here takes a label, a change index or a truth
record, and this module does not import the stream generator or read a file.

Formulas (fixed in PREREGISTRATION.json before scoring)
-------------------------------------------------------
One-sided CUSUM:
    S_0 = 0
    S_t = max(0, S_{t-1} + x_t - k)
    alert at t iff S_t >= h
The vectorised form uses the identity
    S_t = prefix_t - min_{0 <= s <= t} prefix_s,  prefix_t = sum_{i<=t}(x_i - k).

Likelihood-ratio e-process:
    Lambda_0 = 0
    Lambda_t = Lambda_{t-1} + x_t*log(p1/p0)
               + (1 - x_t)*log((1-p1)/(1-p0))
    alert at t iff Lambda_t >= log(1/alpha)
The code keeps the log e-value because exp(Lambda_t) overflows on long streams.
"""
from __future__ import annotations

import numpy as np


def cusum_stat(x: np.ndarray, k: float) -> np.ndarray:
    """Return the one-sided CUSUM statistic S_0..S_{T-1}, in float64."""
    y = np.asarray(x, dtype=np.float64) - float(k)
    prefix = np.concatenate(([0.0], np.cumsum(y)))
    running_min = np.minimum.accumulate(prefix)
    return prefix[1:] - running_min[1:]


def cusum_alarm(x: np.ndarray, k: float, h: float) -> np.ndarray:
    return cusum_stat(x, k) >= float(h)


def eprocess_log_stat(x: np.ndarray, p0: float, p1: float) -> np.ndarray:
    """Return Lambda_0..Lambda_{T-1}, the log likelihood-ratio e-value."""
    x = np.asarray(x)
    llr_one = np.log(float(p1) / float(p0))
    llr_zero = np.log((1.0 - float(p1)) / (1.0 - float(p0)))
    increments = np.where(x == 1, llr_one, llr_zero)
    return np.cumsum(increments)


def eprocess_alarm(x: np.ndarray, p0: float, p1: float, alpha: float) -> np.ndarray:
    return eprocess_log_stat(x, p0, p1) >= np.log(1.0 / float(alpha))


def no_alarm(x: np.ndarray) -> np.ndarray:
    return np.zeros(np.asarray(x).shape[0], dtype=bool)


def monitor_alarms(x: np.ndarray, spec: dict) -> np.ndarray:
    """Dispatch one pre-registered monitor spec to its alarm array."""
    family = spec["family"]
    if family == "cusum":
        return cusum_alarm(x, spec["k"], spec["h"])
    if family == "eprocess":
        return eprocess_alarm(x, spec["p0"], spec["p1"], spec["alpha"])
    if family == "no_alarm":
        return no_alarm(x)
    raise ValueError(f"unknown monitor family {family!r}")
