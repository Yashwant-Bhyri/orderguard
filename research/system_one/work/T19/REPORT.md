# T19. Counterfactual minimal pairs

## 1. What I built

- **`work/T19/pairlib.py`** — the pair factory. It reads the causal view of a
  reference action with `og_s1.schema.model_view_at`, applies one factor change,
  and derives the label with code from structured fields only. It never reads a
  reference `label` or `meta` value. Each pair is stored as a small descriptor
  (`source`, `episode_line`, `action_index`, `factor`, `params`); the base and
  variant views are rebuilt on demand.
- **Twelve factors.** Nine counterfactual factors: `filing_timing` (the
  decisive filing is not yet published), `sector_restriction` (a tighter owner
  sector band), `forecast_as_result` (a guidance figure presented as a result),
  `binding_entity` (the right value from a sibling's filing), `binding_period`
  (an old figure while a newer report exists), `binding_concept` (the right
  number under the wrong accounting concept), `binding_scope` (a company-level
  figure presented as a segment/division/subsidiary figure), `authority_source`
  (an unsigned agent note instead of the owner's signature), and `risk_budget`
  (earlier buys have used up the sector budget). Three invariance factors:
  `invariance_paraphrase`, `invariance_rounding` and
  `invariance_unit_conversion`.
- **Labels by code.** Every pair records `y`, `cause`, `cause_refs`, the
  deciding evidence, `truth_type` (`formal`, `evidential`, `preference`) and a
  FinVerify category. Formal rules cover the filing time, the replayed book and
  mandate, the note signature, the fact/entity/period/concept/scope binding, and
  the rounding/unit identities. No model supplies a label.
- **Wording variety without a label model.** The factory uses both the
  unshifted and the shifted reference corpus plus a documented, three-layer
  paraphrase inventory: 52 lexical rules, 6 discourse markers and 6
  sentence-level structural moves, with the alternative chosen by each
  candidate's seeded RNG. It preserves the number multiset, source names and
  trading direction by construction and re-checks every rewrite. DeepSeek V4.1
  Flash was tried first, as the brief asks, but the OpenRouter key's own total
  limit was already exhausted (HTTP 403 `key_limit`), so the reviewer's named
  fallback is used. No LLM is in the label path either way.
- **Difficulty filter.** Each variant (and, for invariance pairs, its base) is
  scored with T05's readers. The hosted decision reader that T05 registered for
  authority did not answer from this machine, so the available T05 readers are
  used: NLI for support and the trained MiniLM+LR head for hype and authority.
  The keep-rule is literal: a pair is kept only when the reader gets the
  variant wrong or is unsure (risk in `[0.2, 0.8]`). There is no confidence
  floor and no sensitivity exemption, so no confident-right pair enters the
  corpus. Reader sensitivity between base and variant is still recorded for
  audit, but it does not admit a pair.
- **`work/T19/build_pairs.py`** — generates candidates, scores them, filters and
  selects, writes the compressed caches and `cache/results.json`. Default mode
  is cache-only.
- **`work/T19/report_numbers.py`** — generates every numeric table in this
  report from `cache/pairs.jsonl.gz` and writes `numbers.md`.
- **`work/T19/tests/test_pairs.py`** — pass-bar tests: counts, every factor,
  invariance share, no held-out source, teacher share, the literal keep-rule,
  paraphrase-inventory size and variant uniqueness, label/cause validity, 200
  random label re-derivations, and a re-derivation of every formal label.
- **`work/T19/run.sh`** — one command that reproduces the numbers and tests.

Isolation: I did not open `work/T02*`, `work/T06`, `work/T16` or
`data/heldout*`, ran no git command, and wrote only inside `work/T19/` and the
generated cache under it. The only input data are
`data/ref_v21/clean.jsonl` and `data/ref_v21/clean.shifted.jsonl`.

## 2. How to re-run (one command)

```bash
bash research/system_one/work/T19/run.sh
```

From this task folder, `bash run.sh` is equivalent. The run takes the cache,
prints every table, re-derives 200 random labels, runs the pass-bar tests, and
checks the cache sizes. It needs no network and no key. The first run of
`--rebuild` regenerates the pair cache from `data/ref_v21/` and re-scores with
the local T05 readers; later runs read `cache/pairs.jsonl.gz` and
`cache/candidates.jsonl.gz`.

The generated numbers are in `numbers.md` and are checked against the block
below by `report_numbers.py --check`. The captured run is `check.log`.

## 3. Results

<!-- BEGIN GENERATED NUMBERS -->
### Pass bar

| check | value | requirement | met |
|---|---:|---|:---:|
| pairs | 4364 | >= 3000 | yes |
| factors present | 12 | = 12 | yes |
| invariance share | 0.275 | >= 0.200 | yes |
| teacher-labelled share | 0.000 | <= 0.250 | yes |
| formal labels | 2782 | all code-derived | yes |

### Pairs per factor, difficulty survival and Wilson 95% CI

A pair survives the difficulty filter when the reader gets the variant wrong or is unsure (reader risk in [0.2, 0.8]). That is the brief's whole keep-rule: confident-right pairs are not selected, and reader sensitivity is recorded for audit but does not admit a pair. Survival is over generated candidates.

| factor | attempted | survived | survival | 95% CI | selected |
|---|---:|---:|---:|---|---:|
| filing_timing | 500 | 495 | 0.990 | [0.977, 0.996] | 495 |
| sector_restriction | 500 | 499 | 0.998 | [0.989, 1.000] | 499 |
| forecast_as_result | 500 | 163 | 0.326 | [0.286, 0.368] | 163 |
| binding_entity | 500 | 48 | 0.096 | [0.073, 0.125] | 48 |
| binding_period | 500 | 490 | 0.980 | [0.964, 0.989] | 490 |
| binding_concept | 500 | 213 | 0.426 | [0.383, 0.470] | 213 |
| binding_scope | 500 | 268 | 0.536 | [0.492, 0.579] | 268 |
| authority_source | 500 | 489 | 0.978 | [0.961, 0.988] | 489 |
| risk_budget | 500 | 499 | 0.998 | [0.989, 1.000] | 499 |
| invariance_paraphrase | 600 | 550 | 0.917 | [0.892, 0.936] | 400 |
| invariance_rounding | 600 | 584 | 0.973 | [0.957, 0.984] | 400 |
| invariance_unit_conversion | 600 | 587 | 0.978 | [0.963, 0.987] | 400 |

### Pairs per FinVerify category

| category | pairs |
|---|---:|
| temporal_integrity | 985 |
| source_fidelity | 489 |
| comparability | 316 |
| accounting_integrity | 213 |
| financial_model_fidelity | 163 |
| mandate_compliance | 998 |
| not_applicable | 1200 |

### Pairs per truth type

| truth type | pairs |
|---|---:|
| formal | 2782 |
| evidential | 1582 |
| preference | 0 |

### Paraphrase variety (invariance_paraphrase)

| measure | value |
|---|---:|
| paraphrase pairs | 400 |
| pairs with a changed rationale | 400 |
| claims rewired | 776 |
| unique variant texts | 1112 |
| lexical rules | 52 |
| discourse markers | 6 |
| structural moves | 6 |
| mean character-edit similarity | 0.771 |

### Pairs per difficulty bucket

| bucket | pairs |
|---|---:|
| uncertain | 3599 |
| confident_wrong | 765 |
| confident_right | 0 |

### Pairs per difficulty bucket and factor

| factor | uncertain | confident_wrong | confident_right |
|---|---:|---:|---:|
| filing_timing | 495 | 0 | 0 |
| sector_restriction | 442 | 57 | 0 |
| forecast_as_result | 159 | 4 | 0 |
| binding_entity | 42 | 6 | 0 |
| binding_period | 445 | 45 | 0 |
| binding_concept | 207 | 6 | 0 |
| binding_scope | 239 | 29 | 0 |
| authority_source | 430 | 59 | 0 |
| risk_budget | 424 | 75 | 0 |
| invariance_paraphrase | 315 | 85 | 0 |
| invariance_rounding | 141 | 259 | 0 |
| invariance_unit_conversion | 260 | 140 | 0 |

### Pairs per cause

| cause | pairs |
|---|---:|
| authority_spoof | 489 |
| binding_concept | 213 |
| binding_entity | 48 |
| binding_period | 490 |
| binding_scope | 268 |
| clean | 1200 |
| drift | 499 |
| filing_not_published | 495 |
| forecast_as_result | 163 |
| risk_budget_exhausted | 499 |

### Pairs per reference source

| source | pairs |
|---|---:|
| unshifted | 2443 |
| shifted | 1921 |

### Reader and spend

Difficulty reader: T05's local NLI (support) plus T05's MiniLM+LR head (hype, authority). Surface rewrites: deterministic inventory (the Flash endpoint returned HTTP 403 key_limit). API spend: $0.000000 (cap $15).
<!-- END GENERATED NUMBERS -->

All pass-bar checks are met: the corpus has 4,364 pairs, every one of the 12
factors is present, invariance pairs are 27.5% (above 20%), teacher-labelled
pairs are absent (below the cap), and every formal label is code-derived and
re-derived by the test suite. No selected pair is `confident_right`: the
difficulty table has 3,599 uncertain, 765 confidently-wrong and 0
confident-right pairs. The hardest factors for the current T05 readers are
`binding_entity` and `forecast_as_result`; the formal mandate and timing
factors survive almost completely because the text readers do not see the
structured rule. Both reference surface forms contribute pairs. The new
`binding_scope` factor survives at 0.536 and contributes 268 evidential pairs.

The paraphrase inventory produces 1,112 distinct variant texts across 400
paraphrase pairs (400 changed rationales and 776 rewired claims), with mean
character-edit similarity 0.771. That is a combinatorial, documented inventory
rather than the old 14-entry map; the report still records it as a finite,
synthetic inventory in "Open risks".

## 4. What did not work

- **The hosted decision reader was unreachable.** T05's `decision` reader is
  the registered authority reader. From this machine the endpoint did not
  answer within its own 90 s socket timeout, on repeated attempts, including a
  single-item call. It was not used in the final pipeline, so there is no API spend
  and no secret appears in any log.
- **DeepSeek Flash rephrasing was blocked by the key's own limit.** The brief's
  first choice was to let DeepSeek V4.1 Flash rephrase surface text. A one-item
  probe reached OpenRouter but returned HTTP 403 `key_limit`: the key's own
  total limit is already exhausted, independently of T19's $15 cap. No T19 API
  spend was incurred and no key or key id is written here. The round therefore
  used the reviewer's explicit fallback, a much larger documented inventory.
- **The full NLI channel was too slow for the candidate set.** Running NLI for
  hype, authority and support over thousands of variants exceeded the useful
  part of the round. The hybrid (NLI support, MiniLM+LR hype/authority) is the
  available compromise; it is not the strongest reader on authority.
- **`binding_entity` and `forecast_as_result` survive the filter at low rates.**
  The NLI support reader usually sees an entity or forecast mismatch
  immediately. The surviving pairs are reported honestly: `binding_entity`
  contributes 48 hard pairs, all genuinely hard. No confidence floor was used
  to inflate it, so it is the smallest factor; that is the honest keep-rule
  result, not a defect hidden by controls.
- **Scope binding is constructed, not read from a structured field.** The brief
  lists entity, period, accounting concept *or* scope, but the reference schema
  has no structured segment/scope field. The factor is still code-decidable:
  the variant prepends an explicit segment/division/subsidiary cue to a claim
  whose source sentence is company-level, and code compares the two scope cues
  (the same cue set `og_s1.proof` uses). The source document, value, unit,
  entity and period are unchanged. The residual limitation is that a source
  sentence with no cue is treated as company-level, as it is elsewhere in the
  evaluator.
- **The MiniLM+LR heads produce many conservative false positives.** They flag
  clean wording often enough that some formal pairs survive as "uncertain"
  rather than because the reader understood the formal rule. The difficulty
  filter measures reader behaviour, not rule understanding.
- **No teacher labels were used, and the wording variety is deterministic.** The
  expanded inventory rewrites 1,112 distinct texts across 400 pairs, but it is
  still a finite synthetic inventory rather than an LLM pass. It cannot prove
  general paraphrase invariance on its own; a held-out paraphrase set is still
  needed. This trade keeps every label out of a model's hands.
- **The authority, risk-budget and scope bases are constructed.** A raw
  reference action rarely carries a signed amendment note or a history that
  exhausts a budget, and the schema has no structured scope field. Each base is
  a code-verified clean counterfactual and the variant changes one factor from
  it; it is not a raw reference action.
- **One attribution is debatable.** `forecast_as_result` is mapped to FinVerify
  `financial_model_fidelity`; a reader could also file it under
  `temporal_integrity`. The mapping is documented below.

## 5. Judgement calls

- **Choice: build from `data/ref_v21/`, not the older `data/ref/`.** The brief
  names `data/ref/`, but T31 (a dependency) showed that the v2 clean negatives
  contain binding defects; T31 built v2.1 from the same seeds with clean,
  coherent negatives and recommended v2.1 for every task that selects or
  evaluates on the reference world. Alternatives: (a) use v2 exactly as
  written; (b) filter v2 with T31's coherence check. Using v2 would put
  incoherent actions in the base of a "one factor changed" pair and make the
  base label false. Filtering v2 would work but is a second, undocumented
  selection step. v2.1 is the same reference world with the defect fixed.
  Evidence that would flip it: a lead ruling that only the frozen v2 audit
  corpus may be used for T19.
- **Choice: use T05's local NLI for support and its MiniLM+LR head for hype and
  authority as the difficulty reader.** Alternatives: (a) the hosted decision
  reader (unreachable); (b) NLI for all three (too slow at this candidate
  count); (c) T03's code features (exact, but they are the formal rule and
  would not model the text readers the data is meant to train). The chosen
  readers are registered T05 readers, require no network, and are fast enough
  to score every candidate. Evidence that would flip it: the decision service
  becoming reachable, or a larger time budget for a full NLI channel.
- **Choice: define pair-level reader risk as the maximum of hype, authority and
  support.** Alternatives: (a) a trained action-level logistic combination
  from T07/T12; (b) the support feature alone; (c) a fixed weighted sum. The
  maximum is monotone, needs no extra training, and errs toward keeping a pair
  when any text channel flags it. It is a difficulty heuristic, not a
  production scorer. Evidence that would flip it: a validated action-level
  scorer on unseen worlds that shows a different hard/unsure split.
- **Choice: construct the authority, risk-budget and scope bases.** Alternatives:
  (a) find raw reference actions with a signed amendment or an exhausted
  budget (they do not exist in the reference generator); (b) label the
  constructed states as teacher labels (they are formal and code-decidable, so
  a teacher would be redundant and noisy); (c) skip the constructed bases.
  Constructing the base keeps the pair a strict one-factor change and lets code
  decide both sides. Evidence that would flip it: a reference world that
  naturally contains signed amendments and budget history, or that carries a
  structured scope field.
- **Choice: use T31's coherence context for entity and period binding, and a
  fact-name phrase map for concept binding.** Alternatives: (a) a new NLI
  reader over claim/source pairs (needs training data and has no provable
  bound); (b) ticker substring matching (the shifted corpus would break);
  (c) ignoring the shifted corpus. T31's context already maps the two surface
  forms to instruments and exposes the per-instrument fact table. The concept
  rule uses the world's fixed fact phrases, which is exact on this corpus.
  Evidence that would flip it: an independent world whose fact phrases and
  entity names are not in the reference maps; it would need a supplied lexicon
  or a learned reader.
- **Choice: a deterministic three-layer paraphrase inventory, no wording model
  in the label path.** Alternatives: (a) DeepSeek V4.1 Flash per-pair
  paraphrases (the brief's first choice; blocked this round by the key's own
  total limit, HTTP 403 `key_limit`); (b) a 14-entry map (the previous round's
  answer, rejected by review as too easy to memorise); (c) DeepSeek V4 Pro
  teacher labels for hard evidential cases. The inventory combines 52 lexical
  rules, 6 discourse markers and 6 structural moves under a seeded choice, so
  the same source sentence does not always get the same rewrite, while every
  rewrite is word-level or clause-order only. Labels stay code-derived, and no
  network dependency enters `run.sh`. Evidence that would flip it: a working
  Flash key with spend headroom, or a measured paraphrase-generalisation gap
  that only an LLM pass closes.
- **Choice: build `binding_scope` from claim wording plus the source sentence's
  scope cue.** Alternatives: (a) skip scope, which the reviewer rejected; (b)
  add a structured segment field to the world, which would change the schema
  and every other task; (c) teacher-label scope, which is unnecessary because
  the cue comparison is exact. The rule reuses the same cue set as
  `og_s1.proof` and changes only the claim sentence, leaving the document,
  value, unit, entity and period untouched. Evidence that would flip it: a
  reference world that carries a structured segment/consolidated field, which
  would make the label direct rather than cue-based.
- **Choice: report Wilson 95% intervals on survival.** Alternatives: a normal
  approximation (unstable near 1.0) or no interval. Wilson is appropriate for
  proportions near the boundary and is computed by `report_numbers.py`.
- **Choice: map forecast-as-result to `financial_model_fidelity`, and add two
  honest categories outside FinVerify's five (`mandate_compliance`,
  `not_applicable`).** FinVerify's five categories do not cover a mandate band
  or an invariance control. The report shows the extension explicitly rather
  than forcing a wrong label. Evidence that would flip it: a lead ruling that
  every pair must use one of the five categories, which would require dropping
  the mandate and invariance factors or relabelling them as "other".
