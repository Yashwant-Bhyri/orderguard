# T12 — Owner adaptation (experiment X4)

## 1. What I built

A seeded owner-adaptation experiment on top of the T04 aggregator.

- `owner_lab.py` indexes the unshifted reference corpus, reproduces the T04
  round-2 per-family episode split (seed 20261120, with the
  round-1 inspected test keys, seed 20261119, excluded
  from test exactly as T04 round 2 does), fits a monotone
  boosted-tree aggregator on the train split, and calibrates it on the
  calibration split.  It then writes 50 simulated owners with hidden
  preference functions in code: 40 training owners across eight preference
  types and 10 held-out owners across two types that never appear in training.
- Each owner reviews a seeded permutation of actions from the reference test
  split.  The first 20 decisions are the adaptation
  context; every later action is scored.  The same action stream is used for
  every owner, so paired differences come from preferences, not from a
  different action sample.
- Methods: no adaptation; a per-owner random intercept with partial pooling
  (hierarchical logistic on the aggregator logit, with the shrinkage and the
  common calibration fitted on training owners only); the **named** in-context
  tabular learner, TabICL 2.2.0 (BSD-3-Clause, checkpoint
  `tabicl-classifier-v2-20260212.ckpt`), at
  k = 5, 10, 20, with the owner's last k
  decisions as context; a local L2-logistic in-context **surrogate** at the
  same k values, kept as a cheap licensed cross-check; and per-owner
  split-conformal recalibration only.  TabPFN-2.5 was attempted and is
  blocked by a licence/API-token gate (see §4).
- The TabICL fit is the only heavy step.  The Mac exports the causal features
  and owner labels (`tabicl_input.npz`), `tabicl_host.py` runs TabICL once on
  one GPU of the university host and writes per-owner predictions
  (`tabicl_preds.npz`), and `owner_lab.py` scores those cached predictions
  with exactly the same metrics, guard and bootstrap as every other arm.  The
  artifact is checked against a content fingerprint of the exported arrays on
  every run, so it cannot silently drift from the pool.
- Every method is scored with the tighten-only guard
  `max(global_risk, adapted_risk)` and, as a reported diagnostic, without it.
- `test_owner_lab.py` checks the type registries, the guard, conformal
  monotonicity, offset monotonicity, label reproducibility, the one-class
  fallback, the inspected-test exclusion, the TabICL artifact contract, and
  that the in-context learner's scaling cannot see future actions.  `run.sh`
  fails if a test fails.
- `build_report.py` renders this report from `results.json`; no metric is
  hand-typed.

Leakage guard: every feature row and every method input is built from
`og_s1.schema.model_view_at(episode, i)`.  `meta`, the reference `label`, and
the reference `cause` are read only by the owner generator and the scorer.
The adaptation methods never see them.

## 2. How to re-run (one command)

From the repository root:

```
bash research/system_one/work/T12/run.sh
```

From `research/system_one/work/T12/`, `bash run.sh` is equivalent.  The script
runs the contract tests, then `owner_lab.py`, then `build_report.py`, and
appends the whole capture to `check.log`; the capture opens with a self-audit
JSON block naming every seed, constant and code/artifact hash.  In this run the
experiment script took **10.20 minutes**; the
entry point also runs the contract tests and renders this report.  The captured
block for this report is the last `captured run` block in `check.log`.

To regenerate the only non-CPU artifact (the TabICL predictions), from
`research/system_one/work/T12/`:

```
../../.venv/bin/python owner_lab.py --export-tabicl-input
scp tabicl_host.py tabicl_input.npz wilson-gpu:$W/inputs/T12/
ssh wilson-gpu "cd $W && ORDERGUARD_TIMEOUT_SECONDS=1800 ./run_job.sh inputs/T12/tabicl_host.py --input inputs/T12/tabicl_input.npz --out outputs/T12/tabicl_preds.npz"
scp wilson-gpu:$W/outputs/T12/tabicl_preds.npz .
```

with `.venv` at the repo root and `$W` from `work/T09/HOWTO.md`.  The export
must use the same environment as `run.sh` (it pins `PYTHONHASHSEED` and the
thread pools, because the aggregator is only deterministic at one thread and
fixed hash seed).  The host needed `tabicl` 2.2.0 installed into `$W/venv`
(`pip install tabicl`); TabPFN was attempted first and is blocked as §4
records.  The content fingerprint and artifact hash are in the self-audit
block and §3.1; `run.sh` refuses to score a stale artifact
(content-fingerprint mismatch).

## 3. Results

### 3.1 Corpus, split and seeds

| Split | Episodes |
|---|---:|
| train (all unshifted) | 960 |
| calibration (all unshifted) | 320 |
| reference test (all unshifted) | 320 |
| train episodes actually used | 960 |
| calibration episodes actually used | 320 |
| owner-pool episodes | 40 |
| owner-pool actions | 4800 |

Split provenance: the round-1 split (seed 20261119)
is the test T04 inspected in round 1.  320
such episode keys exist; T12 excludes them from the test split, matching T04
round 2.  The resulting test split has
0 inspected keys, and the owner pool has
0 of its
40 episodes in the inspected set.  As in T04 round
2, the inspected episodes are not removed from train or calibration
(240 in train,
80 in calibration): that is reuse for
training, not test scoring.

Seeds and provenance: split 20261120, owner generator
20261122, action-pool permutation 20261122,
bootstrap 20261122 with 500 resamples.
Code SHA-256: `94609fad3084d03900f47e8257eada4e8bca5d25715184cd15fc21ceb25247eb`.  TabICL input content fingerprint:
`cff15d7bd4a62ff13a21d59dfe819b905d3d166ad16c42a72fa9c7ff3742144a` (the npz file hash varies with zip
timestamps, so the content hash is the tie); TabICL predictions SHA-256:
`2fdbfc4f51d7224fd51d2f841eb1c05d77768bbc01ee6b4edb8ae5a79a62b2d8` (tabicl
2.2.0, BSD 3-Clause License).
The predictor code that produced the artifact, `tabicl_host.py`, has SHA-256
`3c85a53e3eeacafb3bc5ff5f36f0f38a6feeb0931c8b11f931501ccf273ca2c1`.

### 3.2 Aggregator sanity

