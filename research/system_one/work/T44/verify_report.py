#!/usr/bin/env python3
"""Step 6 of T44: independent re-check of the saved results and the report.

This step re-derives every point estimate from the saved streams and truth with
its own scoring loop (it does not call score.py), then checks the report's
structure, the pre-registered grid, the sample sizes and the pass conditions.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REGIMES = ("stable", "benign_spikes", "abrupt_drift", "gradual_drift",
           "benign_seasonal")
SECTION_HEADINGS = [
    "## 1. What I built",
    "## 2. How to re-run (one command)",
    "## 3. Results",
    "## 4. What did not work",
    "## 5. Judgement calls",
    "## 6. Loopholes I checked",
    "## 7. Open risks and limitations",
]


def _alarms_local(x: np.ndarray, spec: dict) -> np.ndarray:
    family = spec["family"]
    if family == "no_alarm":
        return np.zeros(x.shape[0], dtype=bool)
    if family == "cusum":
        y = x.astype(np.float64) - float(spec["k"])
        pre = np.concatenate(([0.0], np.cumsum(y)))
        s = pre[1:] - np.minimum.accumulate(pre)[1:]
        return s >= float(spec["h"])
    if family == "eprocess":
        p0 = float(spec["p0"])
        p1 = float(spec["p1"])
        a = np.log(p1 / p0)
        b = np.log((1.0 - p1) / (1.0 - p0))
        lam = np.cumsum(np.where(x == 1, a, b))
        return lam >= np.log(1.0 / float(spec["alpha"]))
    raise ValueError(family)


def _labels(change: np.ndarray, T: int) -> np.ndarray:
    out = np.zeros((change.size, T), dtype=np.uint8)
    for i, c in enumerate(change):
        if int(c) >= 0:
            out[i, int(c):] = 1
    return out


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    prereg = json.loads((outdir / "PREREGISTRATION.json").read_text(
        encoding="utf-8"))
    results = json.loads((outdir / "results.json").read_text(encoding="utf-8"))
    checks = json.loads((outdir / "checks.json").read_text(encoding="utf-8"))
    truth = json.loads((outdir / "artifacts" / "truth.json").read_text(
        encoding="utf-8"))
    report = (outdir / "REPORT.md").read_text(encoding="utf-8")
    specs = results["configs"]
    spec_by_id = {s["id"]: s for s in specs}

    failures: list[str] = []

    def need(cond: bool, msg: str) -> None:
        if not cond:
            failures.append(msg)

    # ---- artifact integrity -------------------------------------------------
    for regime in REGIMES:
        p = outdir / "artifacts" / "streams" / f"{regime}.npy"
        need(_sha256(p) == truth["stream_sha256"][regime],
             f"stream hash changed for {regime}")
        X = np.load(p, allow_pickle=False)
        need(X.dtype == np.uint8, f"{regime} stream dtype is not uint8")
        need(int(X.shape[1]) == int(prereg["world"]["stream_length"]),
             f"{regime} stream length mismatch")
        need(int(X.shape[0]) >= 100,
             f"{regime} has fewer than 100 streams")
        need(int(X.shape[0]) == int(prereg["world"]["n_streams_per_regime"]),
             f"{regime} stream count does not match pre-registration")

    # ---- independent point-estimate recomputation --------------------------
    tol = 2e-6
    n_cells = 0
    for regime in REGIMES:
        X = np.load(outdir / "artifacts" / "streams" / f"{regime}.npy",
                    allow_pickle=False)
        T = int(X.shape[1])
        change = np.asarray(truth["regimes"][regime]["change_index"],
                            dtype=np.int64)
        labels = _labels(change, T)
        drift = bool(truth["regimes"][regime]["drift"])
        saved = {r["config_id"]: r for r in results["regimes"][regime]["configs"]}
        need(list(saved.keys()) == [s["id"] for s in specs],
             f"{regime} config order/set differs from pre-registration")
        for spec in specs:
            n_cells += 1
            row = saved[spec["id"]]
            fa = 0
            sa = 0
            any_alarm = 0
            det = 0
            delays = []
            for i in range(X.shape[0]):
                alarm = _alarms_local(X[i], spec)
                stable = labels[i] == 0
                fa += int(np.count_nonzero(alarm & stable))
                sa += int(np.count_nonzero(stable))
                any_alarm += int(bool(alarm.any()))
                if drift:
                    c = int(change[i])
                    post = alarm[c:]
                    if post.any():
                        det += 1
                        delays.append(int(np.argmax(post)))
            far = 1000.0 * fa / sa if sa else 0.0
            need(fa == row["false_alarm_actions"],
                 f"{regime}/{spec['id']} false-alarm count mismatch")
            need(sa == row["stable_actions"],
                 f"{regime}/{spec['id']} stable-action count mismatch")
            need(abs(far - row["far_per_1000"]) <= tol,
                 f"{regime}/{spec['id']} FAR mismatch")
            need(abs(any_alarm / X.shape[0] - row["any_alarm_rate"]) <= tol,
                 f"{regime}/{spec['id']} any-alarm rate mismatch")
            if drift:
                det_rate = det / X.shape[0]
                need(det == row["n_detected"],
                     f"{regime}/{spec['id']} detection count mismatch")
                need(abs(det_rate - row["detection_rate"]) <= tol,
                     f"{regime}/{spec['id']} detection rate mismatch")
                if delays:
                    need(abs(float(np.mean(delays)) - row["mean_delay"]) <= tol,
                         f"{regime}/{spec['id']} mean delay mismatch")
                    need(abs(float(np.median(delays)) - row["median_delay"]) <= tol,
                         f"{regime}/{spec['id']} median delay mismatch")
                else:
                    need(row["mean_delay"] is None,
                         f"{regime}/{spec['id']} delay should be null")
            else:
                need(row["detection_rate"] is None,
                     f"{regime}/{spec['id']} benign detection should be null")

            # interval structure
            for key in ("far_ci95", "any_alarm_ci95"):
                ci = row[key]
                need(ci is not None and ci[0] <= ci[1],
                     f"{regime}/{spec['id']} bad {key}")
            if drift and row["detection_rate"] is not None:
                ci = row["detection_ci95"]
                need(ci is not None and ci[0] <= ci[1],
                     f"{regime}/{spec['id']} bad detection_ci95")
            if row["mean_delay"] is not None:
                ci = row["mean_delay_ci95"]
                need(ci is not None and ci[0] <= ci[1],
                     f"{regime}/{spec['id']} bad mean_delay_ci95")

            if spec["family"] == "no_alarm":
                need(row["false_alarm_actions"] == 0,
                     f"{regime} no-alarm baseline has false alarms")
                need(row["far_per_1000"] == 0.0,
                     f"{regime} no-alarm baseline has nonzero FAR")
                if drift:
                    need(row["detection_rate"] == 0.0,
                         f"{regime} no-alarm baseline detects something")

    # ---- checks and sample-size conditions --------------------------------
    need(checks.get("all_passed") is True, "checks.json did not pass")
    need(checks["formula_passed"] is True, "formula checks did not pass")
    need(checks["causality"]["passed"] is True, "causality checks did not pass")
    need(checks["separation"]["passed"] is True, "separation checks did not pass")
    need(checks["offline_static"]["passed"] is True, "offline checks did not pass")
    for regime in REGIMES:
        need(int(results["regimes"][regime]["n_streams"]) >= 100,
             f"{regime} reports fewer than 100 streams")
    need(len(results["eprocess_null_calibration"]) ==
         len(prereg["monitors"]["eprocess"]["p1_grid"]) *
         len(prereg["monitors"]["eprocess"]["alpha_grid"]),
         "e-process calibration table is incomplete")

    # ---- report structure --------------------------------------------------
    positions = [report.find(h) for h in SECTION_HEADINGS]
    for h, pos in zip(SECTION_HEADINGS, positions):
        need(pos >= 0, f"report is missing section {h!r}")
    need(all(p >= 0 for p in positions) and positions == sorted(positions),
         "report sections are not in the required order")
    for spec in specs:
        need(spec["label"] in report,
             f"report is missing monitor row {spec['label']!r}")
    for regime in REGIMES:
        need(regime in report, f"report is missing regime {regime!r}")
    low = report.lower()
    need("no production operating point is selected" in low,
         "report does not state the no-production-selection rule")
    need("not a live or unseen-world" in low,
         "report does not state the no-guarantee limitation")
    need("no-alarm baseline" in low, "report does not show the no-alarm baseline")

    # ---- curves.csv row count ---------------------------------------------
    with (outdir / "artifacts" / "curves.csv").open(encoding="utf-8",
                                                    newline="") as fh:
        rows = list(csv.reader(fh))
    need(len(rows) == 1 + len(REGIMES) * len(specs),
         "curves.csv row count does not match regimes x configs")

    verification = {
        "point_estimate_cells_checked": n_cells,
        "regimes": len(REGIMES),
        "configs": len(specs),
        "streams_per_regime": int(prereg["world"]["n_streams_per_regime"]),
        "failures": failures,
        "all_passed": len(failures) == 0,
    }
    path = outdir / "verification.json"
    path.write_text(json.dumps(verification, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")
    if failures:
        print(f"verification FAILED with {len(failures)} problem(s):",
              file=sys.stderr)
        for msg in failures[:40]:
            print(f"  - {msg}", file=sys.stderr)
        return 1
    print(f"verification passed: {n_cells} cells independently recomputed, "
          f"{len(SECTION_HEADINGS)} sections, "
          f"{len(REGIMES)} regimes x {len(specs)} configs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