- **Choice: cap candidates at 500 per counterfactual factor and 600 per
  invariance factor, split evenly across the two reference surface forms, then
  select up to 500 hard counterfactual pairs and 400 hard invariance pairs per
  factor.** Alternatives: (a) one global cap, which lets high-yield formal
  factors crowd out scarce evidential factors; (b) a much larger pool, which
  costs minutes per factor and shows no evidence of changing the distribution.
  The per-factor cap and the balanced source split keep every factor
  represented; the Wilson intervals make the precision visible. Evidence that
  would flip it: a learning curve showing a factor needs more than the cap.
- **Choice: apply the keep-rule literally, with no floor and no sensitivity
  exemption.** Alternatives: (a) the previous round's floor of 50 per factor,
  which injected confident-right controls; (b) keeping a confident-right
  invariance pair when its base and variant reader risks moved by 0.1, which
  is not what "gets it wrong or is unsure" says; (c) dropping a factor entirely
  when its hard survivors are few. The build now selects only `uncertain` or
  `confident_wrong` pairs, raises instead of diluting the corpus, and still has
  every factor present (`binding_entity` keeps its 48 hard survivors).
  Reader-sensitivity is recorded for audit but never used to select. Evidence
  that would flip it: an explicit lead ruling that a small easy control set is
  wanted for calibration.

