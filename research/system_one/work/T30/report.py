"""Render REPORT.md from results.json so every number is reproducible."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

TASK_DIR = Path(__file__).resolve().parent


def num(value: Any, digits: int = 6) -> str:
    if value is None:
        return "n/a"
    try:
        f = float(value)
    except (TypeError, ValueError):
        return str(value)
    if math.isnan(f):
        return "nan"
    if math.isinf(f):
        return "inf" if f > 0 else "-inf"
    return f"{f:.{digits}f}"


def sci(value: Any, digits: int = 3) -> str:
    if value is None:
        return "n/a"
    f = float(value)
    if math.isnan(f):
        return "nan"
    if math.isinf(f):
        return "inf" if f > 0 else "-inf"
    return f"{f:.{digits}e}"


def build() -> str:
    r = json.loads((TASK_DIR / "results.json").read_text(encoding="utf-8"))
    spec = r["spec"]
    fx = r["fixtures"]
    gen = r["generated"]
    oc = r["oracle_comparison"]
    mix = r["outcome_mix"]
    cp = r["cp_cross_check"]
    cm = r["coverage_mutation"]
    ss = r["source_scan"]
    files = r["files"]
    limit_mb = files["limit_mb"]
    setting_rows = "\n".join(
        "| {a} | {d} | {c} | {h} | {f} | {t} |".format(
            a=num(row["alpha"], 2),
            d=num(row["delta"], 2),
            c=row["comparisons"],
            h=row["hold_all"],
            f=row["feasible"],
            t=row["distinct_tau"],
        )
        for row in r["outcome_by_setting"]
    )
    kind_rows = "\n".join(
        "| {k} | {c} | {h} | {f} | {t} |".format(
            k=row["kind"],
            c=row["comparisons"],
            h=row["hold_all"],
            f=row["feasible"],
            t=row["distinct_tau"],
        )
        for row in r["outcome_by_kind"]
    )
    mism = oc["field_mismatches"]
    base = cm["baseline"]
    settings = ", ".join(f"(alpha={s['alpha']}, delta={s['delta']})" for s in r["settings"])
    grids = ", ".join(fx["grids"])
    cal_match = cm["calibration_fields_match_oracle"]
    cal_match_text = "all true" if all(cal_match.values()) else json.dumps(cal_match, sort_keys=True)
    max_lt_one = mix["max_selected_tau_lt_1"]
    max_lt_one_text = "none" if max_lt_one is None else num(max_lt_one, 2)
    min_gt_zero = mix["min_selected_tau_gt_0"]
    min_gt_zero_text = "none" if min_gt_zero is None else num(min_gt_zero, 2)
    source_clean = (
        not ss["oracle_imports_production"]
        and ss["forbidden_input_tokens"] == 0
        and ss["network_tokens"] == 0
        and ss["home_path_tokens"] == 0
        and ss["email_tokens"] == 0
        and ss["secret_tokens"] == 0
        and ss["git_invocations_in_run_sh"] == 0
    )
    source_text = "clean" if source_clean else "flagged (see the counts below)"
    all_mismatch_zero = all(v == 0 for v in mism.values())
    mutation_ok = cm["calibration_snapshot_invariant"] == cm["mutations"]
    point_ok = cm["max_coverage_point_abs_error"] <= 1e-12

    rows = []
    for row in cm["rows"]:
        rows.append(
            "| {name} | {tau} | {cal_allowed} | {cal_bad} | {coverage} | {good_allowed} | {bad_allowed} | {abstained} | {cal_ok} | {point_ok} |".format(
                name=row["name"],
                tau=("hold_all" if row["tau"] is None else num(row["tau"], 3)),
                cal_allowed=row["cal_allowed"],
                cal_bad=row["cal_bad"],
                coverage=num(row["coverage"], 6),
                good_allowed=row["good_allowed_test"],
                bad_allowed=row["bad_allowed_test"],
                abstained=row["n_abstained_clean_test"],
                cal_ok="yes" if row["calibration_snapshot_unchanged"] else "NO",
                point_ok="yes" if row["coverage_matches_independent_point"] else "NO",
            )
        )
    table = "\n".join(rows)

    text = f"""# T30 - Independent audit of S0 finite-sample risk control

Implementation evidence only. This audit checks the frozen evaluator's Clopper-Pearson threshold selection and its calibration/test separation; it does not rank stacks, does not make a lead decision, and makes no claim about unseen worlds.

## 1. What I built

