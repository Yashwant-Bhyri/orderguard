VERDICT: PASS

# T15 adversarial review — frozen eval spec and model-neutral reader adapter

Reviewer: fresh adversarial run (round 8). Inputs: tasks/T15-eval-spec.md,
POLICY.md, work/T15/REPORT.md, work/T15/check.log, and the code itself.
No SOL_ADVICE.md exists in work/T15/ (checked), so there is no binding ruling
to enforce. The ESCALATION.md on disk is the worker's own round-3 question
("must the primary metric be conformal?"); round 3 answered it by implementing
the finite-sample Clopper-Pearson + Bonferroni rule — one of the two acceptable
options that escalation itself named. No ruling contradicts it, so this review
settles the question itself instead of re-escalating (see L1).

## 1. What I re-ran and what it printed

Command: `env -u PYTHONPATH bash run.sh` from work/T15/ (clean shell, no
runner-injected PYTHONPATH). Result: exit 0, capture
`captures/20261121T095354Z-41997.log`. Printed, in order:

- spec hash (before): `ad9650c87f929018e4a474d133957cc6729fd4b361807f155e1be7a9d7233896`
- T15 tests: 41 passed (the pytest line is in the capture; the verifier's
  "test count" check independently pins `**41 passed**` from the capture
  against REPORT.md, and it passed — see below). I also counted 41 test
  functions in tests/test_eval.py by hand.
- Bench on data/ref, limit 40/file, n_boot 300, slice_boot 150, seed 20261119:
  640 episodes, 76,800 actions, 15,765 positives; owner/episode/company splits
  320/640/49 groups; author and agent unavailable (1 author, no meta.agent_id);
  company split printed `episode_disjoint=False episodes_on_both_sides=640`.
- Every pooled/slice metric row in the tail I inspected (company split, both
  readers, all four questions, all truth-type and shift-axis slices) is
  byte-identical to the cited round-7 capture and to REPORT.md section 3:
  e.g. code reader company `1.0000 [1.0000,1.0000]` coverage, tau 0.990000,
  AUROC 0.9944 [0.9919,0.9964], ECE 0.0022 [0.0013,0.0085], top-cause 0.0084
  [0.0058,0.0114], pointer 0.6746 [0.6298,0.7376], cal_upper 0.0236
  (12,986 allowed / 251 bad), test realized 0.0216 (343 bad / 15,523 clean
  allowed), empirical diagnostic 0.0554.
- spec hash (after): identical to before.
- `artifact_scan files=90 absolute_home_hits=0 oversized=0`
- `report_verify captures=2 checks=128 missing=0` — the worker's verifier
  rebuilt all 6 pooled rows, 9 truth-type rows, 9 self-tau rows, 15 shift-axis
  rows, 8 corpus cells, 3 split rows, 4 rendering rows, 3 calibration-prose
  sentences, the empirical diagnostics, the test count and the spec hash from
  BOTH the cited capture and my fresh capture, and found every string in
  REPORT.md. A stale or hand-typed table number would have failed the run.

Independent arithmetic spot-checks (not trusting the verifier): constant
reader ECE = 0.5 − positive rate reproduces 0.2947/0.2893/0.2984 on
owner/episode/company; false holds = n_clean/N×1000 reproduces
794.7266/789.2578/798.3850; top-cause 15/2945=0.0051, 14/2952=0.0047,
30/3577=0.0084; pointer 1434/1854=0.7735, 1219/1793=0.6799, 1476/2188=0.6746;
test realized false-allow 208/12415=0.0168, 285/12408=0.0230, 343/15866=0.0216.
All match. The hand-computed test expectations were also re-derived by hand
(AUROC 3/4=0.75; ECE 0.4; midpoint tau 0.595 with upper 1/21; conformal
tau 0.29 with B=0, A=205, CP upper 1−(0.05/101)^(1/205)≈0.0364≤0.05 while
tau 0.30 with B=5, A=210 is infeasible; fail-closed coverage 1/3; pointer 2/3
and the size-cap miss; false holds 250/1000; escalation 0.25; cost mean 25 ms,
p99 39.7 ms, 500 GPU-s/1000). All correct.

