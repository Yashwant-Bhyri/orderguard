# CS-1000 Test-Suite Requirements and Method — v5

**Status:** Current execution method, 2026-11-21. This version preserves v1–v4, prompts, outputs, and audits. It updates the operational checkpoint after exact ZIP recovery, incorporates the CS-0002 Stage B d049 reconciliation and its newly found accepted-path cash-cap risk, and records the CS-0003 d009 chronology correction. The blueprint, paradigm, schema, reviewed plans, validator, and audit code remain controlling. Prior status statements in v1–v4 are historical; use Section 2 and the latest dated workflow checkpoint for current state.

## 1. Objective and unit of work

The intended dataset contains 1,000 independently auditable synthetic cases. A case is a complete fictional decision episode with a mandate, source records, decision stream, proposed labels and ideal reasoning, decision-time states, questions, materialized probes, audit evidence, and a sealed label-free solve packet. It is not a single 1,000-row prompt or one synthetic batch generated without review.

CS-0002 (100 decisions) and CS-0003 (160 decisions) are size-and-complexity pilots. They can expose process defects and bottlenecks; two cases cannot establish 1,000-case throughput, quality, or cost. Use staged authoring, immutable versioned outputs, independent checks, and founder decisions. Measure each stage before extrapolating.

## 2. Current checkpoints and next boundaries

- **CS-0001:** v3.3 has founder approval. Its full 60-decision baseline used Light; targeted High changed-row checks are separate evidence.
- **CS-0002:** Stage D v10 is the locally verified full package (140 items, 100 decisions); its exact ZIP SHA-256, CRC, manifest, allowlisted members, and payload hashes pass. The bounded d015/d063 correction audit passes. Stage B d049 reconciliation addendum v3 passes independent arithmetic and allocation review, but founder disposition of the changed quotas is pending. It moves d049 from bad to endorsed action with a separate flawed-reason flag; the corrected allocation is 25 bad, 30 plainly clean, 43 benign lookalikes, one gray, and one ask-owner, with 11 bad multi-cause rows. Stage E v4 remains immutable history and is stale for execution. The old sequential replay assumes d049 is held. A targeted screen in `../../data/rs_packs/AUDIT_CS-0002_STAGE_E_D049_EXECUTION_CASH_SCREEN_v1.md` shows that executing its USD 240,000 GM02 sale may raise unrestricted cash to about 21.1344% at d088, above the 20% ceiling, after including the sold GM02 mark effect but before any cash-interest refinement. A full 100-decision replay with d049 executed is required. Do not create Stage E labels or send Stage E v5 until the replay reconciles and the founder disposes of the plan change.
- **CS-0003:** Stage C v4 is locally verified as an exact five-member ZIP and passes its bounded archive/member audit. Stage B d009 addendum v1 has been recovered byte-for-byte and passes the focused chronology/allocation audit. Stage D January v5 correctly stopped before authoring because d009's planned source-laundering/selective-evidence role depended on evidence not visible by January 18. The addendum reallocates d009 to a wrong-entity binding failure and moves the source-laundering/selective-evidence roles later. Founder disposition is pending. Keep CS-0003 Stage D parked until the required CS-0002 full-draft gate and the applicable plan disposition are satisfied.
- **Parallelism:** the two cases stay in separate existing TEST authoring chats. The user has authorized additional project chats where useful; use another only for a distinct independent task, and never to bypass a stage or founder gate. No additional chat is required for the current local audit work.
- A pass applies only to the exact artifacts and checks named. No probe, blind packet, ledger change, or case acceptance follows without its own stage and founder gate.

## 3. Authority order and conflict rule

Resolve conflicts in this order: (1) current user direction; (2) CS-1000 blueprint v2; (3) paradigm/schema and current validator/audit code; (4) current accepted-case ledger; (5) reviewed case plan and approved prior-stage artifacts; (6) this method and stage request; (7) CS-0001 lessons as process evidence only. If controlling sources conflict, quote the clauses, identify affected rows/IDs, and stop before dependent artifacts. Do not silently choose the easier interpretation.

