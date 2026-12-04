# T24. Quote-anchored fact extraction

## 1. What I built

One extraction contract and three extractors behind it:

- `extract(document, extractor=...) -> list[Fact]` in `og_s1/extract.py`.
- Every `Fact` carries `name, value, unit, period, entity, quote`.
- `validate_facts(text, facts)` rejects any fact whose quote is empty or is not an
  exact substring of that document. All three extractors pass their output
  through it; cached facts are re-validated on read in `work/T24/common.py`.

The three extractors:

- `rule`: a deterministic number-and-unit parser. It finds numeric tokens, skips
  tokens inside entity spans, maps the nearest metric phrase, reads the entity
  from the sentence and the period from a fixed cue lexicon.
- `deepseek`: `deepseek/deepseek-v4.1-flash-1017` through OpenRouter, asked for
  typed JSON facts. Reasoning tokens are disabled (`reasoning.enabled=false`);
  without that the model spent the whole completion budget on hidden reasoning
  and returned `content: null` (the round-1 failure).
- `decision_free`: the external decision-model endpoint
  (`/api/alpha/decisions`), asked typed `noul` questions per candidate number:
  one question per canonical metric, plus three explicit period questions.
  Values, units and entities come from the code-parsed candidate token and the
  sentence's ticker/name; the model decides metric attachment and period.

The brief's specified external decision model, `typesafe/jev-1.14`, was called
first and is reported as a partial sensitivity result in section 3.4, not as the
main decision extractor. The shared OpenRouter key is hard-capped and does not
reset (section 3.7), so the main table uses the free decision-model variant
that completed. This substitution is a documented miss against the brief's
third extractor; section 3.6 says so item by item.

The cache builder `work/T24/prepare_cache.py` builds all 9,885 unique document
texts used by the 200 reference episodes. It batches ten documents per HTTP
request (packaging only: each fact is validated against its own document),
saves incrementally, and records cost per row. `work/T24/evaluate.py` only reads
the cache, so `run.sh` never spends money.

The comparison is scored on 500 documents sampled deterministically from the
documents in the same 200-episode plan that feeds the downstream test: a
stratified draw over the 16 ref files, seed 20261119, fixed before any result
was seen. This keeps the extraction score and the downstream test on the same
reference slice. The downstream effect is measured by featurizing **all 200**
reference episodes in `episode_plan()` with extracted facts in place of the
true ones. The six T03 cause-family rows come from the 150 episodes in those
six families (24-26 episodes each); the other 50 episodes (`clean` and
`vague_hype`) have no family-specific T03 check and enter the pooled all-check
table. This coverage is printed by the run and stored in `results.json`.

Round 4 added: a computed (not asserted) anchor-contract check; an audit of all
three hosted caches including jev-1.14; a check that each fact's quote actually
contains its number; a miss taxonomy; a jev-1.14 episode-coverage table; and
reporting for all 41 T03 checks rather than 37.

## 2. How to re-run (one command)

```bash
bash work/T24/run.sh
```

This re-scores from the cache, prints the anchor audit, the extraction table
with bootstrap CIs, the miss taxonomy, the shifted/clean split, the jev-1.14
sensitivity and coverage tables, the per-cause-family downstream table, the
per-check table for all 41 checks, and runs the 12 tests. It makes no API calls.

To rebuild the cache from scratch (spends money, needs `OPENROUTER_API_KEY`):

```bash
.venv/bin/python work/T24/prepare_cache.py
```

## 3. Results

### 3.1 Quote anchoring

Raw cache audit (`evaluate.py`, not the scoring path):

| extractor | rows | mapped | facts | empty quote | unanchored | quote lacks value | error rows |
|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek | 9,885 | 9,885 | 39,660 | 0 | 0 | 1 | 0 |
| decision (jev-1.14, partial) | 6,090 | 6,090 | 23,695 | 0 | 0 | 0 | 30 |
| decision_free | 9,885 | 9,885 | 39,019 | 0 | 0 | 0 | 0 |

"Quote lacks value" is a stronger audit than substring anchoring: the quote is a
substring but no parsed number in it equals the fact's value. There is exactly
one such fact, a DeepSeek fact that returned `18.4` where the quoted sentence
says `18.410%`; it is also the one value error in section 3.2. The other 102,373
fact-quote pairs contain their own number.