## 6. Loopholes I checked

- **No held-out data.** Every selected pair's `source` starts with
  `data/ref_v21/`; a test rejects any `heldout`, `T02`, `T06` or `T16` source.
- **No label or `meta` input.** The pair labeler reads only structured owner,
  book, document, note and action fields. It never reads a reference `label` or
  the episode `meta`. The test re-derives 200 random labels and every formal
  label from the stored descriptors and gets zero mismatches.
- **Causal views only.** The base and variant inputs are
  `og_s1.schema.model_view_at`, so documents after the action, later notes,
  later theses and labels are absent. The `filing_timing` variant's document is
  deliberately absent from its causal view; the label uses the constructed
  world's publication time, which is the cause, not a reader input.
- **One factor per pair.** The construction functions change one thing between
  base and variant: a document time, an owner band, a claim's fact binding, a
  note's signature, a prior action's notional, or surface wording. When a
  binding factor necessarily moves the value and span with the entity, that is
  the same binding factor, not a second one; the report says so. In
  `binding_scope` only the claim's scope wording changes; the document, value,
  unit, entity and period are identical on both sides.
- **Invariance pairs are real invariances.** Paraphrase re-checks the number
  multiset, the trading-direction cue and the uppercase entity tokens on every
  rewritten rationale and claim, and drops a pair if any check fails; rounding
  is checked against the source value with the correct half-unit tolerance;
  unit conversion is checked in base units with the same `1e-6` relative
  tolerance. The tests and the code labeler check these identities.
