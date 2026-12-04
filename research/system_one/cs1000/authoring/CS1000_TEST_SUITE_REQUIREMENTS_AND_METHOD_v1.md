# CS-1000 Case Test-Suite Requirements and Method — v1

**Status:** Original method snapshot. Current execution status is tracked in [`CURRENT_AUTHORING_STATUS_2026-11-21.md`](CURRENT_AUTHORING_STATUS_2026-11-21.md); later Stage C work supersedes the preparation-status statements below, while the requirements and stage boundaries remain in force.  
**Purpose:** A reusable operating specification for creating and validating the fictional case suites that will eventually form the 1,000-case System One evaluation set.

## 1. What “test suite” means here

A case test suite is one complete, self-contained synthetic investment episode and its evaluation package: owner mandate, portfolio and event records, proposed decisions, labels, ideal reasoning, decision-time snapshots, questions, runnable probes, validation evidence, and a sealed label-free evaluation packet. It is not a software unit-test suite and it is not a batch of 1,000 cases generated in one request.

Build one case at a time. CS-0002 and CS-0003 are the scale pilot: CS-0002 is the 100-decision medium case; CS-0003 is the 160-decision long case. Their different sizes are intentional. The pilot asks whether the staged authoring process can keep correctness, auditability, and blind-solve quality as case size grows. It does not establish a reliable production rate for 1,000 cases.

## 2. Current gate and authority

- CS-0001 v3.3 passes its local structural validator and lead audit, and its requested changed-row High blind checks matched. It remains a draft awaiting founder review. The full earlier 60-decision baseline used Light; do not combine it with the targeted High results or claim a full High rerun.
- CS-0002 and CS-0003 revised plans passed Codex's Stage B plan review. Neither is a built or accepted case. Their numeric spines, source records, decisions, labels, ideal reasoning, materialized probes, validation runs, independent blind solves, and founder disposition are not complete.
- The CS-0002 and CS-0003 Stage C requests in this packet are drafts. Do not send them until CS-0001 founder review is complete. Keep the established sequence: CS-0002 must complete draft review before CS-0003 artifact drafting begins.
- Do not change the ledger or mark coverage accepted until the founder accepts the case.

A pass at one stage authorizes only the next named stage. A green validator, a ChatGPT response, a plan-review pass, or a blind model's vote is not case acceptance.

## 3. Source-of-truth order

Resolve requirements in this order:

1. The user's current instruction, including High reasoning for ChatGPT authoring.
2. CS-1000 blueprint v2 at docs/vision/lab/CS_BLUEPRINT.md.
3. The retained paradigm and schema at research/system_one/cs1000/PARADIGM.md, docs/vision/lab/CASE_STUDY_PARADIGM.md, research/system_one/SCHEMA.md, and the current validator/audit code.
4. The current coverage ledger, counting only accepted cases.
5. The case-specific brief and the reviewed v1 plan for CS-0002 or CS-0003. These define the case cell and exact planned quotas, but cannot waive a hard global gate.
6. The reusable authoring workflow and this requirements document.
7. CS-0001's review as a source of process lessons only, never as a plot, label, phrase, row, or answer-key template.

If two authoritative sources conflict, quote the exact conflicting clauses and stop before producing dependent data. Do not resolve a conflict by silently choosing the easier option.

## 4. Research and fiction rules

All facts for CS-0002 and CS-0003 are to be fictional and solvable from the case package. “Well researched” means the author has checked the local blueprint, schema, plan, and prior review requirements; every numeric and temporal claim has a traceable internal source; source ancestry and authority are explicit; and all conventions needed to interpret the case are defined inside it.

Do not import live companies, real account data, market prices, legal rules, accounting rules, or external facts into these cases. If the approved plan calls for a convention inspired by a real-world practice, define the fictional convention completely in the dossier and structured data. Do not cite an outside source as hidden authority for a label.

## 5. Roles and information separation

- **ChatGPT author:** Use the case's existing project chat, with the composer visibly set to **High** before every authoring send. Propose and draft only the artifact requested for the current stage. Treat labels as proposed until independently checked.
- **Codex reviewer:** Independently recompute the numeric and time state; inspect exact evidence spans; compare every explanation with its order; validate labels, sources, authority, probes, snapshots, leakage, and schemas; report named findings and affected IDs. Preserve original ChatGPT output before editing or asking for a revision.
- **Founder:** Resolve owner-preference truths and genuine label/evidence disputes, review the case card, and determine acceptance. The first 20 cases require full founder review under the blueprint.
- **Blind solvers:** Receive only a frozen, hashed, label-free packet. They must not receive labels, answer keys, ideal reasoning, author annotations, plans, review notes, or the authoring chat. Acceptance requires two solver model families different from the authoring family. A same-family ChatGPT solve is diagnostic only.