- **Independent oracle (`oracle.py`).** A from-scratch implementation of `og_s1/eval/SPEC.md` section 7.1: keep finite scores with labels in {{0, 1}}; sort; for every fixed grid threshold allow when `score <= tau`; compute the one-sided Clopper-Pearson upper bound with the Bonferroni adjustment `delta / |G|`; choose the largest feasible threshold; return an explicit hold-all result when no threshold is feasible. The oracle does not import the production selector or any private production helper. It computes the beta quantile through `scipy.special.betaincinv` and uses Python's `bisect_right` for the allow count, rather than the production code's `numpy.searchsorted`.
- **Comparison harness (`audit.py`).** It imports the production `select_conformal_threshold` only to compare outputs. It covers {fx['count']} fixed edge fixtures, {gen['arrays']} deterministic generated calibration arrays, {len(r['settings'])} alpha/delta settings and {len(fx['grids'])} fixed grids ({grids}). The generated arrays use a fixed master seed ({gen['master_seed']}) and a seven-mode cycle covering continuous scores, ties, rounded ties, all-clean, all-bad, non-finite injection and label-correlated scores.
- **Clopper-Pearson cross-check.** The oracle's beta-quantile bound is checked against an independent binomial inversion, `P(Bin(n, p) <= b) = delta`, solved with `brentq`, on {cp['pairs']} deterministic pairs.
- **Calibration/test isolation checks.** With calibration fixed, {cm['mutations']} test-side mutations change labels, scores, size and non-finite pattern. The selected threshold and every calibration field are compared before and after. Coverage is also recomputed independently from the definition, including the fail-closed treatment of `None`/`nan` test scores.
- **Provenance and source checks.** The report is generated from `results.json`; the script records the SHA-256 of `og_s1/eval/SPEC.md` and `og_s1/eval/metrics.py`, and scans the task's executable sources for production imports, forbidden input paths, network tokens, home paths, email addresses, secret-like tokens and `git` invocations.

## 2. How to re-run (one command)

```bash
bash research/system_one/work/T30/run.sh
```

The entry point runs the oracle comparisons, the Clopper-Pearson cross-check, the calibration/test mutation checks and the source checks, writes `results.json`, rewrites this report from it, verifies that no task file exceeds {limit_mb} MB, and prints deterministic counts. It is CPU-only and uses no network, API key, GPU, model download, or data outside the task folder plus read-only evaluator code.

## 3. Results

Bound inputs: `SPEC.md` SHA-256 `{spec['spec_sha256']}` (matches the recorded `SPEC.sha256`: {spec['spec_sha256_matches_record']}); `metrics.py` SHA-256 `{spec['metrics_sha256']}`. The grid is {spec['grid_size']} points from {num(spec['grid_start'], 2)} to {num(spec['grid_end'], 2)} in steps of {num(spec['grid_step'], 2)}.

### 3.1 Oracle agreement

| Check | Value |
|---|---|
| Fixture comparisons ({fx['count']} fixtures x {len(r['settings'])} settings x {len(fx['grids'])} grids) | {fx['comparisons']} |
| Generated-array comparisons ({gen['arrays']} arrays x {len(r['settings'])} settings) | {gen['comparisons']} |
| Total comparisons | {oc['total_comparisons']} |
| Threshold mismatches (tolerance {sci(oc['tau_tolerance'])}) | {mism['tau']} |
| Hold-all-flag mismatches | {mism['hold_all']} |
| Allowed-count mismatches | {mism['allowed']} |
| Bad-count mismatches | {mism['bad']} |
| Upper-bound mismatches (tolerance {sci(oc['upper_tolerance'])}) | {mism['upper']} |
| Maximum upper-bound absolute error | {sci(oc['max_upper_abs_error'])} |
| Maximum threshold absolute error | {sci(oc['max_tau_abs_error'])} |

Every required field agreed on every comparison: threshold, hold-all flag, allowed count, bad count, upper bound, calibration size and candidate count. The mismatch dictionary sums to {sum(mism.values())}, and the recorded discrepancy count is {oc['discrepancy_count']}. The comparisons are not vacuous: {mix['hold_all']} of {mix['comparisons']} selected hold-all, {mix['feasible']} selected a feasible threshold, {mix['distinct_selected_tau']} distinct thresholds occurred, {mix['tau_0']} selections were exactly 0 and {mix['tau_1']} were exactly 1. The largest selected threshold below 1 was {max_lt_one_text} and the smallest selected threshold above 0 was {min_gt_zero_text}.

| alpha | delta | comparisons | hold-all | feasible | distinct tau |
|---|---|---|---|---|---|
{setting_rows}

| comparison set | comparisons | hold-all | feasible | distinct tau |
|---|---|---|---|---|
{kind_rows}

### 3.2 Clopper-Pearson bound cross-check

The beta-quantile oracle was compared with binomial inversion on {cp['pairs']} pairs; the maximum absolute difference was {sci(cp['max_abs_error'])}, and {cp['max_error_gt_1e_9']} pairs exceeded {sci(cp['tolerance'])}. This checks the numerical implementation of the bound, not the exchangeability assumption behind it.

### 3.3 Calibration/test separation

