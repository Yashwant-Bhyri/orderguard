VERDICT: PASS

Adversarial review of T12 (experiment X4, owner adaptation). Read the brief
(tasks/T12-owner-adaptation.md), POLICY.md, work/T12/REPORT.md and check.log.
No SOL_ADVICE.md exists in work/T12, so there is no binding ruling to check
against. I re-ran the entry point myself and audited the code; I did not edit
any worker code. The submitted REPORT.md / results.json / check.log / npz were
backed up before the re-run and restored byte-identical afterwards, so the
folder is exactly as submitted plus this review.

## What I re-ran and what it printed

- `bash run.sh` from work/T12 (captured run 20261120T230952Z). It ran the 12
  contract tests (`Ran 12 tests ... OK`), then owner_lab.py, then
  build_report.py. Experiment runtime ~613 s. No traceback; entry point exited
  clean.
- I diffed the regenerated outputs against the submitted ones:
  - results.json is BIT-IDENTICAL after excluding only meta.runtime_seconds,
    aggregator.fit_seconds and the sampled latency_ms block (0 differing
    leaves). Every AUROC, ECE, bootstrap CI, kill delta, label-count-to-90%,
    owner positive count, split-provenance count, learning-curve point and
    equal-label AUROC reproduces exactly from my independent run.
  - REPORT.md differs ONLY in documented volatile fields: the runtime line
    (10.20 -> 10.16 min), the aggregator fit-seconds cell (31.30 -> 30.44), and
    the sampled CPU latency p50/p99/mean columns (no-adaptation, offset,
    conformal, local surrogate). The TabICL latency rows are unchanged (cached
    GPU artifact). Every metric cell is byte-identical, so no number is
    hand-typed; the report is rendered from results.json by build_report.py.
    This matches the worker's own reproducibility claim in §9, which excludes
    exactly these sampled fields.
- Kill delta reproduced: heldout_delta_equal10_guarded = -0.002110039328184099,
  keep = False, verdict "DROP the in-context learner (TabICL, commercially
  licensed) (X4 kill criterion)". Bootstrap CI [-0.0068, 0.0021],
  P(delta < 0.03) = 1.000. Surrogate equal-10 delta -0.0275.
- Integrity chain verified independently (numpy, from the npz arrays):
  - recomputed TabICL input content fingerprint =
    cff15d7bd4a62ff13a21d59dfe819b905d3d166ad16c42a72fa9c7ff3742144a (matches
    report §3.1 and the audit block);
  - tabicl_preds.npz SHA-256 =
    2fdbfc4f51d7224fd51d2f841eb1c05d77768bbc01ee6b4edb8ae5a79a62b2d8 (matches
    report); artifact meta.input_fingerprint equals the recomputed fingerprint;
    preds shape (50, 5, 4800), all finite, owner order matches the input;
  - tabicl_input.npz keys are features/labels/global_risk/logit/owner_ids/
    owner_splits/contexts/context_labels only — NO reference label, cause, meta
    or owner preference parameters. owner_splits is exported but tabicl_host.py
    never loads it, so the host cannot tune on the split.
  - owner_lab.py SHA-256 = 94609fad...247eb equals the audit code_sha256 and the
    actual file; tabicl_host.py SHA-256 = 3c85a53e...ca2c1 matches the audit.

## Pass-bar items

1. Owner generator seeded; held-out owner types truly unseen — MET.
   Seeds are fixed constants (split 20261120; owner, pool-permutation and
   bootstrap 20261122). TRAIN_TYPES (8) and HELDOUT_TYPES (2:
   claim_support_strict, instrument_cap_aversion) are disjoint; _check_owner_split
   asserts disjointness and the 40/10 counts before any fit; a contract test
   covers the registries. Owner labels are drawn from per-owner seeded RNGs.

2. Every number reproduces from run.sh — MET.
   results.json reproduces bit-exact (all metrics); REPORT.md metric cells are
   byte-identical. Only sampled wall-clock latency / runtime / fit-seconds vary,
   which §3.8 and §9 explicitly document as sampled and load-dependent. No
   hand-typed or hard-coded result: build_report.py renders every table from
   results.json, confirmed by the diff.

3. Kill criterion applied; verdict stated plainly — MET.
   ARCHITECTURE.md X4 is quoted verbatim ("Drop the in-context learner if it
   does not beat the offset by 0.03 AUROC at k = 10"). Code: keep = (TabICL
   equal-budget k=10 guarded held-out delta >= 0.03). Delta -0.0021 -> DROP,
   stated plainly. The verdict is robust to the criterion's ambiguities: vs the
   20-label offset -0.0040; unguarded -0.0862; train equal-10 +0.0070 — all
   below 0.03, so no reading flips it.

## Brief-specific guards the reviewer must check