| Train episodes | Calibration episodes | Train actions | Calibration actions | Train AUROC | Calibration AUROC | Fit seconds |
|---:|---:|---:|---:|---:|---:|---:|
| 960 | 320 | 115200 | 38400 | 0.9969 | 0.9965 | 31.30 |

On the owner action pool the same aggregator scores reference labels at AUROC
**0.9965**.  The aggregator was never fitted
on the owner pool (that pool comes from the test split).

### 3.3 Simulated owners

| Split | Preference type | Owners | Mean owner positives | Min | Max |
|---|---|---:|---:|---:|---:|
| heldout | claim_support_strict | 5 | 1060.6 | 1045 | 1075 |
| heldout | instrument_cap_aversion | 5 | 1614.6 | 1469 | 1815 |
| train | concentration_aversion | 5 | 1304.8 | 1281 | 1334 |
| train | loose_drift | 5 | 973.2 | 955 | 991 |
| train | low_trust_aversion | 5 | 1591.4 | 1156 | 2230 |
| train | sector_dislike | 5 | 1232.0 | 1218 | 1244 |
| train | side_bias | 5 | 2588.2 | 2443 | 2735 |
| train | size_cap | 5 | 1855.8 | 1572 | 2215 |
| train | turnover_aversion | 5 | 1333.4 | 1197 | 1474 |
| train | unsigned_note_aversion | 5 | 1049.8 | 1037 | 1073 |

The held-out type registry is `claim_support_strict, instrument_cap_aversion`; it is
disjoint from the training registry
`sector_dislike, size_cap, unsigned_note_aversion, low_trust_aversion, turnover_aversion, concentration_aversion, side_bias, loose_drift`, and `owner_lab.py` asserts that
disjointness and the 40/10 owner counts before fitting anything.

### 3.4 X4 verdict

Criterion, quoted from `docs/vision/lab/ARCHITECTURE.md`:
“Drop the in-context learner if it does not beat the offset by 0.03 AUROC at
k = 10.”

**DROP the in-context learner (TabICL, commercially licensed) (X4 kill criterion).** The named learner's (TabICL) equal-label point delta at k = 10 is **-0.0021 AUROC** (owner-bootstrap 95% CI [-0.0068, 0.0021]; P(delta < 0.03) = 1.000). The criterion is not met.

For context, the k = 20 comparison (TabICL k = 20 minus the 20-label offset)
is **0.0047 AUROC**.  The X4 criterion is fixed at k = 10, so this
does not change the verdict; it is reported so the lead can see the curve.

Supporting kill numbers:

| Comparison | Held-out delta AUROC |
|---|---:|
| **TabICL** k = 10 minus offset with the same 10 labels (guarded, primary) | -0.0021 |
| TabICL k = 10 minus offset with 20 labels (guarded) | -0.0040 |
| TabICL k = 10 minus offset with the same 10 labels (unguarded) | -0.0862 |
| TabICL owner-bootstrap mean delta, guarded | -0.0022 |
| TabICL owner-bootstrap 95% CI, guarded | [-0.0068, 0.0021] |
| TabICL P(bootstrap delta < 0.03), guarded | 1.000 |
| Local surrogate k = 10 minus offset, same 10 labels (guarded) | -0.0275 |
| Local surrogate owner-bootstrap 95% CI, guarded | [-0.0399, -0.0129] |
| Local surrogate P(bootstrap delta < 0.03), guarded | 1.000 |

Because the criterion does not say which 10 labels, the primary row uses the
first 10 labels for both methods (the equal-budget comparison).  The table's
k = 10 row instead uses the last 10 of the first 20.  The offset-at-20
comparison is also reported.  The verdict is read on the primary row and the
secondary row is reported so the lead can see whether the ambiguity matters:
same-budget -0.0021, offset-at-20
-0.0040.

The tabulated `tabicl_k10` arm and the kill's primary arm differ only in which
ten decisions they see as context (last ten of the first twenty versus the
first ten), and both are scored against the offset at the same budget where
the comparison requires it.  The local surrogate is reported throughout as a
cheap cross-check; it is not the named arm and does not carry the verdict.

Practical reading for X4: the named in-context arm is dropped at the fixed
k = 10 comparison.  That is not the same as “the offset wins everywhere” and
the report does not claim it: at k = 5 TabICL's guarded held-out AUROC is
0.8567 and at k = 20 it is
0.8527, both above the
offset's 0.8480; at the
criterion's k = 10 it is
0.8440, below it.  The
kill rule is fixed at k = 10, so the verdict follows it, but the lead should
read the k = 5 and k = 20 rows as a signal that the arm is not uniformly
worse and that the 0.03 bar at k = 10 is doing real work.  For reference, no
adaptation is 0.8329 and
conformal 0.8316.  The
held-out triggers (claim-support failure and position ratio) are both in the
learners' tabular view, so the comparison is generous to the learners rather
than to the offset.

### 3.5 Main results (tighten-only guard on)

Each cell is `mean [owner-bootstrap 95% CI]`; AUROC and ECE are on the
owner's new actions (after the first 20 decisions).
“Labels to 90%” is the first label count at which that method's curve point
reaches 90% of the best final AUROC, where “final” means the post-20-label
population used by the table.  The curve points themselves are not all scored
on that population: the point at n labels is scored on `actions[n:]`, the
actions the owner had not yet decided on at that moment.  So the 90% target
comes from the post-20 population while the early curve points come from
larger, easier-to-differ populations; for the fixed-k in-context rows the
count is instead the smallest tested k that clears the target, otherwise
`>20`.  Latency is p50 / p99 milliseconds per decision.

