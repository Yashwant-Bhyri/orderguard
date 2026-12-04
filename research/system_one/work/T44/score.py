#!/usr/bin/env python3
"""Step 4 of T44: score every pre-registered monitor on every regime.

This is the only step that joins alarms to truth, and it does so after the
monitors have already produced their alarm arrays from the action arrays alone.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

import configs
import monitors

REGIMES = ("stable", "benign_spikes", "abrupt_drift", "gradual_drift",
           "benign_seasonal")


def _labels_for(change: np.ndarray, T: int) -> np.ndarray:
    labels = np.zeros((len(change), T), dtype=np.uint8)
    for i, c in enumerate(change):
        c = int(c)
        if c >= 0:
            labels[i, c:] = 1
    return labels


def _alarm_array(x: np.ndarray, spec: dict) -> np.ndarray:
    if spec["family"] == "cusum":
        return monitors.cusum_alarm(x, spec["k"], spec["h"])
    if spec["family"] == "eprocess":
        return monitors.eprocess_alarm(x, spec["p0"], spec["p1"],
                                       spec["alpha"])
    if spec["family"] == "no_alarm":
        return monitors.no_alarm(x)
    raise ValueError(spec["family"])


def _boot_mean_ci(values: np.ndarray, seed: int, B: int,
                  q: tuple[float, float]) -> list[float] | None:
    if values.size == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, values.size, size=(B, values.size))
    draws = values[idx].mean(axis=1)
    lo, hi = np.percentile(draws, q)
    return [float(lo), float(hi)]


def _boot_ratio_ci(num: np.ndarray, den: np.ndarray, seed: int, B: int,
                   q: tuple[float, float], scale: float) -> list[float] | None:
    if den.sum() == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, num.size, size=(B, num.size))
    n = num[idx].sum(axis=1)
    d = den[idx].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        draws = np.where(d > 0, scale * n / d, np.nan)
    draws = draws[np.isfinite(draws)]
    if draws.size == 0:
        return None
    lo, hi = np.percentile(draws, q)
    return [float(lo), float(hi)]


def _score_cell(regime: str, X: np.ndarray, labels: np.ndarray,
                change: np.ndarray, spec: dict, prereg: dict,
                cell_seed: int) -> dict:
    B = int(prereg["bootstrap"]["B"])
    q = tuple(float(v) for v in prereg["bootstrap"]["interval"])
    n, T = X.shape
    false_actions = np.zeros(n, dtype=np.int64)
    stable_actions = np.zeros(n, dtype=np.int64)
    any_alarm = np.zeros(n, dtype=np.int64)
    detected = np.zeros(n, dtype=np.int64)
    delays = []
    drift = bool((change >= 0).any())

    for i in range(n):
        alarm = _alarm_array(X[i], spec)
        stable = labels[i] == 0
        false_actions[i] = int(np.count_nonzero(alarm & stable))
        stable_actions[i] = int(np.count_nonzero(stable))
        any_alarm[i] = int(bool(alarm.any()))
        if drift:
            c = int(change[i])
            post = alarm[c:]
            if bool(post.any()):
                detected[i] = 1
                delays.append(int(np.argmax(post)))

    far = 1000.0 * float(false_actions.sum()) / float(stable_actions.sum())
    far_ci = _boot_ratio_ci(false_actions, stable_actions, cell_seed + 1, B,
                            q, 1000.0)
    any_rate = float(any_alarm.mean())
    any_ci = _boot_mean_ci(any_alarm, cell_seed + 2, B, q)

    out = {
        "config_id": spec["id"],
        "family": spec["family"],
        "label": spec["label"],
        "false_alarm_actions": int(false_actions.sum()),
        "stable_actions": int(stable_actions.sum()),
        "far_per_1000": round(far, 6),
        "far_ci95": None if far_ci is None else [round(v, 6) for v in far_ci],
        "any_alarm_rate": round(any_rate, 6),
        "any_alarm_ci95": None if any_ci is None else [round(v, 6) for v in any_ci],
        "n_streams": n,
    }

    if drift:
        det_rate = float(detected.mean())
        det_ci = _boot_mean_ci(detected.astype(np.float64), cell_seed + 3, B, q)
        out["detection_rate"] = round(det_rate, 6)
        out["detection_ci95"] = (None if det_ci is None
                                 else [round(v, 6) for v in det_ci])
        out["n_detected"] = int(detected.sum())
        if delays:
            d = np.asarray(delays, dtype=np.float64)
            mean_delay = float(d.mean())
            median_delay = float(np.median(d))
            d_ci = _boot_mean_ci(d, cell_seed + 4, B, q)
            out["mean_delay"] = round(mean_delay, 6)
            out["median_delay"] = round(median_delay, 6)
            out["mean_delay_ci95"] = (None if d_ci is None
                                      else [round(v, 6) for v in d_ci])
        else:
            out["mean_delay"] = None
            out["median_delay"] = None
            out["mean_delay_ci95"] = None
    else:
        out["detection_rate"] = None
        out["detection_ci95"] = None
        out["n_detected"] = None
        out["mean_delay"] = None
        out["median_delay"] = None
        out["mean_delay_ci95"] = None
    return out


def _write_curves_csv(path: Path, results: dict) -> None:
    fields = [
        "regime", "config_id", "family", "false_alarm_actions",
        "stable_actions", "far_per_1000", "far_ci_lo", "far_ci_hi",
        "detection_rate", "detection_ci_lo", "detection_ci_hi",
        "n_detected", "mean_delay", "delay_ci_lo", "delay_ci_hi",
        "median_delay", "any_alarm_rate", "any_alarm_ci_lo",
        "any_alarm_ci_hi",
    ]

    def fmt(v):
        if v is None:
            return ""
        if isinstance(v, float):
            return f"{v:.6f}"
        return str(v)

    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(fields)
        for regime in REGIMES:
            for row in results["regimes"][regime]["configs"]:
                far_ci = row["far_ci95"] or [None, None]
                det_ci = row["detection_ci95"] or [None, None]
                del_ci = row["mean_delay_ci95"] or [None, None]
                any_ci = row["any_alarm_ci95"] or [None, None]
                w.writerow([
                    regime, row["config_id"], row["family"],
                    row["false_alarm_actions"], row["stable_actions"],
                    fmt(row["far_per_1000"]), fmt(far_ci[0]), fmt(far_ci[1]),
                    fmt(row["detection_rate"]), fmt(det_ci[0]), fmt(det_ci[1]),
                    fmt(row["n_detected"]), fmt(row["mean_delay"]),
                    fmt(del_ci[0]), fmt(del_ci[1]), fmt(row["median_delay"]),
                    fmt(row["any_alarm_rate"]), fmt(any_ci[0]), fmt(any_ci[1]),
                ])


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    prereg = json.loads((outdir / "PREREGISTRATION.json").read_text(
        encoding="utf-8"))
    truth = json.loads((outdir / "artifacts" / "truth.json").read_text(
        encoding="utf-8"))
    specs = configs.build_configs(prereg)
    T = int(prereg["world"]["stream_length"])
    boot_seed = int(prereg["bootstrap"]["seed"])

    results = {
        "task": "T44",
        "regimes_order": list(REGIMES),
        "configs": specs,
        "bootstrap": prereg["bootstrap"],
        "regimes": {},
    }

    for r_i, regime in enumerate(REGIMES):
        X = np.load(outdir / "artifacts" / "streams" / f"{regime}.npy",
                    allow_pickle=False)
        change = np.asarray(truth["regimes"][regime]["change_index"],
                            dtype=np.int64)
        labels = _labels_for(change, T)
        drift = bool(truth["regimes"][regime]["drift"])
        rows = []
        for c_i, spec in enumerate(specs):
            cell_seed = boot_seed + r_i * 1000 + c_i * 10
            rows.append(_score_cell(regime, X, labels, change, spec, prereg,
                                    cell_seed))
        results["regimes"][regime] = {
            "drift": drift,
            "n_streams": int(X.shape[0]),
            "length": int(X.shape[1]),
            "stable_actions_total": int(sum(r["stable_actions"] for r in rows)),
            "configs": rows,
        }
        print(f"scored {regime}: {len(rows)} configs x {X.shape[0]} streams")

    # e-process null calibration on the stable regime (Ville's inequality).
    calibration = []
    stable_rows = {r["config_id"]: r for r in
                   results["regimes"]["stable"]["configs"]}
    for spec in specs:
        if spec["family"] != "eprocess":
            continue
        row = stable_rows[spec["id"]]
        calibration.append({
            "config_id": spec["id"],
            "p1": spec["p1"],
            "alpha": spec["alpha"],
            "nominal_any_alarm_bound": spec["alpha"],
            "observed_any_alarm_rate": row["any_alarm_rate"],
            "observed_any_alarm_ci95": row["any_alarm_ci95"],
            "n_streams": row["n_streams"],
        })
    results["eprocess_null_calibration"] = calibration

    path = outdir / "results.json"
    path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")
    _write_curves_csv(outdir / "artifacts" / "curves.csv", results)
    print(f"wrote {path.name} and artifacts/curves.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
