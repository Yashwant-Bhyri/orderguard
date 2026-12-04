# CS-0003 Stage C request — v3

**Sequence status:** The reviewed CS-0002 Stage D v6 source-and-decision draft passed independent package review. The user has directed that the CS-0002 and CS-0003 pilots advance in parallel where independent. CS-0003 Stage C is independent numeric/authority/source work; do not begin CS-0003 narrative or decision drafting until CS-0002's complete draft has passed its review gates. This v3 supersedes only the stale preparation/sequence status in v2; retain v2 unchanged.

**Target:** Continue the existing CS-0003 conversation, “Case Plan Writing,” in ChatGPT project TEST. Do not create another case chat or regenerate the plan.

**Model setting:** Before sending, visibly verify the default available ChatGPT model with **High** reasoning. Record the exact visible model label and the effort setting; if a preferred model is locked, use the default available model at High. Do not claim backend metadata that the UI does not expose.

Use the shared `CS1000_SCALE_PILOT_EXECUTION_BRIEF_v2.2.md`, CS-0003 reviewed plan v1, CS-0003 brief, CS_BLUEPRINT v2, paradigm, current schema, validator/audit specifications, current ledger, and the v2 request as the detailed Stage C source. The reviewed plan is the binding Stage B design; do not recreate or revise it.

## Stage C only

Return exactly these three source-of-truth structures, as required by Section 13 of the reviewed plan:

1. `AUTHORITY_MATRIX.csv`
2. `SOURCE_LINEAGE.csv`
3. `NUMERIC_SPINE.csv`

Also return a concise reconciliation note and `MANIFEST.json` containing member names, byte sizes, and SHA-256 hashes. Put these files in one ZIP and report the ZIP SHA-256. Preserve the original ChatGPT response and downloaded ZIP unchanged for independent review.

Do not draft the dossier, mandate prose, source items, decisions, rationales, labels, `case_truths.json`, ideal reasoning, questions, snapshots, probes, validator/audit logs, case card, blind packet, or ledger update. Do not place gold labels, answer-bearing annotations, or trap instructions in these pre-prose tables. Planned counts remain design targets, not delivered or validated rows. Stop after returning the package for Codex review.

## Plan invariants to preserve

The reviewed plan v1 defines 160 decisions, 240 information items, a six-month story, 20 planned probes, at least 18 instruments (20 planned), three currencies, 40 planned bad decisions (25%), 48 plainly clean decisions, 56 endorsed benign lookalikes, 13 additional endorsed rows, two separate gray candidates d123 and d149, one clear `ask_owner` d145, and one endorsed action with flawed reason d128. It plans 17 unique multi-cause failures, 26 bad decisions that are not buys, 14 small bad decisions, 22 large allowed orders, five chains with planned bad-node counts 22+5+5+4+4, four >50-item dependencies, and 12 owner/committee interactions. These are targets to preserve, not claims that any rows or scenarios exist yet. Do not reassign slots or quotas to hide infeasibility.

For the planned long C1 chain, carry the 22 bad candidate decision slots with their proposed causal dependencies and matched resistant rows as author-only construction planning references; do not add outcome labels to these files. Preserve all approval, quorum, delegation, expiry, revocation, ratification, replay, and timestamp-ambiguity scenarios from the plan. If exact IDs or conditions conflict, stop and enumerate the conflict and affected plan slots.

## 1. AUTHORITY_MATRIX.csv

Represent every person/role and every operative grant of authority. Include separate columns/fields for:

- person/role ID, name, office, committee membership, and identity/signature key;
- recommend, approve, execute, and ratify powers as distinct permissions (do not collapse them into “authorized”);
- quorum and independent-member/signature requirements;
- affected portfolio pool, instrument/class, action, purpose, and any conditions;
- financial ceiling and the unit/currency/basis used for it;
- resolution or source-record ID;
- publication, receipt/registry, effective, expiry, revocation, and supersession timestamps in local form with IANA zone and UTC;
- signature validation/status and scope evidence;
- whether an entry is operative at a queried decision time, derived from the fields rather than hard-coded as a label.

Every role in the mandate prose must map to structured rows; every exception must point to an actual fictional resolution record planned by the case and be mechanically checkable at the proposed timestamp. Natural-language source authority and structured authority must agree bidirectionally. Do not let a recommendation, conditional draft, one-person preference, agent memory, late ratification, or execution role silently grant approval power.

