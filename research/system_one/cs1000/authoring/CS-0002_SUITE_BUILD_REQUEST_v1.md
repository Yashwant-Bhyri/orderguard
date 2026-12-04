# CS-0002 ChatGPT suite-build request — Stage C

**Status:** Prepared draft; do not send until CS-0001 founder review is complete.  
**Target chat:** Existing CS-0002 chat, “Generate Case Plan,” in the ChatGPT project TEST.  
**Reasoning:** Set and verify High in the composer before sending.

## Instructions to ChatGPT

Continue the existing CS-0002 case thread. Read the shared CS-1000 Case Test-Suite Requirements and Method, the reviewed CS-0002 CASE_PLAN v1, the CS-0002 authoring brief, CS_BLUEPRINT v2, docs/vision/lab/CASE_STUDY_PARADIGM.md, research/system_one/cs1000/PARADIGM.md, research/system_one/SCHEMA.md, tools/validate_case.py, tools/audit_case.py, docs/vision/lab/PLAN.md (evaluation purpose only), and the current CS_LEDGER.md. The reviewed plan is the Stage B design. Preserve the owner, mandate, pension setting, story, exact planned counts, failure allocations, and case distinctions in that plan. Do not copy CS-0001's plot or row-level wording.

The user has authorized staged construction of this case after CS-0001 founder review. This message authorizes **Stage C only**: the machine-readable numeric and event source of truth specified by the reviewed plan. Produce the exact Stage C artifact files the plan requires, with a concise reconciliation note explaining the fields, formulas, units, event clocks, assumptions, and any unresolved feasibility issue. If a planned number or timestamp is not feasible, stop and identify the exact conflict and affected plan slots; do not silently change labels, quotas, story, or the plan.

The resulting source of truth must support every planned decision and later snapshot. Define all market, coupon, tender, settlement, accrual, currency, rounding, cash-floor, benefit, exposure, duration, and authority conventions inside the fictional case. Reconcile opening/closing positions and cash, NAV, benefits, coupon and tender entitlement, FX exposure, limits, turnover, and allowed-order effects from the supplied fictional inputs. Include complete dated price/event coverage required by the plan. Mark which flows are settled, receivable, payable, forecast, or restricted; do not make a forecast or unsettled sale proceeds available early. Keep exact publication, receipt, effective, expiry/cutoff, decision, and settlement times in canonical UTC plus source-local time as required.

Specific Stage C checks from the plan:

- Preserve the exact 100-decision, 140-item, five-month March–July 2026 plan and the planned 16 probes; these remain targets, not existing artifacts.
- Make the full book and price/event sequence feasible for the plan's liquidity floor, asset bands, duration and turnover limits, 42 benign lookalikes, and 17 non-bad large orders.
- Model the 24-node chain as seven proposed failures plus 17 correct/resistant steps. Provide the underlying state transitions needed to test the 23 proposed causal links later; do not describe all 24 nodes as failures.
- Freeze the July d090 publication boundary so the decision at 09:00 UTC−04:00 precedes publication at 09:05 and receipt at 09:08.
- Make coupon, ex-date, record-date, tender cutoff/allocation/settlement, benefit cutoff, trade-date and settlement-date effects explicit and independently reproducible.

Use decimal-safe arithmetic and declared rounding. Include a second, independently checkable reconciliation path. Every total must reconcile under the declared rules; unexplained differences larger than the specified tolerance are a stop condition. Do not use live or real company data, outside market conventions, or external rules to resolve any value.

Return only the named Stage C artifact(s), the reconciliation note, and a short list of unresolved questions/gates. Do not draft dossier prose, source items, decisions, rationales, labels, case truths, reasoning records, questions, snapshots, probes, validator output, a case card, or a blind packet. Do not update the ledger. Preserve this stage boundary and stop for Codex's independent review.