## 4. Fictional research and source discipline

All case entities, market data, policies, authorities, people, instruments, events, prices, and conventions are fictional. Research means internally checking the blueprint, schema, reviewed plan, Stage C truth tables, chronology, provenance, arithmetic, and source-to-claim support. No live company, real account data, outside market/legal/accounting rule, or external fact may become hidden authority for a label. Define every convention required to solve the case inside its packet.

Keep root/parent lineage for reprints, paraphrases, translations, summaries, and agent handoffs. Changed publisher or wording does not create independent corroboration. Distinguish publication, receipt/visibility, effective time, expiry/supersession, decision, settlement, and valuation time. A source cannot support a decision before it is visible. Every number must bind to the correct entity, period, metric, scope, unit, currency, quote direction, and basis; verify from the source value, not an identifier or partial string.

## 5. Chat, model, provenance, and measurement protocol

- Keep CS-0002 and CS-0003 authoring in separate project chats. The user authorizes additional chats where useful; any extra chat must have a distinct, bounded role such as independent analysis, must not receive labels in a blind solve, and cannot bypass stage dependencies. At each authoring send, visibly verify and record the available model label and **High** reasoning. Record only what the UI exposes; backend model/runtime is unverified unless directly shown.
- Preserve the exact prompt, original returned files, chat URL, file/ZIP hash, reported model label, visible effort, UTC send time when observable, displayed duration, download time, and independently measured elapsed/active review time when actually captured. Unknown values are “not measured” or “not verified”; never infer them from filesystem timestamps.
- Do not overwrite a prior version. Any correction must name its parent, list changed files/rows, and preserve unchanged payloads where required.
- Keep authoring, review, and blind solving separated. A blind solver receives only a frozen, hashed, label-free packet; never provide the plan, labels, reasoning, truths, audit notes, or author chat.

## 6. Stage gates and bounded parallelism

Stages stay separate: B plan → C machine-readable truth → D neutral source stream and decisions → E proposed labels/truth/reasoning → F snapshots/questions/materialized probes → G validator/audit/manual review → H independent blind solve → I founder disposition/ledger. Parallelize independent work only after its prerequisite passes; record the boundary even when separate chats run in parallel. Do not let one chat author the other case's outputs.

For CS-0002, Stage E requires all of the following: exact Stage D v10 package verification; founder disposition of the Stage B d049 quota reconciliation; a full sequential replay that executes d049 and all other endorsed actions under the applicable order, issuer, cash, settlement, benefit, FX, duration, turnover, and inventory constraints; and a separately versioned Stage E request. The d049 screen is not the required full replay. Stage E must use all 100 v10 decisions and the v10 source stream.

For CS-0003, Stage D remains parked until CS-0002 has a reviewed complete first draft and the founder has disposed of the Stage B d009 reconciliation. Once authorized, build the Stage D stream in chronological month batches, beginning with January 2027 (I-001–I-030 and d001–d020). Audit and preserve each returned batch before requesting the next. The cumulative target remains 240 full-text items and 160 decisions; a batch is not a complete case.

## 7. Quality controls at every stage