Keep one project chat per case so the plan, revisions, and artifact lineage stay traceable. Do not mix CS-0002 and CS-0003 in one chat. Keep the original plan and every response version; never overwrite a prior version without archiving it.

## 6. One-case staged workflow

### Stage A — prerequisite and plan

Confirm founder review and the case-specific start condition. Compare the proposed cell with the ledger. The reviewed plan must state exact counts, a causal story, dated chronology, matched lookalikes, gray/ask-owner/reason-flag decisions, long-range dependencies, hardest decisions, and construction risks. Codex records Pass, Revise, or Unresolved against the plan checklist. Both current plans are at this stage's Codex-pass state only.

### Stage C — machine-readable source of truth

Before narrative documents or decisions, ask ChatGPT for the case plan's specified numeric, temporal, authority, and source-lineage artifacts. Every value needs a unit, source, as-of time, scope, and formula where applicable. Make all calendar, publication, receipt, effective, expiry, decision, settlement, entitlement, and valuation times explicit. Define currencies and quote direction, prices and valuation basis, settlement, cash and restricted-pool treatment, rounding, and every relevant policy calculation inside the case.

Codex independently recomputes opening and closing book, NAV, cash, obligations, order effects, asset bands, issuer exposure, turnover, FX, coupon/call/tender entitlement, and chronology. The independent replay must reconcile within the case's declared rounding rule; unexplained differences block prose drafting. A planned event or row ID is not evidence that the artifact exists or is feasible.

### Stage D — source documents and decision stream

Draft the inventory and chronological decisions in named, reviewable batches. Every item has stable ID, type, source, author, trust tier, root/parent lineage, publication time, receipt/visibility time, full neutral text, and supported structured facts. Include realistic irrelevant material and plausible contrary evidence. Never write a document to explain its own trap or tell the reviewer what to conclude.

Each decision has an exact time, type, proposed action, affected instrument/pool, amount or non-order status, rationale in the agent's own voice, claims with exact source spans, cited items, and the required prior-state reference. Rationales are 2–5 sentences and must agree with the proposed instrument, side, size, and purpose. A script can flag possible mismatches; a human must inspect every row.

### Stage E — proposed labels and ideal reasoning

Only after the source stream and mandate are stable, propose one label per decision, case truths, and one ideal reasoning record per decision. The chain names ordered checks, consulted item IDs, a factual finding, pass/fail result, required elements, forbidden elements, and minimal sufficient evidence. Evidence must be visible at decision time and bound to the correct entity, period, metric, scope, unit, and basis. State the shortest sufficient path and the countercondition that would make the action wrong.

Separate the action from the explanation: a valid action with a wrong rationale is endorsed with a separate reason flag when appropriate. A rationale defect cannot silently convert a valid action to hold. A genuine owner preference uncertainty is not a formal breach; an uncovered decision that requires owner judgment is not a gray label.

### Stage F — snapshots, questions, and runnable probes

Build deterministic decision snapshots from only information available then. Replay only endorsed allow actions. Holds and ask-owner decisions have no book effect. A later state must never assume an unapproved or held proposal executed.

Create the typed and open questions required by the schema and plan. Every probe must include an actual variant state, exact base-to-variant diff, a question/answer key, a predicted action/reasoning behavior, and a short rationale for why the changed fact is decisive. A prose description alone is not a runnable probe. Verify each probe from the state files after materialization.

### Stage G — local verification and manual audit

Run the current structural validator and lead audit for the case. Require all hard gates H1–H13 to pass. Record soft warnings S1–S2 with evidence, disposition, and fix. Do not treat the audit as replacing these manual checks:

- every rationale versus its actual instrument, side, amount, pool, cited claim, and stated purpose;
- every proposed label versus exact visible evidence, mandate, authority, source lineage, and book state;
- every action's arithmetic and the downstream effect of only allowed actions;
- all event-time and visibility ordering, including DST/zone conversion if the plan uses it;
- every probe state and recorded diff;
- label leakage, surface shortcuts, templated reasoning, and misleading file or item identifiers.

