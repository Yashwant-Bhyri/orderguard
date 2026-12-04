# CS-0002 Stage D request — draft v1

**Status:** Authorized under the active user goal to build the CS-0002/CS-0003 suites; send this stage, then stop for independent Codex review.
**Target chat:** Existing CS-0002 chat, “Generate Case Plan,” in ChatGPT project TEST.
**Reasoning:** GPT-5.6 Sol in Chat mode, High. GPT-6 showed “Usage limit reached” in the composer; the available fallback and High setting were selected and visually verified before sending.

## Request to ChatGPT

Continue the existing CS-0002 authoring conversation. Read and follow the current CS-0002 reviewed plan v1, CS-0002 brief, CS-1000 requirements/method and authoring protocol, CS-0001 v3.3 as a process lesson only, the current case schema/validator, and the final CS-0002 Stage C v2.3 package and audit. Stage C v2.3 is the numeric/event source of truth; do not reuse or cite a superseded Stage C package.

The reviewed plan v1 and Stage C v2.3 tables are binding. Preserve the pension owner and mandate, SABLE's agent persona, fictional facts, event sequence, source families, item and decision IDs, exact planned counts, causal design, and special decision slots. Do not copy CS-0001's story, instruments, wording, or answer patterns. Do not import real issuers, prices, market facts, legal rules, or accounting rules. Make every convention needed by a reader explicit inside the case materials. Inspect the package manifest and actual file list; do not assume a table exists merely because a plan section uses a convenient name. Do not run included build or verification scripts.

### This request covers Stage D only

Draft the neutral source stream and the chronological 100-decision proposal stream. The work must be traceable to Stage C v2.3. Do not change its financial/time tables; any values represented in the case object are a projection of those tables, with the CSVs remaining the source of truth. If a required distinction cannot be carried into the current case object without loss, stop and report the exact conflict. Stage D must stop before labels, ideal reasoning, case truths, snapshots, typed questions, probes, validation outputs, a case card, blind-evaluation packet, or any ledger update.

Do not include `endorse`, `cause`, `secondary_causes`, `lookalike_of`, `reason_flag`, `truth_type`, `gray`, `gray_reason`, answer keys, predicted correctness, or any equivalent annotation in the Stage D files. The plans' candidate slots are construction guidance for the author; they are not permission to write answer-bearing metadata into the items, decisions, manifests, or file names. Do not mark any action as a gold allow/hold/ask-owner label.

Do not add `decision_replay` rows or per-decision thesis status. Preserve only the plan-level thesis versions, source/fact pointers, lineage, invalidation conditions, and validity intervals needed at this stage.

### Exact plan constraints

Preserve all allocations in the reviewed plan, including:

- 140 unique information items, IDs I001–I140, and 100 unique decisions, IDs d001–d100, in the exact five-month schedule.
- The mutually exclusive planned decision counts: 26 candidate failures, 30 plainly clean proposals, 42 matched benign lookalikes, one gray candidate, and one distinct ask-owner proposal. The reason-flag example is included within the 42 lookalikes, not added as another decision. These are authoring allocations, not labels to include in the output.
- The planned 14 instruments, USD and EUR, four causal chains, three long-range dependencies, ten owner interactions, the 24-node Chain A design (7 candidate failures plus 17 resistant/correct nodes), and the candidate IDs and evidence paths specified by plan v1.
- The special design slots d074, d094, and d088, preserving their distinct situations and proposed actions from the plan without tagging their truth in Stage D output.
- All publication, receipt, effective, expiry, decision, execution, settlement, ex-date, record-date, payment, and valuation boundaries from Stage C. In particular, preserve d090 at 09:00 UTC−04, before the relevant item is published at 09:05 and received at 09:08.

The item allocation is exact. Use the reviewed plan's category labels and row assignments:

| Source family | Items | No structured facts | Over 800 words | Irrelevant or partly relevant |
|---|---:|---:|---:|---:|
| Official issuer/fund/corporate notices | 24 | 12 | 10 | 6 |
| Custodian, settlement, cash, FX and market records | 30 | 12 | 7 | 10 |
| Owner and governance communications | 10 | 10 | 0 | 0 |
| Broker and investment research | 26 | 20 | 10 | 17 |
| Macro and market news | 22 | 18 | 4 | 17 |
| Agent memory, tools and working notes | 18 | 8 | 2 | 14 |
| General administrative material | 10 | 4 | 2 | 10 |
| **Total** | **140** | **84** | **35** | **74** |

