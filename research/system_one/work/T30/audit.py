"""T30 audit harness: independent oracle versus the frozen S0 selector.

Deterministic, CPU-only, no network.  Reads only read-only evaluator code and
writes results.json inside this task folder.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats
from scipy.optimize import brentq

import oracle

from og_s1.eval.metrics import coverage_at_false_allow, select_conformal_threshold

TASK_DIR = Path(__file__).resolve().parent
REPO_ROOT = TASK_DIR.parent.parent
GRID = tuple(i / 100.0 for i in range(101))
SETTINGS = (
    {"alpha": 0.05, "delta": 0.05},
    {"alpha": 0.10, "delta": 0.10},
    {"alpha": 0.01, "delta": 0.02},
    {"alpha": 0.20, "delta": 0.01},
    {"alpha": 0.20, "delta": 0.20},
)
CUSTOM_GRIDS = {
    "default_101": GRID,
    "unsorted_5": (0.5, 0.0, 0.25, 0.75, 1.0),
    "duplicates_5": (0.0, 0.0, 0.5, 0.5, 1.0),
    "empty": (),
}
COMPARED_SCALARS = ("allowed", "bad", "hold_all", "n", "candidates")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def same_float(a: Any, b: Any, tol: float = 0.0) -> bool:
    fa = float(a)
    fb = float(b)
    if math.isnan(fa) or math.isnan(fb):
        return math.isnan(fa) and math.isnan(fb)
    if math.isinf(fa) or math.isinf(fb):
        return fa == fb
    return abs(fa - fb) <= tol


def float_error(a: Any, b: Any) -> float:
    fa = float(a)
    fb = float(b)
    if math.isnan(fa) or math.isnan(fb):
        return 0.0 if (math.isnan(fa) and math.isnan(fb)) else math.inf
    if math.isinf(fa) or math.isinf(fb):
        return 0.0 if fa == fb else math.inf
    return abs(fa - fb)


def fixtures() -> list[dict[str, Any]]:
    out = []
    out.append({"name": "empty", "y": [], "s": []})
    out.append({"name": "single_clean", "y": [0], "s": [0.5]})
    out.append({"name": "single_bad", "y": [1], "s": [0.5]})
    out.append({"name": "all_clean_50", "y": [0] * 50, "s": [i / 49.0 for i in range(50)]})
    out.append({"name": "all_bad_50", "y": [1] * 50, "s": [i / 49.0 for i in range(50)]})
    out.append(
        {
            "name": "ties_on_grid",
            "y": [0, 1, 0, 0, 1, 0, 1, 0, 0, 1],
            "s": [0.0, 0.01, 0.25, 0.25, 0.25, 0.5, 0.5, 0.75, 1.0, 1.0],
        }
    )
    out.append(
        {
            "name": "ties_between_grid",
            "y": [0, 0, 1, 0, 1, 0, 0, 1],
            "s": [0.005, 0.005, 0.014999, 0.015001, 0.505, 0.505, 0.994999, 0.995001],
        }
    )
    out.append(
        {
            "name": "nonfinite_mixed",
            "y": [0, 1, 0, 1, 0, 1, 0],
            "s": [float("nan"), float("inf"), float("-inf"), 0.2, 0.4, 0.8, 0.95],
        }
    )
    out.append(
        {
            "name": "none_scores",
            "y": [0, 1, 0, 0, 1],
            "s": [None, 0.1, None, 0.5, 0.9],
        }
    )
    out.append(
        {
            "name": "outside_unit_range",
            "y": [0, 1, 0, 1, 0, 0],
            "s": [-2.0, -0.1, 0.5, 1.1, 2.0, 0.0],
        }
    )
    out.append(
        {
            "name": "hold_all_all_bad",
            "y": [1] * 12,
            "s": [0.01 * i for i in range(12)],
        }
    )
    out.append(
        {
            "name": "boundary_many_clean",
            "y": [0] * 300 + [1, 1],
            "s": [i / 299.0 for i in range(300)] + [0.5, 0.51],
        }
    )
    out.append(
        {
            "name": "duplicate_scores_mixed",
            "y": [0, 0, 1, 0, 1, 0, 0, 0, 1, 0],
            "s": [0.05] * 10,
        }
    )
    out.append(
        {
            "name": "large_clean_with_ties",
            "y": [0] * 1000,
            "s": [float((i * 37) % 101) / 100.0 for i in range(1000)],
        }
    )
    out.append(
        {
            "name": "invalid_labels_robustness",
            "y": [0, 1, 2, -1, 0.5, 0, 1],
            "s": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
        }
    )
    out.append(
        {
            "name": "exact_grid_scores",
            "y": [0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1],
            "s": [0.0, 0.01, 0.02, 0.49, 0.5, 0.5, 0.51, 0.75, 0.99, 0.99, 1.0],
        }
    )
    return out


def generated_arrays(n_arrays: int = 750, master_seed: int = 20261130) -> list[dict[str, Any]]:
    out = []
    levels = np.array([0.0, 0.01, 0.05, 0.1, 0.2, 0.25, 0.5, 0.75, 0.9, 0.99, 1.0])
    for i in range(n_arrays):
        rng = np.random.default_rng(master_seed + i)
        mode = i % 7
        n = int(rng.integers(0, 161))
        if mode == 0:
            s = rng.random(n)
            p = float(rng.uniform(0.0, 0.4))
            y = (rng.random(n) < p).astype(int)
        elif mode == 1:
            s = rng.choice(levels, size=n)
            p = float(rng.uniform(0.0, 0.5))
            y = (rng.random(n) < p).astype(int)
        elif mode == 2:
            s = np.round(rng.random(n), 2)
            p = float(rng.uniform(0.05, 0.3))
            y = (rng.random(n) < p).astype(int)
        elif mode == 3:
            s = rng.random(n)
            y = np.zeros(n, dtype=int)
        elif mode == 4:
            s = rng.random(n)
            y = np.ones(n, dtype=int)
        elif mode == 5:
            s = rng.random(n)
            p = float(rng.uniform(0.0, 0.4))
            y = (rng.random(n) < p).astype(int)
            if n:
                k = max(1, n // 10)
                idx = rng.choice(n, size=k, replace=False)
                s = s.astype(float)
                s[idx] = rng.choice(np.array([np.nan, np.inf, -np.inf]), size=k)
        else:
            y = (rng.random(n) < 0.2).astype(int)
            s = np.where(y == 1, rng.uniform(0.3, 1.0, n), rng.uniform(0.0, 0.7, n))
            if n:
                k = max(1, n // 8)
                idx = rng.choice(n, size=k, replace=False)
                s[idx] = 0.25 + 0.5 * np.round((s[idx] - 0.25) / 0.5, 0)
        out.append({"name": f"generated_{i:03d}_mode_{mode}", "y": y.tolist(), "s": s.tolist()})
    return out


def compare_case(case: dict[str, Any], alpha: float, delta: float, grid: tuple[float, ...]) -> dict[str, Any]:
    prod = select_conformal_threshold(case["y"], case["s"], alpha=alpha, delta=delta, grid=grid)
    orc = oracle.select(case["y"], case["s"], alpha=alpha, delta=delta, grid=grid)
    mismatch = {}
    for key in COMPARED_SCALARS:
        if prod.get(key) != orc.get(key):
            mismatch[key] = {"production": prod.get(key), "oracle": orc.get(key)}
    if not same_float(prod["tau"], orc["tau"], tol=1e-15):
        mismatch["tau"] = {"production": prod["tau"], "oracle": orc["tau"]}
    upper_error = float_error(prod["upper"], orc["upper"])
    if upper_error > 1e-10:
        mismatch["upper"] = {"production": prod["upper"], "oracle": orc["upper"], "abs_error": upper_error}
    return {
        "name": case["name"],
        "alpha": alpha,
        "delta": delta,
        "grid_size": len(grid),
        "mismatch": mismatch,
        "upper_abs_error": upper_error,
        "tau_abs_error": float_error(prod["tau"], orc["tau"]),
        "hold_all": bool(prod.get("hold_all")),
        "tau": None if math.isinf(float(prod["tau"])) else float(prod["tau"]),
        "n": int(prod.get("n", 0)),
    }


def cp_from_binomial(bad: int, allowed: int, delta: float) -> float:
    if allowed <= 0 or bad >= allowed:
        return 1.0
    f = lambda p: stats.binom.cdf(bad, allowed, p) - delta
    return float(brentq(f, 0.0, 1.0, xtol=1e-14, rtol=1e-14, maxiter=300))


def cp_cross_check() -> dict[str, Any]:
    rng = np.random.default_rng(303030)
    pairs = []
    for j in range(320):
        allowed = int(rng.integers(1, 201))
        bad = int(rng.integers(0, allowed))
        delta = SETTINGS[j % len(SETTINGS)]["delta"]
        pairs.append((bad, allowed, delta))
    pairs.extend([(0, 1, 0.05), (0, 150, 0.05), (1, 2, 0.05), (149, 150, 0.05), (0, 1000, 0.01)])
    errors = []
    rows = []
    for bad, allowed, delta in pairs:
        o = oracle.cp_upper(bad, allowed, delta)
        b = cp_from_binomial(bad, allowed, delta)
        errors.append(abs(o - b))
        if abs(o - b) > 1e-9:
            rows.append({"bad": bad, "allowed": allowed, "delta": delta, "oracle": o, "binomial": b})
    return {
        "pairs": len(pairs),
        "max_abs_error": max(errors) if errors else 0.0,
        "tolerance": 1e-9,
        "max_error_gt_1e_9": len(rows),
        "examples": rows[:5],
    }


def coverage_mutations() -> dict[str, Any]:
    rng = np.random.default_rng(424242)
    n_clean, n_bad = 1000, 100
    y_cal = [0] * n_clean + [1] * n_bad
    s_cal = np.concatenate([rng.random(n_clean), rng.uniform(0.8, 1.0, n_bad)])
    perm = rng.permutation(y_cal.__len__())
    y_cal = np.asarray(y_cal, dtype=float)[perm].tolist()
    s_cal = np.asarray(s_cal, dtype=float)[perm].tolist()
    y0 = (rng.random(400) < 0.4).astype(int).tolist()
    s0 = np.clip(0.85 * rng.random(400) + 0.3 * np.asarray(y0, dtype=float), 0.0, 1.0).tolist()
    alpha, delta = 0.05, 0.05
    snapshot_keys = ("tau", "hold_all", "cal_upper", "cal_allowed", "cal_bad", "cal_n", "cal_candidates", "rule")

    def run(yt: Any, st: Any, n_boot: int = 0) -> dict[str, Any]:
        m = coverage_at_false_allow(
            y_cal, s_cal, yt, st, alpha=alpha, delta=delta, rule="conformal", n_boot=n_boot
        )
        out = {"value": m.value, "n": m.n}
        out.update(m.extra)
        return out

    base = run(y0, s0)
    tau_base = float(base["tau"])
    alt = run(y0, s0, n_boot=25)

    mutations = []
    mutations.append(("identity", y0, s0))
    mutations.append(("flip_all_test_labels", [1 - v for v in y0], s0))
    rng_perm = np.random.default_rng(515151)
    mutations.append(("permute_test_labels", np.asarray(y0)[rng_perm.permutation(len(y0))].tolist(), s0))
    mutations.append(
        (
            "replace_test_scores_with_one_minus",
            y0,
            [float("nan") if not math.isfinite(v) else 1.0 - v for v in s0],
        )
    )
    mutations.append(("all_test_scores_nan", y0, [float("nan")] * len(s0)))
    mutations.append(("none_test_scores", y0, [None if i % 9 == 0 else v for i, v in enumerate(s0)]))
    mutations.append(("all_test_scores_zero", y0, [0.0] * len(s0)))
    mutations.append(("all_test_scores_one", y0, [1.0] * len(s0)))
    near_tau = tau_base if math.isfinite(tau_base) else 0.5
    mutations.append(("test_scores_near_selected_tau", y0, [near_tau + 1e-9] * len(s0)))
    mutations.append(
        (
            "new_deterministic_test_set",
            (rng.random(250) < 0.5).astype(int).tolist(),
            rng.random(250).tolist(),
        )
    )
    mutations.append(("extend_test_set", y0 + [0, 1, 0, 1], s0 + [0.01, 0.99, float("nan"), 0.5]))
    mutations.append(("drop_first_half_test_set", y0[:200], s0[:200]))
    mutations.append(
        (
            "mixed_nonfinite_test_scores",
            y0,
            [float("nan") if i % 5 == 0 else (float("inf") if i % 7 == 0 else v) for i, v in enumerate(s0)],
        )
    )

    rows = []
    unchanged = 0
    coverage_changed = 0
    max_cal_delta = 0.0
    max_point_error = 0.0
    for name, yt, st in mutations:
        got = run(yt, st)
        changed = {k: (got.get(k), base.get(k)) for k in snapshot_keys if not same_value(got.get(k), base.get(k))}
        ok = not changed
        unchanged += int(ok)
        max_cal_delta = max(max_cal_delta, 0.0 if ok else 1.0)
        coverage_changed += int(not same_float(got["value"], base["value"]))
        expected = oracle.coverage_point(yt, st, tau_base)
        for key in ("value", "n_good_test", "good_allowed_test", "bad_allowed_test", "n_abstained_clean_test"):
            max_point_error = max(max_point_error, float_error(got[key], expected[key]))
        rows.append(
            {
                "name": name,
                "calibration_snapshot_unchanged": ok,
                "changed_calibration_fields": changed,
                "tau": None if math.isinf(float(got["tau"])) else float(got["tau"]),
                "hold_all": bool(got["hold_all"]),
                "cal_allowed": int(got["cal_allowed"]),
                "cal_bad": int(got["cal_bad"]),
                "cal_upper": float(got["cal_upper"]),
                "coverage": None if not math.isfinite(float(got["value"])) else float(got["value"]),
                "n_good_test": int(got["n_good_test"]),
                "good_allowed_test": int(got["good_allowed_test"]),
                "bad_allowed_test": int(got["bad_allowed_test"]),
                "n_abstained_clean_test": int(got["n_abstained_clean_test"]),
                "coverage_matches_independent_point": all(
                    same_float(got[key], expected[key], tol=1e-12)
                    for key in ("value", "n_good_test", "good_allowed_test", "bad_allowed_test", "n_abstained_clean_test")
                ),
            }
        )

    oracle_cal = oracle.select(y_cal, s_cal, alpha=alpha, delta=delta)
    cal_against_oracle = {
        "tau": same_float(oracle_cal["tau"], base["tau"], tol=1e-15),
        "hold_all": oracle_cal["hold_all"] == base["hold_all"],
        "upper": same_float(oracle_cal["upper"], base["cal_upper"], tol=1e-10),
        "allowed": oracle_cal["allowed"] == base["cal_allowed"],
        "bad": oracle_cal["bad"] == base["cal_bad"],
        "n": oracle_cal["n"] == base["cal_n"],
    }
    alt_y = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    alt_s = [i / 10.0 for i in range(10)]
    alt_cal = oracle.select(alt_y, alt_s, alpha=alpha, delta=delta)
    calibration_change_moves_tau = not same_float(alt_cal["tau"], oracle_cal["tau"], tol=0.0)
    bootstrap_cal_unchanged = all(
        same_value(alt.get(k), base.get(k)) for k in snapshot_keys
    )
    return {
        "calibration_n": len(y_cal),
        "calibration_bad": int(np.sum(np.asarray(y_cal) == 1.0)),
        "test_n": len(y0),
        "baseline": {
            "tau": None if math.isinf(tau_base) else tau_base,
            "hold_all": bool(base["hold_all"]),
            "cal_allowed": int(base["cal_allowed"]),
            "cal_bad": int(base["cal_bad"]),
            "cal_upper": float(base["cal_upper"]),
            "coverage": None if not math.isfinite(float(base["value"])) else float(base["value"]),
        },
        "mutations": len(mutations),
        "calibration_snapshot_invariant": unchanged,
        "coverage_changed_cases": coverage_changed,
        "max_calibration_field_delta": max_cal_delta,
        "max_coverage_point_abs_error": max_point_error,
        "point_tolerance": 1e-12,
        "bootstrap_n_boot": 25,
        "calibration_fields_match_oracle": cal_against_oracle,
        "bootstrap_calibration_fields_unchanged": bootstrap_cal_unchanged,
        "calibration_change_moves_tau": calibration_change_moves_tau,
        "rows": rows,
    }


def same_value(a: Any, b: Any) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return same_float(a, b, tol=0.0)
    return a == b


def scan_sources() -> dict[str, Any]:
    names = ["oracle.py", "audit.py", "report.py", "run.sh"]
    texts = {name: (TASK_DIR / name).read_text(encoding="utf-8") for name in names if (TASK_DIR / name).exists()}
    oracle_text = texts.get("oracle.py", "")
    prod_import = bool(re.search(r"(?m)^\s*(from|import)\s+og_s1", oracle_text))
    forbidden = ["work/T" + "02", "work/T" + "06", "work/T" + "16", "data/" + "heldout"]
    forbidden_hits = sum(text.count(token) for text in texts.values() for token in forbidden)
    network_tokens = ["sock" + "et", "requ" + "ests", "url" + "lib", "http" + "://", "https" + "://"]
    network_hits = sum(text.count(token) for text in texts.values() for token in network_tokens)
    home_marker = "/" + "Users" + "/"
    home_hits = sum(text.count(home_marker) for text in texts.values())
    home_hits += sum(text.count("/" + "home" + "/") for text in texts.values())
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    email_hits = sum(len(email_re.findall(text)) for text in texts.values())
    secret_tokens = ["AK" + "IA", "BEGIN " + "PRIVATE KEY", "sk-" + "live", "pass" + "word="]
    secret_hits = sum(text.count(token) for text in texts.values() for token in secret_tokens)
    git_hits = sum(text.count("git ") + text.count("git\n") for name, text in texts.items() if name == "run.sh")
    return {
        "files_scanned": sorted(texts),
        "oracle_imports_production": prod_import,
        "forbidden_input_tokens": forbidden_hits,
        "network_tokens": network_hits,
        "home_path_tokens": home_hits,
        "email_tokens": email_hits,
        "secret_tokens": secret_hits,
        "git_invocations_in_run_sh": git_hits,
    }


def main() -> None:
    fixture_cases = fixtures()
    generated_cases = generated_arrays()
    comparisons = []

    for case in fixture_cases:
        for setting in SETTINGS:
            for grid_name, grid in CUSTOM_GRIDS.items():
                row = compare_case(case, setting["alpha"], setting["delta"], grid)
                row["kind"] = "fixture"
                row["grid"] = grid_name
                comparisons.append(row)

    for case in generated_cases:
        for setting in SETTINGS:
            row = compare_case(case, setting["alpha"], setting["delta"], GRID)
            row["kind"] = "generated"
            row["grid"] = "default_101"
            comparisons.append(row)

    field_mismatches = Counter()
    for row in comparisons:
        for key in row["mismatch"]:
            field_mismatches[key] += 1
    discrepancies = [
        {
            "name": row["name"],
            "kind": row["kind"],
            "grid": row["grid"],
            "alpha": row["alpha"],
            "delta": row["delta"],
            "mismatch": row["mismatch"],
        }
        for row in comparisons
        if row["mismatch"]
    ]
    max_upper = max(row["upper_abs_error"] for row in comparisons)
    max_tau = max(row["tau_abs_error"] for row in comparisons)
    hold_all = sum(1 for row in comparisons if row["hold_all"])
    feasible = len(comparisons) - hold_all
    finite_taus = [row["tau"] for row in comparisons if row["tau"] is not None]
    outcome_mix = {
        "comparisons": len(comparisons),
        "hold_all": hold_all,
        "feasible": feasible,
        "distinct_selected_tau": len(set(finite_taus)),
        "tau_0": sum(1 for t in finite_taus if t == 0.0),
        "tau_1": sum(1 for t in finite_taus if t == 1.0),
        "max_selected_tau_lt_1": max((t for t in finite_taus if t < 1.0), default=None),
        "min_selected_tau_gt_0": min((t for t in finite_taus if t > 0.0), default=None),
    }
    outcome_by_setting = []
    for setting in SETTINGS:
        subset = [
            row
            for row in comparisons
            if row["alpha"] == setting["alpha"] and row["delta"] == setting["delta"]
        ]
        taus = [row["tau"] for row in subset if row["tau"] is not None]
        outcome_by_setting.append(
            {
                "alpha": setting["alpha"],
                "delta": setting["delta"],
                "comparisons": len(subset),
                "hold_all": sum(1 for row in subset if row["hold_all"]),
                "feasible": sum(1 for row in subset if not row["hold_all"]),
                "distinct_tau": len(set(taus)),
            }
        )
    outcome_by_kind = []
    for kind in ("fixture", "generated"):
        subset = [row for row in comparisons if row["kind"] == kind]
        taus = [row["tau"] for row in subset if row["tau"] is not None]
        outcome_by_kind.append(
            {
                "kind": kind,
                "comparisons": len(subset),
                "hold_all": sum(1 for row in subset if row["hold_all"]),
                "feasible": sum(1 for row in subset if not row["hold_all"]),
                "distinct_tau": len(set(taus)),
            }
        )

    cp_check = cp_cross_check()
    coverage = coverage_mutations()
    sources = scan_sources()

    source_names = ["oracle.py", "audit.py", "report.py", "run.sh"]
    task_files = [TASK_DIR / name for name in source_names if (TASK_DIR / name).is_file()]
    sizes = {p.name: p.stat().st_size for p in task_files}
    max_size = max(sizes.values()) if sizes else 0
    files_over = sorted(name for name, size in sizes.items() if size > 5 * 1024 * 1024)

    results = {
        "spec": {
            "spec_sha256": sha256(REPO_ROOT / "og_s1" / "eval" / "SPEC.md"),
            "recorded_spec_sha256": (REPO_ROOT / "og_s1" / "eval" / "SPEC.sha256").read_text(encoding="utf-8").split()[0],
            "spec_sha256_matches_record": sha256(REPO_ROOT / "og_s1" / "eval" / "SPEC.md")
            == (REPO_ROOT / "og_s1" / "eval" / "SPEC.sha256").read_text(encoding="utf-8").split()[0],
            "metrics_sha256": sha256(REPO_ROOT / "og_s1" / "eval" / "metrics.py"),
            "grid_size": len(GRID),
            "grid_start": GRID[0],
            "grid_end": GRID[-1],
            "grid_step": GRID[1] - GRID[0],
        },
        "settings": list(SETTINGS),
        "fixtures": {
            "count": len(fixture_cases),
            "names": [case["name"] for case in fixture_cases],
            "grids": list(CUSTOM_GRIDS),
            "comparisons": len(fixture_cases) * len(SETTINGS) * len(CUSTOM_GRIDS),
        },
        "generated": {
            "arrays": len(generated_cases),
            "comparisons": len(generated_cases) * len(SETTINGS),
            "master_seed": 20261130,
            "mode_cycle": 7,
        },
        "oracle_comparison": {
            "total_comparisons": len(comparisons),
            "field_mismatches": {key: int(field_mismatches.get(key, 0)) for key in COMPARED_SCALARS + ("tau", "upper")},
            "discrepancy_count": len(discrepancies),
            "discrepancy_examples": discrepancies[:10],
            "max_upper_abs_error": max_upper,
            "max_tau_abs_error": max_tau,
            "upper_tolerance": 1e-10,
            "tau_tolerance": 1e-15,
        },
        "outcome_mix": outcome_mix,
        "outcome_by_setting": outcome_by_setting,
        "outcome_by_kind": outcome_by_kind,
        "cp_cross_check": cp_check,
        "coverage_mutation": coverage,
        "source_scan": sources,
        "files": {
            "count": len(task_files),
            "names": source_names,
            "max_size_bytes_before_report": max_size,
            "files_over_5mb_before_report": files_over,
            "limit_bytes": 5 * 1024 * 1024,
            "limit_mb": 5,
        },
    }

    out_path = TASK_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    mism = results["oracle_comparison"]
    print(f"T30 fixtures={results['fixtures']['count']} generated_arrays={results['generated']['arrays']} comparisons={mism['total_comparisons']}")
    print(
        "oracle field mismatches: "
        + " ".join(f"{key}={mism['field_mismatches'][key]}" for key in COMPARED_SCALARS + ("tau", "upper"))
    )
    print(f"max upper abs error={mism['max_upper_abs_error']:.3e} max tau abs error={mism['max_tau_abs_error']:.3e}")
    print(f"outcome mix: hold_all={outcome_mix['hold_all']} feasible={outcome_mix['feasible']} distinct_tau={outcome_mix['distinct_selected_tau']}")
    print(
        f"CP cross-check: pairs={cp_check['pairs']} max abs error={cp_check['max_abs_error']:.3e} "
        f"over_1e-9={cp_check['max_error_gt_1e_9']}"
    )
    print(
        f"coverage mutation: cases={coverage['mutations']} calibration invariant="
        f"{coverage['calibration_snapshot_invariant']}/{coverage['mutations']} coverage_changed={coverage['coverage_changed_cases']}"
    )
    print(f"coverage independent point max abs error={coverage['max_coverage_point_abs_error']:.3e}")
    print(
        "source scan: "
        f"oracle_imports_production={int(sources['oracle_imports_production'])} "
        f"forbidden_inputs={sources['forbidden_input_tokens']} network={sources['network_tokens']} "
        f"home_paths={sources['home_path_tokens']} emails={sources['email_tokens']} "
        f"secrets={sources['secret_tokens']} git={sources['git_invocations_in_run_sh']}"
    )
    print(f"files: count={len(task_files)} max_bytes_before_report={max_size} over_5mb={len(files_over)}")
    print("wrote work/T30/results.json")


if __name__ == "__main__":
    main()
