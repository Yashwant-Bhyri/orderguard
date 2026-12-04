# T30 - Independent audit of S0 finite-sample risk control

Implementation evidence only. This audit checks the frozen evaluator's Clopper-Pearson threshold selection and its calibration/test separation; it does not rank stacks, does not make a lead decision, and makes no claim about unseen worlds.

## 1. What I built

- **Independent oracle (`oracle.py`).** A from-scratch implementation of `og_s1/eval/SPEC.md` section 7.1: keep finite scores with labels in {0, 1}; sort; for every fixed grid threshold allow when `score <= tau`; compute the one-sided Clopper-Pearson upper bound with the Bonferroni adjustment `delta / |G|`; choose the largest feasible threshold; return an explicit hold-all result when no threshold is feasible. The oracle does not import the production selector or any private production helper. It computes the beta quantile through `scipy.special.betaincinv` and uses Python's `bisect_right` for the allow count, rather than the production code's `numpy.searchsorted`.
- **Comparison harness (`audit.py`).** It imports the production `select_conformal_threshold` only to compare outputs. It covers 16 fixed edge fixtures, 750 deterministic generated calibration arrays, 5 alpha/delta settings and 4 fixed grids (default_101, unsorted_5, duplicates_5, empty). The generated arrays use a fixed master seed (20261130) and a seven-mode cycle covering continuous scores, ties, rounded ties, all-clean, all-bad, non-finite injection and label-correlated scores.
- **Clopper-Pearson cross-check.** The oracle's beta-quantile bound is checked against an independent binomial inversion, `P(Bin(n, p) <= b) = delta`, solved with `brentq`, on 325 deterministic pairs.
- **Calibration/test isolation checks.** With calibration fixed, 13 test-side mutations change labels, scores, size and non-finite pattern. The selected threshold and every calibration field are compared before and after. Coverage is also recomputed independently from the definition, including the fail-closed treatment of `None`/`nan` test scores.
- **Provenance and source checks.** The report is generated from `results.json`; the script records the SHA-256 of `og_s1/eval/SPEC.md` and `og_s1/eval/metrics.py`, and scans the task's executable sources for production imports, forbidden input paths, network tokens, home paths, email addresses, secret-like tokens and `git` invocations.

## 2. How to re-run (one command)

```bash
bash research/system_one/work/T30/run.sh
```

The entry point runs the oracle comparisons, the Clopper-Pearson cross-check, the calibration/test mutation checks and the source checks, writes `results.json`, rewrites this report from it, verifies that no task file exceeds 5 MB, and prints deterministic counts. It is CPU-only and uses no network, API key, GPU, model download, or data outside the task folder plus read-only evaluator code.

## 3. Results

Bound inputs: `SPEC.md` SHA-256 `ad9650c87f929018e4a474d133957cc6729fd4b361807f155e1be7a9d7233896` (matches the recorded `SPEC.sha256`: True); `metrics.py` SHA-256 `73ca3155555f1c9b1991bde252036ea235dbc426b54284ba676c08020c66759f`. The grid is 101 points from 0.00 to 1.00 in steps of 0.01.

### 3.1 Oracle agreement

| Check | Value |
|---|---|
| Fixture comparisons (16 fixtures x 5 settings x 4 grids) | 320 |
| Generated-array comparisons (750 arrays x 5 settings) | 3750 |
| Total comparisons | 4070 |
| Threshold mismatches (tolerance 1.000e-15) | 0 |
| Hold-all-flag mismatches | 0 |
| Allowed-count mismatches | 0 |
| Bad-count mismatches | 0 |
| Upper-bound mismatches (tolerance 1.000e-10) | 0 |
| Maximum upper-bound absolute error | 0.000e+00 |
| Maximum threshold absolute error | 0.000e+00 |

Every required field agreed on every comparison: threshold, hold-all flag, allowed count, bad count, upper bound, calibration size and candidate count. The mismatch dictionary sums to 0, and the recorded discrepancy count is 0. The comparisons are not vacuous: 3579 of 4070 selected hold-all, 491 selected a feasible threshold, 48 distinct thresholds occurred, 0 selections were exactly 0 and 390 were exactly 1. The largest selected threshold below 1 was 0.99 and the smallest selected threshold above 0 was 0.24.