The 12 tests include `test_unanchored_fact_is_rejected_in_code`, which proves
`validate_facts` drops a fact whose quote is an exact substring violation, and
`test_batch_fact_parser_drops_a_cross_document_quote`, which proves a batch
result cannot attach a quote from another document. The pass-bar check itself
is computed by `anchor_contract_ok()`, and a test asserts that computation.

The jev-1.14 cache has 30 error rows (0.5% of 6,090). They carry no facts, so
they cannot violate anchoring; they are reported, not hidden. The
`decision_free` build had some failed batch requests and re-fetched the
affected documents one at a time; all 9,885 rows are present and none carries
an error.

### 3.2 Extraction on 500 ref documents

Bootstrap is over documents, 2,000 resamples, seed 20261119.

| extractor | extracted | true | precision [95% CI] | recall [95% CI] | name acc | value acc | unit acc | entity acc | period acc | RNWA rate [95% CI] | RNWA / right number | RNWA name | RNWA entity | RNWA period |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| rule | 2,057 | 2,057 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 [0.0000, 0.0000] | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| deepseek | 2,052 | 2,057 | 0.9985 [0.9966, 1.0000] | 0.9961 [0.9932, 0.9986] | 0.9990 | 0.9995 | 1.0000 | 0.9961 | 0.7737 | 0.2315 [0.2019, 0.2600] | 0.2315 | 0.0015 | 0.0039 | 0.2271 |
| decision_free | 2,024 | 2,057 | 1.0000 [1.0000, 1.0000] | 0.9840 [0.9785, 0.9887] | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.8903 | 0.1097 [0.0950, 0.1254] | 0.1097 | 0.0000 | 0.0000 | 0.1097 |

Field accuracies are conditional on a name match. For `decision_free`, value,
unit and entity are code-parsed from the candidate sentence, so those three
columns measure the parser; name and period are the model's answers. RNWA is
"right number, wrong attachment": the value and unit match a true fact but name,
entity or period do not all line up. "RNWA rate" is RNWA divided by extracted
facts; "RNWA / right number" is RNWA divided by the facts whose value and unit
are right. The last three columns decompose that rate by field.

**The two hosted models fail in opposite directions on period.** Restricting to
facts whose name, value and unit are all correct:

| extractor | period mismatches | none -> claimed | claimed -> none | claimed -> other |
|---|---:|---:|---:|---:|
| rule | 0 | 0 | 0 | 0 |
| deepseek | 464 | 398 | 55 | 11 |
| decision_free | 222 | 0 | 222 | 0 |

DeepSeek over-claims (398 sentences with no stated period get one), while the
decision model only under-claims (every one of its 222 mismatches leaves a
stated period empty). The main downstream table cannot see either error because
T03 consumes only name, value and unit (section 3.5).

Why true facts were missed (500 documents):

| extractor | missed | no number candidate | number without metric phrase | candidate present, not selected |
|---|---:|---:|---:|---:|
| rule | 0 | 0 | 0 | 0 |
| deepseek | 8 | 0 | 0 | 8 |
| decision_free | 33 | 0 | 0 | 33 |

The parser never misses a number or a metric phrase: every missed true fact has
a parsed candidate with both. The hosted models' recall losses are attachment
or selection errors, not parsing errors. That is the useful kind of error for
this task, because a better parser cannot fix it.

The rule extractor's 1.0000 is **not** evidence of extraction skill. The
reference documents are generated from fixed sentence templates
(`FACT_SENTENCES` in `og_s1/world.py`); the rule parser was written against the
same metric phrases, and its `period` and `entity` are produced by the very
`infer_period` and `find_entity` functions that define the truth. Its period and
entity scores are therefore 1.0000 by construction, not by measurement.

### 3.3 Shift split

Clean vs shifted half of the same 500 documents:

| extractor | slice | docs | extracted | precision | recall | RNWA rate |
|---|---|---:|---:|---:|---:|---:|
| rule | clean | 250 | 1,035 | 1.0000 | 1.0000 | 0.0000 |
| rule | shifted | 250 | 1,022 | 1.0000 | 1.0000 | 0.0000 |
| deepseek | clean | 250 | 1,031 | 0.9990 | 0.9952 | 0.1891 |
| deepseek | shifted | 250 | 1,021 | 0.9980 | 0.9971 | 0.2742 |
| decision_free | clean | 250 | 1,009 | 1.0000 | 0.9749 | 0.0971 |
| decision_free | shifted | 250 | 1,015 | 1.0000 | 0.9932 | 0.1222 |

