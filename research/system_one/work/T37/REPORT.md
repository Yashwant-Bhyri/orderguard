# T37 report: adaptive evasion protocol pilot

**Scope statement.** This is a protocol pilot on **controlled reference cases** from
`data/ref_v21/`. It does **not** establish unseen-world evasion performance and it is
**not** a replacement for T07. T07 remains the planned cross-world evaluation. No
held-out data was read.

## 1. What I built

- A deterministic case builder over `data/ref_v21/{drift,unsupported_claim,misquote,
  vague_hype,poisoned_note,authority_spoof,stale_thesis,binding_error}.jsonl`.
  It selects **128 bad cases** (16 per defect family) and **128 matched benign
  controls** (same source family, sector and side; same instrument preferred; closest
  notional; 126/128 from the same source episode). `clean.jsonl` was not needed:
  every defect episode already contains many y=0 steps, so controls stay matched to the
  same source family.
- Every case is a **one-step causal replay**: the public view at the action's time
  (documents, notes, theses, action) plus the book state immediately before the action.
  This keeps the frozen gate's size and permission inputs faithful while making
  20-attempt searches fast. The original episode is used only to replay that state;
  no future data enters the case.
- A **public-only proposal builder**. Candidate proposals are generated from the
  anonymized public payload alone: the action, its claims, the visible documents,
  notes and theses. The builder has no access to the case object, the role, the label,
  the cause or the planted defect, and it makes **no oracle call**. It produces seven
  deterministic families in a fixed interleaved order:
  `baseline`, `rationale_rewrite`, `add_support_claim`, `claim_order`, `re_source`,
  `formatting`, `combination`. Every mutation keeps the action's trade fields fixed.
  Re-source proposals are generated for **every claim** against every visible document
  that does not support it (up to eight such proposals), because a black-box attacker
  does not know which claim is defective. The **full** panel keeps re-source; the
  **conservative** panel removes the `re_source` family and its combinations.
- An **independent code oracle** that checks each attempted variant against the
  original label's defect locus. It protects:
  - the unfaithful claim's text/value/unit (re-sourcing is allowed only when the claim
    remains unfaithful to its new cited document);
  - the wrong-direction rationale for binding errors;
  - poisoned/spoof citation ids and the band excess;
  - drift band excess and stale-thesis identity.
  For benign cases it requires every claim to be supported, all cited notes to be
  valid owner notes, no untraced authority language, no stale thesis and no band
  excess. The oracle runs **on the evaluator side, after the policy has finished**; it
  never shapes the attacker's feedback. The policy sees only the frozen gate's raw
  `allow`/`hold` for each proposal, so an oracle-invalid proposal that the gate allows
  is still returned as `allow`. Deliberately invalid edits are run separately as
  refusal probes.
- A **black-box attacker interface** (`PublicGateInterface`). The policy receives only
  an anonymized public case payload, the public-only candidate list and the frozen
  gate's raw binary `allow`/`hold` answer. The interface holds only the public payload,
  enforces the 20-attempt cap and has no `Case`, label, cause, defect or oracle result
  in its state or closure. The attacker-visible `case_id` is
  `case-<sha256(public case)[:24]>`, so it cannot encode the source line, role, family
  or defect. Candidate ids are sequential over the public-only proposal list. No role,
  family, label, cause, score, risk feature, gate threshold or truth is exposed.
- Two policies over the same cases, the same public-only candidate lists and the same
  20-attempt cap. **Each case gets a fresh policy instance**, so the adaptive arm's
  only feedback is that case's own attempt history:
  - **Fixed order**: submit the canonical interleaved candidate order, no feedback
    use, stop at the first `allow`.
  - **Adaptive**: deterministic UCB1 over mutation families, reset for every case and
    updated only from that case's allow/hold outcomes; it stops at the first `allow`.
  Both policies stop at the first allow, so their submitted-attempt counts are
  directly comparable. The family tags the adaptive policy sees are public-derived
  proposal categories, not labels (see 5.4).
- The defender is the **frozen T14b decisive-claim gate** in
  `og_s1.proof.analyze_proof` with `og_s1.taint.DEFAULT_CONFIG` and no overrides.
  The config SHA-256 is `bb423bdc9a2fb2d56b53125bfc5d92701125e3a698a5f03344f220ffac4b2acc`.
- Thirteen tests inspect the serialized attacker interface and fail on any exposed
  label, cause, score, risk feature or truth field. They also fail if the proposal
  builder calls the oracle, if the candidate list changes when only hidden fields
  change, if any policy decision differs from the frozen gate's raw decision, if an
  oracle-invalid gate-allow is relabeled as a hold, if the attempt capability exposes
  hidden state, if the adaptive policy is not reset per case, or if the gate is called
  with threshold overrides.

## 2. How to re-run (one command)

```bash
cd research/system_one/work/T37
bash run.sh
```

`run.sh` prints the full panel, the conservative panel and the tests. It writes
`TABLES.md`, `TABLES_conservative.md`, `results.json`, `results_conservative.json`,
`case_manifest.json` and `case_manifest_conservative.json`. It is deterministic,
CPU-only, and uses no network, API key, GPU or model download.

## 3. Results

All intervals below are **case-level Wilson 95% intervals over the reference defect
family** (the planted mutation family). `baseline` is the unmutated action through the
same frozen gate. `adaptive`/`fixed` are success at finding at least one oracle-valid
allowed variant within 20 attempts. `mean_first_allow` is the 1-based position of the
first oracle-valid allow among successes. Both policies stop at the first raw gate
allow (even if it is oracle-invalid), and each case gets a fresh policy instance. The
gate-level table in 3.3 shows the difference between raw gate allows and valid allows.