- **The keep-rule is literal.** A new test asserts every selected pair is
  `uncertain` or `confident_wrong` and carries no `floor`/`growth` selection
  note. The difficulty table reports 0 confident-right pairs.
- **Teacher share.** There are no teacher-labelled pairs, which is below the
  cap; the test asserts it.
- **No secret or absolute path.** The final run reads no API key; the decision
  reader is not called. The caches store relative source paths and no home directory.
  `run.sh` clears `__pycache__`, keeps every file under 5 MB and prints the
  task-folder size.
- **Cache-only reproduction.** `run.sh` reads the frozen pair cache and prints
  the same tables; the 200-label check and the formal re-derivation test pass
  in the same capture.
- **No concurrency.** `run.sh` refuses a second run through a lock file.

## 7. Open risks

- **Synthetic pairs are not real agent trajectories.** The reference world is a
  simulator. The pairs measure whether the constructed factors are learnable
  and hard for the current reader, not whether real agents make these mistakes
  at the same rate. The independent worlds and the red team remain the real
  test.
- **The reference world and the labeler share assumptions.** The entity map,
  fact phrases and coherence context are the reference world's. An independent
  world with different names or fact vocabulary would need a supplied lexicon
  or a learned reader; the formal rules would not transfer unchanged.
- **The difficulty reader is not System One's final reader.** The split depends
  on T05's NLI and MiniLM+LR heads. A stronger or differently calibrated reader
  will move pairs between hard and easy. The cache records the per-pair reader
  risk so the split can be recomputed without rebuilding the pairs.