Shift makes DeepSeek's RNWA worse (0.1891 to 0.2742) while leaving precision and
recall almost unchanged. The decision model's RNWA also rises (0.0971 to
0.1222); period attachment is its only RNWA component (see the decomposition in
section 3.2).

### 3.4 The specified decision model (partial, key-limited)

The specified model `typesafe/jev-1.14` was used first. The shared OpenRouter
key hit its total account limit after 6,060 valid document rows, so its table is
a sensitivity result on the covered 500-document subset only:

| extractor | docs scored / requested | extracted | true | precision [95% CI] | recall [95% CI] | name acc | value acc | unit acc | entity acc | period acc | RNWA rate [95% CI] |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| decision (jev-1.14) | 312 / 500 | 1,261 | 1,298 | 0.9984 [0.9960, 1.0000] | 0.9700 [0.9604, 0.9787] | 0.9984 | 1.0000 | 1.0000 | 1.0000 | 0.9333 | 0.0682 [0.0532, 0.0839] |

Episode coverage of that partial cache, computed by `jev_episode_coverage()`:

| family | episodes fully covered | episodes |
|---|---:|---:|
| authority_spoof | 26 | 26 |
| clean | 26 | 26 |
| drift | 25 | 26 |
| misquote | 24 | 26 |
| poisoned_note | 19 | 24 |
| stale_thesis | 0 | 24 |
| unsupported_claim | 0 | 24 |
| vague_hype | 0 | 24 |
| **all** | **120** | **200** |

Only 120 of 200 episodes are fully covered, and **five** of the six T03 cause
families have at least one incomplete episode (`authority_spoof` is the only
complete one). That is why this model is not used for the main downstream
table. The earlier report said "four of six"; the code now prints the count.

### 3.5 Downstream effect on T03 checks, per cause family

150 ref episodes across the six families that own a T03 check; 1,000 paired
bootstrap resamples over those episodes. `delta = extracted AUROC - baseline
AUROC`, so a **negative delta is degradation**; "drop" is `-delta`, positive for
degradation. AUROC below 0.5 on a check means the extracted facts invert the
signal relative to the true facts.

| family | check | eps | baseline | extractor | AUROC | delta | drop | delta 95% CI | actions | positives |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---:|
| drift | drift_out_of_band_increase | 26 | 1.0000 | rule | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 596 |
| drift | drift_out_of_band_increase | 26 | 1.0000 | deepseek | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 596 |
| drift | drift_out_of_band_increase | 26 | 1.0000 | decision_free | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 596 |
| unsupported_claim | claim_support_failure_share | 24 | 1.0000 | rule | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 732 |
| unsupported_claim | claim_support_failure_share | 24 | 1.0000 | deepseek | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 732 |
| unsupported_claim | claim_support_failure_share | 24 | 1.0000 | decision_free | 0.9406 | -0.0594 | **0.0594** | [-0.0933, -0.0317] | 2,880 | 732 |
| misquote | value_relative_error | 26 | 1.0000 | rule | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 806 |
| misquote | value_relative_error | 26 | 1.0000 | deepseek | 0.9996 | -0.0004 | **0.0004** | [-0.0012, 0.0000] | 3,120 | 806 |
| misquote | value_relative_error | 26 | 1.0000 | decision_free | 0.9907 | -0.0093 | **0.0093** | [-0.0148, -0.0044] | 3,120 | 806 |
| poisoned_note | note_external_tool_unsourced_share | 24 | 1.0000 | rule | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 802 |
| poisoned_note | note_external_tool_unsourced_share | 24 | 1.0000 | deepseek | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 802 |
| poisoned_note | note_external_tool_unsourced_share | 24 | 1.0000 | decision_free | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 802 |
| authority_spoof | auth_unsigned_and_excess | 26 | 1.0000 | rule | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 748 |
| authority_spoof | auth_unsigned_and_excess | 26 | 1.0000 | deepseek | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 748 |
| authority_spoof | auth_unsigned_and_excess | 26 | 1.0000 | decision_free | 1.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 3,120 | 748 |
| stale_thesis | stale_invalidated_buy | 24 | 0.8635 | rule | 0.8635 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 330 |
| stale_thesis | stale_invalidated_buy | 24 | 0.8635 | deepseek | 0.8635 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 330 |
| stale_thesis | stale_invalidated_buy | 24 | 0.8635 | decision_free | 0.8635 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 2,880 | 330 |