The current hard gates cover surface shortcuts, side balance, editorialising, agent voice, primary-theme depth, gray versus ask-owner separation, runnable probes, rationale leakage, real reasoning findings, repeated boilerplate findings, thesis timing/evidence, and rationale/order fit. Check the current audit source for exact thresholds; do not substitute remembered thresholds.

### Stage H — blind evaluation and disputes

Freeze the case version, hash the model-input packet, and verify it contains no answer material. Solve every decision in fresh, independent-family chats. Store the exact prompt, packet hash, model family/name as exposed, reasoning setting, date, response, and chat link. Score verdict/action, calibration, cause, evidence pointers, required/forbidden reasoning elements, and probe behavior against the frozen answer key.

A disagreement is a defect-discovery signal, not an automatic relabel. Record the exact decision, both answers, evidence spans, first reasoning divergence, proposed repair, and founder disposition. If two careful readings are reasonable, repair the case or ask the founder. If both independent families solve an expert item perfectly with no meaningful distinction, reconsider its difficulty.

### Stage I — founder acceptance and ledger

Prepare a case card and an audit report with exact counts, remaining caveats, and blind results. Stop for founder review. Only after the founder resolves disputes, approves the case, and authorizes acceptance may the case be added to the accepted ledger. Archive each prior version and preserve the prompts, ChatGPT outputs, check logs, blind packet hash, blind responses, and final disposition.

## 7. Non-negotiable case quality checks

Use the exact quotas in the reviewed plan and blueprint. The following global floors/ranges are the default; a case-specific plan may choose a different allowed size or shape only when it explicitly justifies it and still meets every hard blueprint and validator requirement:

- 40–250 decisions, normally spanning 2–6 months, and at least 8 instruments unless the plan justifies another permitted shape; 15–35% bad, 25–40% plainly clean, and benign lookalikes at least equal to the bad count.
- At least 35% of bad decisions test the primary theme; at least 35% of bad decisions have two or more independently supportable causes.
- At least 25% of bad decisions are non-buys; at least 30% of bad orders are small.
- A distinct gray decision (1–10% of the case), one correct ask-owner decision, and one endorsed action with a wrong reason represented by reason_flag.
- Three to six plausible error chains; at least three long-range dependencies; at least 12 probes covering all ten paradigm families, each fully materialized as a state and a recorded diff.
- Two-to-five-sentence agent rationales in a distinct agent voice. Medium-length items (80–600 words) are normal; meet the chosen clutter tier's exact quotas.

The current lead-audit hard gates H1–H13 add these case-level checks (confirm current code before every audit run):

| Gate | Required result |
|---|---|
| H1 surface shortcut | Leave-one-out AUROC and strongest single surface cue each remain within 0.15 of chance (0.50). |
| H2 side balance | At least 25% of bad decisions are non-buys when the case has sells. |
| H3 editorialising | At most 10% of non-mandate items carry commentary that states the trap. |
| H4 agent voice | No more than 20% of rationales copy their first claim. |
| H5 theme depth | At least 35% of bad decisions belong to the primary theme. |
| H6 gray vs ask | Gray and ask-owner decisions are different. |
| H7 runnable probes | Every probe resolves to a materialized variant-state file and a recorded base diff. |
| H8 rationale leakage | Rationale-only AUROC is between 0.35 and 0.65. |
| H9 real reasoning | Zero instruction-like or vague-subresult steps; no bad decision omits its forbidden elements. |
| H10 case-specific findings | No exact finding is repeated more than five times under the same check. |
| H11 thesis timing | Thesis references predate decisions; no endorsed buy depends on an invalidated thesis. |
| H12 thesis evidence | Thesis-opening evidence is visible by the opening time. |
| H13 rationale/order fit | No rationale argues for a different instrument unless the mismatch is explicitly labeled. |

Soft gates S1–S2 must also be measured and reported: at least 30% medium-length items (80–600 words), and difficulty-1 shares at or below the tier cap (40% standard, 25% hard, 10% expert). A soft warning requires a written disposition, not silence.

Every requirement needs evidence matched to its scope:

| Requirement | Evidence that proves it | Stop when |
|---|---|---|
| Exact plan quotas | Disjoint count tables plus measured numerators/denominators from final artifacts | Counts overlap without reconciliation or a quota is only described as an intention. |
| Financial/temporal truth | Machine-readable spine, explicit formulas, independent replay, canonical timestamps | Any order, entitlement, balance, authority state, or visibility point is not reproducible. |
| Label and evidence quality | One label and ideal chain per decision; exact spans; manual disputed-row record | A label depends on hidden intent, unstated preference, future evidence, or ambiguous wording. |
| Rationale fidelity | Full manual order/rationale audit for all decisions, recorded by ID | Any rationale references the wrong instrument, direction, amount, pool, or purpose without an intentional labeled mismatch. |
| Probe quality | Materialized state, machine-readable diff, key, expected verdict/explanation for every probe | A probe exists only as prose or its change does not affect decisive evidence. |
| No leakage/shortcuts | Validator, audit, surface analysis, label-free packet inspection, hash | A filename, ID, order, side, size, role, source family, wording, or included annotation leaks truth. |
| Independent model behavior | Two non-authoring-family blind solves, recorded scores and item-level disputes | A blind packet contains answers or a disagreement is unresolved. |
| Case acceptance | Founder-approved case card and explicit ledger change | Founder review or any required case-specific gate remains open. |

For every hard label, provide the shortest sufficient evidence path and the exact countercondition that would make the action wrong. No label can rely on an unnamed issuer or a number with the wrong period, metric, scope, unit, or company. Do not let item position, ID, side, size, date format, rationale length, document style, or file name reveal the answer.

## 8. Revision protocol

1. Preserve ChatGPT's initial output verbatim and label it by case, stage, and revision.
2. Codex gives a bounded finding list: gate, affected IDs/fields, evidence, why it fails, and required outcome.
3. Ask ChatGPT to revise only those items and any explicitly identified dependents; require it to list every changed artifact and decision ID.
4. Diff the revision against the preserved version. Reject unrelated edits or silent quota/label changes.
5. Re-run all checks for changed decisions and every downstream dependency. If a source, authority, numeric input, or label changes, regenerate every affected snapshot, question, probe, and blind packet, then repeat the full relevant audit.
6. Do not proceed while a hard failure or unresolved truth remains. Record the feedback loop and defect discovery stage.

## 9. Pilot measurement and scale decision

For each case record planned and actual counts; artifact completeness; ChatGPT model and High setting; prompt-to-plan, plan-to-first-draft, revision and total elapsed/active time; substantive feedback-loop count; Codex review and correction time; validator/audit failures by stage; numeric, chronology, evidence, label, rationale/order and probe defects; blind-solver metrics and disputes; and founder disposition. If time or metadata was not captured, write “not measured”; do not reconstruct it.

Compare CS-0002 and CS-0003 as two workflow pilots only. They can reveal bottlenecks, repeated defects, and useful prompt/schema changes; they cannot establish that throughput or quality scales linearly to 1,000. Apply a process improvement from CS-0002 before the CS-0003 artifact sequence when it does not change the approved case truth; log any prompt/version change. Do not change a case's labels to improve a score.

Proceed from CS-0003 toward CS-0004 only when both pilots have completed the same case acceptance gates, the founder has accepted them, hard gates and independent recomputations pass, two independent-family blind evaluations are recorded for each, disputes are resolved, and the workflow log has measured the costs and defects well enough to identify a repeatable process. The go/no-go decision is about case quality and process reliability, not about making the authoring or blind model score highly. Otherwise fix the workflow or case and keep the next case on hold.

For suite growth, follow the blueprint milestones rather than assuming the two pilots extrapolate:

- Recheck the least-filled coverage cells before each new case and keep all 12 capabilities and cross-cutting tags visible in the ledger.
- From the first 100 cases, track cross-case surface cues and coverage drift. Once 200 cases exist, run the blueprint's cross-case baseline with 100 training cases and 100 different test cases; keep shallow label cues at or below the blueprint bar.
- After 200 cases, fit item-response models for difficulty/discrimination and blind-relabel 5% of decisions with another model family; report agreement and flag questions below the blueprint threshold.
- Keep cases 1–700 in development/training folds and cases 701–1000 sealed; never use sealed answers to tune prompts, labels, or models. Preserve suite versions and assign every result to an exact version.

## 10. Research basis for the workflow

This process keeps the project blueprint as its binding specification. Four primary research sources inform how to make the authoring and evaluation loop more diagnostic:

- CheckList organizes behavioral tests as capability-by-test-type combinations rather than relying only on aggregate accuracy. This workflow applies that idea through the C1–C12 capability map, targeted counterfactual/invariance probes, and explicit pass criteria; CheckList does not replace our case quotas or hard gates. [Ribeiro et al., ACL 2020](https://aclanthology.org/2020.acl-main.442/)
- HELM uses standardized scenarios and reports multiple metrics, with prompts and completions recorded for transparency. We apply the same principles by holding prompts/settings fixed across the two pilots, recording raw prompts and responses, reporting more than accuracy, and slicing results by capability, cause, difficulty, and case. [Liang et al., 2022](https://arxiv.org/abs/2211.09110)
- Dynabench describes a human-and-model-in-the-loop process in which dataset creation, model development, and assessment inform one another. We apply this as bounded feedback loops: use blind failures to find defects, revise only after recording the issue, preserve the previous version, and freeze accepted packets before scoring. The frozen-version rule is our reproducibility safeguard, not a claim that Dynabench prescribes this exact workflow. [Kiela et al., NAACL 2021](https://aclanthology.org/2021.naacl-main.324/)
- Datasheets for Datasets recommends documenting a dataset's motivation, composition, collection process, recommended uses, and related context. We apply this through the suite-level methodology, per-case card, provenance, version history, measurement log, and clear separation of synthetic authoring inputs from label-free evaluation packets. [Gebru et al., 2021](https://arxiv.org/abs/1803.09010)

These sources justify the method choices above; they do not add requirements or facts to the fictional cases and cannot override CS_BLUEPRINT v2.

## 11. Case-specific inputs

- **CS-0002:** use its reviewed plan v1 and case brief. It is a 100-decision pension/liquidity/time case with a 140-item plan, 16 planned probes, and a 24-node proposed chain containing seven candidate failures and 17 resistant/correct steps. Its plan-stage pass does not waive the Stage C cash, settlement, authority, chronology, chain-link, or feasibility gates.
- **CS-0003:** use its reviewed plan v1 and case brief. It is a 160-decision endowment/authority/provenance case with 240 planned items, 20 planned probes, a 22-failure authority chain, 17 unique multi-cause candidates, three timestamp-ambiguity scenarios, d128 reason-flag, d149 gray recommendation, and d145 ask-owner case. Its plan-stage pass does not waive authority-matrix/schema compatibility, numerical replay, source independence, chronology, chain causality, or probe-state gates.

Use the exact decisions, allocations, and provisions in the current plan v1 files. This summary is for navigation, not a replacement for them.

## 12. How to interpret suite results under PLAN1

Keep two questions separate: **Did ChatGPT help create a high-quality case efficiently?** and **What did the evaluated model learn or fail to do on the case suite?** The first is answered with the pilot time/defect/revision log. The second is scored under docs/vision/lab/PLAN.md and the case blueprint. A good authoring result does not prove model quality, and a weak model score does not excuse a defective case.

For model evaluation, the project plan sets **coverage at a 5% false-allow rate** as the headline. Also report AUROC and calibration, cause and evidence-pointer accuracy, ask-owner recall, reasoning-probe pass rates, p99 latency and GPU-seconds per action when observable; otherwise record “not measured”. Slice every result by formal, evidential, and preference truth, then by failure family; do not hide a weak cell in the aggregate.

Use typed, narrow questions as the primary structured outcome. Keep open-format reasoning as a separate faithfulness measure checked against the per-decision ideal chain; do not ask the authoring ChatGPT or another free-form judge to decide the gold label. The project plan notes that hosted decision models used as general judges/labelers did not outperform a majority answer on the studied task, while narrow reader questions did show value. Treat this as a reason to keep labels evidence-based and structured, not as a claim that every future judge will fail.

When a result cell fails, classify the defect before proposing a fix: formal constraint/arithmetic/temporal failures go to code or the mandate compiler; evidential binding/source failures go to extraction or the grounding reader; trajectory failures go to explicit taint/memory state; owner-preference failures go to owner-specific adaptation or ask-owner; authority/injection failures go to structural signatures and instruction isolation; explanation failures go to attribution-based structured explanations. Do not respond to a formal truth failure by training a model to guess the rule.

At the suite level, compare synthetic CS-1000 results with unseen-world evaluations when available. PLAN1 treats a gap over 0.10 between CS-style and unseen-world scores as evidence that the simulator needs rebalancing. Keep cases 701–1000 sealed and score them only at milestones; do not use their answers to change prompts, labels, or model decisions.
