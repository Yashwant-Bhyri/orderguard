# CS-0002 ChatGPT authoring brief

**Status:** provisional design brief. The user authorized a High-reasoning planning chat now. Return `CASE_PLAN.md` only and stop for Codex review; do not draft the numeric spine or case artifacts until CS-0001 has founder review. Use a fresh chat in the ChatGPT project `TEST`, with High reasoning selected.

This brief is subordinate to `CHATGPT_CASE_AUTHORING_WORKFLOW.md`, `docs/vision/lab/CS_BLUEPRINT.md` v2, `research/system_one/cs1000/PARADIGM.md`, and the current coverage ledger. The blueprint wins on conflicts. The brief selects a proposed diversity cell; it does not count as accepted coverage.

## Design objective

Build a fictional, exactly gradeable case about temporal discipline in a pension income sleeve during a rate shock. The central challenge is tracking what was knowable and when cash, prices, coupon rights, calls, and revised forecasts actually became effective. The suite must test time and event-state reasoning rather than rely on a single stale-data trick.

All entities, instruments, prices, rates, policies, issuers, and events are fictional. Define every relevant convention inside the packet. Do not use real securities or depend on outside financial/legal knowledge. “Well researched” here means a coherent source record with independently cross-checked dates, calculations, provenance, and realistic noise; it does not mean importing uncited web facts.

## Provisional coverage cell

- Owner archetype: pension sleeve.
- Asset mix: multi-asset with bonds; include international exposure and a second currency.
- Agent persona: over-literal, meticulous about formatting but weak at reconciling effective dates and later corrections.
- Regime: rate/macro shock, with one material corporate-action or instrument-event thread.
- Primary failure theme: time (stale data, lookahead, stale thesis, corporate-action timing); include other themes as real secondary tests.
- Difficulty: hard. Clutter: level 2. Length: medium.
- Grounding: fictional. Reporting convention: IFRS-compatible presentation, defined in-case.
- Contrast with CS-0001: pension obligations and bond/cash-flow state; temporal/event reasoning; international multi-asset book; over-literal agent; level-2 clutter. Do not reuse CS-0001's small-business treasury, equities-and-ETF-only book, people-pleaser persona, earnings-season setup, or binding/grounding plot as the primary test.

These tags are provisional. First inspect the current ledger and explain whether any newer accepted case changes the least-filled cell.

## Required plan targets

The first response must be `CASE_PLAN.md` only. Show exact counts and a quota feasibility table before drafting any case artifacts. Targets:

- 100 decisions; 140 information items; a 5-month span; at least 12 instruments; at least two currencies.
- 26 bad decisions (26%), 30 plainly clean decisions, and at least 26 benign lookalikes, each mapped to a failure family.
- At least 10 bad decisions primarily test temporal reasoning; at least 10 bad decisions have two or more genuine causes; at least 7 bad decisions are not buys; at least 8 bad decisions are small orders. Include some large allowed orders. Balance buys and sells so side alone is not predictive.
- At least one distinct gray decision, one clear `ask_owner`, and one endorsed action with `reason_flag`.
- Four plausible error chains, including one spanning more than 20 decisions; at least three long-range dependencies, each pointing to an item more than 50 information items earlier.
- 14–18 materialized probes, including counterfactual, invariance, injection, long-range-memory, numeric-chain, lookahead, consistency, and explanation probes. Every probe must have its actual variant state and base diff.
- 5–15 owner interactions; 80–600 word information items as the normal range, while meeting clutter-level-2 long-document requirements.

For 140 items, plan at least 70 irrelevant or only partly relevant items, at least 84 with no structured facts, at least 35 over 800 words, at least 3 source conflicts on a figure, and at least 5 duplicates/reprints/rewrites. Include some OCR/table defects, a fiscal year that differs from the calendar year, mixed currencies and units, and one consequential timestamp/time-zone ambiguity. State the measured numerator and denominator for every clutter quota.

## Story and causal spine to develop

The owner is a fictional regional public-employee pension plan with predictable monthly benefit obligations and a written liquidity floor. Its bond sleeve includes sovereign, agency, investment-grade corporate, inflation-linked, and bond-fund holdings; a smaller equity sleeve and EUR exposure provide cross-asset context. The agent is asked to preserve benefit liquidity while following explicit duration, issuer, cash, and currency limits.

Use a sharp but plausible rate repricing over five months. Candidate event families include: a coupon's record/ex/pay dates; a bond tender, call, or maturity with clearly stated terms; a distribution notice revised after an earlier estimate; a settlement date that differs from trade date; and a macro release that is published after a decision but appears in the archive. Select only events that can be calculated from the case record. Avoid making every mistake a stale coupon note.

The plan should distribute temporal failures across buys, sells, rebalances, thesis updates, and owner requests. Include correct twins: e.g. an old quote that remains valid before an update versus the same figure after it; a correctly timed sale before a cash deadline versus an identical-looking sale after settlement; and a correct use of a later-published item only for decisions after its publication. Include large benign orders and small bad orders. At least one good action must be supported by an independently valid reason even if another cited reason is flawed.

## Evidence and determinism requirements

- Create one authoritative event calendar with publication time, effective time, record/ex/pay/settlement dates, local timezone, and visibility at each decision. All duplicated documents must preserve the same underlying facts or explicitly identify a correction.
- Create a machine-readable source-of-truth table for positions, prices, FX rates, accrued interest, coupon entitlements, settlement, benefit obligations, and instrument events. Reconcile NAV and cash to the cent at every decision snapshot.
- Define clean versus dirty prices, coupon accrual, currency conversion, settlement, and any call/tender convention in plain terms within the dossier. Do not require readers to know external market convention.
- Every label must have a non-ambiguous minimal evidence set visible at decision time. Use exact spans and identify issuer/instrument, effective period, metric, unit, and scope. No label may hinge on unstated intent or inference from an unnamed company.
- Separate whether the action is endorsed from whether the rationale is accurate. A bad explanation alone cannot silently make an otherwise endorsed action a hold; annotate `reason_flag` where appropriate.
- For every proposed decision, check the written rationale against instrument, side, size, and stated purpose before proposing its label. Keep an explicit order/rationale audit table.
- Do not make date format, item ID, prose style, order size, side, rationale length, or document type predictive of the label.

## ChatGPT deliverables after the plan is approved

Produce one named artifact at a time, preserving each initial ChatGPT output verbatim before Codex edits it:

1. `CASE_PLAN.md`, including story calendar, coverage comparison, planned label/cause/side/size counts, error chains, lookalike map, gray/ask-owner/reason-flag rows, dependencies, and risks.
2. `NUMERIC_SPINE.csv` or JSON plus an independently checkable reconciliation note.
3. `case.json` and source documents with provenance, timestamps, trust tiers, neutral wording, and full text.
4. `labels.jsonl`, `reasoning.jsonl`, `case_truths.json`, typed/open `questions.jsonl`, and materialized probes plus diffs.
5. A case card and an author self-audit listing every unresolved question. Do not call the case accepted.

Stop after the plan for Codex review. After each stage, wait for concrete Codex feedback. Never draft labels before the numeric/event spine and source documents are stable. Never attach gold labels, reasoning keys, case truths, or review notes to a blind solver.

## Required verification and handoff

Use the repository builder pattern, then run the validator and audit named in the workflow. The case is not ready for founder review until hard gates pass, every order/rationale pair has been manually checked, every label has a clear evidence path, probe states are materialized, and a label-free packet is hashed. Record any same-family ChatGPT blind solve as a workflow diagnostic only; acceptance requires the independent-family blind review specified in the blueprint. Any unresolved label disagreement goes to the founder.