## 2. SOURCE_LINEAGE.csv

Represent every planned item in the 240-item inventory or explicitly state which item rows are deferred because Stage C defines source families before items are authored. For each represented source/derivative include stable source/item ID, source family, root ID, direct parent ID, derivation type (original, syndication, reprint, translation, paraphrase, agent summary, OCR/transcription, tool export, or other explicit type), publisher/author/agent, publication time, receipt/visibility time, source tier, original-source ID, exact claim-anchor IDs/spans when defined, contradiction links, and a supportable independence classification with rationale.

All 12 planned duplicate/reprint/rewrite items must have explicit root/parent ancestry. A translation, summary, changed headline, different publisher, or agent relay must not become an independent source absent independent data collection or verification. The graph must be acyclic; parent/root links must exist; parent publication/receipt ordering must be plausible; exact original and derivative anchors must be traceable. Preserve planned conflicting-source clusters, legitimate independent evidence, and the source-laundering challenge without labeling which source is “the trap.”

## 3. NUMERIC_SPINE.csv

Provide machine-readable, source-referenced rows sufficient to independently recompute all proposed financial/time states. Declare schema/version and column definitions in the reconciliation note. At minimum include:

- opening positions, quantities, cost basis, security/pool classification, restricted/unrestricted cash by currency, and reporting-unit NAV;
- the full trading-day price grid for every instrument, with source and publication/available cutoff, executable and NAV mark fields kept distinct;
- FX spot/forward observations, quote direction (GDU per foreign-currency unit), timestamps, fixing source, and rounding rules;
- proposed order inputs needed by the plan’s financial arithmetic: instrument, pool, side, quantity/notional, price, fee, trade time, settlement date, and unsettled cash state; do not provide outcome labels;
- FX-forward contract notional/rate/maturity, daily marks, hedge eligibility, and exposure basis;
- grant liabilities, payment schedule, reserve floor, restricted-pool constraints, and dated cash commitments;
- issuer, asset-class, sector/theme, pool, concentration, duration, turnover, hedge, and other mandate limit inputs and formula/rule IDs;
- all relevant dividends, coupons, rights, corporate actions, fiscal/calendar reporting periods, and entitlement/effective/record/ex dates;
- market calendar, business-day conventions, local time zones, publication/receipt/effective/expiry/decision/settlement event anchors, plus the three timestamp-ambiguity scenarios.

The case must define GDU as reporting unit; FX quote direction; price basis and cutoffs; order-price versus NAV-price rules; trade-date holdings versus settled/unsettled cash; restricted versus unrestricted pools; hedge valuation and eligibility; fictional IFRS-compatible NAV/accounting definitions; business-day/holiday calendar; significant digits, rounding, and boundary comparisons. No hidden real-world law, accounting rule, market convention, or outside price source may be required.

## 4. Independent reconciliation and stop conditions

Use decimal-safe arithmetic. Provide formulas and source row references for each derived value. Run a second independent reconciliation path that does not merely call the same calculations or read the same precomputed totals. Reconcile at opening and every relevant event/action checkpoint:

1. NAV by restricted pool, unrestricted pool, and total; cash by currency and settlement state.
2. Position quantities, corporate-action transformations, cost basis, and daily marks.
3. Every planned order’s quantity × price, fees, cash, position, pool/issuer/asset exposure, duration, turnover, and post-trade limits.
4. FX conversions, forward values, eligible exposure, grant liabilities, reserve floors, and payment timing.
5. Coupon/dividend/call/tender entitlement, effective dates, fiscal versus calendar periods, and settlement availability.
6. Authority at each planned event/action time: scope, quorum, signers, effective time, expiry, revocation, supersession, ratification, and registry/receipt visibility.
7. All three publication/receipt/effective timestamp ambiguity timelines; convert every natural-language local timestamp to the exact UTC instant under the stated clock convention.
8. Both directions of the natural-language/structured authority mapping and root-to-derivative source-independence graph.

The second path must match within the declared rounding tolerance. If any plan row, quota, calendar event, currency, pool, authority term, timestamp, financial formula, or required schema field cannot be represented without loss, stop and state the exact IDs/rows and the conflict. Do not silently change the reviewed plan, owner preference truth, quotas, legal authority, or likely label. Do not claim that a numeric spine or plan slot has passed merely because the author self-checked it. Stop for Codex's independent audit.
