VERDICT: REVISE

## Rerun and output

I ran `bash work/T33/run.sh` from the research workspace. It rebuilt the unshifted v2.1 corpus and shifted validation twins, recreated the 1080/360/360 episode split, fit both combiners for seeds 0, 1, and 2, generated `results.json` and `REPORT.md`, and ran the tests. The build printed `wrote work/T33/results.json in 3794.7s`; pytest printed `12 passed, 1 warning in 29.69s`; the final line was `BUILD AND TEST STATUS: PASS (pipeline + tests only; risk-bound status is in REPORT.md section 4)`.

The generated report reproduced exactly from the current `results.json`. It reports EBM / boosted-tree AUROC 0.9973 / 0.9977, ECE 0.0039 / 0.0026, episode-mean loss 0.0447 / 0.0446, 95% Hoeffding upper endpoints 0.1165 / 0.1164, pooled allowed-only bad rates 0.0538 / 0.0537 with intervals [0.0483, 0.0595] / [0.0460, 0.0621], and CPU p99 6.061 / 8.188 ms. All six per-class/model Hoeffding upper endpoints exceed alpha=0.05; the report says the validation bound is not established. The buy allowed-only diagnostic also exceeds 0.05. Latency differed from the saved check output, as its report says wall-clock timing is not deterministic; the other displayed model and risk metrics reproduce.

## Pass bar

1. **MET — Reproducibility and episode isolation.** The entry point completed from scratch. The manifest contains 1080 train, 360 calibration, and 360 validation episodes; the split test passed. The fixed seeds and split are in the code and manifest. Wall-clock measurements vary, but the run and non-latency results reproduced.
2. **MET — Monotonicity and tighten-only behavior.** The tests passed. The perturbation test uses 1,000 validation rows for every feature and both combiners; the report records zero score decreases across 69 features. The novelty/drift test also passed.
3. **NOT MET — Calibration-only fitting and prescribed reporting.** Source inspection confirms temperature and CRC thresholds receive calibration arrays only, and the required validation metrics are generated. However, the code computes both endpoints of the two-sided episode-level Hoeffding interval while `REPORT.md` prints only the upper endpoint. SOL_ADVICE.md directs the report to give the 95% interval for the episode-mean loss. The allowed-only diagnostic does include its full bootstrap interval.
4. **MET — Run-generated values and no held-out-world inputs.** `REPORT.md` matches `report.build_report()` exactly for the fresh `results.json`. The entry point reads `data/ref_v21` and its shifted validation twins; I found no held-out-world path in its data inputs. The post-run scan found no absolute home paths, email addresses, or credential-like strings, and no task-folder file exceeded 5 MB.

## Required fixes

1. Report both endpoints of the 95% Hoeffding interval for episode-mean loss, overall and per action class/model. The values are already in `results.json`; regenerate `REPORT.md` from them.
2. Make the CPU p99 latency unit explicit and measure it consistently. The current end-to-end p99 divides the full-episode proof pass by the episode's action count, then combines that amortized value with per-action timings. Report this as an amortized per-action estimate, or measure and report actual per-action latency separately; do not label the synthetic combination simply as CPU p99 latency.

## Loopholes and limitations found

- The validation 95% upper bound is above alpha in all six class/model cells. The calibration correction is satisfied, but this validation split does not establish the target at 95%; the worker reports that miss plainly.
- Overall cause attribution is 0.6624 for EBM and 0.6054 for trees, below the report's stated 0.80 C2 target. Drift and poisoned-note attribution are both 0.0000. These misses are disclosed.
- The task measures only v2.1. Its shifted diagnostic is on same-generator twins and supports no unseen-world claim; the report stays within that scope.
- The novelty quantiles are computed by querying training rows against a neighbor reference sampled from those same training rows. Reference rows therefore include themselves among their neighbors, which can make the train distance scale optimistic relative to held-out rows. No leakage into calibration or validation was found, but the novelty scale is a fragility to account for.
- Latency uses 27 validation episodes, two passes, and an episode-averaged proof cost. The small timing sample and machine-load sensitivity limit interpretation; the report discloses the sampling and variability.
- I found no validation-based threshold or seed search in the entry point, no prohibited held-out input, no hard-coded result table, and no path or secret exposure in the task-folder artifacts.

No high-level escalation is needed: the outstanding findings are fixable reporting and measurement issues, so the verdict is REVISE.