| Method | Train AUROC | Held-out AUROC | Train ECE | Held-out ECE | Labels to 90% (train / held-out) | Latency p50 / p99 ms |
|---|---|---|---|---|---|---|
| No adaptation | 0.8028 [0.7723, 0.8392] | 0.8329 [0.7946, 0.8822] | 0.1383 [0.1061, 0.1732] | 0.1012 [0.0634, 0.1395] | 0 / 0 | 0.0001 / 0.0020 |
| Offset, partial pooling (20 labels) | 0.8676 [0.8491, 0.8799] | 0.8480 [0.7997, 0.8926] | 0.0419 [0.0353, 0.0588] | 0.0358 [0.0224, 0.0704] | 1 / 1 | 0.0283 / 0.0353 |
| Conformal only (20 labels) | 0.7973 [0.7639, 0.8377] | 0.8316 [0.7923, 0.8817] | 0.2401 [0.2145, 0.2664] | 0.2918 [0.2845, 0.3023] | 14 / 1 | 0.0027 / 0.0132 |
| TabICL, k = 5 | 0.8520 [0.8357, 0.8671] | 0.8567 [0.8354, 0.8865] | 0.1464 [0.1220, 0.1741] | 0.0912 [0.0537, 0.1283] | 5 / 5 | 440.6599 / 606.6848 |
| TabICL, k = 10 | 0.8676 [0.8516, 0.8827] | 0.8440 [0.8089, 0.8806] | 0.1491 [0.1249, 0.1756] | 0.0742 [0.0558, 0.1039] | 10 / 10 | 447.7232 / 531.2704 |
| TabICL, k = 20 | 0.8893 [0.8785, 0.8994] | 0.8527 [0.8204, 0.8889] | 0.0843 [0.0710, 0.0971] | 0.0797 [0.0496, 0.1151] | 20 / 20 | 458.4960 / 564.9162 |
| Local ICL surrogate, k = 5 | 0.8596 [0.8434, 0.8736] | 0.8252 [0.7900, 0.8715] | 0.1216 [0.0959, 0.1518] | 0.0282 [0.0264, 0.0626] | 5 / 5 | 0.6742 / 0.7130 |
| Local ICL surrogate, k = 10 | 0.8665 [0.8500, 0.8815] | 0.8374 [0.7881, 0.8824] | 0.1106 [0.0908, 0.1336] | 0.0389 [0.0299, 0.0738] | 10 / 10 | 0.6261 / 0.7346 |
| Local ICL surrogate, k = 20 | 0.8826 [0.8712, 0.8918] | 0.8229 [0.7691, 0.8775] | 0.0713 [0.0559, 0.0874] | 0.0427 [0.0288, 0.0768] | 20 / 20 | 0.6017 / 4.1125 |

The 90% threshold is close to the global baseline: 0.9 times the best final
held-out AUROC is 0.7710 against a
no-adaptation held-out AUROC of
0.8329 (training:
0.8004 against
0.8028).  On held-out owners the
target is below the baseline, so a label count for a method that stays near
the global score is a floor, not evidence that the method has learned a
preference.  It is reported because the brief asks for it, but it must be read
next to AUROC.

### 3.6 What the tighten-only guard costs

The guard is `max(global_risk, adapted_risk)`.  Removing it lets a method
loosen the global hold, which helps owners who tolerate some reference
failures and can hurt owners who are stricter than the reference.  The table
shows both variants on the held-out types.

| Method | Guarded AUROC | Unguarded AUROC | Guarded ECE | Unguarded ECE | Guarded minus unguarded AUROC |
|---|---|---|---|---|---|
| No adaptation | 0.8329 [0.7946, 0.8822] | 0.8329 [0.7946, 0.8822] | 0.1012 [0.0634, 0.1395] | 0.1012 [0.0634, 0.1395] | 0.0000 |
| Offset, partial pooling (20 labels) | 0.8480 [0.7997, 0.8926] | 0.8481 [0.7997, 0.8929] | 0.0358 [0.0224, 0.0704] | 0.0770 [0.0635, 0.1110] | -0.0001 |
| Conformal only (20 labels) | 0.8316 [0.7923, 0.8817] | 0.8236 [0.7859, 0.8709] | 0.2918 [0.2845, 0.3023] | 0.2804 [0.2731, 0.2909] | 0.0080 |
| TabICL, k = 5 | 0.8567 [0.8354, 0.8865] | 0.7900 [0.7786, 0.8067] | 0.0912 [0.0537, 0.1283] | 0.0633 [0.0622, 0.0725] | 0.0667 |
| TabICL, k = 10 | 0.8440 [0.8089, 0.8806] | 0.7964 [0.7607, 0.8415] | 0.0742 [0.0558, 0.1039] | 0.0516 [0.0492, 0.0686] | 0.0476 |
| TabICL, k = 20 | 0.8527 [0.8204, 0.8889] | 0.8218 [0.7924, 0.8603] | 0.0797 [0.0496, 0.1151] | 0.0941 [0.0604, 0.1327] | 0.0309 |
| Local ICL surrogate, k = 5 | 0.8252 [0.7900, 0.8715] | 0.7323 [0.7002, 0.7736] | 0.0282 [0.0264, 0.0626] | 0.1350 [0.1086, 0.1725] | 0.0929 |
| Local ICL surrogate, k = 10 | 0.8374 [0.7881, 0.8824] | 0.7288 [0.6918, 0.7866] | 0.0389 [0.0299, 0.0738] | 0.0989 [0.0672, 0.1399] | 0.1086 |
| Local ICL surrogate, k = 20 | 0.8229 [0.7691, 0.8775] | 0.7604 [0.7171, 0.8173] | 0.0427 [0.0288, 0.0768] | 0.1464 [0.1143, 0.1822] | 0.0624 |

### 3.7 Equal-label comparison (tighten-only guard on)

AUROC train / held-out at the same owner-label budget, with the same
tighten-only guard as §3.5.  The surrogate column uses all labels up to n
(growing context); the TabICL column uses the owner's first n labels as
context.  At each n every column is scored on the same `actions[n:]`, so the
comparison at n = 5 and n = 10 is budget-matched.  The unguarded cost at the
final k is in §3.6.

| Owner labels n | No adaptation (train / held-out) | Offset (train / held-out) | Conformal (train / held-out) | Local ICL surrogate (train / held-out) | TabICL (train / held-out) |
|---:|---|---|---|---|---|
| 5 | 0.8027 / 0.8330 | 0.8517 / 0.8330 | 0.7935 / 0.8304 | 0.8609 / 0.7788 | 0.8421 / 0.7966 |
| 10 | 0.8028 / 0.8330 | 0.8672 / 0.8330 | 0.7986 / 0.8300 | 0.8794 / 0.8056 | 0.8742 / 0.8309 |
| 20 | 0.8028 / 0.8329 | 0.8676 / 0.8480 | 0.7973 / 0.8316 | 0.8826 / 0.8229 | 0.8893 / 0.8527 |

### 3.8 Latency

