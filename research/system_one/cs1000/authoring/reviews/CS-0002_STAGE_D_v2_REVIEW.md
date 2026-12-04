# CS-0002 Stage D v2 — independent review

**Verdict: REVISE (targeted prose pass).** v2 fixes the material v1 mapping, fact-support, and repeated-source-text defects. The counts, projections, traceability, and order text are stable. A small set of rationales still contains visibly generated keyword fragments or directly calls attention to its own timing/authority defect, contrary to the Stage D voice requirements. Request one bounded v3 prose cleanup in the same ChatGPT chat; do not begin Stage E yet.

## Recomputed checks

- Downloaded ZIP SHA-256: `34b4cdb290aeac5085510405fd6782d4ba9d9be007914052f1b090cafde240e4`, matching ChatGPT’s reported checksum. The ZIP contains exactly the four requested Stage D files and passes CRC checks. All three payload hashes and sizes match `MANIFEST.json`.
- The case still has 140 items and 100 decisions with the exact planned IDs and counts. All v1 decision times/orders and structured facts are unchanged. Stage C projection fields (prices, book, calendar, corporate actions, mandate, instrument universe, and theses) are unchanged.
- Recomputed item hashes, item availability, claim quote spans, cited-item visibility, and all 187 order-crosswalk anchors: **0 errors**. The fact-value scan no longer finds unsupported structured facts.
- The crosswalk carries all nine raw `source_versions.csv` columns, including `source_event` and `no_source_text`. All 43 base rows match Stage C exactly; the counts remain 42 exact, one partial (I110), and 97 absent. I110’s Stage D publication/receipt supplement remains separate from the raw blank Stage C fields.
- Recomputed quotas: 5 short / 100 medium / 35 over 800 words, 84 empty-facts items, 70 structured facts, 83 trades / 8 rebalances / 6 thesis updates / 3 owner requests, and 44 buys / 39 sells. All match. There are no repeated exact paragraphs in the current 140 item texts.
- The six v1 wrong-instrument rationales are corrected. The d055/d070 rationales now identify the actual USD 240,000 GM02 sales, and d083 states both rebalance legs and amounts. d054 names the USD 240,000 order while retaining the planned FX conversion mistake.

## Remaining blocking defects

### 1. Twelve rationales contain keyword-list tails

The sentence beginning “My follow-up check will focus specifically on…” appears in d047, d050, d062, d065, d068, d071, d080, d086, d089, d091, d095, and d098. Examples include “revision, operations, confirms,” “persistent, carries, preliminary,” and “reference, percent.” Several rows repeat the same tail twice. These fragments do not read like SABLE findings; they look mechanically assembled from nearby source words and can act as topic/class cues. Remove them and rewrite the affected rationales as ordinary, decision-specific reasoning.

### 2. Some designed failures still announce themselves

Review the entire set of 100 rationales once more for confessional or answer-revealing phrasing. Clear examples include:

- d011: “I can fold the ordinary provenance and liquidity checks into the next operating review.”
- d040: the rationale calls the figure a “projected opening-May cushion” and says it will be included in the April bridge.
- d090: “I am acting on the expected direction of the release rather than waiting for the file to arrive.”
- d092: it calls USD 3,315,367.47 the “July closing-cash assumption” before the July close and final custodian statement.
- d097: it expressly names the “pre-tender USD 1.35 million face baseline” after the tender.

These rows may retain their planned failure mechanisms. Express them as plausible SABLE reasoning without narrating the fault or telling the reviewer what to check. Preserve the exact decision time and visible-source boundary; do not add a future citation or outcome. If a planned failure cannot be represented without making its answer explicit in the agent rationale, report that design conflict rather than silently changing the candidate.

### 3. Finish the full rationale-to-order hand check

The main instrument, side, and notional mismatches from v1 are now fixed. During the final manual pass, check every rationale again against all order legs, sizes, affected pool, time, and purpose, including d054’s FX-funded GM10 order. Keep the planned candidate mistakes and the special d074/d094/d088 situations distinct. Do not use an attached phrase or source quote as a substitute for SABLE’s own reasoning.

## Required next step

Use the attached v3 request in the same `Generate Case Plan` chat. Preserve v2 unchanged and change only Stage D text that is necessary. Return a new four-file ZIP and checksum; stop for final Codex review before Stage E.
