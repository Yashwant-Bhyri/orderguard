VERDICT: PASS

## Re-run

I removed the generated records, counterfactuals, index, summary and report, then ran `bash run.sh` from `work/T38/` to check the clean-task-folder path. It rebuilt the artifacts and printed:

- Sample: seed `20261125`; 9 families; 27 episodes; 135 records; 41 features; 7 signal groups; threshold `0.5`.
- Hashes: records `75432f07066385907e290d00494dba6060ad00c17e5bb1666edb45fdc8b42e5d`; counterfactuals `24630b4871c79d7a84876d5af22ec080ec6aff4ba31bc4aec4c950f6b0b78354`; record set `de58f346657e857f1132f5add6dd7fb782fb20c56dec6d5029b175e5687197dd`.
- Replay: input hashes, feature maps and hashes, and outputs and hashes each matched `135/135`.
- Counterfactuals: `135`; exactly one signal, versions, sample identity, before/after outputs and after hashes each verified `135/135`; all `135` outputs changed and `11` decisions changed.
- Mutation probe: snapshots and hashes unchanged `135/135` across 27 episodes.
- Tests and report check: `11 passed`; `REPORT CHECK: PASS`.

The output hashes and counts match `REPORT.md` and `check.log`. No `SOL_ADVICE.md` was present.

## Pass bar

- **Met:** 135 actions from 27 distinct episodes, selected deterministically with the documented seed. The build and tests compare every stored snapshot with `model_view_at` and verify its canonical hash.
- **Met:** Records contain model, reader, rule and calibration versions, prototype outputs, and feature/output attribution pointers. Unexecuted reader, calibration and evaluation components are marked `not_run`.
- **Met:** Replay reproduces all 135 input hashes, feature maps, feature hashes, outputs and output hashes. Tests mutate future documents and notes, current-step `new_notes`, thesis status, later actions, `meta` and `label`; snapshots and hashes remain unchanged.
- **Met:** 135 counterfactuals each zero exactly one recorded nonzero signal, retain versions and sample identity, and reproduce before/after outputs with the same scorer.
- **Met:** `bash run.sh` passes after generated artifacts are absent and regenerates the report. The report clearly limits the result to an offline contract prototype, not a System One evaluation.

## Required fixes

None.

## Loopholes found

- No test-set peeking, label use in sampling/scoring, seed or threshold selection from test results, metric mismatch, hard-coded result, report/run mismatch, or worker isolation breach was evident in the task code or artifacts reviewed. The sample is explicitly limited to unshifted `data/ref_v21`; no held-out claim is made.
- The report checker verifies generated values by substring presence rather than linting every possible numeric claim in prose. The current report's measured values are generated from the run summary and match the rerun; the remaining checker weakness is a maintenance risk, not a present pass-bar failure.
- A scan of task-folder artifacts, including decompressed gzip records, found no absolute home paths, email addresses, or common API-key/token patterns. No artifact exceeded 5 MiB.