| alpha | delta | comparisons | hold-all | feasible | distinct tau |
|---|---|---|---|---|---|
| 0.05 | 0.05 | 814 | 795 | 19 | 1 |
| 0.10 | 0.10 | 814 | 730 | 84 | 4 |
| 0.01 | 0.02 | 814 | 811 | 3 | 1 |
| 0.20 | 0.01 | 814 | 652 | 162 | 26 |
| 0.20 | 0.20 | 814 | 591 | 223 | 37 |

| comparison set | comparisons | hold-all | feasible | distinct tau |
|---|---|---|---|---|
| fixture | 320 | 285 | 35 | 1 |
| generated | 3750 | 3294 | 456 | 48 |

### 3.2 Clopper-Pearson bound cross-check

The beta-quantile oracle was compared with binomial inversion on 325 pairs; the maximum absolute difference was 3.997e-15, and 0 pairs exceeded 1.000e-09. This checks the numerical implementation of the bound, not the exchangeability assumption behind it.

### 3.3 Calibration/test separation

Base calibration: 1100 cases, 100 bad. The selected baseline threshold is 0.840, with calibration allowed 872, calibration bad 22, calibration upper bound 0.047757 and baseline test coverage 0.995595. The calibration fields match the independent oracle: all true. A 25-resample bootstrap run left the calibration fields unchanged: True. Changing the calibration data did move the selected threshold: True; the test-side comparison is therefore not inert.

| Test mutation | tau | cal allowed | cal bad | test coverage | good allowed | bad allowed | clean abstained | cal unchanged | independent point agrees |
|---|---|---|---|---|---|---|---|---|---|
| identity | 0.840 | 872 | 22 | 0.995595 | 226 | 109 | 0 | yes | yes |
| flip_all_test_labels | 0.840 | 872 | 22 | 0.630058 | 109 | 226 | 0 | yes | yes |
| permute_test_labels | 0.840 | 872 | 22 | 0.832599 | 189 | 146 | 0 | yes | yes |
| replace_test_scores_with_one_minus | 0.840 | 872 | 22 | 0.801762 | 182 | 173 | 0 | yes | yes |
| all_test_scores_nan | 0.840 | 872 | 22 | 0.000000 | 0 | 0 | 227 | yes | yes |
| none_test_scores | 0.840 | 872 | 22 | 0.881057 | 200 | 98 | 26 | yes | yes |
| all_test_scores_zero | 0.840 | 872 | 22 | 1.000000 | 227 | 173 | 0 | yes | yes |
| all_test_scores_one | 0.840 | 872 | 22 | 0.000000 | 0 | 0 | 0 | yes | yes |
| test_scores_near_selected_tau | 0.840 | 872 | 22 | 0.000000 | 0 | 0 | 0 | yes | yes |
| new_deterministic_test_set | 0.840 | 872 | 22 | 0.784000 | 98 | 109 | 0 | yes | yes |
| extend_test_set | 0.840 | 872 | 22 | 0.991266 | 227 | 110 | 1 | yes | yes |
| drop_first_half_test_set | 0.840 | 872 | 22 | 1.000000 | 112 | 56 | 0 | yes | yes |
| mixed_nonfinite_test_scores | 0.840 | 872 | 22 | 0.682819 | 155 | 75 | 71 | yes | yes |

Calibration fields stayed fixed in 13 of 13 mutations; test coverage changed in 12 of 13. The maximum absolute error between the production coverage point estimate/counts and the independent definition was 0.000e+00. The calibration-snapshot invariant is satisfied, and the independent coverage-point comparison is satisfied at a 1.000e-12 tolerance.

### 3.4 Interpretation

These are implementation results on synthetic calibration arrays, not a held-out or unseen-world result. Passing means the production selector matches an independent implementation of the documented rule on the tested inputs, and that the selector reads only calibration data. It does not establish that a selected threshold will meet the false-allow target on a future distribution: that requires the binomial/exchangeability assumption and would need held-out-world evidence, which this task does not claim.

No confidence intervals are reported because the brief asks for deterministic implementation agreement and exact fixed-calibration comparisons, not a sampling estimate. All checks above are exact reruns of seeded code.

### 3.5 Source and artifact checks

The executable-source scan is clean: production import in the oracle = 0, forbidden-input tokens = 0, network tokens = 0, home-path tokens = 0, email tokens = 0, secret-like tokens = 0, `git` invocations in `run.sh` = 0. The 4 persistent source files were scanned; the largest was 24425 bytes and 0 exceeded 5 MB. `run.sh` also checks the generated `results.json` and `REPORT.md` after writing them.

## 4. What did not work