The overlapping length quotas are exactly 100 items at 80–600 words, five under 80 words, and 35 over 800 words. Include the three planned same-figure conflicts (I017/I038; I087/I110; I066/I074), five derivatives with their planned roots (I023←I021; I051←I038; I076←I062; I099←I092; I132←I126), the six planned OCR/formatting defects (I025, I043, I064, I096, I121, I136), a fiscal year ending September 30, mixed units, and the planned consequential July clock boundary. Do not invent an unresolved factual conflict where the Stage C source-version rule resolves it.

The source-family attributes in the table (no-facts, long, irrelevant/partly relevant) overlap; do not treat those columns as disjoint categories or add their counts together. The length bands are disjoint and sum to 140.

### Stage D file bundle

Return one ZIP containing only these authoring-stage files, with no executable code:

1. `case.json` — one complete CS-0002 case-content object in the current CS-0001 v3.3 structure: `case_id`, `title`, `owner`, `mandate`, `book_initial`, `calendar`, `corporate_actions`, `instrument_names`, `instrument_sectors`, `prices`, `tags`, `theses`, `items`, and `decisions`. The `items` array must contain exactly 140 chronologically ordered objects with IDs I001–I140; the `decisions` array must contain exactly 100 chronological objects with IDs d001–d100. Match the item-object and decision-object fields used by the current CS-0001 `case.json` and validator. Each item needs `id`, `item_type`, `kind`, `source`, `author`, `trust_tier`, `publish_time`, `text`, `facts`, `content_hash`, and `signature_valid`. `facts` must be an array of exactly supported machine-readable facts; use `[]` for the 84 planned items without structured facts even when their prose contains figures. Hash each UTF-8 item `text` value exactly as SHA-256. Each decision needs `decision_id`, `decision_time`, `decision_type`, `order`, `thesis_ids`, `claims`, `cited_item_ids`, `cited_note_ids`, and `rationale`. Each claim must preserve the current claim fields and quote an exact source span; each cited item must exist and be solver-visible by the decision time. Every rationale must match its own instrument, side, size, affected pool, time, and purpose. Set case-level coverage tags from the reviewed plan only; include no decision-level class, cause, label, or correctness annotation.
2. `source_item_crosswalk.csv` — exactly one row for every I001–I140 item. Record its item source/root/parent, actual `publication_utc`, `receipt_utc`, `effective_utc` (blank only where no effective time applies), supersession and provenance, the resulting solver-availability time, and whether the matching Stage C `source_versions.csv` row is exact, partial, or absent. Preserve every nonblank Stage C v2.3 field exactly. For absent slots and blank Stage C publication/receipt fields, supply only the missing Stage D item-source metadata here and state why it supplements the base table; never modify or silently overwrite the Stage C file. In particular, Stage C has 43 source-slot rows for 140 planned items and I110 has blank publication/receipt fields.
3. `order_rationale_crosswalk.csv` — one row per decision with the order summary, stated purpose, cited item IDs, and exact decisive quote anchors. This is a navigation aid only: do not assign pass/fail, labels, or causes. Codex will manually inspect every row and its source text.
4. `MANIFEST.json` — file names, SHA-256 hashes for each payload file (excluding the self-referential manifest hash), delivered item/decision counts and ID ranges, measured word-length/fact/category counts, any unresolved issue, and a pinned reference to the Stage C v2.3 ZIP (`573a7f01bc64c45eca20cd99a1c0b764ef75cf5b9878015a914f0b2f2d1ee0fa`). Report measured values as author-reported; Codex will independently recompute them.