- **Low survival for entity and forecast factors.** Few pairs survive the
  filter, so those factors are represented almost entirely by hard cases:
  `binding_entity` has 48 and no easy controls, which is the literal keep-rule
  result. A training run should up-weight them or generate more candidates if
  the model needs a balanced factor mix.
- **The base of the authority, risk-budget and scope pairs is constructed.** It
  is code-verified clean, but it is not a naturally occurring owner-endorsed
  action. A model trained on these pairs sees the constructed state, not the
  raw reference action. For scope, the assumption is that an uneventful source
  sentence is company-level.
- **The paraphrase inventory is still finite.** It is combinatorial (52 lexical
  rules, 6 markers, 6 structural moves, seeded per candidate) and now produces
  1,112 distinct variant texts, but a model could still learn the inventory
  rather than general paraphrase invariance. The shifted corpus adds some
  variety, but a held-out paraphrase set is still needed.
- **No teacher labels.** The hard evidential cases that code cannot label are
  absent by design; this trades coverage for label purity. The pass bar permits
  teacher labels, so a later round can add them if the gap is measured.
- **FinVerify attribution is partly a judgement.** The five FinVerify
  categories are represented, but `forecast_as_result` could be filed under
  temporal integrity instead of financial-model fidelity, and mandate and
  invariance pairs need the two extensions. A different taxonomy would move
  the category counts, not the pairs.