- Causal input (model_view_at only) — MET. og_s1/checks.py featurize builds each
  row from model_view_at(episode, i) (checks.py:738); build_action_pool takes
  sector/side/notional from model_view_at and the ICL view from causal feature
  columns + the aggregator logit. model_view_at (schema.py:372) strips meta and
  labels, gates documents/notes/theses by action time, and drops thesis status.
- No label/meta leakage into methods — MET. Methods receive only the owner's
  past labels, the causal feature matrix, the logit and global risk. meta,
  label.y and label.cause are read only by the owner generator and the scorer.
  The TabICL export carries no reference label, meta or owner parameters.
- No future-action leakage in the in-context scaler — MET. icl_predict refits
  mean/scale on features[:n_labels] (the past prefix); a contract test shuffles
  future rows and asserts earlier predictions are unchanged.
- No test-set peeking / held-out tuning — MET. Aggregator fit on train,
  calibrated on calibration; owner pool drawn from the clean round-2 test split
  that excludes T04's inspected round-1 keys (test overlap 0, pool overlap 0;
  reuse in train/cal 240/80 disclosed). Shrinkage tau and the common calibration
  are fitted on training owners only. The two development passes are disclosed
  void; the final owner/permutation/bootstrap seeds are constants fixed before
  the final run, and the audit block makes the configuration checkable per run.
- Isolation — MET. No code path opens data/heldout*, work/T02* or work/T06. The
  worker disclosed a top-level ls of data/ and work/ that showed directory names
  only; nothing inside them was listed or read.
- Secrets / absolute home paths — MET. Scan of task-folder text files found no
  key, token, password or /Users path (the only match is run.sh's own scrub
  regex). run.sh redacts home paths from check.log. tabpfn_blocker.txt quotes a
  placeholder, not a real token.
- Disk / report form — MET. Task folder 4.5 MB (< 5 MB). REPORT.md has sections
  1-7 in the required order; each major judgement call (§5.1-5.12) records the
  choice, >=2 real alternatives, why it wins, and what would flip it.

## Required fixes

None. Every pass-bar item is met and every metric reproduces bit-exact from an
independent re-run.

## Loopholes and weaknesses found (non-blocking; most are disclosed by the worker)

1. "Labels to 90% of best AUROC" mixes populations: the target comes from the
   post-20-label population while early curve points are scored on actions[n:].
   On held-out owners the target (0.7710) is below the no-adaptation baseline
   (0.8329), so the count is a floor, not evidence of learning. The report flags
   this explicitly and says to read it next to AUROC. Defensible given the
   brief's ambiguous metric, but it is a fragile summary number.
2. TabPFN-2.5 (the architecture's first-named in-context candidate) was not run:
   tabpfn_probe.py + tabpfn_blocker.txt show a verified TabPFNLicenseError
   credential gate (a POLICY dire situation the worker cannot resolve). The
   verdict is honestly scoped to TabICL and the report says it cannot be read as
   "TabPFN would lose". The brief's "also try a commercially licensed in-context
   learner if one runs" is satisfied by TabICL (BSD-3-Clause), so this is not a
   pass-bar gap; it remains an open risk.
3. Only 10 held-out owners across 2 types -> wide owner-bootstrap CI. The DROP
   is not knife-edge here (the whole CI is below 0.03), but the held-out sample
   is narrow; a larger owner set could move the gap size.
4. The TabICL predictions are a cached GPU artifact. A reviewer can verify every
   reported number (done) but cannot regenerate the 250 fits without one A6000;
   the code, exact command and content fingerprint are provided, and run.sh
   refuses a stale artifact. Acceptable per the brief's host-for-heavy-work rule.
5. Several owner strictness thresholds are quantiles of the shared action pool's
   features (never its labels). This is a generator-design choice that makes
   synthetic strictness meaningful on the reviewed stream; disclosed in §7. No
   method sees the parameters or quantiles.
6. check.log contains interleaved duplicate capture blocks from concurrent
   runner invocations of run.sh. The last block is internally consistent and
   matches REPORT.md; this is a runner artifact, not a worker defect.
7. The cached npz artifacts (4.0 MB preds + 0.15 MB input) live in the task
   folder rather than data/. They are under the 5 MB hard limit and are needed
   for the entry point to reproduce; disclosed. Minor policy-style note.
8. Latency excludes the precomputed aggregator forward pass and is not a
   same-machine comparison (CPU arms on the Mac, TabICL on one A6000); §3.8
   states this and gives both the cold per-decision refit (~450 ms) and the
   batched amortised figure (0.190 ms, verified in the artifact meta).

## Conclusion

Every pass-bar item is met. Every metric number reproduces bit-exact from my
independent `bash run.sh`; the only non-reproducing fields are sampled wall-clock
timings the report explicitly documents as such. The causal-input and leakage
guards are verified in the code (model_view_at throughout, no meta/label into
methods, past-prefix scaler, clean test split, train-only tuning). The X4 kill
criterion is applied exactly and the DROP verdict is plain, scoped and robust
across readings. No overclaim, hard-coded result, isolation breach, secret or
home path found. PASS.