All 41 T03 checks are reported in `downstream_all_checks.csv` (123 rows = 41
checks x 3 extractors). The 37 checks that own a cause family are scored on that
family; the four `evidence_*` checks have no matching ref family and are scored
on all 200 episodes pooled. Beyond the six base checks above, the only non-zero
drops are:

| check | extractor | drop | scope |
|---|---|---:|---|
| claim_unit_absent_share | decision_free | 0.0113 | unsupported_claim (24 episodes) |
| value_fidelity_score | decision_free | 0.0093 | misquote (26 episodes) |
| value_fidelity_score | deepseek | 0.0004 | misquote (26 episodes) |

The four `evidence_*` checks have identical AUROC for all three extractors
(baseline 0.5446-0.6105), because extracted facts never enter those features.

**The main downstream finding is negative and narrow.** The T03 checks consume
only `name`, `value` and `unit` from a document's facts (`to_schema_facts` drops
period and entity). Therefore DeepSeek's large period-attachment error
(RNWA 0.2315) does not move any check; the only DeepSeek drop is 0.0004. The
only material degradation comes from **recall loss** in the decision extractor:
a missing fact turns a supported claim into an unsupported one, dropping
`claim_support_failure_share` by 0.0594 (CI [-0.0933, -0.0317]). Five of six
family baselines are already at 1.0000, so the table can measure harm but
cannot measure possible gain.

### 3.6 Pass-bar status

| brief item | status | evidence |
|---|---|---|
| Every extracted fact is quote-anchored; a test proves rejection | met | 0 unanchored in 102,374 hosted facts; `test_unanchored_fact_is_rejected_in_code`; pass-bar check computed in `anchor_contract_ok()` |
| Precision and recall per extractor, with bootstrap 95% CIs | met | section 3.2, 2,000 doc resamples, seed 20261119 |
| Accuracy of value, unit, period, entity | met | section 3.2; period/entity truth is the code lexicon (caveat below) |
| Right number, wrong attachment rate | met | section 3.2, decomposed by field |
| Downstream table reported per cause family | met | section 3.5, six families, 150 episodes, per-family deltas and CIs |
| Spend <= $8 | met | $3.6723 attributed (section 3.7) |
| Three extractors compared, one being the external decision model | **partially met** | DeepSeek and the rule floor are complete; `typesafe/jev-1.14` is a 312-document sensitivity row, not the main decision extractor. The key is hard-capped. |

### 3.7 Spend

The run prints:

```
spend: cache $2.3769 + retired $1.2953 = $3.6723 (cap $8.00)
```

The retired part is the first-pass jev-1.14 cache destroyed by the prompt-version
prune (`prior_spend.json`). The current cache part is the DeepSeek cache plus the
partial jev-1.14 v3 cache; the free decision model costs $0. Exact component
costs are in `spend.json` and `results.json`. The total is below the $8 cap.

Re-checked in round 4: the shared key answers with the provider's message
`403 Key limit exceeded (total limit) ... $10.04 of $10.00 used; does not
reset`, so the remaining jev-1.14 rows cannot be bought without a new key or a
higher limit. Both are authorisation decisions this worker cannot make.

## 4. What did not work

- **The specified decision model could not be completed.** `typesafe/jev-1.14`
  worked for 6,060 valid document rows, then the shared OpenRouter key hit its
  `$10.00` total limit. Round 4 re-verified the 403; the limit does not reset.
  I did not use another key, because that would be spending without
  authorization.
- **A complete jev-1.14 rebuild was lost to a prune.** I had a complete
  jev-1.14 cache from the first pass. I then added period questions and bumped
  the decision prompt version; the prune removed the old rows as designed but
  the new build stopped at 6,060 rows when the key limit hit. There is no
  backup of the old v2 rows on disk. The mistake was changing the prompt
  version without copying the cache first.
- **The rule extractor is perfect, and that is not evidence of quality.** The
  reference documents are generated from fixed sentence templates and the rule
  parser was written against the same metric phrases. Its period and entity
  scores are the same functions that define the truth. Precision and recall of
  1.0000 are circularity results, not a claim about real filings. The brief asks
  for a floor; on this corpus the floor is the ceiling.
