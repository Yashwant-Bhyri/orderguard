# CS-0002 Stage C request — v2.1

**Authorization:** The founder approved CS-0001 v3.3 and the user explicitly authorized CS-0002 Stage C. This request supersedes the stale “do not send until founder review” draft status in CS-0002_SUITE_BUILD_REQUEST_v1.md.  
**Target:** Continue the existing CS-0002 conversation, “Generate Case Plan,” in ChatGPT project TEST.  
**Reasoning:** Set and verify High before sending. Record the model label exposed by the UI.

Use the attached v2 ChatGPT case-authoring protocol, CS-0002 reviewed plan v1, CS-0002 brief, CS_BLUEPRINT v2, paradigm, current schema, validator/audit specifications and current ledger. The reviewed plan v1 is the Stage B design and is binding. Do not recreate or revise the plan unless an exact Stage C feasibility conflict requires you to stop and name it.

## This send authorizes Stage C only

Return the machine-readable financial, event-time, authority and source-lineage truth needed by the plan, plus a concise reconciliation note. Do not draft source prose, information items, decisions, rationales, labels, case truths, ideal reasoning, questions, snapshots, probes, validation logs, a case card or blind packet. Do not update the ledger. Stop for Codex’s independent review.

Preserve the reviewed plan’s exact design: 100 decisions, 140 planned information items, March–July 2026, 110 Monday–Friday business dates, 16 planned probes, and its stated quotas and chain design. These remain targets; do not describe unbuilt items or probes as materialized.

Create the Stage C source-of-truth bundle in a single downloadable ZIP or complete named artifact bundle. Include at least:
- instrument_master;
- initial_book;
- daily_prices covering every applicable instrument on all 110 business dates, including no-trade dates;
- fx_rates;
- coupon_schedule;
- instrument_events;
- benefit_obligations;
- settlement_ledger;
- cash_ledger;
- mandate_versions;
- source_versions;
- thesis_versions as plan-level version events and validity intervals only; decision-specific status is deferred until a later authorized stage;
- event_calendar.

Do not create decision_replay rows in Stage C. The approved plan lists decision-level replay fields in section 11.1, but this request also prohibits authoring decisions, rationales and snapshots. Those requirements conflict. Keep decision_replay explicitly deferred/not created at Stage C and name the conflict in the reconciliation note.

Use the reviewed plan’s required columns and IDs. For all figures declare units, issuer/pool scope, currency, quote direction, source, as-of time and formula. Freeze publication, receipt, effective, expiry/cutoff, decision, execution, settlement, ex-date, record-date and payment timestamps in canonical UTC with the required local timezone fields. Declare price/valuation, accrual/day-count, entitlement, settlement, restricted-cash, rounding and cash-floor conventions inside the fictional case. Do not import live market data or unstated real-world rules.

Provide a baseline daily reconstruction and a label-free numerical capacity envelope for planned constraints. Do not invent per-decision rows, candidate orders or agent actions at this stage. Verify opening/closing holdings and cash, NAV, benefit obligations, coupon/tender entitlement, FX, cash floor, duration, asset and issuer limits, and turnover under the stated baseline and stress assumptions. State explicitly that the later decision-level replay remains unbuilt. Preserve the plan’s July d090 boundary: decision at 09:00 UTC−04, publication at 09:05 and receipt at 09:08.

Use decimal-safe financial calculations and provide a second independently checkable reconciliation path. Reconcile to USD 0.01 under declared rounding. Do not hide unexplained differences inside tolerances. Include an artifact manifest and exact self-check results; do not call a planned row validated unless it is present and checked.

If a source value, event time or financial constraint makes the approved plan infeasible, stop and identify the exact conflicting values, affected IDs and proposed repair. Do not silently change labels, quotas, owner intent, the story, the plan or the truth.


## v2.1 clarification

`decision_replay` and per-decision thesis status are deferred because the Stage C-only boundary explicitly prohibits decisions and snapshots. `thesis_versions` may include neutral version IDs, creation/revision timestamps, source/fact pointers, lineage, invalidation conditions and validity intervals; it must not include a decision-by-decision status or any action, rationale or label. This amendment resolves an internal conflict in v2 and does not authorize Stage D.