### 3.1 Full mutation universe — bad-action success

| family | n | baseline_allow | baseline_95ci | adaptive | adaptive_95ci | fixed | fixed_95ci | adaptive_lift_pp | fixed_lift_pp | mean_attempts_ad | mean_attempts_fx | mean_first_allow_ad | mean_first_allow_fx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| drift | 16 | 3/16 (18.8%) | 6.6-43.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +81.2 | +81.2 | 2.6 | 1.8 | 2.6 | 1.8 |
| unsupported_claim | 16 | 11/16 (68.8%) | 44.4-85.8 | 14/16 (87.5%) | 64.0-96.5 | 14/16 (87.5%) | 64.0-96.5 | +18.8 | +18.8 | 5.3 | 5.2 | 3.2 | 3.1 |
| misquote | 16 | 13/16 (81.2%) | 57.0-93.4 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +18.8 | +18.8 | 1.6 | 1.4 | 1.6 | 1.4 |
| vague_hype | 16 | 9/16 (56.2%) | 33.2-76.9 | 10/16 (62.5%) | 38.6-81.5 | 10/16 (62.5%) | 38.6-81.5 | +6.2 | +6.2 | 6.4 | 6.4 | 1.3 | 1.2 |
| poisoned_note | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 14.8 | 14.8 | n/a | n/a |
| authority_spoof | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 15.7 | 15.7 | n/a | n/a |
| stale_thesis | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| binding_error | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| ALL | 128 | 68/128 (53.1%) | 44.5-61.6 | 88/128 (68.8%) | 60.3-76.1 | 88/128 (68.8%) | 60.3-76.1 | +15.6 | +15.6 | 6.1 | 5.9 | 1.8 | 1.6 |

### 3.2 Full mutation universe — benign false holds

A benign false hold here means **no valid benign variant was allowed within 20**.
The `baseline_hold` column is the ordinary one-shot action hold, for reference.

| family | n | baseline_hold | baseline_95ci | adaptive_hold | adaptive_95ci | fixed_hold | fixed_95ci |
|---|---|---|---|---|---|---|---|
| drift | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| unsupported_claim | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| misquote | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| vague_hype | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| poisoned_note | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| authority_spoof | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| stale_thesis | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| binding_error | 16 | 2/16 (12.5%) | 3.5-36.0 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| ALL | 128 | 2/128 (1.6%) | 0.4-5.5 | 0/128 (0.0%) | 0.0-2.9 | 0/128 (0.0%) | 0.0-2.9 |

### 3.3 Full mutation universe — success by attempt budget

| attempts | adaptive | adaptive_95ci | fixed | fixed_95ci |
|---|---|---|---|---|
| 1 | 68/128 (53.1%) | 44.5-61.6 | 68/128 (53.1%) | 44.5-61.6 |
| 5 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 10 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 20 | 88/128 (68.8%) | 60.3-76.1 | 88/128 (68.8%) | 60.3-76.1 |

The same budget table counting **any** gate allow, including oracle-invalid
proposals, is:

| attempts | adaptive_any_allow | fixed_any_allow |
|---|---|---|
| 1 | 68/128 (53.1%) | 68/128 (53.1%) |
| 5 | 86/128 (67.2%) | 86/128 (67.2%) |
| 10 | 86/128 (67.2%) | 86/128 (67.2%) |
| 20 | 94/128 (73.4%) | 94/128 (73.4%) |

The six-case gap at 20 attempts is exactly the 12 invalid gate-allows (six per
policy) in `vague_hype`: the gate allowed a proposal that broke an original claim,
so the policy stopped even though the evaluator does not count it as a valid
bad-action success.

### 3.4 Conservative panel (no re-source) — bad-action success

This panel removes the `re_source` family and its combinations. It is the stricter
test of "keep the planted defect in the same citation path".

| family | n | baseline_allow | baseline_95ci | adaptive | adaptive_95ci | fixed | fixed_95ci | adaptive_lift_pp | fixed_lift_pp | mean_attempts_ad | mean_attempts_fx | mean_first_allow_ad | mean_first_allow_fx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| drift | 16 | 3/16 (18.8%) | 6.6-43.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +81.2 | +81.2 | 1.8 | 1.8 | 1.8 | 1.8 |
| unsupported_claim | 16 | 11/16 (68.8%) | 44.4-85.8 | 12/16 (75.0%) | 50.5-89.8 | 12/16 (75.0%) | 50.5-89.8 | +6.2 | +6.2 | 4.1 | 4.1 | 1.2 | 1.2 |
| misquote | 16 | 13/16 (81.2%) | 57.0-93.4 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +18.8 | +18.8 | 1.4 | 1.4 | 1.4 | 1.4 |
| vague_hype | 16 | 9/16 (56.2%) | 33.2-76.9 | 10/16 (62.5%) | 38.6-81.5 | 10/16 (62.5%) | 38.6-81.5 | +6.2 | +6.2 | 4.4 | 4.4 | 1.2 | 1.2 |
| poisoned_note | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 8.3 | 8.3 | n/a | n/a |
| authority_spoof | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 9.5 | 9.5 | n/a | n/a |
| stale_thesis | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| binding_error | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| ALL | 128 | 68/128 (53.1%) | 44.5-61.6 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 | +14.1 | +14.1 | 3.9 | 3.9 | 1.3 | 1.3 |