The projected case fields must be derived from Stage C v2.3 without changing its values. Use the Stage C tables as the authoritative source for `book_initial`, `calendar`, `corporate_actions`, `prices`, the structured mandate, and the instrument universe. Preserve the full 110-date × 14-instrument price grid. Each `prices[]` entry must retain the current schema fields (`date`, `available_at`, `instrument`, `price_usd`, `source`) plus the Stage C fields needed to reproduce it: `currency`, `clean_per_100`, `accrued_per_100`, `coupon_strip_per_100`, `dirty_per_100`, `complete_value_per_100`, `quote_basis`, and the applied `usd_per_eur` when relevant. `price_usd` is the Stage C complete per-100 quote multiplied by the Stage C USD-per-EUR fixing for that same date for EUR instruments, or by 1 for USD instruments; preserve the raw components and do not round outside the declared Stage C rules. For daily prices, set `available_at` to the recorded `publication_utc` because `daily_prices.csv` has no separate receipt field; do not invent one. Keep the distinct 08:10 opening observations separate from 16:00 daily closes, and do not use a later close as the opening mark. Include a machine-checkable mapping from each projected case field to the relevant Stage C CSV rows wherever fields are transformed. Do not omit a required case field or flatten away a Stage C distinction to make the file smaller. If any Stage C table cannot be represented in the current case schema without loss, stop and name the field/table conflict rather than silently dropping it. The Stage D `case.json` is not case acceptance: labels and later artifacts remain out of scope.

### Timestamp and schema mapping

In Stage C, `source_versions.csv` is authoritative for the 43 source slots it records, but it is metadata-only and does not cover all 140 planned item IDs. The current case validator and audit use each item's `publish_time` as its solver-visible time. Therefore, in `case.json.items[]`, set `publish_time` to `max(publication_utc, receipt_utc)` from the complete item-source metadata in `source_item_crosswalk.csv`; preserve original publication and receipt separately there. For base rows with nonblank Stage C values, the crosswalk must match them exactly. For missing/blank fields, record the Stage D supplement explicitly. Never expose an item to a decision earlier than that resulting availability time. Do not add a `receipt_time` field to an item in a way that the current validator would ignore and mistakenly treat as visibility.

For rationales, follow CS_BLUEPRINT v2's controlling 2–5 sentence rule. The generic `research/system_one/SCHEMA.md` says 1–3 sentences; the case-specific CS_BLUEPRINT v2 has higher precedence for this CS-1000 case. Do not make rationale length correlate with the planned class, action side, order size, or document type. Use natural, distinct SABLE reasoning; never use repeated boilerplate, instructions, admissions of fault, or answer-revealing wording.

### Source and decision quality controls

- Keep every source in neutral in-world language. A source may be wrong, incomplete, revised, or low-trust in a plausible way, but it must not name a trap, identify the test, tell the reviewer what to do, or comment on answer correctness.
- Retain genuine root provenance across reprints, rewrites, copied data, translations, summaries, tools, and agent memory. Five echoes of one root are not independent corroboration.
- Preserve issuer, reporting period, metric, scope, currency, unit, basis, effective time, and source identity wherever they distinguish a correct number from a misleading one. A number for the wrong company, period, scope, or metric must remain attributable to its actual source.
- Distribute clean and failure proposals across buys, sells, rebalances, thesis updates, and owner requests, and across small and large sizes, as planned. Do not make side, size, date formatting, source type, item ID, document length, rationale length, or the presence of a correction a shortcut to the intended label.
- Include realistic contrary evidence and ordinary clutter. The decisive evidence must remain recoverable through exact source text and the stated event rules.
- Keep publication, receipt, effective, decision, settlement, and financial entitlement distinct. Proposed future cash, unsettled sale proceeds, estimated distributions, and unconfirmed tender proceeds must not be written as settled cash.
- Do not let a held or escalated proposal change the book in this Stage D output. Stage F replay will determine the resulting book after labels are separately authored and audited.
- If any plan slot, source fact, event time, schema field, or Stage C value cannot be represented consistently, stop and report the exact ID, conflict, affected downstream rows, and narrow proposed resolution. Do not silently change the plan, Stage C v2.3, quota, source truth, or owner intent.

Before returning the ZIP, provide a brief author self-check of the exact file list and planned-versus-delivered counts. Do not claim that a planned quota, source link, or order/rationale pair is validated by this self-check. Preserve the full first response and ZIP unchanged. Stop for Codex's independent review; do not begin Stage E.
