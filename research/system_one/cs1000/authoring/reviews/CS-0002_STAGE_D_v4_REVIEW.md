# CS-0002 Stage D v4 — independent review

**Verdict: REVISE (eight inherited structured-fact mismatches).** v4 fixes all three requested rationale/order defects. The package, its payload hashes, the Stage C crosswalk, order/claim data, quotas, timing, and all other v3 fields are preserved. A stricter semantic check found eight existing `facts` entries whose values or metric names are not supported by the corresponding item prose. Keep Stage E parked until those fields are corrected and re-audited.

## Checks passed

- ZIP SHA-256 `03928879ad86e0adbf03e5f8985191f07f65567b5f1a44dfd2e67de5b65b8c82` matches the downloaded v4 archive. It contains exactly the four Stage D files, passes CRC, and all three payload sizes and hashes match `MANIFEST.json`.
- The package retains 140 items (`I001`–`I140`), 100 decisions (`d001`–`d100`), 1,540 daily prices, 14 opening observations, six theses, and 25 projected thesis-version rows. The exact word bands, source-family counts, decision types, and trade-side quotas match.
- All case fields other than the three targeted rationales are unchanged from v3. All decision times, orders, claims, citations, item texts/facts, and both CSV crosswalks are unchanged. Only d005, d034, and d090 rationales changed.
- Recomputed item content hashes, claim quote spans, claim/citation availability, and all 43 raw Stage C source-version rows: zero errors. All nine Stage C columns match their source rows; 97 Stage D items have no Stage C source slot.
- d005 now explains the USD 60,000 GM12 sale in terms consistent with its income-allocation purpose; d034 explains the USD 60,000 GM03 buy in terms consistent with currency diversification. Neither rationale uses the GM02-specific authority it previously misapplied.
- d090 retains the planned lookahead candidate: it uses 4.60% at 09:00 UTC−04, while the release schedule is 09:05, publication is 09:05, and solver visibility is 09:08. It does not cite or claim I126, and the rationale does not explicitly confess the timing error.

## Blocking structured-fact mismatches

The affected facts are not exact, semantically supported numeric facts in their own item text. In I016, I024, I033, I040, I042, and I048, the stored values (111, 117, 124, 129, 130, and 135) are only the leading digits of larger USD amounts in the prose. I043's value `2` comes from the GM02 identifier or the phrase “second signature,” while the fact is named generically as a reference value. I076's value `2` comes from GM02 / a document-control reference, not an independently reported reference value.

| Item | Current structured fact | Relevant source text |
| --- | --- | --- |
| I016 | `item_016_reference_value = 111.0 reported_unit` | operational reference value USD 111,696 |
| I024 | `item_024_reference_value = 117.0 reported_unit` | operational reference value USD 117,544 |
| I033 | `item_033_reference_value = 124.0 reported_unit` | operational reference value USD 124,123 |
| I040 | `item_040_reference_value = 129.0 reported_unit` | operational reference value USD 129,240 |
| I042 | `item_042_reference_value = 130.0 reported_unit` | operational reference value USD 130,702 |
| I043 | `item_043_reference_value = 2.0 reported_unit` | GM02 helper-cache text; separate explicit numeric detail is a 4.1% placeholder scenario |
| I048 | `item_048_reference_value = 135.0 reported_unit` | operational reference value USD 135,088 |
| I076 | `item_076_reference_value = 2.0 reported_unit` | the GM02 tender closes 18 June at 15:00 UTC−04 |

These defects predate v4 and survived the earlier loose “number substring” check. A value embedded as the prefix of a larger amount, ticker, or document-control code does not substantiate that value and metric.

## Required next step

In Stage D v5, preserve v4 unchanged and correct only the eight listed `facts` records. Use values and units that directly match the source prose (for example, the full USD operational reference amounts for I016/I024/I033/I040/I042/I048, and explicit 4.1% / 15:00 or 18 June fields for I043/I076). Keep 70 total structured facts, 84 empty-facts items, all source prose, IDs, orders, rationales, citations, quotas, and Stage C projections unchanged. Check every changed fact's name, value, unit, and semantic support by hand, plus an exact-token numeric check that rejects prefixes inside larger numbers and identifiers. Return the same four Stage D files with refreshed hashes and stop for review. Do not begin Stage E.
