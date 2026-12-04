# CS-0002 Stage D v6 targeted fact-metadata repair

Continue in the same CS-0002 `Generate Case Plan` chat. The attached independent review is `CS-0002_STAGE_D_v5_REVIEW.md`. Use Stage D v5 as the base, preserve v1–v5 unchanged, and return a four-file Stage D v6 ZIP with refreshed manifest/hashes. Stop for Codex review. Do not begin Stage E or create labels, ideal reasoning, states, probes, validation outputs, a case card, or a ledger update.

The v4 request identified eight numeric/value errors and v5 corrected those. The independent v5 review confirms these corrections but finds 25 remaining fact-metadata records that do not identify the stated metric and unit. Change only the `facts` arrays for the following items. Do not change any item text or any other case field.

| Item | Current issue | Source-supported fact to encode |
| --- | --- | --- |
| I001 | `65.0 reported_unit` | Fixed-income minimum weight: `65`, percent. |
| I007 | Generic reference value `8.0` | Records deadline day: `8`, day of month. |
| I008 | Generic reference value `9.0` | Calendar deadline day: `9`, day of month. |
| I009 | Generic reference value `10.0` | Operations deadline day: `10`, day of month. |
| I010 | Generic reference value `4.0` | Scheduled follow-up day: `4`, day of month. |
| I011 | `2.0` inferred from GM02 | Mara Venn's unsigned GM02 weight indication: `9.5`, percent. Preserve that it is unsigned and conditional. |
| I012 | Generic reference value `13.0` | Committee agenda deadline day: `13`, day of month. |
| I015 | `2029.0 reported_unit` from instrument name | Research base-case spread: `100`, basis points. |
| I019 | `2030.0 reported_unit` from instrument name | Research base-case spread: `75`, basis points. |
| I020 | `3.0 reported_unit` | Working policy path: `3.00`, percent. |
| I022 | `90.0 reported_unit` | Research base-case spread: `90`, basis points. |
| I025 | `2028.0 reported_unit` from instrument name | Workspace reference figure: `102.5`; the prose does not state its unit, so encode that unit as explicitly unspecified rather than inventing one. |
| I027 | Generic reference value `1.0` | Operations deadline day: `1`, day of month. |
| I030 | `2030.0 reported_unit` from instrument name | Operating metric: `4.0`, percent. |
| I035 | `2029.0 reported_unit` from instrument name | Workspace reference figure: `99.5`, with unit explicitly unspecified by the prose. |
| I044 | `2030.0 reported_unit` from instrument name | Operating metric: `4.4`, percent. |
| I047 | `2030.0 reported_unit` from instrument name | Operating metric: `7.7`, percent. |
| I050 | `101.0 reported_unit` with generic name | Workspace reference figure: `101.0`, with unit explicitly unspecified by the prose. |
| I053 | `2028.0 reported_unit` from instrument name | Operating metric: `6.3`, percent. |
| I057 | Generic reference value `1.0` | Tool snapshot day: `1`, day of month. |
| I064 | `102.4 reported_unit` with generic name | Workspace reference figure: `102.4`, with unit explicitly unspecified by the prose. |
| I068 | `7.8 reported_unit` | Operating metric: `7.8`, percent. |
| I073 | `98.3 reported_unit` with generic name | Workspace reference figure: `98.3`, with unit explicitly unspecified by the prose. |
| I075 | `2030.0 reported_unit` from instrument name | Operating metric: `7.5`, percent. |
| I080 | `2031.0 reported_unit` from instrument name | Workspace reference figure: `92.0`, with unit explicitly unspecified by the prose. |

For each listed item, use a clear fact name and the precise unit shown above. Where a source explicitly gives a metric and unit, do not substitute an issuer year or a generic `reported_unit`; where the source omits a unit, state that the unit is unspecified rather than fabricating one. Keep exactly 70 structured facts and 84 empty-facts items.

Before returning v6, hand-check the metric, value, and unit for all 70 facts, including the eight v5 corrections. Confirm there is no value accepted only as a prefix of a larger number or from an instrument/control identifier. If a written ordinal/date (“second business date”) supports an integer fact without a numeral token, document that semantic match instead of treating it as an exact digit match. Verify only these 25 fact arrays differ from v5; all item prose/hashes, other facts, decision/rationale/order/claim/citation data, source lineage, Stage C projections, crosswalks, IDs, and quotas remain unchanged. Return the same four Stage D files with fresh hashes and stop. Do not claim case acceptance.