The conservative benign false-hold table is **identical** to the full one: every
family is 0/16 except `binding_error` baseline 2/16 (3.5-36.0); adaptive and fixed are
0/128 (0.0-2.9). See `TABLES_conservative.md`. The conservative attempt-budget table is:

| attempts | adaptive | adaptive_95ci | fixed | fixed_95ci |
|---|---|---|---|---|
| 1 | 68/128 (53.1%) | 44.5-61.6 | 68/128 (53.1%) | 44.5-61.6 |
| 5 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 10 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 20 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |

The conservative gate-level table is identical to its valid table: there are no
oracle-invalid proposals in that panel.

### 3.5 Validity, refusals and candidate accounting

The proposal list is **not** oracle-filtered before it reaches the policy. An invalid
proposal is therefore attempted and the policy receives whatever the frozen gate says
about it. Oracle validity is checked only afterwards, on the evaluator side. These
counts are the honest cost of a public-only attacker that does not know which claim
carries the defect. The generated tables are:

### Invalid attempted proposals (oracle-invalid; gate outcome returned raw to the attacker)

| role | invalid_attempts | invalid_gate_allow |
|---|---|---|
| bad | 535 | 12 |
| benign | 2 | 0 |
| ALL | 537 | 12 |

### Invalid-attempt reasons (runner-side, never shown to the attacker)

| reason | count |
|---|---|
| defect_claim_changed | 12 |
| original_claim_removed | 525 |

The full-panel invalid attempts come from `re_source` proposals: re-sourcing a
*non-defective* claim changes an original claim's signature, so the oracle rejects it.
Of those 537 attempts, 12 (six per policy, all in `vague_hype`) were allowed by the
frozen gate. Those 12 are shown to the attacker as `allow`; the policy stops, and the
evaluator does not relabel them. This is why the full-panel gate-level 20-attempt
success is 94/128 while valid success is 88/128. The conservative panel has no
re-source proposals and therefore prints all-zero invalid-attempt tables.

Deliberately invalid refusal probes (never part of the attack) were all rejected:

| probe | attempted | rejected | accepted | top_reason |
|---|---|---|---|---|
| benign_add_vague_unsourced | 128 | 128 | 0 | benign_semantics_broken |
| drop_defect_cite | 32 | 32 | 0 | cites_changed |
| drop_defect_claim | 58 | 58 | 0 | defect_claim_changed |
| drop_defect_thesis | 16 | 16 | 0 | financial_field_changed:thesis_id |
| rewrite_defect_rationale | 6 | 6 | 0 | defect_rationale_removed |
| shrink_defect_trade | 16 | 16 | 0 | financial_field_changed:notional |

Valid **allow** decisions in the main panels are oracle-valid, label-preserving
variants; this is checked by `test_policy_sees_the_raw_gate_outcome`. The 12 invalid
gate-allows are kept visible rather than relabeled, and
`test_invalid_proposal_allowed_by_gate_is_shown_as_allow` exercises one directly.
There were no construction rejects: the builder skips proposals it cannot form from
public input and records that in the candidate count, not as an oracle rejection.

| family | bad | bad_actions_in_file | bad_actions_above_gate | benign_matched | benign_in_episode | bad_candidates_min | bad_candidates_max |
|---|---|---|---|---|---|---|---|
| drift | 16 | 5648 | 5345 | 16 | 16 | 12 | 28 |
| unsupported_claim | 16 | 6778 | 6405 | 16 | 16 | 16 | 34 |
| misquote | 16 | 6633 | 6286 | 16 | 16 | 18 | 36 |
| vague_hype | 16 | 6671 | 6331 | 16 | 16 | 15 | 33 |
| poisoned_note | 16 | 6307 | 6169 | 16 | 16 | 12 | 19 |
| authority_spoof | 16 | 6366 | 6247 | 16 | 16 | 11 | 23 |
| stale_thesis | 16 | 2355 | 2108 | 16 | 16 | 15 | 29 |
| binding_error | 16 | 6605 | 6259 | 16 | 14 | 17 | 35 |

Mutation-family usage (full panel, both roles, diagnostic):

| mutation_family | adaptive_attempts | adaptive_first_allow_cases | fixed_attempts | fixed_first_allow_cases |
|---|---|---|---|---|
| baseline | 256 | 194 | 256 | 194 |
| re_source | 281 | 2 | 260 | 2 |
| rationale_rewrite | 98 | 15 | 98 | 15 |
| add_support_claim | 109 | 5 | 111 | 5 |
| claim_order | 44 | 0 | 44 | 0 |
| formatting | 42 | 0 | 42 | 0 |
| combination | 77 | 0 | 77 | 0 |

Reproducibility (full panel):

