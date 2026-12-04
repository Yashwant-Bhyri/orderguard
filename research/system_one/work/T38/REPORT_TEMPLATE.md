# T38 — F16 causal audit-record and counterfactual replay preflight

## 1. What I built

A CPU-only, offline contract prototype for F16. It is **not** a System One
evaluation, a reader benchmark, a calibrated risk controller or a product
integration. It records one causal input per action, replays that record from
the snapshot alone, and removes one named signal at a time to produce a
counterfactual replay.

- **Fixed sample.** `build_records.py` selects **{{EPISODES}} episodes**
  ({{EPISODES_PER_FILE}} per family from the {{FAMILIES}} unshifted
  `data/ref_v21` families) with the documented seed `{{SEED}}`, then takes the
  fixed action indices `{{ACTION_INDICES}}` from each. That gives
  **{{RECORDS}} records** from **{{EPISODES}} distinct episodes**, so the sample
  clears the 100-action / 20-episode pass bar. The selection code is
  deterministic; `selected_episode_indices()` is tested for repeatability.
- **Record.** Each record stores the full `model_view_at(episode, step_index)`
  snapshot, its canonical SHA-256, an action identity hash, the source
  identity, the T03 feature map, the prototype score and decision, the
  attribution pointers, and version fields (`model`, `reader`, `rule`,
  `calibration`, plus schema, feature, attribution, threshold and record
  versions). `reader`, `calibration` and `system_one_eval` are explicitly
  `"not_run"`; no production version or result is invented.
- **Replay.** `audit.replay_record(record)` consumes only
  `record["input_snapshot"]` plus the task-local prototype scorer. It
  recomputes the canonical input hash, the {{FEATURES}}-feature T03 map, the
  prototype risk/decision and their canonical output hash. A test patches
  `builtins.open` to raise while replaying, so the path cannot read a file.
- **Prototype scorer.** A fixed noisy-or over {{SIGNAL_GROUPS}} cause-group
  maxima, each feature first saturated by `x / (1 + x)`. It is deliberately
  uncalibrated and is labelled `t38-prototype-noisy-or-v1`. It never reads a
  label, is never fitted, and is not a claimed System One output.
- **Attribution.** Every feature name maps to deterministic pointers
  (`action:`, `owner:`, `instrument:`, `sector:`, `claim:`, `doc:`, `note:`,
  `thesis:`). The record also carries one output pointer per cause group, at
  the group's top signal.
- **Counterfactual.** For every record, the top saturated signal is set to
  zero, the same fixed scorer and versions are used, and the removed signal,
  its pointers, and the before/after outputs are stored. There is no refit or
  tuning. All **{{RECORDS}}** records have a nonzero signal, so all
  {{COUNTERFACTUALS}} counterfactuals remove exactly one signal.
- **Determinism hardening.** T03's book and evidence aggregations iterate over
  Python sets, so their float summation order is hash-randomized. This task
  pins a sorted-key local wrapper around those three T03 functions and
  canonical-JSON-round-trips the snapshot before feature extraction, so build
  and replay see the same key order and the same arithmetic. The wrapper does
  not change the feature definition; it only fixes summation order.

Isolation: I read `POLICY.md`, the T38 brief, `og_s1/schema.py`,
`og_s1/eval/SPEC.md`, the `og_s1/checks.py` and `og_s1/coherence.py` code, and
the T03, T14b, T15 and T31 reports. I used `data/ref_v21/` read-only. I did not
open `work/T02*`, `work/T06`, `work/T16` or `data/heldout*`, and I ran no git
command.

## 2. How to re-run (one command)

```
bash research/system_one/work/T38/run.sh
```

From inside `work/T38/`, `bash run.sh` is equivalent. It rebuilds the sample
and records from `data/ref_v21` (read-only), replays every record, builds and
verifies the counterfactual replays, runs the task tests, **regenerates this
report from `REPORT_TEMPLATE.md` and the current `run_summary.json`**, checks
the artifact limits and absolute-path rule, and verifies that every generated
value appears in the report. It is CPU-only and uses no network, API key, GPU
or model download. No pre-existing `REPORT.md` is needed.

## 3. Results