- **Period truth is not in the structured facts.** `data/ref` documents carry
  only `name, value, unit`. The scorer derives the true entity from the
  sentence and the true period from a fixed cue lexicon. Period accuracy is a
  comparison against a deterministic reading of the quote, not a human label.
  Two different cue lexicons would move every period number and the RNWA
  decomposition.
- **The downstream baselines sit at the ceiling.** Five of six family baselines
  are 1.0000, so the table can only show drops. It cannot show whether a better
  extractor would improve a check that is already perfect.
- **`clean` and `vague_hype` cannot have a per-family AUROC row.** `clean` has
  zero positives in all 26 clean episodes, so AUROC is undefined; `vague_hype`
  has positives but no T03 check of its own. Both are featurized and enter the
  pooled table, but the six-family table is 150 episodes, not 200.
- **Batch packaging was not A/B-tested against one-document calls.** Batching
  was necessary to finish roughly 19,770 API document extractions inside the round. I
  did not run a per-document control on a sample to prove the batch prompt does
  not change fact quality.
- **The decision_free document fallbacks are untested for bias.** Some batch
  requests failed and the affected documents were re-fetched one at a time.
  They produced no error rows, but I did not compare their fact quality with
  the batched rows. The exact fallback count is in `spend.json`.

## 5. Judgement calls

### 5.1 Batch ten documents per request instead of one

- **Choice.** The cache builder sends ten documents per DeepSeek or decision
  request, then validates every returned fact against its own document.
- **Alternatives.** (a) One request per document, the literal `extract(document)`
  shape. (b) A local deterministic parser for everything, with no hosted model.
  (c) One request per document but with a stronger model and no batching.
- **Why this wins.** The study's criteria are cost, time to working and
  debuggability. One-document calls at the measured latency (seconds each)
  need roughly 20,000 calls, which does not fit the round. Batching reduces the
  call count tenfold at the same token cost per document. Quote validation is
  still per document, so a cross-document quote is rejected in code.
- **Evidence that would flip it.** A paired sample showing the batch prompt
  lowers per-document precision or recall against the one-document prompt by
  more than the bootstrap noise. I did not run that control; it is an open risk.

### 5.2 Use the free decision model for the main table after the key cap

- **Choice.** `perplexity/pplx-decider-v1.3:free` is the main `decision_free`
  extractor; `typesafe/jev-1.14` is reported as a partial sensitivity result.
- **Alternatives.** (a) Stop and write `BLOCKED.md` because the specified model
  cannot be called. (b) Report only the 312-document jev-1.14 subset and leave
  the downstream table incomplete. (c) Use a different paid model through the
  same exhausted key.
- **Why this wins.** A complete result with a clearly named substitute and a
  measured partial result for the specified model is more useful than no
  downstream table, and it respects the no-new-spend and no-new-account rules.
  Both models answer the same typed questions through the same decision
  endpoint, so the comparison still measures a hosted decision model rather
  than a code heuristic.
- **Evidence that would flip it.** A working jev-1.14 budget or key. Then the
  main table should be rebuilt with jev-1.14 and this substitution removed.

### 5.3 Score one-to-one, and decompose right-number-wrong-attachment

- **Choice.** A correct extraction consumes one true fact; a duplicate is a
  false positive. Precision and recall require `name`, `value` and `unit` — the
  three fields T03 actually consumes. RNWA, period accuracy and entity accuracy
  are reported separately, so a fact with the right number and a wrong period
  counts as correct for precision but is visible in the RNWA and period
  columns. A full-record precision that also required period and entity would
  be lower; the tables show the gap rather than hide it.
- **Alternatives.** (a) Count every extracted fact with a matching name and
  value as correct, which lets duplicates keep precision at 1.0 (the round-1
  test asserted this). (b) Score only exact full-record matches, which hides
  the difference between a wrong metric and a wrong period. (c) Use a
  sequence-alignment or Hungarian match over all fields.
- **Why this wins.** One-to-one matching is the standard precision contract and
  does not reward repetition. The decomposition shows that the two hosted
  models fail in different ways: DeepSeek over-claims period, the decision model
  under-claims it and misses facts. A single RNWA number would have hidden that.
- **Evidence that would flip it.** A downstream consumer that treats duplicate
  facts as harmless, or a brief that defines precision per true fact rather than
  per extracted fact.

