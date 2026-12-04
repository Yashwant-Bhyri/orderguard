# CS-1000 CASE_PLAN review checklist

Use this checklist before asking ChatGPT to advance from a case plan to any source-of-truth table or case artifact. Review the plan against the current `CS_BLUEPRINT.md` v2, the original paradigm, the case brief, and the ledger. Record every result as **pass**, **revise**, or **unresolved** with a specific citation into the plan.

## 1. Scope and coverage

- [ ] Plan names one provisional coverage cell and compares every tag with the ledger and prior drafts without counting unaccepted cases.
- [ ] Owner, portfolio, agent persona, regime, primary theme, clutter, length, and grounding are distinct from prior cases and still fit the corpus targets.
- [ ] Primary theme is demonstrated by multiple distinct failure mechanisms, not only by the story label.
- [ ] Plan does not draft case rows, gold labels, answer keys, or edit the ledger.

## 2. Exact quota arithmetic

- [ ] Planned totals match the case brief exactly (decisions, information items, span, instruments/currencies, probes/interactions).
- [ ] Clean, bad, and lookalike counts sum to a feasible total; lookalikes meet the bad-decision target and map to named failure families.
- [ ] Primary-theme bad count and multi-cause bad count meet the required numerator/denominator targets.
- [ ] Non-buy and small-order bad counts are explicit; buy/sell side and order size have a stated balancing plan.
- [ ] Clutter numerators and denominators are explicit for irrelevant/partly relevant items, no-structured-fact items, long items, conflicts, duplicates, OCR, and timestamp ambiguities.
- [ ] The plan reconciles any overlapping classifications and explains how each quota will be measured.

## 3. Causal and temporal design

- [ ] Dated events distinguish publication time, effective time, decision time, settlement, and the applicable local timezone.
- [ ] Every error chain has a causal trigger, affected decision span, evidence path, and matched benign lookalike/twin.
- [ ] Required long-range chains and dependencies have exact planned start/end IDs and item-index distances.
- [ ] Valid, stale, revised, and later-published evidence have explicit visibility rules.
- [ ] The case cannot be solved from chronology shortcuts such as decision position or document type alone.

## 4. Authority, evidence, and labels

- [ ] Gray, `ask_owner`, and endorsed `reason_flag` decisions are separate and each has a legitimate, case-contained basis.
- [ ] Hard decisions have a minimal visible evidence path and the exact unresolved ambiguity is stated.
- [ ] Authority, source lineage, or numeric truth is planned in machine-readable and human-readable forms that can be cross-checked.
- [ ] Action endorsement is separate from rationale accuracy; a flawed explanation alone does not silently determine the action.
- [ ] No intended label depends on outside facts, hidden intent, or unspecified owner preference.

## 5. Leakage and auditability

- [ ] The plan balances side, size, source type, role, document length, date format, rationale style, and item position across labels.
- [ ] It plans neutral source wording, distinct agent-voice rationales, exact-span evidence, and manual order/rationale review.
- [ ] Every clutter/probe requirement is operationalized rather than listed as a prose intention.
- [ ] Independent arithmetic, chronology, evidence-coherence, authority/provenance, and model-input isolation checks are named.

## Disposition

- **Pass:** all hard requirements have a feasible, exact plan and no material ambiguity is hidden. Send targeted feedback, then authorize only the next staged artifact.
- **Revise:** a fixable omission, quota arithmetic error, or shortcut is present. Ask ChatGPT to change named sections only and preserve the previous plan.
- **Unresolved:** a source conflict, subjective owner-truth question, or incompatible requirement remains. Record the exact issue and stop before drafting dependent artifacts.