- The audit found no disagreement between the oracle and the production selector. That is a negative audit result, not proof of correctness; it covers the tested fixtures, generated arrays, settings and grids only.
- The artifacts intentionally go beyond the evaluator's stated contract in a few fixtures (scores outside `[0, 1]`, invalid labels, custom/empty/duplicated grids). Those are robustness probes; a production mismatch there would be documentation-worthy, but a pass there does not imply the spec requires those inputs.
- I did not audit the bootstrap interval endpoints of `coverage_at_false_allow`; the mutation checks use the point estimate and calibration fields. The report does not claim the interval is correct.

## 5. Judgement calls

**Independent oracle by reimplementation, not a wrapper.** The choice: write the rule from the spec with independent filtering, sorting, allow counting and beta inversion. Alternatives: (a) import the production selector and assert it equals itself, which is vacuous; (b) a property-based search that only looks for any disagreement and cannot report counts; (c) a formal proof of the implementation, which is out of scope and would not exercise the frozen code. Reimplementation wins on debuggability, auditability and time to working because it can report a field-by-field discrepancy count while staying independent of production internals. Evidence that would flip it: a formal verification toolchain becoming available and cheap enough to prove the frozen function directly.

**Beta quantile plus binomial inversion, not one numerical method alone.** The choice: compute the bound with `scipy.special.betaincinv` and verify it against `brentq` on the binomial CDF. Alternatives: (a) `scipy.stats.beta.ppf`, which is the production path and would share its wrapper; (b) a hand-rolled incomplete-beta bisection, which is slower and easier to get wrong; (c) a lookup table, which would not generalise to the tested pairs. The two-method approach wins on independent validation, speed and clarity. Evidence that would flip it: a discovered disagreement between the two methods, which would make the numerical bound itself the finding.

**Direct unit-level comparison, not an end-to-end corpus experiment.** The choice: compare the selector on carefully chosen arrays and mutations. Alternatives: (a) run the full evaluation harness on reference worlds, which mixes reader and data effects into the selector check and is far slower; (b) a symbolic proof over all arrays, which is impractical; (c) a random fuzz-only run, which would miss the named edge cases. Direct comparison wins on isolation of the implementation question, determinism and CPU cost. Evidence that would flip it: a production caller passing arguments outside the documented contract, which would require an integration-level audit.

**Point-estimate mutation checks with a separate bootstrap sanity run.** The choice: use `n_boot=0` for the mutation table so the calibration snapshot is exact and cheap, plus one 25-resample run to show the calibration fields survive resampling. Alternatives: (a) the production default resampling count for every mutation, which adds nondeterministic-looking interval noise without testing the selector more; (b) no bootstrap check at all, which would miss a path where resampling mutates calibration state. The chosen design wins on determinism and coverage of both paths. Evidence that would flip it: a bug that appears only at a specific resample count or group structure.

**Generate `REPORT.md` from `results.json`.** The choice: `report.py` renders every number from the recorded results. Alternatives: (a) hand-write the report, which POLICY forbids for results; (b) print results and paste them, which drifts; (c) store a static report, which a rerun cannot reproduce. Generation wins on reproducibility and honesty. Evidence that would flip it: a report requirement that cannot be expressed as a pure function of the results, which is not the case here.

## 6. Loopholes I checked

- The oracle source does not import production code: the scan reports 0 production imports in `oracle.py`.
- The harness compares every pass-bar field, not just the threshold: threshold, hold-all flag, allowed count, bad count, upper bound, calibration size and candidate count. All mismatch counts are zero: True.
- The comparison is non-vacuous: it includes hold-all selections, feasible mid-grid selections, ties on and between grid points, exact-zero and exact-one scores, empty arrays, all-clean and all-bad arrays, non-finite calibration scores, scores outside `[0, 1]`, invalid labels as a robustness probe, custom unsorted grids, duplicated grids and an empty grid.
- Non-finite calibration scores are held (excluded), while non-finite test scores stay in the clean denominator and are never allowed. The mutation table exercises both.
- Changing only test labels or scores cannot move the threshold: 13 of 13 mutations left every calibration field fixed. Changing calibration did move the threshold (True), so the fixed-test result is not an artefact of a constant selector.
- The bound is checked against a second numerical method (binomial inversion), not only against itself.
- The report is regenerated from `results.json`; no result table is hard-coded in prose.
- `run.sh` is the single entry point and enforces the 5 MB task-file limit.
- No forbidden input path, network token, home path, email, secret-like token or `git` invocation appears in the executable sources (clean).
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
