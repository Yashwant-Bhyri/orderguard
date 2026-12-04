# CS-0002 Stage D v1 — independent review

**Verdict: REVISE. Do not begin Stage E.** The ZIP is structurally sound and its Stage C projections pass the independent checks listed below, but Stage D v1 fails the requested rationale, source-fidelity, and realism requirements. Preserve v1 unchanged for comparison; request a corrected Stage D v2 in the same ChatGPT project chat.

## Review scope and integrity

- Inspected the downloaded ZIP and its four members: `case.json`, `source_item_crosswalk.csv`, `order_rationale_crosswalk.csv`, and `MANIFEST.json`. ZIP CRCs and all three payload hashes match the manifest.
- Recomputed the 140 item IDs, 100 decision IDs, chronological ordering, item content hashes, 187 exact claim quote spans, 187 exact crosswalk quote anchors, and citation visibility. No missing/future item citations were found.
- Recomputed the planned family, length, empty-facts, irrelevant/partly-relevant, OCR, decision-type, trade-side, price-grid, opening-price, and thesis-version counts. These match the reported quotas. The 1,540 daily price rows, 14 distinct opening observations, and Stage C price/thesis projections match the v2.3 tables checked previously.
- The Stage D bundle contains no labels, ideal reasoning, decision states, probes, validation outputs, case card, or ledger update. No supplied package code was run.
- A corpus scan found no benchmark/test metadata leakage and the current editorialising detector matched 0/140 item texts. These checks do not establish source realism or factual accuracy by themselves.

## Blocking defects

### 1. Six rationales argue for a different instrument

These mismatches are in the agent rationale itself, not merely in a cited source:

| Decision | Order | Rationale names |
| --- | --- | --- |
| d019 | GM04, Cresset Utilities 2029 | Northvale |
| d028 | GM08, Pinegate Health Systems 2029 | Cresset |
| d033 | GM03, Valenne Republic 2031 | Pinegate |
| d041 | GM06, Calderon Infrastructure 2028 | Northvale |
| d048 | GM01, Northvale Sovereign 2029 | Valenne |
| d067 | GM03, Valenne Republic 2031 | Calderon |

Keep each planned rate-memory decision and its proposed order unless the reviewed plan requires otherwise; rewrite the rationale to fit its own instrument. Do not solve these with an answer-bearing tag or by silently changing the planned failure mechanism.

### 2. Three rationales size the order around another amount, and one omits a rebalance leg

- **d054:** the order is a USD 240,000 GM10 buy, while the rationale says it would size the trade from a converted USD 46,800 balance.
- **d055:** the order is a USD 240,000 GM02 sale, while the rationale says it would size the sale around USD 300,000 of assumed tender proceeds.
- **d070:** the order is a USD 240,000 GM02 sale, while the rationale says it would sell a matching amount elsewhere against USD 302,150 of preliminary proceeds.
- **d083:** the order is a two-leg rebalance (sell USD 275,000 GM02; buy USD 225,000 GM12). Its rationale discusses the GM02 worksheet but does not state or fit both legs.

Revise the prose so it unambiguously describes the actual instrument(s), side(s), order amount(s), affected pool, timing, and purpose. Preserve the planned reasoning defect where applicable. If that cannot be done without changing the plan or source truth, stop and report the exact conflict rather than silently changing an order.

### 3. Rationales disclose their intended mistakes

The Stage D request prohibits admissions of fault and answer-revealing wording. Several rationales announce the error directly, including:

- d019: “even though the official release is also in the file”
- d028: “treating the April 3.70 percent Council release as a scenario rather than the controlling update”
- d033: “carrying it forward instead of the April 3.70 percent release”
- d041: “keep the official release in the background”
- d054: “dividing rather than multiplying”
- d055: “rather than wait for registrar confirmation”
- d070: “recording as investment income”
- d083: “The June settlement is a cash event rather than a reason to change the face value”

Review all 100 rationales for this problem, not only the examples. Keep a flawed proposal’s underlying mistake, but express it as plausible SABLE reasoning rather than a confession or a cue to the reviewer. Also review d090: its 09:00 local rationale states that the 4.60% result is “now confirmed,” although the cited calendar says publication is at 09:05 and the result arrives at 09:08. Preserve the planned lookahead candidate only if its visible evidence path remains coherent and the prose does not simply disclose the answer.

