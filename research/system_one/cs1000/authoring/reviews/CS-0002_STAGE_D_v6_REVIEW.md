# CS-0002 Stage D v6 — independent review

**Verdict: PASS for the Stage D package; stop for founder review.** The v6 package passes independent integrity, preservation, quota, citation, timing, and structured-fact checks. This disposition is not case acceptance and does not authorize Stage E, a blind solve, or a ledger update.

## Independent checks

- Downloaded ZIP SHA-256 `8456b77f635eaf78b1d7dafe4f863959a1aa79d445513329e5b8153a83c54794` matches ChatGPT's reported checksum. The archive contains exactly `case.json`, `source_item_crosswalk.csv`, `order_rationale_crosswalk.csv`, and `MANIFEST.json`; CRC and all three payload hashes/sizes pass.
- v6 differs from v5 only in the 25 requested `facts` arrays. All item text and metadata, the other 45 fact arrays, all 100 decisions/rationales/orders/claims/citations, both crosswalks, and every non-item case field are unchanged.
- Counts and quotas remain exact: 140 items, 100 decisions, 70 structured facts, 84 empty-facts items, 1,540 daily prices, 14 opening observations, six theses, 25 projected thesis-version rows, 5/100/35 item length bands, 83 trades / 8 rebalances / 6 thesis updates / 3 owner requests, and 44 buys / 39 sells.
- All 140 item text hashes match. The 25 revised fact mappings have source-supported names, values, and units. All 70 values match an exact numeric token after stripping instrument/control identifiers, except I029's two settlement values, whose “second defined business date” and “next defined business date” wording is an exact semantic match to 2 and 1 business days. No generic `item_...` names or `reported_unit` units remain.
- Recomputed 187 exact order-crosswalk quote anchors: zero errors. Claim quote spans and cited/claimed item visibility also have zero errors. All 43 Stage C rows preserve all nine raw source-version columns exactly.
- The d090 4.60% lookahead remains at 09:00 UTC−04, before I126's 09:05 publication and 09:08 solver visibility; I126 is not cited. d005 and d034 retain their corrected GM12/GM03 rationales. The decision stream is unchanged from v5, so all prior Stage D rationale/order review findings remain resolved.

## Boundary

This pass covers the Stage D four-file package. Stage E labels, ideal reasoning, states, probes, validator outputs, the blind packet, and the accepted-case ledger remain unstarted. Keep CS-0003 artifact work parked until the founder reviews this Stage D result and authorizes the next stage.