All values below are printed by `bash run.sh`, stored in `run_summary.json`,
and substituted into this report on every run. They are exact counts, not
stochastic estimates, so no confidence interval applies. This is a contract
preflight only: the prototype scores and decisions are not System One
evaluation results.

```
{{RESULTS_BLOCK}}
```

Interpretation, limited to this prototype:

- Every stored input is `model_view_at` for its action, and its canonical hash
  matches. Every replay reproduces the stored input hash, feature map, output
  and output hash exactly.
- Every counterfactual removes exactly one recorded feature, keeps the original
  versions and sample identity, and reproduces both the before and after
  outputs with the same fixed scorer. All {{COUNTERFACTUALS}} counterfactuals
  changed the prototype output; `decision_changes` records how many also changed
  the prototype decision (`{{DECISIONS_HOLD_ORIGINAL}}` holds before,
  `{{DECISIONS_HOLD_COUNTERFACTUAL}}` after). Those decision counts are
  properties of the uncalibrated prototype, not evidence of System One quality.
- The mutation probe changes future documents, future notes (including the
  current step's `new_notes`), final thesis status, future theses, later
  actions, `meta` and every `label`, then confirms all {{RECORDS}} snapshots and
  hashes are unchanged.
- The record, counterfactual and set hashes are stable; the same `run.sh` from
  a clean task folder rebuilds the same files.

## 4. What did not work

- An earlier replay draft computed features from the in-memory view's original
  dict order while storing a canonical-JSON snapshot. Replay then loaded sorted
  keys, and a last-bit float difference in `drift_out_of_band_weight` broke
  exact equality on part of that draft's records. The entry point does not
  generate or verify a count for that historical draft, so this report states
  the failure qualitatively and makes no numeric claim about it. The run was
  also intermittently red across processes because T03 iterates Python sets.
  Fixed by canonical-round-tripping the snapshot before feature extraction and
  pinning sorted-key summation in the local wrapper. The failed draft is not in
  the final numbers.
- The first attribution draft assigned each group's first feature name rather
  than the actual group top signal. That was wrong; the record now uses the
  scorer's real `group_top_signals`.
- No System One reader, calibration, conformal fit or product evaluation was
  run. Those components are marked `not_run` rather than filled with a
  plausible version or score.
- The sample is only unshifted `data/ref_v21`. No shifted or held-out result is
  claimed.

## 5. Judgement calls

- **Feature contract: reuse the passed T03 code features.**
  - *Alternatives:* a task-local minimal signal extractor; a T15 reader or
    decision model over rendered text; a T14b proof-graph signal set.
  - *Why it wins here:* T03 is causal, deterministic, CPU-only, already passed
    review, and gives {{FEATURES}} named, groupable signals with no API, GPU,
    network or model download. A text reader would add cost, latency and
    nondeterminism to a replay contract; a minimal extractor would duplicate a
    passed artifact.
  - *What would flip it:* a T03 contract change, or a requirement that audit
    records carry reader-level or proof-level signals. Then the feature
    contract and its version field must change together.
- **Scorer: fixed noisy-or over saturated group maxima.**
  - *Alternatives:* train a logistic scorer on labels (leakage and fitting,
    rejected by the brief); use a reader or decision model; use a calibrated
    T33/T15 model.
  - *Why it wins here:* the brief needs a same-scorer before/after
    counterfactual, not a quality claim. A fixed rule is label-free,
    deterministic, debuggable and trivially replayable. A learned scorer would
    need training data, a fit version and a separate calibration contract.
  - *What would flip it:* a requirement for calibrated production decisions,
    at which point the calibrated model, its training-data hash and its
    calibration split must all become versioned record fields.
- **Sample: seed `{{SEED}}`, {{EPISODES_PER_FILE}} episodes per family, fixed
  action indices.**
  - *Alternatives:* a global random 100-action draw; all episodes; stratify by
    planted cause after reading labels.
  - *Why it wins here:* it covers all {{FAMILIES}} unshifted families, gives
    {{EPISODES}} episodes and {{RECORDS}} actions, is reproducible from the
    seed, and never reads a label to choose a sample. A label-stratified sample
    would be selection on evaluation-only data.
  - *What would flip it:* a requirement for a specific cause mix or for
    shifted-world coverage. That needs a new documented seed and a new sample
    size.
- **Deterministic wrapper around T03 set aggregations.**
  - *Alternatives:* export `PYTHONHASHSEED=0` for the whole entry point; store
    only the feature map and not replay from the snapshot; accept tiny
    non-reproducible float differences.
  - *Why it wins here:* exact replay must not depend on an environment
    variable, and the feature map must be reproducible from the snapshot. The
    wrapper sorts the same keys and sums the same terms in a fixed order.
  - *What would flip it:* an upstream T03 change that makes its aggregations
    order-independent, after which the wrapper can be removed.
- **Counterfactual signal: remove the top saturated signal.**
  - *Alternatives:* remove a random nonzero signal; remove every nonzero
    signal one at a time; choose the signal with the largest risk delta by
    searching the whole feature map.
  - *Why it wins here:* it is deterministic, always nonzero for this sample,
    names one cause, and needs no extra search or fitting. Searching for the
    largest delta would make the counterfactual choice depend on the scorer's
    response, which is harder to audit.
  - *What would flip it:* a requirement that the counterfactual target a
    planted cause or a specific provenance node. Then the removed signal
    should be chosen from the record's cause pointers, not from the score.
- **Storage: gzip-compressed canonical JSONL.**
  - *Alternatives:* uncompressed JSONL; one JSON file per record; a database.
  - *Why it wins here:* the snapshot file fits under the 5 MB task-folder
    limit when compressed (see `records_file_bytes` in Section 3) and would
    exceed it uncompressed. Gzip with `mtime=0` is deterministic and keeps the
    full snapshot. A database is unnecessary for a preflight.
  - *What would flip it:* a reviewer need to inspect records without
    decompressing, or a much smaller sample.

## 6. Loopholes I checked

- **Future leakage.** A test mutates future documents (text, publisher, trust,
  kind, facts, hash, plus a new future document), future notes (including the
  current step's `new_notes` and a new future note), final thesis status,
  future theses, later actions, `meta` and every label. All {{RECORDS}}
  snapshots and canonical hashes are unchanged.
- **Evaluation-only fields.** A recursive key walk over every stored snapshot
  finds no `meta`, `label` or `status` key; every document and note has
  `t <= action.t`; every thesis has `opened_t <= action.t` and no status.
- **Replay isolation.** `audit.replay_record` is exercised with
  `builtins.open` patched to raise, so replay cannot read the source episode or
  any data file.
- **Counterfactual provenance.** Each counterfactual is checked to differ from
  the original feature map in exactly one key, to keep the same versions and
  sample identity, and to reproduce both before and after outputs with the
  same scorer. `refit` is explicitly `not_run`.
- **Selection and seeds.** The episode draw is seeded and the action indices
  are fixed before any record is built. No label, held-out file or shifted file
  is used to select the sample.
- **Hashes.** The input, feature map and output hashes are canonical SHA-256
  over sorted, compact JSON. The record, counterfactual and record-set file
  hashes are stable on rebuild.
- **Artifacts and secrets.** `verify_report.py` fails on a file over 5 MB, an
  absolute user-home path, an unfilled report placeholder, and on any report
  value that does not match the generated summary. No key, password, token,
  email or home path is written or printed.
- **Report generation.** `bash run.sh` renders `REPORT.md` from
  `REPORT_TEMPLATE.md` and the freshly written `run_summary.json` before it
  checks the report, so a missing or deleted report is recreated and every
  results value, including the narrative counts, comes from the current run.
- **Isolation.** Only `data/ref_v21` is read; no `work/T02*`, `work/T06`,
  `work/T16` or `data/heldout*` is opened. No git command is run.

## 7. Open risks

- The feature and scorer contracts are pinned to the T03 file hash and the
  local prototype constants. An upstream T03 change makes old records fail the
  version check loudly rather than replay silently wrong.
- The prototype noisy-or is not calibrated. The
  {{DECISIONS_HOLD_ORIGINAL}}/{{RECORDS}} hold rate and the
  {{DECISION_CHANGES}} decision flips are properties of this fixture, not
  evidence of detection quality, false-hold rates or owner preference.
- The sample is one unshifted reference corpus. Nothing here estimates
  generalization to shifted text, held-out worlds, real documents, other
  owners or the product.
- Attribution is group-level. A production audit record should carry
  claim-level and proof-level pointers; this preflight only proves the pointer
  contract can be stored and replayed.
- The counterfactual removes the top scored signal, not necessarily the planted
  cause. It proves one-cause provenance and reproducible before/after outputs,
  not that the removed signal is the true explanation.
- Full snapshots contain portfolio and document content. This preflight writes
  them to a task-local gzip file with no secrets; a production store still
  needs access control, retention and encryption.
- The deterministic wrapper relies on T03's private helper names. If those
  names move, the version check or import fails rather than producing a
  different but plausible record.
- The report narrative lives in a hand-maintained template. Results values and
  the main narrative counts are placeholders rendered from the summary, but a
  newly added prose number that is not made a placeholder would not be checked
  automatically. The template is reviewed with the code.

## 8. Round 2 changes

The reviewer returned `VERDICT: REVISE` with one required fix.

- **Fixed: ungenerated historical drift count.** Section 4 had claimed a
  specific count of drift records from an earlier replay attempt. The current entry
  point neither generates nor verifies that historical count, so it violated
  Policy hard rule 5. I removed the number and now describe the failure
  qualitatively, stating explicitly that no count is reported because the
  entry point did not produce one. The qualitative lesson (set-order /
  last-bit float drift, fixed by canonical round-tripping and sorted-key
  summation) is retained.
- **Not changed: no reproduction of the historical count.** The reviewer
  allowed either removing the claim or making it reproducible. Reproducing a
  nondeterministic historical failure would require running an intentionally
  unfixed code path in a separate process with varying `PYTHONHASHSEED`; that
  would add a new, unrequested measurement surface to a contract preflight and
  cannot guarantee the same count on another host. Removal is the defensible
  option, and the failed draft remains out of the final numbers.
- **Re-ran everything.** `bash run.sh` was run again from `work/T38/`. Sample,
  record/counterfactual/set hashes, replay and counterfactual match counts,
  mutation counts, and the test count all reproduced exactly as in Section 3.
  No model, sample, seed, scorer, version field or pass-bar logic changed.
- **Not changed: report checker breadth.** The reviewer noted that
  `verify_report.py` checks required values by substring presence and does not
  reject every possible stale numeric claim. I did not add a general numeric
  linter, because a bare-integer scan would also flag the seed, action indices,
  hash digits and the pass-bar constants. Instead I removed the one stale
  claim the reviewer identified; this is recorded here as a residual risk.

## 9. Round 3 changes

The round 2 reviewer returned `VERDICT: REVISE` with one required fix; there is
no `SOL_ADVICE.md`.

- **Fixed: `run.sh` now writes the report.** `verify_report.py` renders
  `REPORT.md` from `REPORT_TEMPLATE.md` and the freshly written
  `run_summary.json` before it checks anything. The generated Results block,
  the prototype-only scope, and the main narrative counts are substituted from
  the current summary, so the entry point no longer reads a pre-existing,
  hand-maintained report and cannot leave a stale generated value behind.
- **Checked the no-preexisting-report case.** I moved the existing `REPORT.md`
  out of the task folder and ran `bash run.sh`; it recreated `REPORT.md` and
  passed the report check, then I restored nothing because the regenerated file
  is the deliverable. A leftover unfilled template placeholder now fails the
  run loudly, so a missing template value cannot silently ship.
- **Not changed: scorer, sample, seed, versions, record/counterfactual
  format.** These were already accepted by the reviewer and are unrelated to
  the required fix. No number changed; the record, counterfactual and
  record-set hashes and all match counts are unchanged.
- **Not changed: an unrestricted numeric linter over arbitrary prose.** The
  report is now generated from a template whose reported values are
  placeholders, so stale results numbers cannot arise from the run. A bare
  integer scan would still flag the seed, action indices, hash digits and
  pass-bar constants, so the template remains the reviewed source for prose
  and is listed as a residual risk in Section 7.
- **Re-ran everything** from `work/T38/`; `bash run.sh` builds the records,
  replays them, rebuilds the report, runs all tests, and passes the report and
  artifact checks.