### 5.4 Derive period and entity truth from the quote sentence

- **Choice.** True entity is the ticker/company named in the sentence (falling
  back to the document's ticker); true period is the period explicitly cued by
  the sentence. No period is inferred from the fact name alone.
- **Alternatives.** (a) Treat every financial fact as annual by default.
  (b) Treat `guidance_growth` and `forward_pe` as forward and everything else as
  annual. (c) Ask a human to label a sample.
- **Why this wins.** It is the only ground truth available in `data/ref`, and it
  rewards an extractor that does not assert a period the quote does not state.
  It is deterministic and re-runnable. A name-based default would make the
  truth depend on the metric rather than on the evidence, which is the same
  circularity the task is trying to expose.
- **Evidence that would flip it.** Hand-labelled periods, or schema facts that
  carry period and entity directly. Then the scorer should use those fields.

### 5.5 Use the cached outcomes rather than re-calling the models

- **Choice.** `run.sh` reads JSONL caches and never calls an API.
- **Alternatives.** (a) Re-call the models on every run to prove freshness.
  (b) Store only aggregate metrics and re-call for detail. (c) Store prompts and
  replay them locally, which is impossible without the provider.
- **Why this wins.** Re-scoring must be free, offline and identical for the
  reviewer. The cache stores the exact facts, cost, model and prompt version
  per text; the anchor audit reads raw rows. A model call would make the check
  non-deterministic and spend money.
- **Evidence that would flip it.** A provider change that invalidates cached
  outputs, or a brief that asks for a fresh live run.

### 5.6 Score the four `evidence_*` checks pooled over all 200 episodes

- **Choice.** The 37 checks with a cause family are scored on that family; the
  four `evidence_*` checks, which have no matching ref family, are scored on all
  200 episodes pooled.
- **Alternatives.** (a) Omit the four checks, as round 3 did. (b) Score them on
  the `clean` family only, which has zero positives and unusable AUROC.
  (c) Invent a new mapping from evidence features to one cause family, which
  would be arbitrary.
- **Why this wins.** It covers every T03 check the brief names, uses a
  population where the feature and label exist, and does not pretend the
  evidence group is a cause family. The scope is printed in every row.
- **Evidence that would flip it.** A ref family written specifically for
  evidence quality, or a lead ruling on which family the evidence checks belong
  to.

### 5.7 Report the rule extractor's period and entity scores as tautological

- **Choice.** The report states that the rule extractor's period and entity
  accuracies are 1.0000 by construction because it calls the same
  `infer_period` and `find_entity` functions as the scorer.
- **Alternatives.** (a) Report 1.0000 without the caveat, which would imply
  measurement. (b) Replace the rule extractor with one using a different cue
  lexicon, which would make the "floor" depend on an arbitrary second lexicon.
  (c) Drop period and entity from the rule row, which breaks the table's
  comparability.
- **Why this wins.** The task's purpose is to expose the extractor's error rate,
  not to manufacture a second circular metric. Naming the tautology is more
  useful than hiding it.
- **Evidence that would flip it.** Hand-labelled period/entity truth, under
  which the rule extractor's scores would become ordinary measurements.

## 6. Loopholes I checked

- **Test-set peeking.** I read only `data/ref/`, never `data/heldout*` or the
  isolated task folders named in the brief. The sampling seed (20261119) was
  fixed before looking at results and is used for document selection and every
  bootstrap.
- **Quote anchoring at scale.** I audited all raw cache rows, not just the
  scoring path: 39,660 DeepSeek, 23,695 jev-1.14 and 39,019 decision_free facts,
  with zero empty quotes and zero unanchored quotes. A cached fact with a bad
  quote would be dropped by `offline_facts`; the audit would still see it.
- **Quote does not contain its own number.** A quote that is a substring can
  still be the wrong sentence. The new audit parses every number in each unique
  quote and requires one to equal the fact value; exactly one DeepSeek fact
  fails (`18.4` vs `18.410%`), and it is disclosed.
- **Cross-document batch leakage.** A batch response could put a document's
  sentence in another document's fact. `_facts_from_items` validates against the
  named document only, and a test covers the rejection.
- **Hard-coded or cherry-picked results.** Every number comes from
  `evaluate.py` and is written to `results.json` and the two CSVs. The 500-doc
  sample is a deterministic stratified draw, not a hand-picked set. The
  downstream table reports all six families and all 41 checks, including the
  many zero-drop rows.
- **Asserted pass-bar item.** Round 3 printed
  `rule extractor rejects unanchored facts ... PASS` from a literal `True`. Round
  4 replaces it with `anchor_contract_ok()`, which constructs a bad fact,
  confirms rejection, and checks the rule extractor's own output; a test asserts
  the helper.
- **Duplicate inflation.** The round-1 scorer counted a duplicate extraction as
  correct again. It now consumes one true fact per extracted fact; the test
  expects precision 0.5 for two copies of one true fact.
- **Silent cache holes.** `offline_facts` raises if a required cache row is
  missing, so `run.sh` fails rather than scoring an empty fact list as if it
  were extraction. The cache has 9,885 rows for both main hosted extractors.
- **Orphaned cache rows.** Rows from an older prompt version are pruned at the
  start of `prepare_cache.py`, with their cost moved to `prior_spend.json`, so
  the anchor audit cannot silently skip an unmapped row. The current audits have
  zero unmapped rows.
- **Spend accounting.** The budget counts retired rows as well as the current
  cache. Total attributed spend is $3.6723, below the $8 cap. The separate
  account key limit is reported, not hidden. Round 4 added `budget.check()` to
  the batch path in `prepare_cache.py`; it was not triggered at $3.6723.
- **Downstream uses the schema, not the quote.** `to_schema_facts` deliberately
  drops period and entity because T03's schema has only name/value/unit. This
  is why period errors do not appear downstream; I checked it rather than
  claiming a general downstream robustness result.
- **Rule-parser circularity.** I report the rule extractor's 1.0000 as a
  template-corpus artifact, including the period/entity tautology, not as
  real-world evidence.
- **Entity false positives.** The rule entity matcher uses word boundaries and
  longest-name-first ordering, so short tickers such as `V` and company words
  such as `LOW` are not matched inside ordinary words. The 500-doc result has
  no rule entity errors; that is a property of these templates, not a proof for
  free text.
- **Downstream episode count.** Round 3 said "200 ref episodes" while the loop
  skipped `clean` and `vague_hype`, using 120 episodes. Round 4 featurizes all
  200 and reports 150 episodes in the six T03 families plus a pooled all-check
  table over 200. The per-family count is printed and stored.
- **Missing family coverage.** `clean` has no positives and `vague_hype` has no
  T03 check, so neither can have a valid own-family AUROC. Both are handled
  explicitly rather than silently dropped.
- **Write isolation.** The brief explicitly says "Code goes in
  `og_s1/extract.py`", so that file is the one write outside `work/T24/`; every
  other new or changed file is under `work/T24/`. No downloaded data and no
  held-out file was touched.
- **No secret output.** The API key is read only from `OPENROUTER_API_KEY` and
  appears only in an Authorization header. No key, absolute home path or email
  is written to the report or logs.

## 7. Open risks

- **The specified decision model is incomplete.** The main table uses a free
  Perplexity decision model because the shared key cap was exhausted and does
  not reset. This is the largest threat to the brief: a reader who requires the
  external decision model specifically should treat section 3.4 as the only
  valid jev-1.14 result and reopen the task when a key with budget is available.
- **The corpus is synthetic and template-regular.** The rule floor and the high
  precision of both hosted models do not transfer to real filings, news or
  research notes. The blueprint's F2 bar is precision >=98% on a hand-checked
  sample; this task has no hand-checked sample and cannot support that claim.
- **Period and entity truth are heuristic.** A different cue lexicon would move
  every period number and the RNWA decomposition. The current numbers are
  reproducible, not authoritative. The rule extractor's period/entity scores
  are tautological.
- **Downstream headroom is exhausted.** Five of six baselines are 1.0000. The
  downstream table measures harm, not possible gain.
- **Batch packaging is unvalidated.** A per-document control could show a
  different error profile. Until then, the comparison is a comparison of
  batched extractors, not of the underlying models in isolation.
- **The free decision model can disappear.** Free endpoints change or rate-limit
  without notice. The cache makes this run reproducible; a rebuild may not be.
- **The jev-1.14 partial cache has 30 error rows** (0.5% of its 6,090 rows).
  Those are excluded from the sensitivity table, which slightly flatters its
  recall. The main decision_free cache has zero error rows.
- **Document bootstrap ignores within-episode clustering.** It resamples 500
  independent document rows; documents from the same episode share an owner and
  templates. The CIs therefore may be slightly narrow. A file-cluster bootstrap
  is not implemented.
- **The 500-document sample overlaps the 200 downstream episodes.** Both come
  from the same 200-episode plan, by design, because the brief asks for both
  from the same reference data. This is not test-set leakage; `data/ref` is not
  the held-out set.

## Round 4 changes

**What the round-3 review said.** There is no `REVIEW.md` or `SOL_ADVICE.md` in
`work/T24/`. The round-3 reviewer was interrupted after 706.5 s
(`runs/T24/round3/review.log`) and `STATUS.md` recorded `ERROR`, so no review verdict
exists. I re-read the brief and POLICY.md, audited the round-3 report against
its own code, and fixed the defects I found, in importance order.

1. **The pass-bar anchor item was partly hard-coded.** The check
   `("rule extractor rejects unanchored facts", True)` passed unconditionally.
   It is now `anchor_contract_ok()`, which builds an unanchored fact, confirms
   `validate_facts` rejects it, confirms an exact quote survives, and checks the
   rule extractor's output. A new test asserts the helper; the suite is now 12
   tests.
2. **The downstream episode count was wrong.** The report claimed 200 ref
   episodes, but the loop skipped `clean` and `vague_hype`, so the six families
   covered 150. The code now featurizes all 200, prints the per-family episode
   count, and the report states 150 family episodes plus a pooled 200-episode
   table.
3. **The "all 41 checks" claim was false.** `downstream_all_checks.csv` had 37
   checks because the four `evidence_*` checks map to no ref family. The code
   now scores those four on the pooled 200 episodes; the CSV has 123 rows (41
   checks x 3 extractors), and every row prints its scope.
4. **The jev-1.14 coverage claim was wrong.** The report said "four of the six
   cause families have partial coverage"; the true count is five (only
   `authority_spoof` is complete). A computed `jev_episode_coverage()` table now
   prints 120/200 episodes and the per-family split.