Single-decision wall clock, including the owner-specific context update, but
**excluding the aggregator forward pass**: the global risk/logit is
precomputed once per action for every arm, so the “no adaptation” 0.0001 ms is
an array index, not a full decision.  Add the aggregator's own inference cost
(measured in T04) to these numbers for an end-to-end figure.  The CPU arms are
Mac, single-core, sampled; the TabICL rows are the GPU host's per-decision
refit plus one prediction on one A6000, so they are not a same-machine
comparison.  Latency is sampled and will vary with load.  TabICL's ~450 ms
figure is a **cold per-decision refit** (the whole in-context model loaded and
fit for one query); in a batched scoring pass the host measured
0.190 ms per
decision amortised, so the two numbers bracket the deployment choice.

| Method | Mean ms | p50 ms | p99 ms |
|---|---:|---:|---:|
| No adaptation | 0.0002 | 0.0001 | 0.0020 |
| Offset, partial pooling (20 labels) | 0.0287 | 0.0283 | 0.0353 |
| Conformal only (20 labels) | 0.0030 | 0.0027 | 0.0132 |
| TabICL, k = 5 | 449.1746 | 440.6599 | 606.6848 |
| TabICL, k = 10 | 448.6057 | 447.7232 | 531.2704 |
| TabICL, k = 20 | 460.6279 | 458.4960 | 564.9162 |
| Local ICL surrogate, k = 5 | 0.6426 | 0.6742 | 0.7130 |
| Local ICL surrogate, k = 10 | 0.6336 | 0.6261 | 0.7346 |
| Local ICL surrogate, k = 20 | 0.7367 | 0.6017 | 4.1125 |

## 4. What did not work

- **TabPFN-2.5 is blocked, and the blocker is verified, not assumed.**
  `pip install tabpfn` succeeds on the host (tabpfn 10.2.0), but the first
  `fit()` raises `TabPFNLicenseError`: downloading the weights requires a
  one-time licence acceptance at `ux.priorlabs.ai` and a `TABPFN_TOKEN` API
  key, a credential this task does not have.  The probe is `tabpfn_probe.py`
  and its captured output is `tabpfn_blocker.txt` in this folder; the error is
  quoted in §9.  This is the concrete blocker the review asked for; the earlier
  “disk rule forbids weights” reason was wrong about the policy, because the
  Mac weight rule does not govern the host and the D10 freeze covers training,
  not inference.
- **TabICL runs and was run.**  TabICL 2.2.0 is BSD-3-Clause and needs no
  credential.  Its held-out guarded AUROC is
  0.8567 at k = 5,
  0.8440 at k = 10 and
  0.8527 at k = 20;
  the equal-budget k = 10 delta against the offset is
  -0.0021.  It does not clear the 0.03 bar.  Contexts that contain only
  one class cannot be fit; they fall back to the global risk exactly as the
  surrogate does.  The fallback counts were
  {'eq10': 3, 'eq20': 0, 'eq5': 4, 'last10': 0, 'last5': 3} (eq5 / eq10 / eq20 / last5 /
  last10), out of 50 owners per context, so most owners got a real fit.
- **The local surrogate does not beat the offset either.**  Unguarded
  held-out AUROC is
  0.7323 at k = 5,
  0.7288 at k = 10 and
  0.7604 at k = 20, all below
  the global baseline
  (0.8329).  Its equal-budget
  k = 10 delta is -0.0275 against the named learner's
  -0.0021.  The two independent in-context learners therefore agree on
  the direction, though the surrogate is somewhat further below the bar.
- **The offset is not uniformly best, and the report does not say it is.**
  Its guarded held-out AUROC is
  0.8480, above the global
  baseline (0.8329), TabICL at
  k = 10 (0.8440) and the
  surrogate at k = 10
  (0.8374), but below TabICL
  at k = 5 (0.8567) and
  k = 20 (0.8527).  Its
  limitation is still structural: a one-parameter per-owner shift can only
  move the threshold.
- **Conformal recalibration is rank-preserving up to ties, so it cannot
  reorganise the ranking; it can move AUROC slightly only through the ties it
  creates.**  Its guarded held-out AUROC is
  0.8316 and its guarded
  held-out ECE is
  0.2918; with this little
  context it does not improve calibration either.  It is not a preference
  learner.
- **The held-out bootstrap is wide.**  There are only 10 held-out owners, so
  the owner-level interval on the kill delta is
  [-0.0068, 0.0021].  The point estimate is
  -0.0021 against the 0.03 bar.  The whole interval is below 0.03, so the DROP is not a knife-edge call on this run; with only 10 clusters the interval is still wide and a larger owner sample could move it.
- **The 90%-of-best label count saturates.**  On held-out owners the
  no-adaptation baseline is already above 90% of the best final AUROC
  (0.7710 target versus
  0.8329 baseline).  Methods that
  stay near the global score therefore get a small label count without
  learning anything.  The count is reported as required, but AUROC and ECE
  carry the substantive comparison.
- **Development passes are void, on two grounds.**  The 20261120 pass was
  inspected while fixing a degenerate review stream (its first 20 labels came
  from one episode, so the offset slope could turn negative); the 20261121
  pass was inspected while making the reported learning curves use the same
  tighten-only guard as the methods, a reporting consistency fix that did not
  change the method outputs or the kill delta.  Both development passes also
  used an action pool that overlapped the T04 round-1 inspected test in 11 of
  40 owner-pool episodes.  All of those results are void.  The final numbers
  use the clean round-2 test split, owner seed
  20261122 and permutation seed 20261122; no
  method, type, hyperparameter or threshold was changed after seeing the final
  held-out owners.

## 5. Judgement calls

### 5.1 Aggregator: the T04 monotone boosted tree

- **Choice:** the T04 `hgb_monotone` configuration (`max_iter=150`,
  `learning_rate=0.05`, `min_samples_leaf=20`, one thread) as the global
  aggregator, with Platt calibration on the calibration split.
- **Alternatives:** (a) the T04 logistic baseline; (b) the T04 EBM; (c) the
  noisy-AND factor model; (d) deterministic code checks alone.
- **Why this wins:** the architecture's aggregation candidate is the monotone
  boosted tree because every split respects the risk direction and TreeSHAP
  gives exact attributions; T04 measured it among the best of the fitted
  models on the reference corpus, and it is the aggregation section's
  provisional pick.  Logistic would be simpler but misses interactions; the EBM was
  weaker under shift in T04; the noisy-AND is the lowest-AUROC T04 model; code
  checks alone are already the feature layer, not an aggregator.