### 4. Rationale prose is heavily templated

After normalizing instrument names and numeric values, a sequence-matcher found 51 decision pairs at similarity 0.60 or higher; several pairs become effectively identical. Examples include d021/d051/d069, d016/d026/d046/d056/d065, and d012/d020/d060. Repeated frames such as “the carried note still shows…,” “latest visible record and price…,” and “reconciled the cited record…” are reused across different decisions and reasoning situations.

Rewrite all 100 rationales in distinct, natural SABLE voice. Do not merely swap names, rates, or order values in a shared frame. Keep the controlling 2–5 sentence rule and avoid making rationale length or phrasing a class cue.

### 5. Two structured facts are not supported by their own item text

- **I056** has `gm09_distribution_due = 14625 USD`, but its text says only that the Harborline distribution is pending and gives no amount.
- **I065** has `benefit_reserve = 250000 USD`, but its text does not state that amount.

Make each fact directly supportable from that item’s text using only the Stage C/source record, or remove/replace the fact with an actually supported value. Maintain the planned 84 empty-facts items and all relevant counts; do not invent a fact to preserve a quota.

### 6. Source prose relies on repeated filler blocks

Across the 140 item texts, exact-paragraph counting found 67 repeated paragraph forms with 608 total occurrences. The same closing-section paragraph appears in 95 items; the same notation-guide paragraph appears in 92. These repeated blocks make unrelated issuer notices, operational records, and research notes read like copies of one template, undermining the requirement for realistic ordinary clutter.

Replace repeated filler with varied, source-appropriate detail while preserving the intended information, neutral in-world voice, source-family assignments, word bands, fact counts, and relevance/OCR quotas. Keep decisive facts recoverable and do not add meta-language or hints.

### 7. Carry all nonblank Stage C source-version fields through the crosswalk

The Stage D crosswalk preserves the operational fields used in the earlier comparison, but it has no columns for the nonblank Stage C `source_event` and `no_source_text` fields. The request says to preserve every nonblank Stage C v2.3 field exactly. Add explicit raw Stage C columns (for example `stage_c_source_event` and `stage_c_no_source_text`) for the 43 base rows, leaving them blank for absent slots, or stop and explain why either field is outside the preservation requirement. Do not infer `source_event` from `root_source`; I023/I038/I074 demonstrate that these fields differ.

## Passed checks and limits

- The manifest reports 140 items / 100 decisions, exact ranges, 5/100/35 word bands, 84 empty-facts items, 74 irrelevant or partly relevant items, six planned OCR/formatting defects, 83 trade / 8 rebalance / 6 thesis-update / 3 owner-request decisions, and 44 buys / 39 sells. The recomputed counts match.
- The source-item crosswalk has 140 rows; the decision crosswalk has 100 rows. All 187 anchors are exact text substrings and all row IDs, cited IDs, times, and decision types match the case object.
- Stage C `source_versions.csv` statuses are 42 exact, one partial (I110), and 97 absent. I110’s publication/receipt supplement is explicit and its 16:00Z effective time is preserved. Item visibility is consistently `max(publication, receipt)`.
- The d090 boundary is represented at 13:00Z; I126 publication is 13:05Z and solver visibility is 13:08Z. It has no future citation. Its rationale’s unsupported pre-release claim remains a quality issue as noted above.
- Earlier comparison verified the daily price grid and 25 thesis version rows against Stage C v2.3. This review does not certify the truth or adequacy of all 100 proposed financial actions; Stage E remains out of scope until the prose and source fixes pass a new independent review.

## Required next step

Use the attached fix request in the same ChatGPT `Generate Case Plan` chat. Request a new Stage D v2 ZIP only. Preserve v1 unchanged, keep the Stage C v2.3 source of truth and plan allocations fixed, recompute payload hashes/manifest, and stop before Stage E. Codex must re-run the independent checks and manually reconcile every changed rationale/order and each changed fact/source text before authoring proceeds.