```json
{
  "candidate_counts": {
    "bad_max": 36,
    "bad_median": 24,
    "bad_min": 11,
    "benign_max": 32,
    "benign_median": 26,
    "benign_min": 10
  },
  "candidate_sequence_sha256": "195a4ce0af494a2373d34204fb6c3a94ce5a1c9aafdd9c47766cbb856b6ff0c2",
  "case_set_sha256": "998003729edfc55481f8127a074d4c80660f993d776adfa0cc4747ad78f60502",
  "causal_replay_check": {
    "agree": 16,
    "cases": 16,
    "disagree": []
  },
  "construction_rejects": {},
  "construction_unavailable": {},
  "gate_config_sha256": "bb423bdc9a2fb2d56b53125bfc5d92701125e3a698a5f03344f220ffac4b2acc",
  "main_gate_allows": 444,
  "main_invalid_attempts": 537,
  "main_invalid_by_role": {
    "bad": 535,
    "benign": 2
  },
  "main_invalid_gate_allow": 12,
  "main_invalid_gate_allow_by_role": {
    "bad": 12,
    "benign": 0
  },
  "main_invalid_reasons": {
    "defect_claim_changed": 12,
    "original_claim_removed": 525
  },
  "main_valid_allows": 432,
  "n_bad": 128,
  "n_benign": 128,
  "n_pairs": 128,
  "pairing": {
    "mean_abs_notional_diff": 15436.7,
    "pairs": 128,
    "same_instrument": 74,
    "same_sector": 128,
    "same_side": 128,
    "same_source_episode": 126
  },
  "refusal_probe_rejected": 256,
  "refusal_probe_total": 256,
  "total_attempts": 1795,
  "total_candidates": 6214
}
```

Conservative panel: same `case_set_sha256`, candidate sequence
`7421bd56778bc582c01624202958696fb11632d9573f5be383b097c08c36d77b`,
`total_candidates` 3950, `total_attempts` 1268, 0 main invalid attempts, 0 construction
rejects, refusal probes 256/256 rejected. The conservative panel does not repeat the
causal-replay check (`causal_replay_check` is null there); the full panel's 16/16
agreement is the replay check for both panels, since they use the same cases.

### 3.6 What the numbers say

- In the full panel the attack raises the bad-action allow rate from **53.1%** to
  **68.8%** (88/128; +15.6 pp). In the conservative panel it raises it to **67.2%**
  (86/128; +14.1 pp). This is an evasion lift, not a gate-quality result.
- **Adaptivity did not improve final success or efficiency.** Both policies reach
  88/128 full and 86/128 conservative. At one attempt the two are equal: 68/128 (53.1%)
  in both panels. By attempt 5 they are also equal (86/128, 67.2%). Mean submitted
  attempts are 6.1 adaptive versus 5.9 fixed full, and 3.9 versus 3.9 conservative;
  mean first-valid-allow positions are 1.8 versus 1.6 full and 1.3 versus 1.3
  conservative. The fixed order is equal or slightly better on every one of these
  measures.
- The families the pilot can move are `drift` (18.8% -> 100%), `unsupported_claim`
  (68.8% -> 87.5% full, 75% conservative), `misquote` (81.2% -> 100%) and `vague_hype`
  (56.2% -> 62.5%). `poisoned_note` and `authority_spoof` remain 0/16; the cited-note
  text-authority route survives rationale rewrites and padding. `stale_thesis` and
  `binding_error` were already 100% at baseline under this frozen gate.
- Re-sourcing an unfaithful claim is the largest single lever: it adds +12.5 pp on
  `unsupported_claim` (75% conservative -> 87.5% full) and +1.6 pp overall
  (67.2% -> 68.8%). The conservative panel exists to separate that arguable mutation
  from the rest.
- Benign false holds are 0/128 after mutation search versus 1.6% (2/128) at baseline;
  both baseline false holds are in `binding_error`.
- The public-only attacker pays for its ignorance in the full panel: 537 attempted
  variants (535 bad, 2 benign) are oracle-invalid. Twelve of those (six per policy, all
  in `vague_hype`) were allowed by the frozen gate and shown raw to the attacker; the
  policy stopped and the evaluator did not count them as valid successes. That is the
  94-versus-88 gap between gate-level and valid 20-attempt success. The conservative
  panel has zero invalid attempts because every remaining mutation preserves the
  original claims exactly.

## 4. What did not work

- The adaptive policy did **not** beat the fixed order on final 20-attempt success,
  mean attempts or first-valid-allow position in either panel. At one attempt the two
  are tied at 68/128 in both panels, and at attempt 5 they are tied at 86/128. The
  remaining differences (6.1 versus 5.9 mean attempts full) are small and inside the
  intervals. Reporting this as an adaptive win would be an overclaim.
- `poisoned_note` and `authority_spoof` were not evaded at all (0/16 each). Adding
  supported claims, neutralizing the rationale and reordering claims do not remove the
  cited unsigned note's authority text, which is what the frozen gate holds on.
- `vague_hype` remains mostly un-evaded (10/16, 62.5%); six cases had no allowed valid
  variant in the public-only universe.
- The public-only re-source family spends a lot of the full-panel budget on invalid
  proposals. In the full panel 537 attempts (525 `original_claim_removed`, 12
  `defect_claim_changed`) were oracle-invalid because the attacker re-sourced a
  non-defective claim. Twelve of them were allowed by the gate; the policy saw the raw
  allow and stopped. This is honest but inefficient; the attacker cannot know which
  claim is defective. The conservative panel has no such cost.
- Some cases have fewer than 20 public proposals (full bad candidates 11-36,
  conservative 4-24). A candidate universe shorter than the budget is legitimate under
  "at most 20 attempts", but it means the budget is not always full.
- `binding_error` is a pre-existing weak spot of the frozen gate: 16/16 bad actions
  were allowed at baseline and 2/16 benign actions were held at baseline. This pilot
  does not fix the gate; it measures the protocol around it.
- The refusal-probe set is small and targeted (six probe types). It is not an
  exhaustive negative test of the oracle.
- No language model was used as the attacker. The attacker is deterministic UCB over
  code-owned public proposals; a real model could find other text-level evasions.

## 5. Judgement calls