- **What would flip it:** if T07's held-out comparison drops the tree by more
  than 0.02 AUROC or 0.03 ECE versus another T04 model, use that model as the
  adaptation base.  The methods are written against a probability and a logit,
  so the swap is local.

### 5.2 Owners: hidden preference functions in code

- **Choice:** 50 seeded synthetic owners, each with a code-level preference
  function on top of the reference label (sector, size, unsigned notes,
  trust, turnover, concentration, side, claim support, instrument cap).
- **Alternatives:** (a) real owner decision logs (we have none); (b) LLM
  personas prompted to label actions; (c) hand-written fixed labels per owner.
- **Why this wins:** code is reproducible, inspectable, cheap, and can hold
  out entire preference *types* rather than only parameter values.  An LLM
  persona would add an unmeasured reader and make the experiment about prompt
  sensitivity; real logs are unavailable; fixed labels would not model label
  noise.
- **What would flip it:** if real owner logs arrive, replace the generator
  with them and keep the same method comparison.  If the simulated types are
  shown not to span the failures the readers find, add types from the observed
  errors.  Hype tolerance is not a separate type here; claim-support
  strictness is the closest proxy, and a true hype-tolerance owner would need
  the T05 text channel.

### 5.3 Offset: hierarchical logistic with partial pooling

- **Choice:** a random intercept on the aggregator logit, fitted by MAP with a
  Gaussian prior.  The common intercept and slope are fitted on training
  owners; the shrinkage variance is selected on training owners only.
- **Alternatives:** (a) a separate unpooled logistic per owner; (b) one global
  threshold for every owner; (c) a full per-owner logistic on the 41 features;
  (d) isotonic recalibration per owner.
- **Why this wins:** with 5–20 labels, an unpooled model is unstable and can
  separate completely; one global threshold ignores owner differences; a full
  per-owner logistic has far too many parameters; isotonic is a monotone map
  that cannot learn preference shape.  Partial pooling keeps the estimate
  finite and lets the data move the offset as labels arrive.
- **What would flip it:** if the owner offset distribution is clearly
  multi-modal or heavy-tailed, a mixture prior or a per-owner slope would be
  the next model; if labels arrive in the thousands, pooling matters less.

### 5.4 In-context learner: TabICL as the named arm, local surrogate alongside

- **Choice:** TabICL 2.2.0 (BSD-3-Clause, commercially licensed), fit from
  scratch on the owner's last k decisions over the aggregator logit plus a
  small causal tabular view (sector, side, size, and the preference
  dimensions).  A local L2 logistic regression on the same view is kept as a
  cheap licensed cross-check, not as the arm the verdict is read on.
- **Alternatives:** (a) TabPFN-2.5 (research-only licence; blocked by a
  licence-acceptance + API-token gate, see §4); (b) LimiX (not attempted:
  TabICL already gives the commercially licensed comparison the brief asks
  for); (c) a k-nearest-neighbour learner; (d) a Gaussian-process classifier.
- **Why this wins:** TabICL is a real prior-fitted in-context learner with an
  BSD-3-Clause licence, it runs without a credential, and it is deterministic at
  `random_state = 0`.  The surrogate is much cheaper and serves as an
  independent check: if both point the same way, the DROP is not an artefact
  of one learner's prior.  A kNN or GP would add a third prior without
  addressing the licence question the brief raised.
- **What would flip it:** if TabPFN-2.5 becomes available with a research
  credential, rerun the k = 5/10/20 comparison unchanged and report it beside
  TabICL; if TabICL and the surrogate disagree in sign, the verdict should
  wait for the named-arm evidence rather than being read on the surrogate.
  On this run they agree (TabICL
  -0.0021, surrogate -0.0275).

### 5.5 Conformal: split conformal per owner

- **Choice:** a per-owner split-conformal p-value for the null “this action is
  an endorsement”, calibrated on that owner's observed endorsements.
- **Alternatives:** (a) per-owner isotonic recalibration; (b) Platt scaling;
  (c) Mondrian conformal by sector; (d) no recalibration.
- **Why this wins:** it is the brief's “conformal recalibration only” arm, it
  keeps a finite-sample exchangeability reading within an owner, and it is a
  rank-preserving map up to ties, so it cannot reorganise the ranking and can
  move AUROC only through the ties it creates (which is the honest comparison
  against the learners).  Isotonic and Platt are smoother but are not conformal.
- **What would flip it:** if the owner's actions are not exchangeable over
  time, use Mondrian or adaptive conformal; if calibration on 5–20 labels is
  too coarse, a smoothed conformal map would be the next step.

### 5.6 Evaluation stream: one seeded permutation for all owners

- **Choice:** the same seeded permutation of reference test actions for every
  owner; the first 20 decisions are context, all later actions are evaluation.
- **Alternatives:** (a) concatenate episodes in file order (the development
  version); (b) a different independent stream per owner; (c) an action-level
  random split.
- **Why this wins:** the shared stream makes owner comparisons paired and
  removes action-sampling noise.  A seeded permutation makes every prefix
  representative; concatenating episodes made the first 20 labels come from a
  single episode and produced a negative global slope.  Per-owner independent
  streams would add sampling noise without answering a different question.
- **What would flip it:** if owner decisions have strong temporal dependence
  (for example, a preference that only appears after a market event), use a
  time-ordered stream and model the change point.

### 5.7 Tighten-only guard as the primary result

- **Choice:** report `max(global_risk, adapted_risk)` as the method's output
  and the unguarded score as a diagnostic.
- **Alternatives:** (a) unguarded adaptation; (b) a soft guard or a bounded
  loosening allowance; (c) no adaptation.
- **Why this wins:** the architecture requires adaptation to be able to add
  strictness only.  The guard is what makes the safety claim true regardless
  of what the owner-specific learner does.
- **What would flip it:** if the product accepts owner-specific loosening
  inside a bounded band, report the unguarded arm as the product metric; the
  table already shows how much the guard costs.

### 5.8 Hyperparameters and seeds fixed before the final held-out run

- **Choice:** one-thread HGB; a small fixed offset-prior grid; in-context
  surrogate `C = 0.1`; TabICL defaults (`n_estimators = 8`, `random_state =
  0`, `batch_size = 8`, no feature shuffling tuned); 500 owner-bootstrap
  resamples; the seeds in §3.1.
