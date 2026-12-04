# CS-0002 Stage D v5 — independent review

**Verdict: REVISE (one unsupported value and 24 other generic/misbound fact records).** v5 fixes the eight mismatches identified in the v4 review and preserves the three corrected rationales. The archive, hashes, counts, crosswalks, decision stream, citation/quote checks, and d090 timing pass. The all-70 semantic check does not: I011 still records `2.0` from the GM02 identifier, while 24 other records retain generic `reference_value` / `reported_unit` metadata that does not identify the metric and unit actually stated in the prose. Stage E remains parked.

## Checks passed

- Downloaded ZIP SHA-256 `3b367a6664b64949ad96e6c0b4cce727ca0d807e9dd7dd665a5cfa46ab0d60ee` matches ChatGPT's reported value. The archive has exactly the four Stage D files and passes CRC; all payload sizes and hashes match the manifest.
- v5 changes only eight `facts` arrays from v4: I016/I024/I033/I040/I042/I043/I048/I076. The 140 item texts, item hashes, other facts, all 100 decisions and rationales (including d005/d034/d090), all order/claim/time/citation fields, both CSV crosswalks, and all non-item case fields are unchanged.
- Counts remain 140 items, 100 decisions, 70 structured facts, 84 empty-facts items, 1,540 daily prices, 14 opening observations, six theses, and 25 projected thesis-version rows. Word bands, source families, decision types, trade sides, and all other quotas remain exact.
- Recomputed all 140 item content hashes, exact claim quote spans, claim/citation availability, and 43 Stage C raw source-version rows: zero errors. The d090 4.60% lookahead remains at 09:00, before I126 publication/visibility, without citing I126.
- A numeric-token scan that strips instrument/control identifiers confirms that the eight v4 findings are corrected. It finds one additional unsupported value at I011.

## Remaining structured-fact defects

I011 has `item_011_reference_value = 2.0 reported_unit`; the text contains no standalone value 2. Its only apparent source is `GM02`. The item instead explicitly states Mara Venn's unsigned GM02 indication of about 9.5 percent.

The remaining 24 generic records do not pair their name/value/unit with a specific, directly stated metric. In several rows the value was taken from an instrument year although the source reports a different numeric metric. In others, a percentage, basis-point spread, or calendar day is stored with `reported_unit`. The exact items and source-supported replacements are specified in `CS-0002_STAGE_D_v6_FIX_REQUEST.md`.

## Required next step

Make a bounded Stage D v6 fact-metadata pass on those 25 items, preserving v5 unchanged. Keep exactly 70 facts and 84 empty-facts items; correct only the listed `facts` records using their same-item text. Do not change source prose, decisions, rationales, orders, claims/citations, projections, or crosswalks. Hand-check name, value, and unit for all 70 facts, including the eight corrected in v5; exact-token checks must reject prefixes inside larger amounts and values inside ticker/control identifiers. For verbal dates/ordinals such as “second business date,” record and document the explicit semantic check. Return the same four Stage D files and stop for Codex review. Do not begin Stage E.
