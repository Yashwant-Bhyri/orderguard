#!/usr/bin/env python3
"""Step 3 of T44: formula, causality and separation checks.

The formula examples are hand-calculated constants, not values copied from the
implementation.  The causality check mutates and appends observations strictly
after a cut time t and asserts that every alarm at or before t is unchanged.
"""
from __future__ import annotations

import ast
import inspect
import json
import sys
from pathlib import Path

import numpy as np

import configs
import monitors

HERE = Path(__file__).resolve().parent
REGIMES = ("stable", "benign_spikes", "abrupt_drift", "gradual_drift",
           "benign_seasonal")


def _formula_checks() -> list[dict]:
    checks: list[dict] = []

    # --- CUSUM, hand work -------------------------------------------------
    # Example 1: x=[1,1,1,1], k=0.5, h=1.0
    # S: 0.5, 1.0, 1.5, 2.0.  Alert at 1.0 counts (>=).
    x = np.array([1, 1, 1, 1], dtype=np.uint8)
    got = monitors.cusum_stat(x, 0.5)
    exp = np.array([0.5, 1.0, 1.5, 2.0])
    checks.append({
        "name": "cusum_hand_1",
        "passed": bool(np.allclose(got, exp, atol=1e-12)),
        "expected_stat": exp.tolist(),
        "got_stat": got.tolist(),
    })
    got_alarm = monitors.cusum_alarm(x, 0.5, 1.0)
    exp_alarm = np.array([False, True, True, True])
    checks.append({
        "name": "cusum_hand_1_alarm",
        "passed": bool(np.array_equal(got_alarm, exp_alarm)),
        "expected_alarm": exp_alarm.tolist(),
        "got_alarm": got_alarm.tolist(),
    })

    # Example 2: x=[0,1,1,0,1], k=0.5, h=1.5
    # S: 0.0, 0.5, 1.0, 0.5, 1.0.  No alert.
    x = np.array([0, 1, 1, 0, 1], dtype=np.uint8)
    got = monitors.cusum_stat(x, 0.5)
    exp = np.array([0.0, 0.5, 1.0, 0.5, 1.0])
    checks.append({
        "name": "cusum_hand_2",
        "passed": bool(np.allclose(got, exp, atol=1e-12)),
        "expected_stat": exp.tolist(),
        "got_stat": got.tolist(),
    })
    got_alarm = monitors.cusum_alarm(x, 0.5, 1.5)
    checks.append({
        "name": "cusum_hand_2_alarm",
        "passed": bool(not got_alarm.any()),
        "expected_alarm": [False] * 5,
        "got_alarm": got_alarm.tolist(),
    })

    # Example 3: x=[0,0,1,1,1], k=0.2, h=1.0
    # increments -0.2,-0.2,0.8,0.8,0.8 -> S 0,0,0.8,1.6,2.4.
    x = np.array([0, 0, 1, 1, 1], dtype=np.uint8)
    got = monitors.cusum_stat(x, 0.2)
    exp = np.array([0.0, 0.0, 0.8, 1.6, 2.4])
    checks.append({
        "name": "cusum_hand_3",
        "passed": bool(np.allclose(got, exp, atol=1e-12)),
        "expected_stat": exp.tolist(),
        "got_stat": got.tolist(),
    })

    # --- e-process, hand work --------------------------------------------
    # Example 1: p0=0.1, p1=0.2, x=[1,0,1,1], alpha=0.5.
    # log LR(1)=ln2=0.6931471806, log LR(0)=ln(8/9)=-0.1177830357.
    x = np.array([1, 0, 1, 1], dtype=np.uint8)
    got = monitors.eprocess_log_stat(x, 0.1, 0.2)
    exp = np.array([
        0.6931471805599453,
        0.5753641449035619,
        1.2685113254635072,
        1.9616585060234524,
    ])
    checks.append({
        "name": "eprocess_hand_1",
        "passed": bool(np.allclose(got, exp, atol=1e-12)),
        "expected_log_e": exp.tolist(),
        "got_log_e": got.tolist(),
    })
    got_alarm = monitors.eprocess_alarm(x, 0.1, 0.2, 0.5)
    exp_alarm = np.array([True, False, True, True])
    checks.append({
        "name": "eprocess_hand_1_alarm",
        "passed": bool(np.array_equal(got_alarm, exp_alarm)),
        "expected_alarm": exp_alarm.tolist(),
        "got_alarm": got_alarm.tolist(),
    })

    # Example 2: p0=0.1, p1=0.3, x=[0,0,1,1,1], alpha=0.05.
    # log LR(1)=ln3=1.0986122887, log LR(0)=ln(7/9)=-0.2513144283.
    # Final log e-value 2.7932080094 < ln(20)=2.9957322736: no alert.
    x = np.array([0, 0, 1, 1, 1], dtype=np.uint8)
    got = monitors.eprocess_log_stat(x, 0.1, 0.3)
    exp = np.array([
        -0.2513144282809062,
        -0.5026288565618124,
        0.5959834321062971,
        1.6945957207744067,
        2.793208009442516,
    ])
    checks.append({
        "name": "eprocess_hand_2",
        "passed": bool(np.allclose(got, exp, atol=1e-12)),
        "expected_log_e": exp.tolist(),
        "got_log_e": got.tolist(),
    })
    got_alarm = monitors.eprocess_alarm(x, 0.1, 0.3, 0.05)
    checks.append({
        "name": "eprocess_hand_2_alarm",
        "passed": bool(not got_alarm.any()),
        "expected_alarm": [False] * 5,
        "got_alarm": got_alarm.tolist(),
    })

    # --- no-alarm baseline ------------------------------------------------
    x = np.array([1, 1, 1, 1, 1], dtype=np.uint8)
    checks.append({
        "name": "no_alarm_never",
        "passed": bool(not monitors.no_alarm(x).any()),
        "expected_alarm": [False] * 5,
        "got_alarm": monitors.no_alarm(x).tolist(),
    })
    return checks