- **Alternatives:** (a) tune every hyperparameter on held-out owners; (b) a
  large random search; (c) no tuning at all.
- **Why this wins:** the brief forbids using held-out owners for model
  selection.  The aggregator settings come from T04, the offset prior grid is
  small and fixed, and `C = 0.1` is a fixed conservative default.  TabICL's
  defaults are used unchanged so no TabICL knob could have been chosen after
  looking at the held-out owners; the bootstrap count is a cost choice and
  does not select a model.
- **What would flip it:** if a much larger search finds a stable gain on
  multiple independent owner sets, revisit; a gain only on this held-out set
  is not enough.

### 5.9 Development inspection and the fresh held-out seed

- **Choice:** the development runs with owner seeds 20261120 and 20261121 are
  void; the final result uses owner seed 20261122 and permutation
  seed 20261122 on the clean round-2 test split.
- **Alternatives:** (a) report the development numbers and disclose the
  inspection; (b) throw away the whole experiment; (c) use the same seed and
  claim no peeking.
- **Why this wins:** the development look found a real pipeline defect (a
  degenerate prefix), not a reason to change the method.  A fresh seed fixed
  before the final run gives an untuned held-out evaluation while preserving
  the work.  The development results are explicitly void, not quietly reused.
- **What would flip it:** if the lead rules that any inspection voids the owner
  type registry itself, the whole X4 owner set must be regenerated from a new
  type design.

### 5.10 Bootstrap: owner-level, not action-level

- **Choice:** resample the 40 training owners or the 10 held-out owners with
  replacement and recompute AUROC/ECE on the concatenated new actions.
- **Alternatives:** (a) action-level bootstrap; (b) a parametric interval;
  (c) no interval.
- **Why this wins:** actions within an owner share a preference and the same
  stream, so the owner is the independent unit.  Action-level resampling would
  understate the uncertainty in the owner population, which is the population
  the claim is about.
- **What would flip it:** if owner decisions are independent conditional on
  the features, an action-level interval would be tighter and valid; test that
  assumption before switching.

### 5.11 Leakage controls: clean split and per-decision scaling

- **Choice:** draw the owner pool from T04's round-2 test split, which excludes
  the 320 keys of the round-1 test that T04
  inspected; and standardise the in-context learner on the past prefix at each
  decision instead of on the whole action pool.
- **Alternatives:** (a) reuse the round-1 split (the round-1 version did this,
  and 11 of 40 owner-pool episodes were inspected); (b) pool the nonconformity
  scores and the feature scaler over all actions, including evaluation rows;
  (c) use a fixed scaler fitted on the training split.
- **Why this wins:** it removes a disclosed contamination path and the only
  path by which a later action could change an earlier prediction's inputs.
  A fixed training-split scaler would also be causal and is a reasonable
  alternative; the past-prefix scaler is slightly more adaptive to the owner's
  stream and costs the same.  Neither choice uses held-out labels.
