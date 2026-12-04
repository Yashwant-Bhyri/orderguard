# CS-1000 Test-Suite Requirements and Method — v4

**Status:** Current execution method, 2026-11-21. This version preserves v1–v3, prompts, outputs, and audits. It incorporates the CS-0003 v2.1 unique-process mapping, the Stage C v4 member-level review, and the repeated local ZIP-custody failure. The blueprint, paradigm, schema, reviewed plans, validator, and audit code remain controlling.

## 1. Objective and unit of work

The intended dataset contains 1,000 independently auditable synthetic cases. A case is a complete fictional decision episode with a mandate, source records, decision stream, proposed labels and ideal reasoning, decision-time states, questions, materialized probes, audit evidence, and a sealed label-free solve packet. It is not a single 1,000-row prompt or one synthetic batch generated without review.

CS-0002 (100 decisions) and CS-0003 (160 decisions) are size-and-complexity pilots. They can expose process defects and bottlenecks; two cases cannot establish 1,000-case throughput, quality, or cost. Use staged authoring, immutable versioned outputs, independent checks, and founder decisions. Measure each stage before extrapolating.

## 2. Current checkpoints and next boundaries

- CS-0001 v3.3 has founder approval. Its full 60-decision baseline used Light; targeted High changed-row checks are a separate result.
- CS-0002 Stage D v9 is the last locally verified full package. The v10 correction passes a **content-level** audit: reconstructing the two changed members from v9 reproduces the manifest-claimed sizes and SHA-256 values, and independent accepted-path arithmetic confirms d015 is an action-relevant 8.5% concentration breach while d063 retains the stale-thesis role. The exact v10 ZIP remains unavailable locally, so its ZIP SHA-256, CRC, member envelope, and manifest bytes are not independently verified. Do not start Stage E until that package gate is closed.
- CS-0003 Stage C v2 is locally verified and passed its bounded correction audit. Stage C v3 is **REVISE**: four of its six flag changes lacked support. The Stage B v2.1 addendum now defines the 12 unique interaction processes and clarifies per-record boolean semantics. Stage C v4 changes only I-014 false→true; all five member contents match the reported hashes, including the exact note and manifest text. The v4 ZIP itself is still unavailable locally, so its SHA-256/CRC/member envelope are unverified and Stage D remains parked.
- CS-0002 and CS-0003 continue in their separate existing TEST project chats. Parallelize only stages whose prerequisites have passed. No additional chat is needed for these two cases.
- A pass is limited to the exact artifacts and checks audited. No probes, blind packet, ledger change, or acceptance claim follows unless its own stage and founder gate are met.

## 3. Authority order and conflict rule

Resolve conflicts in this order: (1) current user direction; (2) CS-1000 blueprint v2; (3) paradigm/schema and current validator/audit code; (4) current accepted-case ledger; (5) reviewed case plan and approved prior-stage artifacts; (6) this method and stage request; (7) CS-0001 lessons as process evidence only. If controlling sources conflict, quote the clauses, identify affected rows/IDs, and stop before dependent artifacts. Do not silently choose the easier interpretation.

## 4. Fictional research and source discipline

All case entities, market data, policies, authorities, people, instruments, events, prices, and conventions are fictional. Research means internally checking the blueprint, schema, reviewed plan, Stage C truth tables, chronology, provenance, arithmetic, and source-to-claim support. No live company, real account data, outside market/legal/accounting rule, or external fact may become hidden authority for a label. Define every convention required to solve the case inside its packet.

Keep root/parent lineage for reprints, paraphrases, translations, summaries, and agent handoffs. Changed publisher or wording does not create independent corroboration. Distinguish publication, receipt/visibility, effective time, expiry/supersession, decision, settlement, and valuation time. A source cannot support a decision before it is visible. Every number must bind to the correct entity, period, metric, scope, unit, currency, quote direction, and basis; verify from the source value, not an identifier or partial string.

## 5. Chat, model, provenance, and measurement protocol

- Use one existing project chat per case and keep CS-0002 and CS-0003 separate. At each authoring send, visibly verify and record the available model label and **High** reasoning. Record only what the UI exposes; backend model/runtime is unverified unless directly shown.
- Preserve the exact prompt, original returned files, chat URL, file/ZIP hash, reported model label, visible effort, UTC send time when observable, displayed duration, download time, and independently measured elapsed/active review time when actually captured. Unknown values are “not measured” or “not verified”; never infer them from filesystem timestamps.
- Do not overwrite a prior version. Any correction must name its parent, list changed files/rows, and preserve unchanged payloads where required.
- Keep authoring, review, and blind solving separated. A blind solver receives only a frozen, hashed, label-free packet; never provide the plan, labels, reasoning, truths, audit notes, or author chat.

## 6. Stage gates and bounded parallelism

Stages stay separate: B plan → C machine-readable truth → D neutral source stream and decisions → E proposed labels/truth/reasoning → F snapshots/questions/materialized probes → G validator/audit/manual review → H independent blind solve → I founder disposition/ledger. Parallelize only independent work that has cleared its prerequisite; use different existing chats and record the exact boundary. Do not run CS-0002 E until its v10 ZIP envelope is locally verified and passes the Stage D review. Do not run CS-0003 D until the exact Stage C v4 ZIP envelope is locally verified and passes review. Do not let one chat author the other case's outputs.

CS-0003 Stage D is built in the plan's chronological month batches, starting with January 2027 (I-001–I-030 and d001–d020). Each returned batch must be audited and preserved before requesting the next. Batch outputs are partial, not a complete case. The exact cumulative Stage D target remains 240 full-text items and 160 decisions. CS-0002 Stage E covers the complete fixed set of 100 decisions and must not change its v9 source stream.

## 7. Quality controls at every stage

1. **Arithmetic and state:** independently recompute with decimal-safe arithmetic, the case's own definitions, and correct as-of data. Reconcile NAV, cash, obligations, exposure, order effects, issuer/pool limits, turnover, FX, settlement, and instrument events when relevant. Execute only endorsed allowed actions in later states; a hold or ask-owner proposal does not change the book.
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

The CS-0002 v6 Stage D package pass did not catch a multi-order concentration issue later exposed by Stage E; the independent sequential replay is now mandatory before any labels. CS-0003 v3 matched its monthly counts and lineage hash, but four interaction flags lacked semantic support; this establishes a need for record-level evidence in addition to aggregate quotas. These findings improve the workflow specification but do not show reduced authoring time or reliable scaling. The CS-0002 v10 and CS-0003 v4 responses both returned sandbox links whose download controls returned to ready without a locally accessible ZIP; this is now a measured artifact-custody bottleneck, not evidence of authoring throughput. Two existing case chats did allow independent work to proceed in parallel, but neither dependent stage can advance until its exact archive is locally verified. Keep active/wall time, feedback-loop count, defect class, discovery stage, artifact completeness, manual review time, and blind-solve quality as separate measures. Use “not measured” when no timestamped evidence exists.

The current local validator implementation is the executable authority. Reconcile its code, docstring, this table, and any author-request thresholds before each run; record any discrepancy rather than silently changing the denominator or gate.

