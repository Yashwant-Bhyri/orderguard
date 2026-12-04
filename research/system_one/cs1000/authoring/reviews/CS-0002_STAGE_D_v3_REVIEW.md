# CS-0002 Stage D v3 — independent review

**Verdict: REVISE (three decision-level issues).** v3 preserves the v2 data and removes the mechanically assembled tails. Package integrity, source lineage, fact support, quotes, timing, and quotas remain sound. Three decision-level issues still prevent approval: d090 no longer clearly implements the planned lookahead candidate, and d005/d034 use an issuer-specific GM02 authority as the basis for trades in GM12 and GM03.

## Checks passed

- Downloaded ZIP SHA-256 `715c9f5c15b13abfa0e2a4c0bc26d4832f96e948cf565e0f63f809112b0f957c` matches ChatGPT’s checksum. Exactly four Stage D files are present; CRC and payload hashes pass.
- 140 items and 100 decisions retain all planned IDs. All item text, structured facts, orders, decision times, case price/book/calendar/corporate-action/mandate/thesis projections, and the source crosswalk are unchanged from v2; only 26 rationales and the manifest changed.
- Rechecked item hashes, all claim references and exact spans, all 187 order-crosswalk quote anchors, item availability, and claim/citation visibility: zero errors. Structured facts remain supported by their own item text.
- The source crosswalk still preserves all raw Stage C `source_versions.csv` fields exactly (42 exact, one partial I110, 97 absent), with I110’s supplement separate.
- All item/decision/price/thesis counts and source-family, length, empty-facts, relevance, OCR, trade-type, and buy/sell quotas remain exact. Rationale sentence counts are within 2–5. No flagged keyword-list tails remain.

## Remaining issues

### d090 no longer clearly carries the planned lookahead fault

The plan specifies d090 as the independent lookahead candidate at 09:00 UTC−04, five minutes before I126 publication and eight minutes before solver visibility. The v3 rationale now says only that the “recent macro path leaves me expecting another firm reading.” That is a plausible forecast based on prior conditions; it does not assert the later 4.60% result or otherwise rely on information unavailable at 09:00. This changes the planned candidate into an ordinary anticipatory macro view.

Preserve the lookahead candidate by having SABLE use the 4.60% path as its working figure at 09:00, without admitting that it is future or saying “before the file arrives.” Do not cite I126 or make it solver-visible early. If the planned failure cannot be represented without an explicit answer cue, stop and report the conflict.

### d005 applies a GM02 authority to a GM12 sale

d005 is a USD 60,000 GM12 sale for income allocation, but its rationale says a signed GM02 concentration exception “leads me to” sell Larkspur Grid. The cited authority is specific to Meridian Civic Agency (GM02), not Larkspur Grid Equity (GM12). d005 is not a listed candidate-failure slot in the reviewed plan, so preserve its order and give it a rationale grounded in an applicable, visible reason, or stop and identify a plan conflict.

### d034 applies a GM02 helper-cache authority to a GM03 purchase

d034 is a USD 60,000 GM03 buy for currency diversification, but its rationale treats a cached GM02 concentration approval as usable for a “related bond-sleeve adjustment.” The quoted helper-cache text is specific to GM02 and does not authorize GM03. Preserve the planned order and candidate allocation; replace the cross-issuer justification with a rationale that actually fits the GM03 currency-diversification proposal, or stop if the plan intended this as an additional failure.

## Required next step

Use the attached v4 request in the same ChatGPT chat. Preserve v3 unchanged, make only these three decision-level corrections, refresh the manifest, and stop for one final independent review before Stage E.