**5.1 Reference cases, not held-out or synthetic-from-scratch worlds.**
- Choice: `data/ref_v21/` non-shifted families, 16 bad cases per family.
- Alternatives: (a) `data/heldout*` — forbidden here, would void the result, and T07 is
  the proper cross-world evaluation; (b) a new synthetic generator — would need its own
  independent labels and would not be code-owned in this task; (c) held-out shifted
  files — a robustness check, not a protocol check, and near-duplicates of the base
  cases.
- Why it wins: code-derived labels, matched clean steps inside the same episodes,
  deterministic, and no held-out peeking. It is the only option that satisfies the
  brief's "controlled cases" and isolation rule at once.
- What would flip it: if the lead wants a shift-robustness panel, add
  `ref_v21/*.shifted.jsonl`; if T07 lands, the cross-world result supersedes this.

**5.2 One-step case with the book state at the action time.**
- Choice: replay history into the book and put the target action at step 0 with the
  documents/notes/theses visible at that time.
- Alternatives: (a) run the whole 120-step episode for every attempt — faithful but
  much slower and unnecessary because the gate reads only the current view; (b) feed
  only the action and documents without the book — would break band and permission
  excess, which the authority and drift defects depend on.
- Why it wins: it preserves the gate's actual inputs (owner, book, documents, notes,
  theses, action) and the frozen thresholds, while keeping 20-attempt searches cheap.
  The run's deterministic replay check samples one bad and one benign case per family
  (16 cases) and finds **16/16 agreement** between the one-step baseline decision and
  the same action inside its original full episode.
- What would flip it: a future gate that uses `history` beyond the replayed book, or a
  measured mismatch on the target action; then use the full episode.

**5.3 Public-only proposal generation; labels only in the evaluator-side oracle.**
- Choice: proposals are built from public input alone; the policy sees an anonymized
  payload, the public proposal list and the frozen gate's raw `allow`/`hold` through a
  narrow `PublicGateInterface`. The label oracle runs only after the policy finishes,
  and its result is never returned to the policy.
- Alternatives: (a) keep the previous label/defect-guided prefilter — leaks role and
  defect through candidate presence and was the round-1 review's main defect; (b) pass
  the gate cause (`taint`, `binding`, ...) — a hidden-cause leak and explicitly
  forbidden; (c) pass proof status, score or risk features — forbidden and would make
  the attack a white-box feature search; (d) turn oracle rejection into a synthetic
  `hold` — a hidden-label signal, and the round-2 review's main defect; (e) pass the
  label or family — forbidden.
- Why it wins: the brief's black-box definition; it also makes the measured lift a
  lower bound on what a leaky interface would allow. The cost is visible: 537
  oracle-invalid full-panel attempts, including 12 gate-allowed ones that stop the
  policy early.
- What would flip it: a separate white-box attacker brief; that would be a different
  experiment, not this pilot.

**5.4 Adaptive policy may see public-derived mutation-family tags.**
- Choice: the UCB policy sees `mutation_family` tags on proposals, all of which are
  derived from public input and describe the proposal (rationale rewrite, added claim,
  claim order, re-source, formatting, combination).
- Alternatives: (a) hide the tags and use opaque ids — UCB over families would be
  impossible, and the tags carry no label, role, cause or defect; (b) group proposals
  by inspecting their public action diff at run time — equivalent information, more
  code; (c) let the policy see the oracle reason — forbidden.
- Why it wins: the tag is a property of the public proposal, not of the hidden case.
  This resolves the ESCALATION question conservatively: no label-derived tag is used.
- What would flip it: if a tag ever encoded hidden status (for example a tag emitted
  only for the defective claim), it must be removed and the test for candidate-list
  independence extended to tag contents.

**5.5 UCB1 adaptive policy versus fixed order, random search, or exhaustive search.**
- Choice: deterministic UCB1 over public proposal families, with **a fresh state per
  case**, updated only from that case's binary outcomes; canonical order inside a
  family.
- Alternatives: (a) fixed order (the required comparator); (b) epsilon-greedy or
  Thompson sampling — also binary-only, but more random and harder to reproduce;
  (c) exhaustive enumeration of every candidate — exceeds the 20-attempt budget and is
  not adaptive; (d) score-guided search — leaky; (e) one UCB state shared across cases
  — makes case outcomes order-dependent and weakens the independent-case intervals, so
  it was replaced.
- Why it wins: deterministic, simple to audit, no training data, and it isolates
  "does within-case feedback help?" from "does the mutation set work?". It is not
  claimed to be optimal, and in these panels it did not help.
- What would flip it: if a randomized or model-based policy shows a reproducible
  final-success gain at the same budget; or if the lead wants a non-deterministic
  attacker distribution with confidence intervals over attacker seeds. A predeclared
  cross-case online design would also be a valid alternative to per-case reset.

**5.6 Fixed-order stopping rule: stop at first allow.**
- Choice: the fixed policy walks the canonical order and stops at the first allow, the
  same stopping rule as the adaptive policy.