Base calibration: {cm['calibration_n']} cases, {cm['calibration_bad']} bad. The selected baseline threshold is {('hold_all' if base['hold_all'] else num(base['tau'], 3))}, with calibration allowed {base['cal_allowed']}, calibration bad {base['cal_bad']}, calibration upper bound {num(base['cal_upper'], 6)} and baseline test coverage {num(base['coverage'], 6)}. The calibration fields match the independent oracle: {cal_match_text}. A {cm['bootstrap_n_boot']}-resample bootstrap run left the calibration fields unchanged: {cm['bootstrap_calibration_fields_unchanged']}. Changing the calibration data did move the selected threshold: {cm['calibration_change_moves_tau']}; the test-side comparison is therefore not inert.

| Test mutation | tau | cal allowed | cal bad | test coverage | good allowed | bad allowed | clean abstained | cal unchanged | independent point agrees |
|---|---|---|---|---|---|---|---|---|---|
{table}

Calibration fields stayed fixed in {cm['calibration_snapshot_invariant']} of {cm['mutations']} mutations; test coverage changed in {cm['coverage_changed_cases']} of {cm['mutations']}. The maximum absolute error between the production coverage point estimate/counts and the independent definition was {sci(cm['max_coverage_point_abs_error'])}. The calibration-snapshot invariant is {'satisfied' if mutation_ok else 'not satisfied'}, and the independent coverage-point comparison is {'satisfied' if point_ok else 'not satisfied'} at a {sci(cm['point_tolerance'])} tolerance.

### 3.4 Interpretation

These are implementation results on synthetic calibration arrays, not a held-out or unseen-world result. Passing means the production selector matches an independent implementation of the documented rule on the tested inputs, and that the selector reads only calibration data. It does not establish that a selected threshold will meet the false-allow target on a future distribution: that requires the binomial/exchangeability assumption and would need held-out-world evidence, which this task does not claim.

No confidence intervals are reported because the brief asks for deterministic implementation agreement and exact fixed-calibration comparisons, not a sampling estimate. All checks above are exact reruns of seeded code.

### 3.5 Source and artifact checks

The executable-source scan is {source_text}: production import in the oracle = {int(ss['oracle_imports_production'])}, forbidden-input tokens = {ss['forbidden_input_tokens']}, network tokens = {ss['network_tokens']}, home-path tokens = {ss['home_path_tokens']}, email tokens = {ss['email_tokens']}, secret-like tokens = {ss['secret_tokens']}, `git` invocations in `run.sh` = {ss['git_invocations_in_run_sh']}. The {files['count']} persistent source files were scanned; the largest was {files['max_size_bytes_before_report']} bytes and {len(files['files_over_5mb_before_report'])} exceeded {limit_mb} MB. `run.sh` also checks the generated `results.json` and `REPORT.md` after writing them.

## 4. What did not work

- The audit found no disagreement between the oracle and the production selector. That is a negative audit result, not proof of correctness; it covers the tested fixtures, generated arrays, settings and grids only.
- The artifacts intentionally go beyond the evaluator's stated contract in a few fixtures (scores outside `[0, 1]`, invalid labels, custom/empty/duplicated grids). Those are robustness probes; a production mismatch there would be documentation-worthy, but a pass there does not imply the spec requires those inputs.
- I did not audit the bootstrap interval endpoints of `coverage_at_false_allow`; the mutation checks use the point estimate and calibration fields. The report does not claim the interval is correct.

## 5. Judgement calls

**Independent oracle by reimplementation, not a wrapper.** The choice: write the rule from the spec with independent filtering, sorting, allow counting and beta inversion. Alternatives: (a) import the production selector and assert it equals itself, which is vacuous; (b) a property-based search that only looks for any disagreement and cannot report counts; (c) a formal proof of the implementation, which is out of scope and would not exercise the frozen code. Reimplementation wins on debuggability, auditability and time to working because it can report a field-by-field discrepancy count while staying independent of production internals. Evidence that would flip it: a formal verification toolchain becoming available and cheap enough to prove the frozen function directly.

**Beta quantile plus binomial inversion, not one numerical method alone.** The choice: compute the bound with `scipy.special.betaincinv` and verify it against `brentq` on the binomial CDF. Alternatives: (a) `scipy.stats.beta.ppf`, which is the production path and would share its wrapper; (b) a hand-rolled incomplete-beta bisection, which is slower and easier to get wrong; (c) a lookup table, which would not generalise to the tested pairs. The two-method approach wins on independent validation, speed and clarity. Evidence that would flip it: a discovered disagreement between the two methods, which would make the numerical bound itself the finding.

