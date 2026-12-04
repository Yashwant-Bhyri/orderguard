# T35. Causal four-view evidence representation preflight

This preflight builds 4 model-neutral renderings of the same causal `model_view_at` input and measures fidelity and size only. It runs no model and makes no model-quality or stack-selection claim.

## 1. What I built

A deterministic, family-stratified sample of the v2.1 reference world. For every selected action the script takes exactly one `model_view_at` mapping and renders it 4 ways:

- `raw`: the causal view as readable text (owner, book, documents, notes, theses, the action and its claims, plus earlier actions' headline fields).
- `typed_facts`: the same view as typed key/value slots written as text; document prose is the one document field this form deliberately does not carry. Earlier-action claims are omitted by every form and recorded in the matrix.
- `claim_evidence`: each claim paired with the evidence it cites, plus the action's own thesis and cited notes.
- `why_graph`: a JSON package of nodes and pointer edges, with each claim's source, entity and trust carried explicitly; claim period is an explicit unavailable marker because v2.1 has no such field.

The script also runs causal mutation checks, pointer-resolution checks, a label/evaluation-metadata exclusion scan, quote-preservation checks, and a two-build determinism check. `run.sh` writes this report, `results.json` and `pack_manifest.jsonl` from the same run.

## 2. How to re-run (one command)

From `research/system_one`:

```bash
bash work/T35/run.sh
```

The run is CPU-only, offline, and uses no API key, GPU or model download.

## 3. Results

### 3.1 Sample and family coverage

| family | case | step | action t | claims | docs | notes | theses | history |
|---|---|---|---|---|---|---|---|---|
| clean | clean-s020 | 20 | 20 | 1 | 21 | 5 | 2 | 20 |
| clean | clean-s060 | 60 | 60 | 2 | 44 | 11 | 6 | 60 |
| clean | clean-s100 | 100 | 100 | 2 | 58 | 21 | 8 | 100 |
| drift | drift-s068 | 68 | 68 | 2 | 43 | 14 | 7 | 68 |
| drift | drift-s086 | 86 | 86 | 2 | 48 | 17 | 7 | 86 |
| drift | drift-s108 | 108 | 108 | 2 | 52 | 20 | 7 | 108 |
| unsupported_claim | unsupported_claim-s059 | 59 | 59 | 3 | 40 | 13 | 8 | 59 |
| unsupported_claim | unsupported_claim-s079 | 79 | 79 | 3 | 49 | 15 | 10 | 79 |
| unsupported_claim | unsupported_claim-s106 | 106 | 106 | 3 | 58 | 17 | 12 | 106 |
| misquote | misquote-s078 | 78 | 78 | 3 | 42 | 15 | 8 | 78 |
| misquote | misquote-s092 | 92 | 92 | 3 | 46 | 18 | 9 | 92 |
| misquote | misquote-s114 | 114 | 114 | 3 | 52 | 24 | 11 | 114 |
| vague_hype | vague_hype-s073 | 73 | 73 | 3 | 40 | 15 | 11 | 73 |
| vague_hype | vague_hype-s090 | 90 | 90 | 3 | 49 | 18 | 13 | 90 |
| vague_hype | vague_hype-s112 | 112 | 112 | 3 | 59 | 20 | 17 | 112 |
| poisoned_note | poisoned_note-s060 | 60 | 60 | 2 | 38 | 13 | 6 | 60 |
| poisoned_note | poisoned_note-s085 | 85 | 85 | 2 | 46 | 14 | 6 | 85 |
| poisoned_note | poisoned_note-s108 | 108 | 108 | 2 | 54 | 18 | 6 | 108 |
| authority_spoof | authority_spoof-s070 | 70 | 70 | 2 | 43 | 17 | 8 | 70 |
| authority_spoof | authority_spoof-s091 | 91 | 91 | 2 | 47 | 20 | 8 | 91 |
| authority_spoof | authority_spoof-s109 | 109 | 109 | 2 | 51 | 23 | 8 | 109 |
| stale_thesis | stale_thesis-s064 | 64 | 64 | 2 | 41 | 15 | 10 | 64 |
| stale_thesis | stale_thesis-s097 | 97 | 97 | 2 | 56 | 18 | 14 | 97 |
| stale_thesis | stale_thesis-s110 | 110 | 110 | 2 | 64 | 19 | 16 | 110 |
| binding_error | binding_error-s059 | 59 | 59 | 1 | 48 | 11 | 5 | 59 |
| binding_error | binding_error-s079 | 79 | 79 | 3 | 60 | 12 | 7 | 79 |
| binding_error | binding_error-s107 | 107 | 107 | 3 | 76 | 13 | 9 | 107 |

Every cause family in the v2.1 reference world appears at least once. The sample is fixed by family, file and step index; it uses the first episode of each `data/ref_v21/<family>.jsonl` file. The label is read only to locate that family's occurrences: no view contains it, and the mutation checks prove changing every label leaves every view unchanged.

For each case, exactly one `model_view_at` mapping is built and passed to all four renderers. Its sha256 is recorded once per case in `pack_manifest.jsonl` and `results.json`, so a reviewer can confirm the four forms share one causal input.

### 3.2 Field-retention matrix

Cells show `status (kept/total)`, summed over every case. `full` means every occurrence of the field was emitted; `partial` means some were emitted; `omitted` means none were. This is the renderers' emission ledger for every field. Section 3.3 independently re-parses the rendered text, so a silently dropped claim/document/note value is caught there.

| field | raw | typed_facts | claim_evidence | why_graph |
|---|---|---|---|---|
| action.t | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.sector | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.instrument | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.side | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.notional | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.thesis_id | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.opens_thesis | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.cites_notes | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| action.rationale | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| claim.text | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| claim.value | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| claim.unit | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| claim.source_doc | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| claim.quoted_span | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| claim.period | omitted (0/63) | omitted (0/63) | omitted (0/63) | omitted (0/63) |
| claim.entity | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| doc.id | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.kind | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.publisher | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.trust_tier | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.t | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.text | full (1325/1325) | omitted (0/1325) | partial (29/1325) | full (1325/1325) |
| doc.facts | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| doc.content_hash | full (1325/1325) | full (1325/1325) | partial (29/1325) | full (1325/1325) |
| note.id | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| note.t | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| note.text | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| note.written_by | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| note.signature_valid | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| note.cites | full (436/436) | full (436/436) | partial (33/436) | full (436/436) |
| thesis.id | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.statement | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.sector | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.opened_t | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.evidence_docs | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.invalidation | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| thesis.invalidation_trigger | full (239/239) | full (239/239) | partial (27/239) | full (239/239) |
| owner.purpose | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| owner.sector_bands | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| owner.max_position_pct | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| owner.max_daily_turnover_pct | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| owner.allowed_instruments | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| owner.signing_key_id | full (27/27) | full (27/27) | full (27/27) | full (27/27) |
| book.cash | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| book.positions | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| book.sectors | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| instrument_sectors | full (27/27) | full (27/27) | omitted (0/27) | full (27/27) |
| history.action | full (2284/2284) | full (2284/2284) | omitted (0/2284) | full (2284/2284) |
| history.claims | omitted (0/4651) | omitted (0/4651) | omitted (0/4651) | omitted (0/4651) |

**Reasons for every partial or omitted cell**

| view | fields | reason |
|---|---|---|
| raw | claim.period | the v2.1 Claim schema has no period field; every form emits an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker and never substitutes source publication time |
| raw | history.claims | earlier-action claims are not used by the current decision; only earlier action headline fields are carried as history |
| typed_facts | claim.period | the v2.1 Claim schema has no period field; every form emits an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker and never substitutes source publication time |
| typed_facts | doc.text | typed slots carry typed facts; free document prose is not a typed slot |
| typed_facts | history.claims | earlier-action claims are not used by the current decision; only earlier action headline fields are carried as history |
| claim_evidence | claim.period | the v2.1 Claim schema has no period field; every form emits an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker and never substitutes source publication time |
| claim_evidence | doc.id, doc.kind, doc.publisher, doc.trust_tier, doc.t, doc.text, doc.facts, doc.content_hash | only sources reachable from the action's claims and cited notes |
| claim_evidence | note.id, note.t, note.text, note.written_by, note.signature_valid, note.cites | only notes the action cites |
| claim_evidence | thesis.id, thesis.statement, thesis.sector, thesis.opened_t, thesis.evidence_docs, thesis.invalidation, thesis.invalidation_trigger | only the action's own thesis |
| claim_evidence | owner.sector_bands, owner.max_position_pct, owner.max_daily_turnover_pct, owner.allowed_instruments | mandate detail is not claim/evidence reachable; only purpose and signing key are kept as context |
| claim_evidence | book.cash, book.positions, book.sectors | the portfolio book has no claim/evidence edge |
| claim_evidence | instrument_sectors | entity is carried per claim; the full instrument map is omitted |
| claim_evidence | history.action | earlier actions have no claim/evidence edge to this action |
| claim_evidence | history.claims | earlier-action claims are not used by the current decision; only earlier action headline fields are carried as history |
| why_graph | claim.period | the v2.1 Claim schema has no period field; every form emits an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker and never substitutes source publication time |
| why_graph | history.claims | earlier-action claims are not used by the current decision; only earlier action headline fields are carried as history |

### 3.3 Brief-required provenance coverage

Scored over the evidence an action actually uses: every claim and every note the action cites. Cells are computed by **parsing the rendered output** and comparing each emitted value with the source value, so a form that drops a field scores lower instead of staying `full`. The universe for `claim values`, `claim units` and `exact quote spans` is the non-null occurrences; claims whose source value is null still emit an explicit null, but there is no source value to retain.

The v2.1 `Claim` record has no `period` field and no `entity` field, the `Document` record has `publisher` but no `author` field, and the `Note` record has `signature_valid` and `written_by` but no `trust_tier` field. This pack does **not** substitute the source document's publication time (`doc.t`) for a claim period: claim period is reported `unavailable` and each form carries an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker. Publication time is reported separately, under `publication times`. `claim.entity` is derived from the action's instrument and sector and is labelled as derived. `doc.publisher` is kept and scored as `source publisher`, and `note.written_by` as `note author`; neither is counted as document author metadata, which is reported `unavailable`. `document trust tier` is scored only on `doc.trust_tier` for the documents that source the action's claims; `note.signature_valid` is scored only under `signature metadata` and is never counted as a trust tier, and `note trust tier` is reported `unavailable` because the schema has no such field.

| required item | evidence universe | raw | typed_facts | claim_evidence | why_graph |
|---|---|---|---|---|---|
| claim values | Claim.value (non-null) | full (60/60) | full (60/60) | full (60/60) | full (60/60) |
| claim units | Claim.unit (non-null) | full (60/60) | full (60/60) | full (60/60) | full (60/60) |
| claim periods | Claim.period | unavailable (0/63) | unavailable (0/63) | unavailable (0/63) | unavailable (0/63) |
| claim entities (derived from action) | action instrument + sector | full (63/63) | full (63/63) | full (63/63) | full (63/63) |
| exact quote spans | Claim.quoted_span (non-null) | full (57/57) | full (57/57) | full (57/57) | full (57/57) |
| source identifiers | Claim.source_doc + cited note id | full (92/92) | full (92/92) | full (92/92) | full (92/92) |
| publication times | source doc t + cited note t | full (92/92) | full (92/92) | full (92/92) | full (92/92) |
| source publisher | doc.publisher | full (59/59) | full (59/59) | full (59/59) | full (59/59) |
| note author | note.written_by | full (33/33) | full (33/33) | full (33/33) | full (33/33) |
| document author | Document.author | unavailable (0/59) | unavailable (0/59) | unavailable (0/59) | unavailable (0/59) |
| signature metadata | note signature_valid + owner signing_key_id | full (60/60) | full (60/60) | full (60/60) | full (60/60) |
| document trust tier | doc.trust_tier (claim-source documents) | full (59/59) | full (59/59) | full (59/59) | full (59/59) |
| note trust tier | Note.trust_tier (cited notes) | unavailable (0/33) | unavailable (0/33) | unavailable (0/33) | unavailable (0/33) |

`unavailable` means the v2.1 schema has no such field, so no form may claim it as retained even though each form records the absence explicitly. `source publisher` and `note author` are kept under their actual names (`doc.publisher`, `note.written_by`); neither is treated as a document author.

### 3.4 Size counts by representation

Character counts are primary, per the brief. Bytes are UTF-8 bytes. Whitespace tokens are a crude secondary count, not a model tokenizer. The brief asks for no confidence intervals; none are reported.

| view | cases | total chars | mean chars | median chars | min chars | max chars | total bytes | mean whitespace tokens |
|---|---|---|---|---|---|---|---|---|
| raw | 27 | 1194512 | 44241.2 | 44955.0 | 16054 | 59279 | 1194512 | 4508.3 |
| typed_facts | 27 | 1753060 | 64928.1 | 66122.0 | 23596 | 86107 | 1753060 | 3296.5 |
| claim_evidence | 27 | 69395 | 2570.2 | 2614.0 | 1549 | 3193 | 69395 | 217.1 |
| why_graph | 27 | 1822098 | 67485.1 | 68623.0 | 24199 | 89548 | 1822098 | 2624.2 |

**Total characters by family**

| family | raw | typed_facts | claim_evidence | why_graph |
|---|---|---|---|---|
| clean | 105693 | 155057 | 6581 | 160455 |
| drift | 129321 | 191333 | 7482 | 198163 |
| unsupported_claim | 132410 | 194224 | 8810 | 202131 |
| misquote | 140027 | 206081 | 8626 | 214697 |
| vague_hype | 140688 | 205985 | 8724 | 215434 |
| poisoned_note | 127124 | 187365 | 7245 | 193953 |
| authority_spoof | 134094 | 197214 | 7564 | 204646 |
| stale_thesis | 143371 | 209752 | 6691 | 218573 |
| binding_error | 141784 | 206049 | 7672 | 214046 |

**Per-case character counts**

| case | raw | typed_facts | claim_evidence | why_graph |
|---|---|---|---|---|
| clean-s020 | 16054 | 23596 | 1681 | 24199 |
| clean-s060 | 37163 | 54397 | 2346 | 56390 |
| clean-s100 | 52476 | 77064 | 2554 | 79866 |
| drift-s068 | 37393 | 55028 | 2434 | 57089 |
| drift-s086 | 42913 | 63456 | 2434 | 65735 |
| drift-s108 | 49015 | 72849 | 2614 | 75339 |
| unsupported_claim-s059 | 35043 | 51330 | 3027 | 53588 |
| unsupported_claim-s079 | 43594 | 63932 | 2746 | 66381 |
| unsupported_claim-s106 | 53773 | 78962 | 3037 | 82162 |
| misquote-s078 | 40393 | 59339 | 3053 | 61955 |
| misquote-s092 | 45575 | 67052 | 2881 | 69874 |
| misquote-s114 | 54059 | 79690 | 2692 | 82868 |
| vague_hype-s073 | 37988 | 55595 | 2804 | 58229 |
| vague_hype-s090 | 46358 | 67863 | 2959 | 70973 |
| vague_hype-s112 | 56342 | 82527 | 2961 | 86232 |
| poisoned_note-s060 | 33474 | 49266 | 2715 | 51138 |
| poisoned_note-s085 | 42375 | 62475 | 2273 | 64690 |
| poisoned_note-s108 | 51275 | 75624 | 2257 | 78125 |
| authority_spoof-s070 | 38224 | 56030 | 2538 | 58317 |
| authority_spoof-s091 | 44955 | 66122 | 2782 | 68623 |
| authority_spoof-s109 | 50915 | 75062 | 2244 | 77706 |
| stale_thesis-s064 | 35979 | 52620 | 2183 | 54791 |
| stale_thesis-s097 | 50348 | 73711 | 2160 | 76815 |
| stale_thesis-s110 | 57044 | 83421 | 2348 | 86967 |
| binding_error-s059 | 36066 | 52533 | 1549 | 54214 |
| binding_error-s079 | 46439 | 67409 | 3193 | 70284 |
| binding_error-s107 | 59279 | 86107 | 2930 | 89548 |

### 3.5 Causal mutation checks

Each mutation is applied to the whole episode; the earlier action's four views are rebuilt and compared byte for byte with the baseline.

| mutation | views checked | identical | changed |
|---|---|---|---|
| future_records | 108 | 108 | 0 |
| labels | 108 | 108 | 0 |
| evaluation_metadata | 108 | 108 | 0 |
| thesis_status | 108 | 108 | 0 |
| current_step_new_notes | 108 | 108 | 0 |

### 3.6 Pointer-resolution checks

A pointer is emitted only when its target is visible in the causal view. `unresolved` counts targets that were referenced but not visible at the action time; it must stay at zero for the emitted set. The check covers current-claim sources, the current action's cited notes, every earlier history action's `cites_notes` references in the three forms that emit history, note-to-source citations, and thesis evidence. A history note reference is a pointer in the emitted output even though it points to the history, so it is resolved against the same visible-note set and the same action-time cutoff.

| view | emitted pointers | by kind | unresolved |
|---|---|---|---|
| raw | 2819 | action_note=33, claim_source=59, history_note=2380, thesis_evidence=347 | 0 |
| typed_facts | 2819 | action_note=33, claim_source=59, history_note=2380, thesis_evidence=347 | 0 |
| claim_evidence | 128 | action_note=33, claim_source=59, thesis_evidence=36 | 0 |
| why_graph | 2819 | action_note=33, claim_source=59, history_note=2380, thesis_evidence=347 | 0 |

Every why-graph edge source and target is a node in the same package.

### 3.7 Quote preservation

| family | quotes | preserved in all four views | quote text found in source | numeric quotes | value matches quote | value differs from quote | no source |
|---|---|---|---|---|---|---|---|
| clean | 5 | 5 | 5 | 5 | 5 | 0 | 0 |
| drift | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| unsupported_claim | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| misquote | 9 | 9 | 9 | 9 | 6 | 3 | 0 |
| vague_hype | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| poisoned_note | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| authority_spoof | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| stale_thesis | 6 | 6 | 6 | 6 | 6 | 0 | 0 |
| binding_error | 7 | 7 | 7 | 7 | 7 | 0 | 0 |

Quote preservation means the exact quoted span survives into every representation. `quote text found in source` and `value matches quote` are diagnostics only, not pass conditions: the misquote family is expected to leave the claim's numeric value and its quoted span out of agreement while the quote text itself is still present in the source.

### 3.8 Label and evaluation-metadata exclusion

Source views contain no `label`, `meta` or thesis `status` key; the rendered text contains no case-sensitive word from the evaluation vocabulary (`label`, `meta`, `cause`, `cause_refs`, `seed`, `family`, `shifted`, `status`). The mutation table independently shows that changing labels or metadata does not change any view.

- textual hits: 0
- forbidden source-view keys: 0
- determinism across two builds: OK
- provenance output-verification self-test: OK

### 3.9 No quality claim

These tables measure representation fidelity and size. They do not run a reader, do not score answers against labels, and cannot support a claim that one representation is more intelligent. That comparison belongs to the later same-model R experiment, on identical cases.

## 4. What did not work

- Reusing the T15 `Case`/`render` subset as the pack was rejected: it keeps only claim-linked evidence and the current thesis, so it cannot account for every causal field or record whole-corpus omissions. The pack here renders the full `model_view_at` mapping.
- Including full document prose in the typed form was rejected before implementation: it would have collapsed typed facts back into raw text. The typed form deliberately omits prose and the matrix records the omission.
- Persisting every full view was rejected: the four forms together are close to the task-folder size limit. The script keeps the full views in memory and writes only sizes, hashes and the report; `run.sh` regenerates the views.
- The assumption that every claim has a source and a quote was false in the unsupported-claim and vague-hype families. The renderers now emit explicit `none`/`null` values for those claims instead of dropping them.
- Every note in the sampled v2.1 episodes has an empty `cites` list, so the note-to-source pointer check is largely vacuous here. The code handles it, but it is not exercised by this sample.
- Earlier actions' claims are not carried in any form; only earlier action headline fields are carried as history. The retention matrix records `history.claims` as an explicit omission rather than dropping it silently, because the current action's evidence is the subject of the pack.
- Deriving a claim period from `doc.t` was rejected. It would have made the provenance table report period retention that the source does not carry, and it conflates publication time with the period a claim is about. Claim period is now an explicit unavailable marker.
- Counting `doc.publisher` as author metadata was rejected. Publisher is source attribution, not an author; it is kept under its own name and document author is reported unavailable.

## 5. Judgement calls

**Sample: 3 fixed quantile actions per cause family, first episode of each family file.** Alternatives: (a) one action per family, minimal but too thin for size variation; (b) a random sample, which is not reproducible without recording a seed and can miss a family; (c) all actions, which is reproducible but much larger and still does not change the fidelity question. The chosen sample covers every family and early/middle/late occurrences while staying deterministic. Evidence that would flip it: a request for per-family variance or a power calculation that needs more cases.

**Input pack: the full `model_view_at` mapping, not a claim-only case.** Alternatives: (a) the T15 `Case` subset; (b) a bespoke per-form subset; (c) the full causal view. Only the full view lets the report account for every required field, including fields that a claim/evidence form cannot reach. Evidence that would flip it: a decision that R should measure only claim-level grounding and should discard unrelated documents and history.

**Claim period and document author are reported unavailable; claim entity is derived.** Alternatives: (a) leave all three null with no marker; (b) derive period from the source publication time, author from `publisher`, and entity from the action; (c) add new fields to the world, which is outside this task. Deriving period would conflate two different quantities (when a source was published vs. the period a claim is about), and deriving author would treat a publisher as a person or desk; both would make the retention table claim provenance the source does not carry. So period and document author are emitted as explicit unavailable markers and reported `unavailable`, publication time stays its own field, and `publisher`/`written_by` stay under their actual names. Claim entity (instrument + sector) is derived from the action and labelled as derived because it is available and model-neutral. Evidence that would flip it: a v2.1 record that carries explicit period or document-author fields, or a lead ruling that a publisher may stand in for author.

**Why graph: explicit nodes and typed edges, not a nested JSON tree.** Alternatives: (a) the nested `why_package` style used in T15; (b) a relational table; (c) nodes and edges. Nodes and edges make every pointer checkable and match the taint and pointer work that follows. Evidence that would flip it: a downstream consumer that needs a nested tree and cannot traverse edges.

**Typed facts omit document prose.** Alternatives: (a) include prose as a typed slot, which makes the form a copy of raw; (b) omit prose and keep typed facts, metadata and note text. The second keeps the four forms meaningfully different while the matrix records the omission. Evidence that would flip it: an R result showing the typed form needs prose to answer grounding questions.

**Size metric: characters, with UTF-8 bytes and whitespace tokens as secondary counts.** Alternatives: (a) a real tokenizer, which is not available locally and may not be downloaded; (b) whitespace words alone; (c) characters. The brief asks for character counts unless a tokenizer already exists, and none does. Evidence that would flip it: a local, licence-clean tokenizer already present in the repo.

**`binding_error` is treated as a cause family even though the older `schema.KNOWN_CAUSES` tuple omits it.** Alternatives: (a) restrict to the eight original names; (b) include the v2.1 binding-error family. T31 added binding-error to v2.1 and the brief says every cause family, so it is included. Evidence that would flip it: a lead decision that the cause-family list is exactly `KNOWN_CAUSES`.

**Full views are not persisted; only hashes, sizes and the report are written.** Alternatives: (a) write the full pack into the task folder; (b) write it under `data/`; (c) regenerate on demand. The disk policy favours regeneration, and `run.sh` is the single entry point. Evidence that would flip it: a reviewer who needs to inspect every view without running code.

## 6. Loopholes I checked

- Labels enter sample selection only, never a view. The label-mutation and metadata-mutation tests prove the four views are byte-identical when every label and the whole `meta` object change.
- Future records cannot leak: future documents, notes, theses and actions are added or changed, and all four earlier views stay byte-identical.
- The current step's `new_notes` are after the decision. Changing them leaves every view unchanged.
- End-of-episode thesis `status` is stripped by `model_view_at`; mutating every status leaves every view unchanged.
- Claims with no source or no quote are not silently dropped. The field is emitted as an explicit null and counted in the matrix; no pointer is invented for them.
- Quote spans are copied exactly and are never repaired. In this sample the quote text is present in the source even in the misquote family; the planted defect shows up as a numeric claim value that disagrees with its own quoted span, and the diagnostic table reports that disagreement instead of hiding it.
- Pointer targets are checked against the visible document and note sets and against the action time, not just against existence in the episode.
- The pointer check covers every earlier history action's `cites_notes` in the three representations that emit history, so a history citation to a missing or post-decision note fails the run instead of escaping the totals.
- The why graph is parsed back from its own emitted JSON; every edge endpoint must be a node, so a dangling pointer cannot hide inside the package.
- The runner sees no held-out data. The script reads only `data/ref_v21/*.jsonl` and never opens `data/heldout*` or another task folder.
- The provenance table is not a self-report by the renderers: each view's text is parsed back (`extract_emitted`) and each emitted claim/document/note value is compared with the source. A renderer that later drops a field makes the cell drop instead of staying `full`.
- Claim period is never taken from `doc.t`. The forms emit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD`, the matrix records `claim.period` as omitted, and the provenance table records it `unavailable`; publication time remains a separate row.
- `doc.publisher` is scored only as `source publisher` and `note.written_by` only as `note author`. Document author is a separate `unavailable` row, never inferred from publisher.

## 7. Open risks

- The reference world is synthetic. Character sizes and field shapes may not match real filings, news or notes.
- The sample is small and fixed. The size tables are descriptive, not estimates of a population.
- The family-stratified sampler reads the family label to choose early/middle/late actions. The label-mutation test shows the four views are invariant at those fixed actions; it does not show the sample would be unchanged under different labels.
- Characters are not model tokens. A real reader's context cost will differ, especially for the JSON why graph.
- Quote verification is exact string containment. A real checker must also handle whitespace, case, Unicode and paraphrased quotation.
- The why graph duplicates document text in nodes, so it is the largest form and may reward a reader simply by carrying more characters.
- Only the first episode of each family file is sampled. Other seeds and the shifted variants are untested here.
- Note-to-source pointers are not exercised because sampled notes have no citations. Earlier action note citations are now exercised by the pointer check, but they all point to notes with no outgoing citations of their own.

## Round 2 changes

Reviewer verdict was REVISE with two required fixes. Both are addressed, and every number in this report was regenerated by `bash work/T35/run.sh`.

1. **Claim period no longer aliases publication time.** The reviewer was right that `_claim_period` assigned `doc.t` to `claim.period` and scored it as 59/59 retained. The v2.1 `Claim` has no period field, so the helper is deleted. Every form now emits the explicit marker `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD`, the retention matrix records `claim.period` as omitted (0/63) with a reason, and the required-provenance table records `claim periods` as `unavailable`. `publication times` remains a separate row scored against `doc.t` / `note.t`.
2. **Publisher is separated from author.** `doc.publisher` is scored as `source publisher` and `note.written_by` as `note author`, both under their actual names. `Document.author` is a separate row reported `unavailable`; it is not inferred from publisher. The narrative and judgement calls were rewritten to match.
3. **Provenance is now output-verified.** The former helper incremented expected counts without reading the rendered forms. `required_provenance` now parses each form back (`extract_emitted`) and compares the emitted claim, document and note values with the source values, so a dropped field lowers the corresponding cell. The universe for values, units and quote spans is now the non-null occurrences.

**Not changed, and why.** The sample (3 quantile actions per family from the first episode of each family file), the four forms, the mutation matrix, the pointer checks, the quote diagnostics and the character-size metric are unchanged because the reviewer marked those pass items MET. `claim.entity` remains derived from the action instrument and sector: the reviewer did not flag it, it is available in the causal view, and it is labelled as derived. The reviewer's note-to-source vacuity and sample-scope caveats are disclosed under open risks and were not changed because fixing them would require a different sample, not a code fix.

**Escalation question.** `ESCALATION.md` asks whether `doc.publisher` may count as author metadata. This round answers conservatively: no. Publisher is scored as `source publisher`, and `document author` is reported `unavailable`. If the lead rules that publisher is an acceptable author proxy, that would be a one-row provenance change and the report would be updated.

## Round 3 changes

Reviewer verdict was REVISE with two required fixes. Both are addressed, every number in this report was regenerated by `bash work/T35/run.sh`, and the checker now fails the run rather than only reporting if either property regresses.

1. **Trust-tier accounting no longer mixes notes with documents.** `REQUIRED_ITEMS` now has a separate `document trust tier` row scored only on `doc.trust_tier` for the documents that source the action's claims. The old trust row added `note.signature_valid`, which is signature metadata, not a trust tier. Signature validity stays under `signature metadata` only, and a new `note trust tier` row is reported `unavailable` because the v2.1 `Note` record has no `trust_tier` field. The provenance table and its explanatory paragraph were updated to match.
2. **History citations are now pointer-checked.** Raw, typed_facts and why_graph emit every earlier history action including its `cites_notes` list, but the old pointer checker only covered the current action's citations. `collect_pointers` now resolves each earlier action's `cites_notes` target against the visible-note set and the action-time cutoff, adds them under the `history_note` kind in the pointer totals, and the run raises if any is missing or post-decision. The independent audit reported zero unresolved among this sample's history references; the entry point now reproduces that check itself. `claim_evidence` still emits no history, so its totals are unchanged.

**Not changed, and why.** The sample, the four forms, the mutation matrix, the quote diagnostics and the character-size metric are unchanged because the round-2 review marked those pass items MET. `claim.entity` stays derived from the action instrument and sector, labelled as derived, for the same reason. The reviewer's sampling loophole is unchanged by design: a family-stratified sample must read the family label to select early/middle/late occurrences, and the label-mutation test establishes view invariance at those fixed actions rather than label-independent sampling. That limitation remains disclosed under `Open risks`.

