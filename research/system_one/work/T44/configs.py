#!/usr/bin/env python3
"""Build the fixed monitor grid from the pre-registration.

The ordering is deterministic and is the ordering used in every table.  This
module contains no results and no stream data.
"""
from __future__ import annotations

import math


def build_configs(prereg: dict) -> list[dict]:
    mon = prereg["monitors"]
    out: list[dict] = []

    for k in mon["cusum"]["k_grid"]:
        for h in mon["cusum"]["h_grid"]:
            out.append({
                "id": f"cusum_k{float(k):.2f}_h{float(h):g}",
                "family": "cusum",
                "label": f"CUSUM k={float(k):g}, h={float(h):g}",
                "k": float(k),
                "h": float(h),
            })

    p0 = float(mon["eprocess"]["p0_fixed"])
    for p1 in mon["eprocess"]["p1_grid"]:
        for alpha in mon["eprocess"]["alpha_grid"]:
            out.append({
                "id": f"eprocess_p1_{float(p1):.2f}_alpha_{float(alpha):.2f}",
                "family": "eprocess",
                "label": f"e-process p1={float(p1):g}, alpha={float(alpha):g}",
                "p0": p0,
                "p1": float(p1),
                "alpha": float(alpha),
                "log_threshold": math.log(1.0 / float(alpha)),
            })

    out.append({
        "id": "no_alarm",
        "family": "no_alarm",
        "label": "no-alarm baseline",
    })
    return out