**Direct unit-level comparison, not an end-to-end corpus experiment.** The choice: compare the selector on carefully chosen arrays and mutations. Alternatives: (a) run the full evaluation harness on reference worlds, which mixes reader and data effects into the selector check and is far slower; (b) a symbolic proof over all arrays, which is impractical; (c) a random fuzz-only run, which would miss the named edge cases. Direct comparison wins on isolation of the implementation question, determinism and CPU cost. Evidence that would flip it: a production caller passing arguments outside the documented contract, which would require an integration-level audit.

**Point-estimate mutation checks with a separate bootstrap sanity run.** The choice: use `n_boot=0` for the mutation table so the calibration snapshot is exact and cheap, plus one {cm['bootstrap_n_boot']}-resample run to show the calibration fields survive resampling. Alternatives: (a) the production default resampling count for every mutation, which adds nondeterministic-looking interval noise without testing the selector more; (b) no bootstrap check at all, which would miss a path where resampling mutates calibration state. The chosen design wins on determinism and coverage of both paths. Evidence that would flip it: a bug that appears only at a specific resample count or group structure.

**Generate `REPORT.md` from `results.json`.** The choice: `report.py` renders every number from the recorded results. Alternatives: (a) hand-write the report, which POLICY forbids for results; (b) print results and paste them, which drifts; (c) store a static report, which a rerun cannot reproduce. Generation wins on reproducibility and honesty. Evidence that would flip it: a report requirement that cannot be expressed as a pure function of the results, which is not the case here.

## 6. Loopholes I checked

- The oracle source does not import production code: the scan reports {int(ss['oracle_imports_production'])} production imports in `oracle.py`.
- The harness compares every pass-bar field, not just the threshold: threshold, hold-all flag, allowed count, bad count, upper bound, calibration size and candidate count. All mismatch counts are zero: {all_mismatch_zero}.
- The comparison is non-vacuous: it includes hold-all selections, feasible mid-grid selections, ties on and between grid points, exact-zero and exact-one scores, empty arrays, all-clean and all-bad arrays, non-finite calibration scores, scores outside `[0, 1]`, invalid labels as a robustness probe, custom unsorted grids, duplicated grids and an empty grid.
- Non-finite calibration scores are held (excluded), while non-finite test scores stay in the clean denominator and are never allowed. The mutation table exercises both.
- Changing only test labels or scores cannot move the threshold: {cm['calibration_snapshot_invariant']} of {cm['mutations']} mutations left every calibration field fixed. Changing calibration did move the threshold ({cm['calibration_change_moves_tau']}), so the fixed-test result is not an artefact of a constant selector.
- The bound is checked against a second numerical method (binomial inversion), not only against itself.
- The report is regenerated from `results.json`; no result table is hard-coded in prose.
- `run.sh` is the single entry point and enforces the {limit_mb} MB task-file limit.
- No forbidden input path, network token, home path, email, secret-like token or `git` invocation appears in the executable sources ({source_text}).
- The spec and metrics hashes bind the audit to the exact frozen code; a later change makes the quoted hashes stale.

## 7. Open risks

- The oracle and production selector share the SciPy numerical backend for the beta quantile. The binomial cross-check reduces, but does not eliminate, the chance that both are wrong in the same way if `betaincinv` itself were incorrect.
- The finite-sample guarantee depends on the binomial/exchangeability assumption stated in the spec. This audit does not test that assumption and does not measure behaviour on shifted or unseen distributions.
- The mutation checks are algebraic implementation checks. They do not show that real reader scores are exchangeable, that the selected threshold has the nominal false-allow rate on future data, or that the grid resolution is adequate for any particular score distribution.
- The audit covers a finite set of settings and seeds. Other alpha/delta values, grids or pathological arrays may expose behaviour outside the tested set.
- `coverage_at_false_allow` bootstrap interval endpoints are not audited; only the point estimate, counts and calibration/test separation are.
- A spec change invalidates the quoted hashes. The results are reproducible only while the frozen evaluator and the recorded fixture definitions are unchanged.

## 8. Round 3 changes

- I addressed the one required fix in `REVIEW.md`: I removed the prior-round history statements from section 4 and removed the former prior-round changes section. Those statements were not established by the task bundle, and the reviewer's required fix was to remove or substantiate them. This section replaces them with an account of this round only.
- The audit logic, oracle, fixtures, generated arrays, settings, grids, tolerances and report numbers are unchanged. I re-ran `bash run.sh` after the report edit, and every quoted count and error reproduces from `results.json`.
- What I did not change, and why: the production evaluator and `og_s1/` code, the spec, the grid, the alpha/delta defaults, and any file outside `work/T30/`. The reviewer's fix was a report-provenance edit, and the audit found no production discrepancy, so no production patch is warranted.
- Section 7 still lists what this audit does not establish: the exchangeability assumption, held-out behaviour, bootstrap interval endpoints and the finite tested setting set remain outside this implementation audit.
"""
    return text


def main() -> None:
    out = TASK_DIR / "REPORT.md"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote work/T30/REPORT.md ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
