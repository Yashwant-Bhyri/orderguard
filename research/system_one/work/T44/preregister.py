#!/usr/bin/env python3
"""Step 1 of T44: freeze the world parameters, formulas and parameter grids.

This file is written before any stream is generated or any statistic is scored.
It contains no results.  Every later step reads it; none of them may change it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TASK = "T44"

PREREG = {
    "task": TASK,
    "purpose": (
        "Deterministic CPU-only operating-characteristics study of sequential "
        "drift alarms on synthetic binary action streams. No production "
        "operating point is selected."
    ),
    "isolate": False,
    "world": {
        "base_seed": 20261126,
        "n_streams_per_regime": 200,
        "stream_length": 1500,
        "p0": 0.05,
        "p1": 0.25,
        "abrupt_change_range": [500, 800],
        "gradual_onset_range": [500, 700],
        "gradual_ramp_actions": 250,
        "benign_spikes": {
            "count": 3,
            "probability_inside_spike": 0.80,
            "length_range": [4, 8],
            "minimum_separation_actions": 100,
            "start_range": [150, 1450],
        },
        "benign_seasonal": {
            "period_actions": 200,
            "amplitude": 0.15,
            "shape": "p_t = p0 + amplitude * max(0, sin(2*pi*t/period))",
        },
    },
    "regimes": {
        "stable": {
            "drift": False,
            "description": "constant Bernoulli(p0) for the whole stream",
        },
        "benign_spikes": {
            "drift": False,
            "description": (
                "constant Bernoulli(p0) except three isolated short bursts at "
                "probability 0.80; benign, no persistent drift"
            ),
        },
        "abrupt_drift": {
            "drift": True,
            "description": (
                "Bernoulli(p0) until a code-drawn change index, then "
                "Bernoulli(p1) for the rest of the stream"
            ),
        },
        "gradual_drift": {
            "drift": True,
            "description": (
                "Bernoulli(p0) until a code-drawn onset, then a linear 250-action "
                "ramp from p0 to p1, then Bernoulli(p1)"
            ),
        },
        "benign_seasonal": {
            "drift": False,
            "description": (
                "periodic raised-rate seasons, benign; no persistent change in "
                "the generating rate"
            ),
        },
    },
    "monitors": {
        "cusum": {
            "formula": [
                "S_0 = 0",
                "S_t = max(0, S_{t-1} + x_t - k),  x_t in {0,1}",
                "alert at t iff S_t >= h",
            ],
            "k_grid": [0.05, 0.10, 0.15, 0.20],
            "h_grid": [1.0, 2.0, 3.0, 5.0],
            "role": "one-sided upper CUSUM for a rise in the Bernoulli rate",
        },
        "eprocess": {
            "formula": [
                "Lambda_0 = 0",
                "Lambda_t = Lambda_{t-1} + x_t*log(p1/p0) + (1-x_t)*log((1-p1)/(1-p0))",
                "E_t = exp(Lambda_t)",
                "alert at t iff E_t >= 1/alpha, equivalently Lambda_t >= log(1/alpha)",
                "under the stable null p=p0, E_t is a nonnegative martingale with E[E_t]=1, "
                "so Ville's inequality gives P(sup_t E_t >= 1/alpha) <= alpha",
            ],
            "p1_grid": [0.10, 0.20, 0.30],
            "alpha_grid": [0.01, 0.05, 0.10],
            "p0_fixed": 0.05,
            "implementation_domain": "log e-value (the code never exponentiates)",
            "role": "likelihood-ratio e-process for a rise in the Bernoulli rate",
        },
        "no_alarm": {
            "formula": ["alert never"],
            "role": "trivial no-alarm baseline",
        },
    },
    "metric_definitions": {
        "alert": "monitor statistic at or above its threshold at an action",
        "stable_actions": "actions whose code-generated truth label is 0 (no drift in force)",
        "far_per_1000_stable_actions": (
            "1000 * (number of stable actions on which an alert is active) / "
            "(number of stable actions), pooled over streams"
        ),
        "detection_rate": (
            "for a drift regime, the fraction of streams with at least one alert "
            "at an action index >= the code-generated change/onset index; n/a for "
            "benign regimes"
        ),
        "detection_delay_actions": (
            "for a detected stream, the first alert index at or after the change/"
            "onset minus the change/onset index; conditional on detection"
        ),
        "uncertainty": (
            "95% percentile intervals from a stream-level cluster bootstrap "
            "(B=2000, fixed seed), resampling whole streams, never individual actions"
        ),
        "any_alarm_rate": (
            "fraction of streams with at least one alert anywhere in the stream; "
            "used for the e-process Ville calibration check on the stable regime"
        ),
    },
    "bootstrap": {"B": 2000, "seed": 440044, "interval": [2.5, 97.5]},
    "scoring_protocol": {
        "labels_to_monitor": False,
        "truth_inputs_to_monitor": False,
        "selection": "report the full pre-registered grid; select no production threshold",
        "streams_are_independent_unit": True,
    },
}


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "PREREGISTRATION.json"
    text = json.dumps(PREREG, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.name} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