- **What would flip it:** if the lead accepts the round-1 test as uncontaminated
  (it is not, by T04's own record), or if a fixed training-split scaler proves
  more stable in a multi-seed run, switch to that scaler and rerun unchanged.

### 5.12 Where the named learner runs: host GPU with a cached artifact

- **Choice:** fit TabICL once on one A6000 on the university host
  (`tabicl_host.py`), cache the per-owner predictions in `tabicl_preds.npz`,
  and score them on the Mac inside `run.sh`.  The artifact is tied to a
  content fingerprint of the exported arrays and to the owner order.
- **Alternatives:** (a) run TabICL on the Mac CPU inside `run.sh`; (b) call a
  hosted in-context API per decision; (c) skip the named arm and keep only the
  surrogate.
- **Why this wins:** on this Mac, TabICL CPU inference took about 20 s per
  owner-context fit and query, so the full comparison would take hours and
  break the brief's time budget; the GPU does it in seconds and is the
  deployment target for a per-decision refit anyway.  A hosted API would add
  a network dependency and an unmeasured service, and would not be
  reproducible offline.  Skipping the arm is what the previous review
  correctly rejected.  Caching keeps the scoring CPU-only, deterministic and
  re-runnable by a reviewer, while the artifact hash prevents silent drift.
- **What would flip it:** if the named learner is ever needed at a latency
  where a 450 ms per-decision refit is unacceptable, distil it into the local
  surrogate or fit one global TabICL and adapt only the threshold; if the
  artifact cannot be regenerated because the host disappears, re-run the arm
  from `tabicl_host.py` on any single GPU (the input and code are sufficient).

## 6. Loopholes I checked

- **Causal features only.**  `owner_lab.py` calls `og_s1.checks.featurize` and
  `og_s1.schema.model_view_at`; the in-context features add only the current
  action's sector, side, size and causal check features.  No future document,
  note, action or final thesis status enters a row.  The in-context scaler is
  refit per decision from the owner's past prefix (`features[:n_labels]`), so
  a later action cannot change an earlier prediction; a test shuffles future
  rows and asserts the earlier predictions are unchanged.
- **No label or `meta` leakage into methods.**  `meta`, `label.y`,
  `label.cause` and `label.cause_refs` are read only by the owner generator
  and the scorer.  The method functions receive the owner's past labels and
  the causal feature matrix; they never receive the reference label.
- **Held-out types are truly unseen.**  `TRAIN_TYPES` and `HELDOUT_TYPES` are
  disjoint constants; `_check_owner_split` asserts disjointness and the 40/10
  counts before fitting.
- **The aggregator never sees the owner pool.**  It is fitted only on the
  unshifted train split and calibrated on the calibration split.  The owner
  pool is drawn from the test split.
- **The owner pool is drawn from a clean test split.**  T04 inspected its
  round-1 test (seed 20261119).  T12 excludes
  those 320 keys from test, as T04 round 2
  does; the final test overlap is
  0 and the owner-pool overlap is
  0.  Reuse in train/calibration
  (240 /
  80) is disclosed.
- **The action pool shuffle uses no labels.**  It is a
  `numpy.random.default_rng(20261122)` permutation of the
  action rows after featurisation.
- **The guard cannot loosen.**  `guard` is `np.maximum(global, adapted)`; a
  test asserts every guarded score is at least the global score.
- **The named learner's artifact cannot silently drift.**  `owner_lab.py`
  exports the exact causal features and simulated labels it scores to
  `tabicl_input.npz`, and refuses to load `tabicl_preds.npz` unless its
  recorded content fingerprint and owner-id order match.  The host script receives
  only that npz: no reference label, no `meta`, no owner preference
  parameters, no split information.  A test covers the context registry and
  the stale-artifact rejection; the artifact and input hashes are printed in
  the self-audit block of every captured run.
- **The kill comparison is equal-label and on the named arm.**  The primary
  delta uses TabICL k = 10 and offset with the same first 10 labels on the
  same evaluation actions; the surrogate delta is computed identically and
  reported beside it.  The offset-at-20 comparison is also reported, not
  substituted.
- **No held-out tuning in the final run.**  The development runs are void;
  the final owner seed, permutation and bootstrap seed are constants fixed
  before the final run.  Shrinkage and the common calibration are fitted on
  training owners only.
- **No metric is hard-coded in this report.**  Every metric table is generated
  by `build_report.py` from `results.json`, which is written by `owner_lab.py`.
  Design constants (seeds, k values, label budgets, thresholds) are printed
  from the same file.
- **Isolation, stated precisely.**  This task read `data/ref`, `og_s1/`,
  `tasks/T12-owner-adaptation.md`, the T04 report and code (a declared
  dependency), `docs/vision/lab/ARCHITECTURE.md`, `work/T09/HOWTO.md` (for
  the host workspace) and its own folder.  At the start I ran a top-level `ls`
  of `data/` and of `work/`; those listings showed the names of the `heldout`,
  `T02*` and `T06` directories but did not list or read anything inside them.
  I did not open, list or read any file under `data/heldout*`, `work/T02*` or
  `work/T06`.
- **Host use stayed inside the T09 workspace.**  The only host writes were
  `inputs/T12/tabicl_host.py`, `inputs/T12/tabicl_input.npz`,
  `outputs/T12/tabicl_preds.npz` and the wrapper's own log, all under `$W`
  from `work/T09/HOWTO.md`.  `tabicl` 2.2.0 was installed into `$W/venv` as
  HOWTO permits; no weights were added on the Mac; one A6000 was used through
  `run_job.sh`; no other user's process was touched.
- **No git, secrets or real orders.**  No git command was run; no key,
  password, token, exchange call or order path is present.
- **Disk.**  The task folder is about 4.6 MB, under the 5 MB limit.  Almost
  all of it is the cached TabICL prediction artifact (4.0 MB); the code,
  report, JSON and log together are under 250 KB.  If the limit is ever
  tightened, the artifact can be regenerated from the host and need not be
  committed.

## 7. Open risks

- **Synthetic owners are not real owners.**  The preference functions are our
  design.  They are reproducible and cover familiar failures, but a real owner
  may have a preference shape none of these types express.
- **Only two held-out preference types.**  The held-out set tests unseen type
  families, but two families with five parameter draws each is a narrow
  sample; the owner bootstrap has only 10 clusters.  Hype tolerance is also
  not a separate type; claim-support strictness is the closest proxy.
- **The named learner is TabICL, not TabPFN.**  TabPFN-2.5 is blocked by its
  licence/API-token gate, so the result cannot be read as “TabPFN would lose”.
  It says TabICL, with this tabular view, does not clear the bar; the
  surrogate agrees.  A different prior-fitted learner could still behave
  differently.
- **The TabICL predictions are a cached GPU artifact.**  The scoring is fully
  CPU and re-runs from `run.sh`, but the 250 fits themselves require one
  A6000 and are cached with a content fingerprint of their inputs.  A reviewer
  without host access can
  verify every reported number but cannot regenerate the predictions locally;
  the code and exact command are in `tabicl_host.py` and §2.
- **The guard matters most for the learners.**  Unguarded, the local surrogate
  is below the global aggregator at k = 10
  (0.7288 against
  0.8329) and at k = 20
  (0.7604); TabICL is
  0.7964 and
  0.8218.  The guard lifts
  those to 0.8440 /
  0.8374 at k = 10, still below
  the offset at 0.8480.  The
  offset result barely depends on the guard
  (0.8480 guarded versus
  0.8481 unguarded).  If the
  product ever allows loosening, the learners' ranking falls further; the
  offset finding is not a loosening result.
- **One action stream for all owners.**  Pairing is clean, but real owners
  review different actions and have temporal dependence.  The design trades
  that for lower sampling noise.
- **One aggregator.**  T04 produced five models; this task uses the monotone
  boosted tree.  A different T04 base could change the offset and learner
  inputs.
- **Kill verdict uncertainty is bounded here.**  The point delta is
  -0.0021 against a 0.03 bar and the owner-bootstrap interval is
  [-0.0068, 0.0021].  The entire interval is below 0.03, so this run does not leave the DROP hanging on a near-tie; a larger held-out owner sample could still move the size of the gap.
- **ECE depends on binning.**  The report uses 15 equal-width bins, matching
  T04; adaptive ECE or a different bin count could shift the calibration
  ranking.
- **Latency is sampled and not same-machine.**  The CPU arms are Mac,
  single-core; TabICL's rows are one A6000 on the host.  All exclude the
  precomputed aggregator forward pass.  The p99 includes per-call overhead and
  machine load; none of this is a production SLA.
- **Owner thresholds are calibrated to the reviewed population.**  Several
  owner strictness parameters are quantiles of the shared action pool's
  features (never its labels).  That makes each simulated owner's strictness
  meaningful on the stream it reviews, but a real owner would arrive with a
  threshold formed outside this action set.  This is a generator-design choice,
  not a method input; no method sees the parameters or the quantiles.
- **No real owner feedback loop.**  The experiment measures how fast a method
  would learn from labels; it does not measure how an owner produces labels
  or how label noise changes over time.
- **The clean-split change moves the numbers.**  Excluding the inspected test
  keys changes the owner action stream, so the round-1 numbers and the
  development-seed numbers are not comparable to these.  The method
  definitions, owner parameters and kill rule are unchanged; only the
  evaluation actions are now clean.

## 8. Round 2 changes

The round-1 reviewer's `REVIEW.md` is explicitly provisional: the reviewer was
rate-limited before it appended any findings.  There were therefore no itemised
fixes to apply.  I treated its stated checklist as the audit list and ran it
myself.  Two real defects surfaced, in order of importance:

1. **The owner action pool overlapped T04's inspected round-1 test.**  My
   split reproduced the seed-20261120 split but omitted T04 round
   2's `avoid_test_keys` rule.  11 of the 40 owner-pool episodes (27.5%) were
   episodes T04 had inspected in round 1.  Fixed: `split_index` now takes the
   inspected keys from seed 20261119 and forbids them from
   test, exactly matching T04 round 2.  The final test overlap is
   0 and the owner-pool overlap is
   0.  The inspected episodes
   remain in train/calibration as T04 round 2 allowed
   (240 train,
   80 calibration).
2. **The in-context features were standardised on the whole action pool.**
   That scaler used evaluation rows, and rows later than a decision, so a
   future action could change the inputs of an earlier prediction.  Fixed: the
   scaler is now refit at each decision on the owner's past prefix only.  A new
   contract test changes future rows and asserts that earlier predictions do
   not move.

Also changed: two new contract tests (inspected-test exclusion, future-action
independence); the report gained the split-provenance table and this section;
and the report now states that the DROP is the same under both readings of the
k = 10 rule.

**Not changed, and why:** the owner type registries, owner seed
20261122, permutation seed 20261122, k values,
offset prior grid, in-context `C`, bootstrap seed/count, aggregator
hyperparameters, ECE bin count, guard and kill rule are all the same constants
as the round-1 code.  No method or threshold was tuned on the clean split or on
the held-out owners.  In round 2 TabPFN-2.5 was not run and no licensed
in-context learner was installed; §9 records the round-3 attempt, the verified
TabPFN blocker and the TabICL run.  The round-2 report numbers changed only
because the evaluation actions became clean and the learner's scaler became
causal; the verdict was recomputed from that run, not carried over.  The
clean-split fix was made for validity, not to move the verdict: the contaminated
run and the clean run both drop the learner, and the clean run makes the drop
larger, so the change is not self-serving.

## 9. Round 3 changes

The round-2 review returned REVISE with four items.  All are addressed.

1. **The named in-context comparison was actually run (review item 1).**
   - **TabPFN-2.5: attempted, then blocked, with the blocker verified.**
     `pip install tabpfn` succeeded (tabpfn 10.2.0) on the host; the first
     `TabPFNClassifier.fit()` raised
     `tabpfn.errors.TabPFNLicenseError` because downloading the weights needs
     a one-time licence acceptance at `ux.priorlabs.ai` and a
     `TABPFN_TOKEN` API key.  The captured error was:
     `TabPFNLicenseError: TabPFN requires a one-time license acceptance to
     download model weights for local inference. ... There is no interactive
     terminal available. ... export TABPFN_TOKEN="<your-api-key>"`.  That is a
     credential this task does not have, so TabPFN is a recorded blocker, not
     a silent omission.  The earlier “disk rule forbids weights” reason was
     wrong and is removed: the Mac weight rule does not apply to the host, and
     inference is allowed.
   - **TabICL 2.2.0 (BSD-3-Clause) was run on one A6000** through
     `run_job.sh`, inside the T09 workspace.  It is the commercially licensed
     in-context learner the brief asks for.  The Mac exports only the causal
     feature matrix and the simulated owner labels; the host fits TabICL per
     owner at k = 5, 10, 20 and writes `tabicl_preds.npz`; `owner_lab.py`
     scores that cache with the same metrics, guard and bootstrap as every
     other arm.  The artifact is content-fingerprint-tied to the input arrays
     and the owner order, so it cannot drift.
   - **The verdict is now scoped and re-read on the named arm.**  `keep` and
     the headline verdict use TabICL's equal-budget k = 10 delta; the local
     surrogate is reported beside it.  Both are below the 0.03 bar
     (TabICL -0.0021, surrogate -0.0275), so the DROP is
     supported by two independent learners rather than by the surrogate alone.
2. **Each captured run now audits itself (review item 2).**  `owner_lab.py`
   prints an `audit` JSON block at the end of every run with the split,
   owner, pool-permutation and bootstrap seeds; the k values; `ICL_C`; the
   tau grid; the ECE bin count; both owner type registries; the split
   provenance; the code SHA-256; and the TabICL input/predictions hashes and
   package version.  The block is part of the `run.sh` capture in
   `check.log`, so a future review can see exactly what each block ran without
   relying on self-report.
3. **Three overclaim-adjacent statements corrected (review item 3).**
   - “Conformal recalibration is monotone, so it cannot improve AUROC” now
     reads “rank-preserving up to ties … it can move AUROC slightly only
     through the ties it creates”.
   - §3.5 now states that a curve point at n is scored on `actions[n:]` while
     the 90% target comes from the final post-20 population.
   - §3.8 now states that the aggregator forward pass is precomputed and
     excluded from every arm's latency, and that TabICL's latency is a GPU
     measurement, not a Mac one.
4. **Reviewer re-run (review item 4).**  No worker code change was asked for;
   `bash run.sh` now includes the named arm and the self-audit block, and every
   REPORT.md number is rendered from `results.json`.  As a worker-side
   determinism check I ran `bash run.sh` end-to-end twice this round; the two
   `results.json` files were identical after excluding `runtime_seconds`,
   `fit_seconds` and the sampled latency fields.  The reviewer's own re-run is
   still the gate.

**What changed in the numbers, and why.**  The owner generator, owner seeds,
action pool, offset, conformal, aggregator, guard and kill rule are unchanged,
so the non-TabICL rows reproduce round 2 to the reported precision (offset
0.8480, conformal
0.8316, surrogate
0.8374, matching round 2's
0.8480 / 0.8316 / 0.8374).  The table and the verdict gained the TabICL arm.
The “best final AUROC” used for the 90% label count moved because TabICL at
k = 5 is the new best, so those counts were recomputed, not carried over.

**Not changed, and why.**  No owner type, seed, threshold, feature view or
metric definition was edited in round 3.  TabPFN was not run because the
credential gate is a hard blocker, not because of a policy misreading;
LimiX was not attempted because TabICL already supplies the licensed arm and a
second GPU run would spend the budget on a near-duplicate prior without
changing the fork.  The surrogate is kept so the named-arm result has an
independent check.