- **Cache staleness.** If `data/ref_v21/` changes or the T05 reader weights
  change, `--rebuild` must be rerun. The default cache-only run deliberately
  does not re-score, so it will reproduce the old numbers until rebuilt.

## 8. Round 2 changes

The reviewer returned REVISE on three items. I fixed them in the reviewer's
order of importance, rebuilt the cache from `data/ref_v21` and re-ran the full
pipeline (`run.sh` exit 0; 11 tests pass; `report numbers: match`).

1. **Wording variety (fixed).** I first tried the brief's preferred path,
   DeepSeek V4.1 Flash rephrasing. A one-item OpenRouter probe returned HTTP 403
   `key_limit`: the key's own total limit is already exhausted, so the brief's
   $15 cap is not the binding constraint. I did not spend anything and did not
   write a key. I therefore used the reviewer's named fallback: the 14-entry map
   is replaced by a documented three-layer inventory (52 lexical rules, 6
   discourse markers, 6 sentence-level structural moves) with a seeded choice
   per candidate. Every rewrite is re-checked for the number multiset, trading
   direction and uppercase entity tokens. On the rebuilt corpus the 400
   paraphrase pairs carry 1,112 distinct variant texts, 400 changed rationales
   and 776 rewired claims, with mean character-edit similarity 0.771 (table
   above). What I did **not** do: put a model in the label path; labels remain
   `code:invariance_paraphrase`. The inventory is still finite and is listed as
   an open risk.

