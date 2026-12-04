#!/usr/bin/env python3
"""Step 2 of T44: generate the fixed-seed synthetic action streams and truth.

The monitors never see anything produced here except the uint8 action arrays.
Truth (regime identity and change indices) is written to a separate file and
is joined to the alarms only inside score.py.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REGIMES = (
    "stable",
    "benign_spikes",
    "abrupt_drift",
    "gradual_drift",
    "benign_seasonal",
)
DRIFT_REGIMES = ("abrupt_drift", "gradual_drift")
REGIME_INDEX = {name: i for i, name in enumerate(REGIMES)}


def _base_probabilities(cfg: dict, regime: str, rng: np.random.Generator,
                        T: int) -> tuple[np.ndarray, int, dict]:
    p0 = float(cfg["world"]["p0"])
    p1 = float(cfg["world"]["p1"])
    if regime == "stable":
        return np.full(T, p0, dtype=np.float64), -1, {}

    if regime == "benign_spikes":
        spec = cfg["world"]["benign_spikes"]
        p = np.full(T, p0, dtype=np.float64)
        starts: list[int] = []
        lo, hi = spec["start_range"]
        min_sep = int(spec["minimum_separation_actions"])
        attempts = 0
        while len(starts) < int(spec["count"]):
            attempts += 1
            if attempts > 100000:
                raise RuntimeError("could not place separated benign spikes")
            s = int(rng.integers(lo, hi + 1))
            if all(abs(s - other) >= min_sep for other in starts):
                starts.append(s)
        starts.sort()
        lengths = []
        for s in starts:
            length = int(rng.integers(spec["length_range"][0],
                                      spec["length_range"][1] + 1))
            lengths.append(length)
            p[s:min(T, s + length)] = float(spec["probability_inside_spike"])
        return p, -1, {"spike_starts": starts, "spike_lengths": lengths}

    if regime == "abrupt_drift":
        lo, hi = cfg["world"]["abrupt_change_range"]
        c = int(rng.integers(lo, hi + 1))
        p = np.full(T, p0, dtype=np.float64)
        p[c:] = p1
        return p, c, {"change_index": c}

    if regime == "gradual_drift":
        lo, hi = cfg["world"]["gradual_onset_range"]
        c = int(rng.integers(lo, hi + 1))
        ramp = int(cfg["world"]["gradual_ramp_actions"])
        t = np.arange(T, dtype=np.float64)
        frac = np.clip((t - c + 1.0) / float(ramp), 0.0, 1.0)
        p = p0 + (p1 - p0) * frac
        p[t < c] = p0
        return p, c, {"onset_index": c, "ramp_actions": ramp}

    if regime == "benign_seasonal":
        spec = cfg["world"]["benign_seasonal"]
        period = float(spec["period_actions"])
        amp = float(spec["amplitude"])
        t = np.arange(T, dtype=np.float64)
        p = p0 + amp * np.maximum(0.0, np.sin(2.0 * np.pi * t / period))
        return p, -1, {"period_actions": spec["period_actions"],
                       "amplitude": amp}

    raise ValueError(f"unknown regime {regime!r}")


def generate_stream(cfg: dict, regime: str, stream_index: int) -> tuple[np.ndarray, int, dict]:
    world = cfg["world"]
    base = int(world["base_seed"])
    T = int(world["stream_length"])
    seed = base + REGIME_INDEX[regime] * 100000 + int(stream_index)
    rng = np.random.default_rng(seed)
    p, change, extra = _base_probabilities(cfg, regime, rng, T)
    # The draws for the actions come after every truth-side draw, so the truth
    # and the observed bits are both deterministic functions of (seed, regime).
    x = (rng.random(T) < p).astype(np.uint8)
    extra = dict(extra)
    extra["seed"] = seed
    extra["change_index"] = change
    return x, change, extra


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    cfg = json.loads((outdir / "PREREGISTRATION.json").read_text(encoding="utf-8"))
    n = int(cfg["world"]["n_streams_per_regime"])
    T = int(cfg["world"]["stream_length"])
    art = outdir / "artifacts"
    (art / "streams").mkdir(parents=True, exist_ok=True)

    truth = {
        "stream_length": T,
        "n_streams_per_regime": n,
        "regimes": {},
        "stream_sha256": {},
    }
    for regime in REGIMES:
        X = np.empty((n, T), dtype=np.uint8)
        changes = np.empty(n, dtype=np.int64)
        details = []
        for i in range(n):
            x, change, extra = generate_stream(cfg, regime, i)
            X[i] = x
            changes[i] = change
            details.append(extra)
        path = art / "streams" / f"{regime}.npy"
        np.save(path, X, allow_pickle=False)
        truth["regimes"][regime] = {
            "drift": regime in DRIFT_REGIMES,
            "n_streams": n,
            "length": T,
            "change_index": changes.tolist(),
            "details": details,
        }
        truth["stream_sha256"][regime] = _sha256(path)
        print(f"{regime}: {n} streams x {T} actions -> {path.name} "
              f"(sha256 {truth['stream_sha256'][regime][:16]}...)")

    truth_path = art / "truth.json"
    truth_path.write_text(json.dumps(truth, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")
    print(f"wrote {truth_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