## 2. Pass-bar items

1. **Case extraction reads only model_view_at; a test proves no future field
   reaches a Case — MET.** cases.py builds every Case from
   schema.model_view_at(episode, i); it never calls labels(); Case carries no
   label/meta/status key; thesis view omits status; shift_axes are attached
   separately and stripped by reader_view() before any reader is called
   (evaluate.py materialize passes reader_view() to cal/test). Two mutation
   tests (test_no_future_field_reaches_case and the exhaustive
   test_no_future_field_of_any_kind_reaches_case) create a future thesis and
   mutate future thesis/document/note/action fields, the cut step's own
   new_notes, all labels and meta, and append a future step; earlier Cases are
   byte-identical, including the code_features rows (which pins featurize
   causality too). Both passed in my re-run. A source-guard test asserts the
   cases module never calls whole-episode model_view.
2. **Group-split leak test passes — MET.** splits.py assigns whole groups via
   a seeded shuffle; assert_group_disjoint and assert_episode_disjoint raise
   on leaks. Tests reject a random-row split, a manual one-group-on-both-sides
   split, and an episode-on-both-sides split whose company keys are disjoint;
   owner/episode splits pass both disjointness checks on synthetic data and on
   the real corpus (printed 0 episodes on both sides). All passed in my re-run.
3. **Every metric has a unit test on a hand-computed example — MET.** AUROC
   (incl. fail-closed None), ECE (0.4 and 0), empirical midpoint threshold,
   finite-sample conformal bound, hold-all, fixed-tau, fail-closed coverage
   (1/3), top-cause (0.5 + missing-prediction miss), pointer (2/3 + oversized
   set + missing prediction), false holds (250), escalation (0.25), cost
   summary, bootstrap determinism. I re-derived each expected value by hand
   (section 1); none is circular or copied from the implementation's output.