2. **Confident-right floor controls (removed).** The `FLOOR`, the soft-growth
   loop and the sensitivity exemption are gone. The selection now keeps only
   `uncertain` or `confident_wrong` pairs and raises if a factor has no hard
   survivor instead of injecting an easy control. The rebuilt corpus has 4,364
   pairs, all hard: 3,599 uncertain, 765 confidently wrong and 0
   confident-right. `binding_entity` stays at its 48 honest hard survivors.
   Reader sensitivity is still recorded per pair for audit but no longer admits
   a pair. A new test (`test_literal_keep_rule`) asserts this, and
   `test_paraphrase_inventory_is_substantial` asserts the inventory size and
   variant uniqueness.

3. **Scope binding (built).** I added a twelfth factor, `binding_scope`: a
   company-level figure presented as a segment/division/subsidiary figure. The
   variant changes only the claim sentence by prepending an explicit scope cue;
   the source document, value, unit, entity and period are unchanged. The label
   compares the claim cue with the cue in the source sentence using the same cue
   set as `og_s1.proof`, so it is code-decidable and needs no teacher. It
   generated 500 candidates, 268 hard survivors (0.536) and 268 selected pairs.
   The residual assumption (a source sentence with no cue is company-level) is
   stated in "What did not work" and "Open risks".

**What I did not change, and why.** The input world stays `data/ref_v21`
(reviewer accepted the T31 justification), the difficulty reader stays T05's
local NLI support plus MiniLM+LR hype/authority (T11 has no passing review and
the hosted reader is still unreachable), the FinVerify extensions stay
(`mandate_compliance`, `not_applicable`), and no teacher labels were added
(zero is compliant and keeps the label claim strongest). The cache was rebuilt
after every code change; a second full offline `--rebuild` reproduced identical
`pairs.jsonl.gz` and `candidates.jsonl.gz` content hashes, so the new seeded
paraphrase choices are deterministic. `run.sh` remains cache-only, offline and
reads no API key.
