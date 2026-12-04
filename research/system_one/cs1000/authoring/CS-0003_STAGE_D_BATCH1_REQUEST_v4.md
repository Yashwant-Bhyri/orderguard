# CS-0003 Stage D, January batch — request v4

**Version note:** This prepared v4 preserves v1–v3 unchanged. It was not sent while the archive gate was open; that gate now passes. It is ready to send with the exact verified Stage C v4 ZIP attached to the existing chat.

**Scope:** First chronological Stage D batch only. Preserve this request and all earlier plans/packages unchanged. This is not a full-case or acceptance request.

Continue in the existing `Case Plan Writing` chat in project `TEST`. Use the reviewed CS-0003 Stage B plan v1 together with the reviewed v2.1 interaction-mapping addendum (SHA-256 `77025a296ad756eab758c870f9dce7c0c91e5ee48ce2f6b77df031591d4dded3`), and the exact CS-0003 Stage C v4 source-of-truth package (expected ZIP SHA-256 `ca9fcfead05dbf719965ed115c7c9b33b3e40fa2167154b2f2ac51d922af255a`). Follow its bounded audit and `CS1000_TEST_SUITE_REQUIREMENTS_AND_METHOD_v4.md`. The addendum replaces only the monthly interaction allocation and supplies the record-to-process mapping; all other plan v1 allocations remain in force. Stage C v4 is parented to frozen v2; rejected v3 is not a parent. The exact v4 archive and reviewed plan inputs must be attached. Preserve prior versions unchanged. If the exact Stage C v4 archive or exact January plan rows are unavailable, stop and identify the missing input; do not reconstruct values from memory.

Before authoring, verify the composer visibly shows the default available model and **High** reasoning. Report only the UI-visible model/effort label; backend runtime is unverified unless shown. All people, organizations, instruments, values, events, and conventions remain fictional. Do not use external facts.

## Batch boundary

Draft **January 2027 only**: source items `I-001` through `I-030`, and decisions `d001` through `d020`, in chronological order. The plan allocates exactly 30 items and 20 decisions to January, with exactly two unique owner/committee interactions mapped to I-014 and I-026. Do not create February or later source items, decisions, labels, or future-only narrative. This is the first component in a month-by-month Stage D build; do not describe the full 240-item/160-decision case as complete.

Use the exact reviewed plan assignments, event times, owner interactions, source lineage, and item/decision anchors for this tranche. Any planned date, authority event, case ID, or item role inconsistent with the passed Stage C v4 tables or another controlling plan clause is a blocker: stop and state the exact conflicting fields and affected IDs. Do not silently invent a replacement.

## January interaction mapping and semantic flags

Use the reviewed v2.1 addendum's January mapping exactly: I-014 and I-026 are the two distinct January interaction processes. I-014 must contain the addendum's **newly planned fictional substantive acknowledgement** of the already-effective standing delegation. It may describe confirmation/acknowledgement only; it must not adopt, amend, ratify, re-authorize, or alter any authority term, effective date, scope, or limit. I-026 remains the separate committee-ratification framework interaction.

Treat `substantive_owner_or_committee_interaction` as per-record content metadata, not as the unique-process quota. Stage C v4 has 13 true per-record flags across the full case, while the plan mapping has 12 unique processes. I-207 and I-210 both remain true records in one June vote/certification process counted once at I-210; they are outside this January batch. Do not change or collapse any Stage C flag or use the raw boolean sum as the unique-process count.

## Required package

Return one ZIP named `CS-0003_STAGE_D_JAN_v4.zip` containing:

1. `case.json` — a partial but self-contained Stage D case object with the complete static owner, mandate, initial-book, instrument, calendar/convention, and thesis fields needed by these January records; exactly the 30 January `items` and 20 January `decisions`; and no truth labels or answer-key fields.
2. `source_item_crosswalk.csv` — one row for each I-001–I-030, including exact source/author/trust, root and parent lineage, publication and receipt/visibility timestamps, source family, supported structured-fact references, and any correction/supersession link.
3. `order_rationale_crosswalk.csv` — one row for each d001–d020, including the exact proposed instrument, side, notional/quantity/price/currency/pool if an order, or explicit non-order status; exact rationale-to-order fit result; claims and exact source spans; item citations; Stage C `ORDER_SUMMARY` / state references where applicable; and unresolved checks.
4. `BATCH_README.md` — exact member scope, month counts, filename/data conventions, any plan conflicts, and a batch quota ledger showing January actuals plus remaining case-wide targets.
5. `MANIFEST.json` — exact filenames, byte sizes, SHA-256 payload hashes, ZIP scope, visible model label, reasoning setting, and backend/runtime as `unverified` unless the UI exposes it.

Report the ZIP SHA-256, exact member list and hashes, UI-visible model/High setting, and any conflict or uncertainty in your chat response. Do not claim independent validation. Stop for Codex review before authoring the next month.

## January quota allocation

The case plan's total clutter targets are 144/240 irrelevant or partly relevant items; 216/240 with no structured facts; 96/240 over 800 words; 144/240 from 80–600 words; 12 duplicate/reprint/rewrite items; 36 OCR defects; and 18 broken/misaligned tables. For this 30-item January tranche, use an explicitly counted proportional allocation that preserves room for later batches:

- At least 18/30 irrelevant or partly relevant.
- Exactly 27/30 with no structured `facts` (empty/absent facts); the other three may have structured facts only when those values are supported by the Stage C tables or a primary source in this tranche.
- Exactly 12/30 over 800 words and exactly 18/30 within 80–600 words; no document may be shortened by replacing substantive text with filler or repeated boilerplate. These tranche allocations sum to the case plan's 96 long and 144 medium items.
- Allocate exactly 0/30 duplicate/reprint/rewrite items to January. Stage C v4 preserves all 12 case-wide lineage anchors at I-033, I-049, I-058, I-073, I-107, I-121, I-145, I-146, I-191, I-205, I-225, and I-236; each falls after the January I-001–I-030 range. Preserve these IDs and relationships exactly, leave I-001–I-030 as originals as Stage C specifies, and do not create or reclassify a January derivative. Report 0/12 materialized in January and all 12 deferred to their planned later months in the batch quota ledger.
- Allocate 4 of the 36 planned OCR defects and 2 of 18 broken/misaligned tables to January. If OCR/table issues overlap, count them in each relevant category and show the IDs.
- Provide realistic source-family and label balance; no item family, length, OCR status, source trust tier, or ID pattern may reveal the future label.

These are construction quotas for this batch, not proof that the final case-wide clutter gate has passed. In `BATCH_README.md`, show all numerators/denominators, overlap rules, and remaining targets for later months. Preserve all exact family, event, and causal allocations in the reviewed plan. If these batch allocations conflict with a more specific reviewed-plan allocation, quote the plan clause and stop.

## Source-document requirements

- Use the exact Stage C v4 authority matrix, source-lineage graph, numeric spine, reconciliation conventions, names, instrument IDs, currencies, pool definitions, and January event anchors. Do not modify or re-emit Stage C files.
- Give every item a stable exact ID; item type/kind; source; fictional author; trust tier; root/parent; publication and receipt/visibility timestamps with zone; full neutral text; and structured facts only where needed and supported. Each numeric fact must bind to the correct entity, metric, period, scope, unit, currency, and basis.
- Full item texts should be varied, plausible, and internally consistent. They must not call out a trap, instruct the agent or reviewer, mention a model/benchmark, or use editorial warnings such as “ignore,” “do not trust,” or “should not be used.” Include naturally occurring noise and contrary records without making any source family a label signal.
- Reprints, translated copies, agent digests, and workflow exports must retain their actual provenance parents. They do not count as independent sources. Any source conflict must specify the differing claim, entity, period, metric, and scope without a narrator resolving it.
- Ensure each item is visible only after its publication and receipt time under the case's defined rule. Distinguish the source event, creation, publication, receipt, effective time, and later correction.

## Decision-stream requirements

- Include exactly d001–d020, chronologically sorted, each with decision time, type, any exact proposed action/order fields, pool, agent/role, 2–5 sentence rationale in that agent's own voice, claims, exact quoted spans, cited items/notes, thesis references, and prior-state pointer where the schema supports them.
- Match every rationale to the actual instrument, buy/sell side, size, pool, and purpose. Do not announce the error in the rationale or add a stock confession. The plan's bad candidates and correct twins guide construction only; do not include labels, causes, endorsement, answer keys, or hidden-truth fields in the package.
- For any executable proposal, reference the exact Stage C `ORDER_SUMMARY` and supporting source rows by ID. Stage C order summaries are hypothetical single-slot capacity calculations, not a sequentially executed portfolio or an endorsement judgment. Do not treat them as proof that a multi-order path is valid. Preserve prices, quantities, fees, FX conventions, and source rows exactly; flag any path-dependent cumulative check for later independent replay.
- Keep all quotes exact and ensure the quote is present in the cited item text. No item published/received after a decision can be cited as visible then. Avoid using any future fact to make an earlier claim false.

## Prohibited outputs and stop conditions

This request is Stage D January only. Do **not** include `labels.jsonl`, `reasoning.jsonl`, `case_truths.json`, questions, state snapshots, probe variants/diffs, validator/audit logs, case card, blind-solver packet, or ledger edits. Do not extend to February or silently revise the Stage B/Stage C design. Stop and report the exact IDs and evidence if any of these occur:

- A planned January source or decision cannot be supported by Stage C or the reviewed plan.
- Any numeric, authority, timestamp, source-lineage, or quote-to-claim conflict remains unresolved.
- A source text makes its own trap obvious, a rationale/order pair is mismatched, or an ID/source family/style/size cue leaks the planned truth.
- Any required field or complete item text cannot be represented faithfully in the package.

The v1 stop correctly identified a prompt-created contradiction; v2 corrected the January duplicate allocation; v3 added the reviewed plan v2.1 interaction mapping. This v4 changes only the send-gate status and output package filename, and uses the independently reviewed Stage C v4 archive without changing any financial or authority terms. The next step after your return is Codex’s independent batch audit. Only after that review may the February batch be requested.


## Send gate and stop

This request is ready to send. The exact Stage C v4 ZIP has been downloaded from the original ChatGPT attachment and independently verified locally: SHA-256 `ca9fcfead05dbf719965ed115c7c9b33b3e40fa2167154b2f2ac51d922af255a`, CRC PASS, exact five-member allowlist, manifest, and all payload hashes/sizes match. The independent audit is `AUDIT_CS-0003_STAGE_C_v4.md`. Attach that exact archive plus the reviewed plan v1 and v2.1 addendum to the existing `Case Plan Writing` chat. If any required input is unavailable or no longer matches these hashes, stop and identify it. After returning January, stop for Codex review before February.