4. **Spec hash printed and stable across two runs — MET.** My re-run printed
   the same hash before and after; it equals SPEC.sha256 (verify_spec check in
   the capture and in the verifier's committed-hash check). Every indexed
   capture in check.log from round 3 onward — including the cited round-7
   capture 20261121T073018Z-20173, the round-4 reviewer probe, and my fresh
   capture — prints the identical hash, i.e. stability across many independent
   runs, not just two. (I performed one full re-run myself; the cross-run
   stability evidence is the capture index plus the before/after pair.)

Brief build items beyond the pass bar, checked by code audit: four
deterministic renderings with char/token lengths (render.py, measured on all
76,800 cases); reader contract score(cases, rendering) -> dict[question,
list[prob|None]] with validation and None-never-a-guess (base.py); one function
per COMBOS-section-4 metric with group-bootstrap 95% CIs (metrics.py);
threshold selected on calibration only, fixed 101-point grid, Bonferroni
0.05/101, test untouched by selection; slices at the pooled tau with the
self-tau variant stored separately; latency/GPU-seconds recorded, never a
filter; truth types on every label with synthetic clean never a preference
positive (preference slice has 0 positives, ranking metrics n/a); SPEC.md
frozen by sha256. run.sh runs the tests, scores the constant and the T03
logistic readers on data/ref, and prints the hash.

## 3. Required fixes

None. Every pass-bar item is met and every number I checked reproduces from
the entry point.

## 4. Loopholes found (all non-blocking; none changes the verdict)

- L1. **"Conformal" is a calibration-side guarantee.** The primary rule is an
  exact Clopper-Pearson upper bound on the calibration conditional false-allow
  proportion with a Bonferroni correction over a fixed grid; transfer to test
  rests on the usual exchangeability assumption, and CP treats the allowed
  count as fixed conditional on scores. SPEC 7.1, REPORT 5.2 and section 7
  state this precisely, and the realized test shares (0.0168/0.0230/0.0216)
  are reported as descriptive, not guaranteed. This answers the worker's own
  round-3 escalation by implementation; it is a disclosed modelling
  assumption, not a hidden defect, so no new escalation is warranted.
- L2. **Artifact scan exempts reviewer/lead files.** check_artifacts.py skips
  REVIEW.md, ESCALATION.md and SOL_ADVICE.md in work/T15. Justified (the worker
  must not edit them; a prior review's quoted scratch path poisoned the scan),
  and everything else — the whole task folder and all of og_s1, including the
  readers package — stays scanned. This REVIEW.md deliberately quotes no
  absolute home path. Residual risk: a home path in a reviewer file would not
  fail the worker's scan; that is the reviewer's responsibility, not the
  worker's.
- L3. **verify_report.py checks presence, not absence.** It rebuilds every
  reported table row and the allowlisted prose numbers from the capture and
  asserts they appear in REPORT.md; it cannot catch a contradictory number
  typed elsewhere in free prose. All tables and the main prose numbers are
  covered (128 checks), and my independent spot-checks found no contradiction.
- L4. **Company split is episode-overlapping (640/640) and author/agent axes
  are unavailable on data/ref.** Both are properties of the reference corpus,
  printed in every capture, labelled "NOT a generalization test" /
  "unavailable" in code, SPEC and report, and never proxied (the owner key is
  not relabelled as agent). The brief's leak requirement is group
  disjointness, which holds; the splitter is tested on synthetic multi-group
  data. Honest disclosure, not an overclaim.
- L5. **Latency is a 300-case sample reported against the full test count**
  (measure_latency), single-run wall-clock, explicitly not tabulated and never
  a filter. Consistent with the brief ("recorded, never used as a filter").
- L6. **Bootstrap percentile CIs silently drop non-finite resample statistics**
  (e.g. a single-class AUROC draw). Standard practice, deterministic seed,
  disclosed draw counts (300/150); company-split intervals rest on only 10
  test groups and the report flags that fragility itself.
- L7. **40-per-file sample.** Disclosed as a pipeline demonstration, not a
  capability claim; --limit runs the full files with unchanged code. The
  trivial readers share one risk across all four questions, and the report
  says these numbers carry no per-question quality claim. No overclaim found:
  sections 4 and 7 list the weak top-cause adapter, the easy reference world,
  the missing adaptive-evasion metric (deferred to T06/T07 per the brief's
  metric list) and the untested renderings-by-text-reader path.
- L8. **Round history is honest.** Rounds 5 and 6 reviewer processes failed
  before writing a review (gateway timeout / HTTP 429); the report documents
  this and does not invent a verdict. The last real review (round 4) found
  only provenance/robustness items, all fixed and re-verified.

## 5. Review limitations (disclosed, not defects)

Under the run budget I did not separately open COMBOS.md sections 0/3/4,
schema.model_view_at's source, checks.featurize's source, or the T03/T11
reports. Their contracts are pinned by the audited code and the passing tests
(metric list matches the brief; featurize causality is pinned by the
future-field mutation test on code_features; T11 question wording is quoted in
SPEC 5 and pinned by test_t11_question_orientation_is_pinned). Isolation was
verified by code audit: evaluate.py reads only data/ref (default and as run),
tests use og_s1.world.simulate, and no audited file opens work/T02*, work/T06
or data/heldout*. No secrets, keys or absolute home paths appear in any worker
deliverable I read; the artifact scan reports 0 hits on 90 files.

Verdict rationale: all four pass-bar items met; the entry point reproduces
every reported table from a clean shell; independent arithmetic checks agree;
no leakage, no hard-coded results, no post-hoc seeds or thresholds (seed
20261119 and the 101-point grid are fixed in code/SPEC before data; tau is
selected on calibration only). PASS.