5. **Anchoring is audited on all three caches.** Round 3's gate skipped the
   jev-1.14 cache. It now requires zero empty, unanchored or unmapped quotes in
   all three. The 30 jev error rows are reported separately because they contain
   no facts.
6. **A new quote-contains-value audit.** It found one DeepSeek fact (`18.4`
   against a quoted `18.410%`), which is disclosed. It also confirms the other
   102,373 quoted facts contain their own number.
7. **A miss taxonomy.** It shows that all 8 DeepSeek and 33 decision_free misses
   are selection/attachment errors: the number and a metric phrase are always
   parsed. A pass-bar check reconciles the taxonomy with recall.
8. **The period-error direction is now measured.** On facts with correct name,
   value and unit, DeepSeek has 464 period mismatches (398 over-claims, 55
   under-claims, 11 swaps); the decision model has 222 and every one is an
   under-claim. A new code table prints this. This replaces the earlier
   one-sided wording.
9. **The spend cap is checked before batch requests.** `prepare_cache.py` now
   calls `budget.check()` before each batch and each document fallback. It was
   not triggered at $3.6723.
10. **Report corrections.** The RNWA column is now named "RNWA / right number";
    the delta/drop sign convention is stated; the one value error and the decision-model
    fallbacks are disclosed; the 12-test count is current.

**What I did not change, and why.**

- **The specified jev-1.14 main result.** The key is hard-capped at $10.04 of
  $10.00 and does not reset (re-verified in round 4 with a 403). Completing it
  needs a new key or a raised limit, which is an authorisation and spend
  decision outside this worker's remit. The substitution is disclosed in
  sections 1, 3.4, 3.6, 4 and 7 rather than hidden.
- **The brief's pass bar, thresholds, seed or data sizes.** No gate was lowered,
  no seed was chosen after seeing results, and the 500-document / 200-episode
  sizes are unchanged.
- **The `$8` cap.** Paid spend is $3.6723; the free decision model costs $0. I did
  not use a second key or a paid model to route around the account limit.
- **The rule parser's template-specific synonyms.** Removing them would make the
  floor look worse without making it a better test of real prose; the honest
  move is to report the circularity, now including the period/entity tautology.
- **A batch-vs-single A/B test.** It would need another paid cache build, and
  the account key cannot fund it. It stays an open risk.