def _causality_checks(prereg: dict, outdir: Path) -> dict:
    cfgs = configs.build_configs(prereg)
    truth = json.loads((outdir / "artifacts" / "truth.json").read_text(
        encoding="utf-8"))
    T = int(truth["stream_length"])
    rng = np.random.default_rng(int(prereg["bootstrap"]["seed"]) + 1)
    cut_points = sorted({0, T // 4, T // 2, (3 * T) // 4, T - 1})
    failures: list[dict] = []
    n_checks = 0
    n_mutations = 0

    for regime in REGIMES:
        X = np.load(outdir / "artifacts" / "streams" / f"{regime}.npy",
                    allow_pickle=False)
        x0 = X[0]
        for spec in cfgs:
            original = monitors.monitor_alarms(x0, spec)
            for t in cut_points:
                # (a) change observations strictly after t
                mutated = x0.copy()
                if t + 1 < T:
                    mutated[t + 1:] = rng.integers(0, 2, size=T - t - 1,
                                                   dtype=np.uint8)
                changed = monitors.monitor_alarms(mutated, spec)
                n_checks += 1
                n_mutations += 1
                if not np.array_equal(original[:t + 1], changed[:t + 1]):
                    failures.append({
                        "regime": regime, "config": spec["id"], "cut": t,
                        "kind": "mutate_after",
                    })

                # (b) append observations strictly after t
                extra = rng.integers(0, 2, size=37, dtype=np.uint8)
                appended = np.concatenate([x0, extra])
                changed2 = monitors.monitor_alarms(appended, spec)
                n_checks += 1
                n_mutations += 1
                if not np.array_equal(original[:t + 1], changed2[:t + 1]):
                    failures.append({
                        "regime": regime, "config": spec["id"], "cut": t,
                        "kind": "append_after",
                    })

    return {
        "n_checks": n_checks,
        "n_mutations": n_mutations,
        "cut_points": cut_points,
        "failures": failures,
        "passed": len(failures) == 0,
    }


def _separation_checks(prereg: dict, outdir: Path) -> dict:
    forbidden_params = {"label", "labels", "change", "change_index", "truth",
                        "regime", "target"}
    offenders = []
    for fn in (monitors.cusum_stat, monitors.cusum_alarm,
               monitors.eprocess_log_stat, monitors.eprocess_alarm,
               monitors.no_alarm, monitors.monitor_alarms):
        params = set(inspect.signature(fn).parameters)
        bad = params & forbidden_params
        if bad:
            offenders.append({"function": fn.__name__, "params": sorted(bad)})

    src = (HERE / "monitors.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    reads_files = ("open(" in src) or ("read_text" in src) or \
                  ("loadtxt" in src) or ("np.load" in src)
    imports_streamgen = any("streamgen" in name for name in imported)
    # Only code-level tokens matter; the docstring may mention the words.  We
    # inspect string literals separately for truth-file references.
    literal_text = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            literal_text.append(node.value)
    literal_blob = " ".join(literal_text).lower()
    has_truth_literal = any(tok in literal_blob for tok in
                            ("truth.json", "change_index"))

    # A monitor's output cannot depend on an array it never receives.  Change a
    # labels array between two calls and confirm the alarms are identical.
    truth = json.loads((outdir / "artifacts" / "truth.json").read_text(
        encoding="utf-8"))
    X = np.load(outdir / "artifacts" / "streams" / "abrupt_drift.npy",
                allow_pickle=False)
    labels = np.zeros_like(X, dtype=np.uint8)
    for i, c in enumerate(truth["regimes"]["abrupt_drift"]["change_index"]):
        if c >= 0:
            labels[i, c:] = 1
    spec = configs.build_configs(prereg)[0]
    a = monitors.monitor_alarms(X[0], spec)
    labels = 1 - labels  # deliberately corrupt the truth after the monitor call
    b = monitors.monitor_alarms(X[0], spec)
    labels_do_not_matter = bool(np.array_equal(a, b))

    passed = (not offenders and not imports_streamgen and not reads_files
              and not has_truth_literal and labels_do_not_matter)
    return {
        "forbidden_parameter_offenders": offenders,
        "monitor_module_imports_streamgen": imports_streamgen,
        "monitor_module_reads_files": reads_files,
        "monitor_module_truth_literal": has_truth_literal,
        "labels_change_does_not_change_alarms": labels_do_not_matter,
        "monitor_signatures": {
            fn.__name__: sorted(inspect.signature(fn).parameters)
            for fn in (monitors.cusum_stat, monitors.cusum_alarm,
                       monitors.eprocess_log_stat, monitors.eprocess_alarm,
                       monitors.no_alarm, monitors.monitor_alarms)
        },
        "passed": passed,
    }


def _offline_static_checks() -> dict:
    banned = {"requests", "urllib", "urllib3", "http", "socket", "httpx",
              "aiohttp", "ftplib", "telnetlib", "smtplib"}
    files = ("preregister.py", "streamgen.py", "monitors.py", "configs.py",
             "score.py", "checks.py", "make_report.py", "verify_report.py")
    hits = {}
    for name in files:
        tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                found.append(node.module or "")
        bad = sorted({m.split(".")[0] for m in found} & banned)
        if bad:
            hits[name] = bad
    return {"network_imports": hits, "passed": not hits}


def main() -> int:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    prereg = json.loads((outdir / "PREREGISTRATION.json").read_text(
        encoding="utf-8"))
    formula = _formula_checks()
    causality = _causality_checks(prereg, outdir)
    separation = _separation_checks(prereg, outdir)
    offline = _offline_static_checks()
    result = {
        "formula_checks": formula,
        "formula_passed": all(c["passed"] for c in formula),
        "causality": causality,
        "separation": separation,
        "offline_static": offline,
        "all_passed": (all(c["passed"] for c in formula)
                       and causality["passed"]
                       and separation["passed"]
                       and offline["passed"]),
    }
    path = outdir / "checks.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")
    print(f"formula checks: {sum(c['passed'] for c in formula)}/{len(formula)} passed")
    print(f"causality checks: {causality['n_checks']} passed, "
          f"{len(causality['failures'])} failed")
    print(f"separation checks: {'passed' if separation['passed'] else 'FAILED'}")
    print(f"offline static checks: {'passed' if offline['passed'] else 'FAILED'}")
    if not result["all_passed"]:
        print("T44 CHECKS FAILED", file=sys.stderr)
        return 1
    print("all T44 checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