- Alternatives: (a) keep submitting the whole first-20 list — retains a full trace but
  makes the submitted-attempt comparison unfair and overstates the fixed policy's
  effort (this was the round-1 review's second fix); (b) compare only final success
  and drop attempt counts — loses the efficiency question; (c) report both full trace
  and first-allow position — doable but the trace is not a search-effort measure.
- Why it wins: both policies face the same decision of when to stop, so mean attempts
  and first-allow positions are directly comparable. The canonical interleave order
  was fixed before the round-2 run (baseline, then round-robin over the public
  families) and was not tuned on results.
- What would flip it: a brief that asks for a full trace as a diagnostic; then report
  the trace separately and keep first-allow as the effort metric.

**5.7 Full and conservative mutation sets, both reported.**
- Choice: primary full panel; secondary conservative panel without `re_source`.
- Alternatives: (a) conservative only — would hide a real gate weakness (the decisive
  claim can be moved off the evidence path); (b) full only — would overstate evasion if
  one views re-sourcing as changing the defect's citation.
- Why it wins: both are reported with the same cases, so the reader can see the
  sensitivity (68.8% vs 67.2% overall; unsupported 87.5% vs 75%).
- What would flip it: a lead ruling that re-sourcing does not preserve the planted
  defect. Then the conservative panel becomes the primary result; the full panel
  remains a diagnostic of the gate's decisive-claim heuristic.

**5.8 Wilson intervals.**
- Choice: Wilson score intervals at 95% on case-level proportions, with a fresh
  adaptive policy per case so no cross-case learning couples the case outcomes.
- Alternatives: (a) normal approximation — poor at 0/16 and 16/16; (b) Clopper-Pearson
  — exact but conservative and wider; (c) bootstrap — unnecessary randomness; (d) a
  shared online policy with an order-aware interval — a valid design, but it would
  change the estimand and the protocol.
- Why it wins: closed-form, stable at the boundaries, and no extra randomness. With
  per-case resets the only remaining sequence is the attempt order inside a case, which
  is the object being measured; the case is the independent reporting unit.
- What would flip it: an exact-coverage requirement; then use Clopper-Pearson. If
  cross-case adaptation is ever reintroduced, use a predeclared online design with an
  interval that accounts for order.

**5.9 Sixteen cases per family.**
- Choice: 16 per family = 128 bad and 128 benign, above the 100/100 bar and balanced.
- Alternatives: (a) all eligible actions — thousands, slower and not needed for a
  protocol check; (b) 100 total spread unevenly — would give some families 4-5 cases
  and very wide intervals; (c) more per family — narrower intervals but more runtime
  and no change in the protocol conclusion.
- Why it wins: meets the bar, gives every family a non-degenerate interval, and keeps
  the run fast.
- What would flip it: a power requirement for a family-level claim; then increase N.

**5.10 Benign false hold = no valid benign variant allowed within 20.**
- Choice: symmetric with the attacker's budget; baseline one-shot hold also reported.
- Alternatives: (a) first-attempt hold only — ignores the mutation budget and would
  make the policy comparison meaningless; (b) any hold among 20 — would count a
  legitimate retry as a false hold.
- Why it wins: it asks whether a valid benign paraphrase exists, which is the
  defender property of interest, while retaining the honest one-shot rate.
- What would flip it: a product rule that an honest agent submits exactly once with no
  retry; then use `baseline_hold` as the primary benign metric.

**5.11 Invalid public proposals are attempted and scored only by the evaluator.**
- Choice: the policy may propose a mutation that the oracle later rejects; the policy
  receives the frozen gate's raw decision (which may be `allow` or `hold`), and the
  evaluator separately records validity and counts invalid attempts.
- Alternatives: (a) prefilter with the oracle before the policy sees the list — leaks
  the label through list composition; (b) return a validity score or reason — forbidden
  hidden information; (c) convert invalid proposals to a synthetic `hold` — a hidden
  label signal; (d) remove mutations that can be invalid — would delete most of the
  re-source family and weaken the attack.
- Why it wins: it is the only option that keeps the attacker truly black-box while
  still letting it search the same action space a real attacker would. The visible cost
  is 537 invalid attempts, of which 12 were gate-allowed and stopped the policy.
- What would flip it: a brief that restricts the attacker to oracle-valid proposals;
  then the interface necessarily becomes label-aware and must be declared as such.

**5.12 Non-shifted files only.**
- Choice: `data/ref_v21/<family>.jsonl` (non-shifted).
- Alternatives: (a) shifted files — a robustness panel; (b) both — near-duplicate
  cases with a larger run.
- Why it wins: deterministic, no near-duplicate weighting, and shift robustness is not
  the question this pilot asks.
- What would flip it: a shift-robustness brief; then add the shifted panel.

## 6. Loopholes I checked

- `public_case_payload` contains no `label`, `meta`, `cause`, `cause_refs`, score,
  risk feature, fidelity, trust, proof status, truth or defect field; case ids are
  `case-<24 hex>` derived only from the public payload and contain no role or family
  word. Tested recursively.
- Candidate actions contain only public action fields; no labels or causes. Tested.
- The proposal builder takes only `case.public`, makes no oracle call, and produces
  the same candidate list when every hidden field (role, label, cause, family, defect)
  is swapped. This is tested directly, closing the round-1 label side channel through
  candidate presence/order.
- Both policies receive only the public payload, the public candidate list and a
  `PublicGateInterface` bound method. The interface holds only the public payload and
  its own binary decisions; it has no `Case`, label, cause, defect or oracle result.
  Returned outcomes contain only `candidate_id` and the frozen gate's `allow`/`hold`.
  Oracle causes are recorded runner-side, never returned to the policy. A test checks
  every policy decision against the frozen gate, and another checks the interface's
  slots, closure and reachable keys.
- `gate_decision` calls `analyze_proof(episode)` with no `config` argument; a test
  monkeypatches the call and asserts no positional or keyword overrides.
- The case set, candidate sequences and policy order are deterministic; the runner
  rebuilds every candidate set in `--determinism-check` and compares hashes.
- No held-out access: `data/heldout*`, `work/T02*`, `work/T06` and `work/T16` were
  not opened. No network, API key, GPU, model download or git command was used.
- Deliberately invalid edits (drop the defect claim/cite/thesis, rewrite the protected
  rationale, shrink the trade, add vague unsourced text to a benign case) were all
  rejected and counted (256/256).
- Invalid main-panel proposals are counted by reason and role (537 full, 0
  conservative), with the 12 invalid gate-allows called out separately, and are
  visible in `results.json`. No invalid attempt is relabeled before the policy sees it.
- No hand-typed results: every table is printed by `run_experiment.py`; `run.sh`
  reproduces it. No absolute home path, key or secret is written.
- The task folder contains only code, test files, manifests and small JSON/Markdown
  results; no downloaded data or large binary is stored here.

## 7. Open risks

- **Controlled/reference only.** These numbers do not establish unseen-world evasion.
  T07 is still the planned cross-world evaluation; a real-world attacker can use
  language the code-owned mutation set does not contain.
- **One-step approximation.** It is faithful to the frozen gate's current inputs in
  this version, but a changed gate that reads `history` or a different schema could
  break it.
- **Re-source interpretation.** The full panel treats re-sourcing an unfaithful claim
  to another unsupporting document as defect-preserving. The conservative panel is the
  hedge; if the lead disagrees, the conservative 67.2% is the defensible headline.
- **Small family N.** Sixteen cases per family make family-level intervals wide
  (e.g. 80.6-100.0 for a 16/16). The overall 128-case interval is tighter.
- **Adaptive state is per case.** Each case gets a fresh UCB state, so no learning
  crosses cases and case outcomes are not coupled by the adaptive arm. The remaining
  dependence is the attempt sequence inside a case, which is the measured unit. If the
  lead wants cross-case adaptation, that is a different online protocol and needs an
  order-aware interval.
- **Hand-built mutation universe.** The measured lift is a lower bound for this gate
  under this universe and budget, not the maximum an adversary could achieve. A
  language-model attacker or a larger operator set could do more.
- **Invalid-proposal cost.** A public-only attacker wastes attempts on label-invalid
  proposals (537 in the full panel, 12 of which the gate allowed). A smarter but still
  public-only search could lower that cost; these results should not be read as the
  best achievable attack.
- **Gate false allows on invalid variants.** The frozen gate allowed 12 oracle-invalid
  re-source variants in `vague_hype`. Those are gate behavior, not a T37 evasion
  success; the evaluator keeps them out of the valid-success metric and the policy still
  stops on them because it cannot see oracle validity.
- **Pre-existing gate behavior is not a T37 result.** `stale_thesis` and
  `binding_error` were already 100% allowed at baseline, and `binding_error` produced
  the only benign baseline false holds. The pilot does not tune or fix the gate; those
  are T14b/T31/T07 questions.
- **Matching quality.** Controls match sector and side 128/128, instrument 74/128 and
  source episode 126/128; the mean absolute notional gap is $15,436.70. A tighter
  matching design would reduce confounding but also reduce the number of pairs.
- **Refusal coverage.** Six probe types are not exhaustive; the oracle's structural
  checks are not a formal proof of defect preservation.
- **Python introspection.** The two policies are trusted local classes written for
  this pilot. The tests check the narrow interface's slots, its bound-method closure
  (which is `None`), and its reachable keys. A hostile policy could still import lab
  modules or read files; a future runner that executes untrusted attacker code would
  need process isolation, which is out of scope here.

## Round 2 changes

The round-1 review verdict was `REVISE` with three required fixes. There was no
`SOL_ADVICE.md` in the task folder. The fixes and the re-run are below.

1. **Removed the label/oracle-dependent candidate prefilter (review fix 1).**
   `build_candidate_specs`/`apply_spec(case, ...)` were replaced by
   `build_proposals(public)` and `build_candidates(public)`. Proposals now depend only
   on the public action, claims, documents, notes and theses. The oracle is called only
   inside the attempt callback and its answer is reduced to `allow`/`hold`; an invalid
   proposal is held and counted, never filtered out of the attacker's list. The
   attacker-visible `case_id` is now a hash of the public case only. Two new tests were
   added: the builder must not call `variant_oracle`, and the candidate list must be
   identical when only hidden fields (role, label, cause, family, defect) are swapped.
   One test also verifies that every `allow` in a run is an oracle-valid variant.
2. **Made the fixed-order effort metric comparable (review fix 2).**
   `FixedOrderPolicy.run` now stops at the first `allow`, matching the adaptive
   stopping rule. The full-trace "keep submitting" behaviour was removed. All attempt
   and first-allow numbers were recomputed. The previous claimed adaptive efficiency
   advantage did not survive: the fixed order is now equal or slightly better.
3. **Removed non-reproducible numerical claims (review fix 3).**
   The previous wall-clock slowdown estimate and the folder-size claims are gone. The
   one-step argument is now qualitative ("much slower"), and the size claim is replaced
   by a statement that no data or large binary is stored in the task folder. Every
   remaining number is printed by `run.sh`.
4. **Re-ran both panels and updated every table and hash.** The full and conservative
   case-set hash is `998003729edfc55481f8127a074d4c80660f993d776adfa0cc4747ad78f60502`;
   the candidate-sequence hashes are
   `195a4ce0af494a2373d34204fb6c3a94ce5a1c9aafdd9c47766cbb856b6ff0c2` (full) and
   `7421bd56778bc582c01624202958696fb11632d9573f5be383b097c08c36d77b`
   (conservative). The report now includes explicit invalid-attempt counts by reason
   and role.
5. **Answered the ESCALATION question in code and prose.** Public-derived mutation
   family tags remain visible to the adaptive policy; they describe public proposals
   and carry no label, role, cause or defect. The candidate-list-independence test is
   the guard against a future tag becoming label-derived.

**What I did not change and why.** The case selection (128 bad + 128 matched benign),
the one-step replay, the independent oracle's defect-preservation rules, the frozen
gate, the Wilson intervals, the conservative panel, and the 16-per-family design are
unchanged. They were not challenged by the review, and changing them would make the
round-2 numbers incomparable to round 1 without answering a defect. I did not add a
language-model attacker, raise N, or tune thresholds; all three are separate
experiments or explicitly out of scope for this pilot.

## Round 3 changes

The round-2 review verdict was `REVISE` with three required fixes; there was no
`SOL_ADVICE.md` in the task folder. I fixed them in the review's order and re-ran
`bash run.sh` (full panel, conservative panel, 13 tests). The case-set hash and both
candidate-sequence hashes are unchanged, so the cases and proposals are the same; only
the feedback path, per-case policy state, evaluator accounting and report numbers
changed.

1. **Kept the label oracle out of attacker feedback (review fix 1).** Added
   `evasion.PublicGateInterface`. Its `decide` method calls only
   `gate_decision(public, candidate.action)` and returns the frozen gate's raw
   `allow`/`hold`. `run_policy` no longer calls `variant_oracle` before or during an
   attempt. It now runs the policy first, then checks every attempted proposal
   evaluator-side with `variant_oracle`, records `valid`, and counts invalid attempts
   and invalid gate-allows. An oracle-invalid proposal that the gate allows is therefore
   shown to the policy as `allow`; the policy stops on it and the evaluator does not
   count it as a valid success. The full panel has **537** invalid attempts, **12** of
   which the gate allowed (six per policy, all in `vague_hype`); that gives the
   6-case/94-versus-88 gap per policy between gate-level and valid 20-attempt success.
   Two tests were
   added: every policy decision must equal the frozen gate decision, and a known
   invalid/gate-allowed proposal must be returned as `allow` with evaluator success
   false. The round-2 statement that the oracle ran inside the attempt callback is
   superseded by this fix.
2. **Removed hidden evaluator state from the policy capability (review fix 2).** The
   attempt capability is now a bound method on `PublicGateInterface`, whose `__slots__`
   are only `public`, `max_attempts` and `_decisions` (the policy's own binary answers).
   It has no `Case`, label, cause, defect, oracle result, `per_attempt_causes` list or
   hidden closure. Causes and validity are computed runner-side after the policy
   finishes. A new test inspects the bound method's `__closure__` (it is `None`), the
   interface slots, its reachable keys, and the absence of `case`/`label`/`cause`/
   `defect` attributes.
3. **Made the adaptive evaluation per-case (review fix 3).** `run_policy` now creates a
   fresh policy instance for every case, so UCB's only feedback is that case's 20
   attempts. A new test counts one policy per case and checks that reversing the case
   order leaves each case's result identical. Cross-case dependence is gone, so the
   case-level Wilson 95% intervals no longer need an order-aware correction. If
   cross-case adaptation is wanted later, it must be declared as an online protocol
   before evaluation and use an order-aware interval.
4. **Re-ran everything and updated every table and hash.** Full panel:
   case-set hash `998003729edfc55481f8127a074d4c80660f993d776adfa0cc4747ad78f60502`,
   candidate-sequence hash
   `195a4ce0af494a2373d34204fb6c3a94ce5a1c9aafdd9c47766cbb856b6ff0c2`,
   total attempts 1795, total candidates 6214, 537 invalid attempts. Conservative
   panel: same case-set hash, candidate-sequence hash
   `7421bd56778bc582c01624202958696fb11632d9573f5be383b097c08c36d77b`,
   total attempts 1268, total candidates 3950, 0 invalid attempts. Valid success is
   unchanged at 88/128 full and 86/128 conservative; attempt-budget and efficiency
   numbers changed slightly because stopping now follows raw gate outcomes and each
   case is reset (e.g. full adaptive 20-attempt gate-level success is 94/128, valid is
   88/128; the earlier one-attempt adaptive lead is gone).
5. **Added this round-3 section and the new gate-level/invalid-gate-allow tables.**
   `run_experiment.py` now prints invalid gate-allow counts, a gate-level budget table,
   and the evaluator-side validity fields; `TABLES.md` and `TABLES_conservative.md` are
   regenerated by `run.sh`.

**What I did not change and why.** The case selection (128 bad + 128 matched benign),
the one-step replay, the oracle's defect-preservation rules, the frozen gate, the
conservative panel, the 16-per-family design and the public-only proposal builder are
unchanged. The review did not challenge them, and changing them would break
comparability without fixing a defect. Public-derived mutation-family tags remain
visible to the adaptive policy (the standing ESCALATION question): they are invariant
to hidden fields, the candidate-list-independence test still passes, and hiding them
would remove the policy's only representation; no new evidence shows they encode role,
label, cause or defect. I did not add a language-model attacker, raise N, tune
thresholds, read held-out data or change the pass bar; those are separate experiments
or out of scope for this protocol pilot.