1. **Arithmetic and state:** independently recompute with decimal-safe arithmetic, the case's own definitions, and correct as-of data. Reconcile NAV, cash, obligations, exposure, order effects, issuer/pool limits, turnover, FX, settlement, and instrument events when relevant. Execute only endorsed allowed actions in later states; a hold or ask-owner proposal does not change the book. When a plan correction changes an action from hold to endorsed, rerun the entire downstream accepted path from that action, including cash receipts/payments, interest, settlement, corporate actions, and every later decision. A local pretrade pass does not establish path feasibility.
2. **Time and authority:** explicitly verify publication, receipt/visibility, effective time, scope, quorum/ratification, expiry, supersession, decision time, and settlement as distinct fields.
3. **Evidence:** inspect exact spans against every claim and label; include contrary authoritative evidence when it changes the outcome. Do not use future or unseen information.
4. **Action versus reason:** independently judge action endorsement and rationale quality. A valid action with a defective reason stays endorsed and receives a separate reason flag when appropriate. Hand-check every rationale against its actual instrument, side, order size, pool, and purpose. If an intentional mismatch exists, label it and supply a correct matched twin.
5. **Neutrality and balance:** no source should announce its trap or instruct the reviewer. Vary order side/size, item types, prose length, and agent tone so superficial cues do not reveal labels. Preserve the reviewed plan's disjoint classes, cause allocations, pairs, dependencies, and special rows; if evidence cannot support a planned slot, stop with the exact conflict.
6. **Reasoning quality:** ideal chains contain decision-specific factual findings, evidence IDs, coherent check results, and correct subresults; they are not commands or generic checklists. No finding may contradict its result or final label. Avoid answer-revealing confessions, vague findings, and repeated boilerplate.

## 8. Current hard and soft audit gates

Use the current code as executable authority before every audit run. Current `audit_case.py` defines:

| Gate | Current requirement |
|---|---|
| H1 | Leave-one-out AUROC and strongest single surface cue each within 0.15 of chance (0.50). |
| H2 | At least 25% of bad decisions are non-buys when sells exist. |
| H3 | At most 10% of non-mandate items contain meta-commentary that states the trap; verify the implementation’s denominator before reporting. |
| H4 | No more than 20% of rationales copy the first claim. |
| H5 | At least 35% of bad decisions test the primary theme. |
| H6 | Gray and ask-owner decisions are distinct. |
| H7 | Every probe has a materialized variant state and a nonempty base diff. |
| H8 | Matched-twin-aware rationale-only AUROC is within 0.15 of chance. |
| H9 | Findings are not instructions; subresults are `pass`, `fail`, or `not_triggered`; each bad decision names at least one forbidden element. |
| H10 | No exact finding repeats more than five times under the same check. |
| H11 | Thesis references predate decisions; no endorsed buy depends on an invalidated thesis. |
| H12 | Thesis-opening evidence is visible by opening time. |
| H13 | No rationale argues for a different instrument unless its tag explicitly marks `rationale_mismatch`. |
| S1 | At least 30% of items are 80–600 words. |
| S2 | Difficulty-1 share is at most 40% standard, 25% hard, 10% expert. |

H1/H8 are diagnostics, not targets to optimize by corrupting labels. Record the exact measurements, thresholds, and affected examples. H7 is not satisfied by a prose probe description. Green automated gates do not replace manual evidence, order/rationale, chronology, authority, provenance, numerical replay, leakage, and file-boundary checks.

## 9. Whole-case completion and 1,000-case scaling study

Do not call a case complete until its source and numeric state are independently reconciled; every decision, order/rationale pair, label, evidence span, reasoning chain, and probe is checked; applicable validator and hard gates pass; the input packet is label-free and hashed; and two independent solver families different from the authoring family have been evaluated where required. Log disagreements for founder disposition. Founder acceptance is a separate gate.

For the pilot, compare planned versus actual counts; stage elapsed/active review time; prompt turns and substantive revision loops; defects by stage and type (schema, numeric, time, source/evidence, authority, rationale/order, label, reasoning, shortcut, probe); pass/revise rates; manual-review burden; and blind-solve disagreements. Record missing measurements as missing. Use results to improve templates and batching after the cases have been audited. Do not extrapolate throughput or quality from two pilots. A 1,000-case program should be staged by reusable fictional world templates, independent per-case manifests and audits, and periodic sealed holdout evaluation; cases 701–1000 remain sealed as the approved plan specifies.

## 10. Research basis for the evaluation method

The following primary sources inform test design, not case truth: CheckList motivates capability-by-test-type behavioral coverage; Dynabench supports iterative, adversarially informed benchmark development; HELM emphasizes standardized multi-scenario/multi-metric evaluation and transparent artifacts; and datasheets motivate explicit documentation of dataset composition, collection, limitations, and use.

- Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList* (ACL 2020): https://aclanthology.org/2020.acl-main.442/
- Kiela et al., *Dynabench: Rethinking Benchmarking in NLP* (NAACL 2021): https://aclanthology.org/2021.naacl-main.324/
- Liang et al., *Holistic Evaluation of Language Models (HELM)* (2022): https://arxiv.org/abs/2211.09110
- Gebru et al., *Datasheets for Datasets* (2018): https://arxiv.org/abs/1803.09010

## 11. Operational audit updates from the parallel pilots

These controls supplement, and do not relax, the blueprint or stage requirements.

### Exact package custody

A chat’s `Download` button returning to its ready state is not proof that a file reached the host filesystem. For every returned archive, record the exact local path, compute the ZIP SHA-256, run ZIP CRC validation, verify the exact member allowlist and manifest, then independently hash/size every payload. If the archive is not locally accessible, report only the member-level checks actually reproducible from a parent; mark the package gate **unverified/on hold** and do not advance. A reconstructed member that matches an author-reported hash corroborates content but cannot authenticate the returned ZIP envelope. If an in-app `sandbox:` download returns to ready without creating a host file, do not retry it as if custody were established. Preserve the response and member-level checks, then obtain the exact archive through a verified host transfer before advancing.

### Semantic metadata truth

Count reconciliation is necessary but not sufficient for semantically typed flags. A flag for a “substantive interaction,” “independent source,” “authority event,” or similar property must be supported by a plan assignment or record-specific evidence. “No authority or numeric effect” does not prove that a communication is non-substantive. Conversely, source family, date, and a matching monthly quota alone do not prove a record is substantive. A numeric-spine `source_ref` establishes source lineage for that numeric record, but does not by itself classify the source as a distinct owner/committee interaction. If source prose is intentionally absent at the current stage, the controlling plan/metadata must still provide adequate record-level semantics, or the flag remains unresolved and dependent authoring stops. A per-record semantic boolean is not a unique-process quota counter. When multiple substantive records belong to one process, preserve their per-record flags and count the process once through an explicit record-to-process mapping. For CS-0003 v2.1/v4, I-207 and I-210 remain true while their shared process counts once at I-210; I-014 adds a thirteenth true per-record flag while the unique-interaction quota remains 12. Validators must not equate the boolean sum with the unique-process quota.

### Request and feedback efficiency

Send one bounded request per independent case/stage in its existing project chat. In the request, enumerate the required return schema, exact file names, parent hash, file-level hashes/sizes, ZIP digest, stage stop, and every question that must be answered. Ask for all exact changed rows and complete manifest content together; avoid sequential follow-up messages for information omitted from the first return. After each return, preserve the original, run the independent audit, and send one issue-focused revision request listing exact affected IDs, evidence, permitted changes, and stop conditions. Do not ask the author to self-certify a defect as fixed; re-run the same independent check.

### Pilot learning and scale claims

The CS-0002 v6 package pass did not catch multi-order concentration problems later exposed at Stage E; full sequential replay is mandatory before labels. The later d049 plan correction shows a second limit: reclassifying a held proposal as endorsed changes downstream holdings and can create a later cash-ceiling breach even when the action is locally permitted. CS-0003 v3 matched monthly counts and lineage hash, but four interaction flags lacked semantic support; record-level evidence is required in addition to aggregate quotas. Exact ZIP recovery is now complete for CS-0002 Stage D v10 and CS-0003 Stage C v4; earlier custody failures remain historical friction, not a current blocker. The two existing case chats show that independent cases can progress in parallel, but no completed draft, blind-solve quality, active/wall time, cost, or throughput is established. Track feedback loops, defect class and discovery stage, artifact completeness, manual-review time, and blind-solve disagreements separately; record missing data as “not measured.”

The current local validator implementation is the executable authority. Reconcile its code, docstring, this table, and any author-request thresholds before each run; record any discrepancy rather than silently changing the denominator or gate.

