#!/usr/bin/env python
"""Record the verified TabPFN-2.5 blocker for T12.

The brief and ARCHITECTURE §2d name TabPFN-2.5.  This probe is the evidence
that the arm was attempted on the university host and failed on a credential
gate, not on a misread policy.  Run it on the host inside the T09 workspace:

    ssh wilson-gpu "cd $W && HF_HOME=$W/hf_home nice -n 10 \
        venv/bin/python inputs/T12/tabpfn_probe.py"

The expected output is a ``TabPFNLicenseError`` explaining that downloading the
weights needs a one-time licence acceptance and a ``TABPFN_TOKEN`` API key.
No token is used or printed here.
"""

from __future__ import annotations

import importlib.metadata as md

import numpy as np


def main() -> int:
    print("tabpfn package version:", md.version("tabpfn"))
    try:
        from tabpfn import TabPFNClassifier
    except Exception as exc:  # pragma: no cover - install failure path
        print(f"{type(exc).__name__}: {exc}")
        return 0
    rng = np.random.default_rng(0)
    x = rng.normal(size=(10, 4))
    y = (x[:, 0] > 0).astype(int)
    try:
        TabPFNClassifier(device="cpu").fit(x, y)
    except Exception as exc:
        print(f"{type(exc).__module__}.{type(exc).__name__}: {exc}")
        return 0
    print("UNEXPECTED: TabPFN fit succeeded without a credential")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
