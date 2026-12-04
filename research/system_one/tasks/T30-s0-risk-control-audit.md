---
id: T30
title: Independent audit of S0 finite-sample risk control
depends: T03, T04, T14b, T31
worker: opencode-go/deepseek-v4.1-flash
variant: high
isolate: false
check: bash run.sh
timeout_min: 90
max_rounds: 3
---

# T30. S0 risk-control implementation audit

This task serves **COMBOS.md section 3, S0 Exact core, and section 4's coverage at a controlled false-allow rate**, plus **BLUEPRINT.md F9, Risk control**. Independently audit the frozen evaluator's Clopper-Pearson threshold selection and calibration/test separation. This is implementation evidence only; it does not rank stacks or make a lead decision.

**Isolation rule:** do not open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`.

## Build

- Work only in `work/T30/`. Read `og_s1/eval/SPEC.md` and the evaluator implementation as needed; do not edit `og_s1/`, `docs/`, `data/` or another task folder.
- Write a small independent oracle for the fixed candidate grid and one-sided Clopper-Pearson upper bound with the Bonferroni correction described in `og_s1/eval/SPEC.md`. Do not import the production selector or its private helper into the oracle.
- Compare the oracle with `og_s1.eval.metrics.select_conformal_threshold` over fixed edge cases and at least 500 deterministic generated calibration arrays. Include ties, empty/all-clean/all-bad arrays, non-finite scores, and at least three `alpha`/`delta` settings. Report every discrepancy; do not patch the production implementation.
- Check `coverage_at_false_allow` with calibration data held fixed while test labels and scores are changed. The selected threshold and calibration counts must remain fixed; test coverage may change.
- Report what this audit does not establish: it is not an unseen-world result or evidence that the selected threshold meets the target on future distributions.

## run.sh

`bash run.sh` runs the independent oracle comparisons and calibration/test mutation checks, prints deterministic counts and maximum numeric error, and writes the report. It must be CPU-only and use no network, API key, GPU, model download, or data outside the task folder plus read-only evaluator code.

## Pass bar

- `bash run.sh` completes reproducibly and all task files remain under 5 MB.
- The independent oracle agrees with the production selector on the chosen threshold, hold-all flag, allowed count, bad count and upper bound for every fixture and generated calibration array; numeric bounds agree within `1e-10`.
- Changing only test labels or scores leaves the threshold and all calibration fields unchanged.
- The report distinguishes calibration guarantees from held-out empirical outcomes and makes no unseen-world claim.
