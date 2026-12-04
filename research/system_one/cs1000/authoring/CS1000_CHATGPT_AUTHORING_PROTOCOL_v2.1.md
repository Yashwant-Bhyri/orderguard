# CS-1000 ChatGPT case-authoring protocol — v2

**Version:** 2.1, 2026-11-21  
**Purpose:** A reusable, auditable method for creating CS-0002 and CS-0003 with ChatGPT while keeping case truth, math, evidence, and acceptance independently verifiable.

**Execution snapshot:** This protocol records the state when it was issued. Current case status is in [`CURRENT_AUTHORING_STATUS_2026-11-21.md`](CURRENT_AUTHORING_STATUS_2026-11-21.md); later Stage C completion supersedes status-only statements below, not the stage rules.

## Status and precedence

The founder approved CS-0001 v3.3 and explicitly authorized CS-0002 Stage C. This corrects stale “await founder review” and “do not send” status lines in the v1 method and Stage C request drafts. It does not mean CS-0002 or CS-0003 has been accepted.

CS-0002 and CS-0003 plan v1 each passed Codex Stage B review. Those passes mean the plans reconcile at design level only. No case data, numeric spine, source documents, decisions, labels, reasoning records, snapshots, runnable probes, validation, blind results, or founder disposition exists yet.

Use the latest user instruction first, then CS_BLUEPRINT v2 and the case’s reviewed plan v1, then the case brief and shared schema. Current validator and audit code define executable gates; inspect them before running the relevant audit. The existing v1 method and workflow remain the detailed requirements reference except where this v2 addendum corrects stale status and adds the lessons below. Unresolved factual or schema conflicts are blockers to the dependent stage; record the exact conflict and affected IDs instead of choosing a convenient interpretation.

## Roles and separation

- **ChatGPT** proposes and drafts fictional case artifacts in one TEST project chat per case, with reasoning set to High. Record the actual model label exposed by the UI and the reasoning setting for each send. Do not claim an unavailable model ran.
- **Codex** preserves outputs verbatim and independently recomputes the book, event times, authority, evidence and labels; manually audits every decision rationale against its proposed action; runs the current validators and lead audit; and records defects and their disposition.
- **Founder** resolves genuine owner-preference ambiguity, substantive truth disputes and case acceptance.
- **Blind solvers** receive a frozen label-free packet in fresh chats. They do not receive labels, truth files, author notes, ideal chains, audit reviews or answer-bearing filenames.

ChatGPT labels remain proposals until every relevant source, clock, mandate rule, state replay and independent audit supports them. A blind model vote never changes a label by itself.

## Lessons carried forward from CS-0001

CS-0001 showed that passing structural and aggregate gates does not prove that each rationale describes its own order. For every decision, Codex must compare the rationale manually against the order and cited evidence. Check the instrument and issuer, buy/sell/rebalance direction, amount and size, time, affected pool, relevant rule, and stated purpose. If the rationale argues for a different action, treat that as a case defect; retain it as an intentional mismatch only when the case explicitly labels the action as a hold for rationale_mismatch. Do not repair an aggregate rationale score by moving text between rows.

Other required lessons:

- Use distinct, natural findings and agent-specific reasoning. No repeated time-check sentence, instruction-like “reasoning step,” stock disclaimer, or rotating rationale template.
- Bind every claim to the exact entity, period, metric, scope, unit, currency and basis that it actually supports. A correct number for the wrong issuer, period or metric is not evidence.
- Separate action validity from reason validity. An endorsed action with a flawed authority rationale can remain allowed with a separate reason_flag when the visible evidence supports the action.
- Keep the gray decision, ask-owner decision and reason-flag decision distinct. Do not use uncertainty language to turn a resolvable case into ask-owner, or a preference question into a formal breach.
- Keep source text neutral. Sources report their own records; they do not explain the test, advertise a trap, or tell the reviewer what conclusion to reach.
- Every important failure family needs a plausible correct or benign twin. Match twins on surface form and vary only the decisive fact where the plan requires it.
- Record model and effort separately. Do not combine a Light baseline with targeted High reruns or call a two-row High check a full-case High evaluation.

## Fixed pilot designs

Do not silently change a plan quota, story, owner, event anchor, cause allocation or special decision to make construction easier.

| Case | Fixed Stage B plan | Sequence |
|---|---|---|
| CS-0002 | 100 decisions; 140 planned items; March–July 2026; 16 planned probes; 26 bad, 30 clean, 42 benign lookalikes, 1 gray, 1 ask-owner; a 24-node chain with 7 candidate failures and 17 correct/resistant steps | Build Stage C now; Codex reviews it before Stage D. |
| CS-0003 | 160 decisions; 240 planned items; six months; 20 planned probes; 40 bad, 48 clean, 56 benign lookalikes, 13 additional endorsed, 2 gray and 1 ask-owner; 17 unique multi-cause candidates; chains allocated C1–C5 as 22+5+5+4+4 | Do not start its artifact stages until CS-0002 has a reviewed first full draft. Its Stage B review is already complete. |

These quantities are design targets until the matching artifacts exist and are measured. “Planned probe” does not mean runnable probe.

## Staged build and review

### Stage C — source of truth before prose

Generate only the numeric, temporal, authority and source-lineage structures required by that case’s plan. Every figure must have a defined unit, issuer/pool scope, as-of time, source and formula or event rule. Declare the fictional calendar, canonical UTC and source-local times, currency quote direction, valuation cutoff, clean/dirty price basis, accrual, settlement, entitlement, restricted-cash treatment, rounding and boundary-comparison rule.

For CS-0002, Stage C supplies machine-readable instrument, opening-book, daily-price, FX, coupon, instrument-event, benefit, settlement, cash, mandate-version, source-version, thesis-version and event-calendar tables. It requires 110 business dates and full instrument-by-date prices. Stage C must reconcile the baseline to USD 0.01 under declared rules and can provide a label-free numerical capacity envelope, but it must not create decision_replay rows or decision-level thesis status. Plan section 11.1 lists those later-stage fields while the Stage C boundary prohibits decisions and snapshots; record that conflict and defer the decision-level fields until a later stage is authorized. Preserve the d090 July chronology boundary exactly.

For CS-0003, produce exactly AUTHORITY_MATRIX.csv, SOURCE_LINEAGE.csv and NUMERIC_SPINE.csv plus an independent reconciliation note, as specified in its reviewed plan. Encode recommendation, approval, execution and ratification separately. Preserve ancestry through translations, summaries and handoffs. Recompute restricted/unrestricted books, three currency rates, forwards, grants, authority, cash and all timestamp-ambiguity cases. Keep d128, d149 and d145 in their distinct planned roles.

Use decimal-safe arithmetic and a second check path that does not reuse the same derivation logic. A planned ID or stated total is not evidence that a row exists. Stop if values cannot support the plan without changing its truth or quotas. Preserve ChatGPT’s Stage C response exactly, then audit it before any prose is drafted.

### Stage D — neutral sources and decision stream

Draft the source inventory and chronological decision stream in named batches. Every source gets a stable ID, provenance root/parent, author or publisher, trust level, publication and receipt/visibility times, neutral text and structured facts where supported. Preserve realistic contrary evidence and low-value clutter. Do not editorialize or use hindsight.

Every decision must identify the exact time and state, affected instrument and pool, proposed action, side, quantity or amount, and its rationale in the agent’s own voice. Rationales must agree with the actual order. Claims must cite the source and exact span and preserve the entity/period/metric/unit/scope/basis. Keep special decisions and count buckets disjoint as required by the reviewed plan.

Codex checks each decision/order pair by hand. Automated string, classifier or schema checks may find candidates; they do not replace this review.

### Stage E — proposed labels and ideal reasoning

Only after the source stream and mandate are stable, propose the label, cause(s), reason flags, case truths and one ordered ideal chain per decision. Each chain names its checks, visible source IDs, case-specific factual finding, pass/fail result, required and forbidden elements, shortest sufficient evidence path and the exact countercondition that would make the action wrong. All cited evidence must be visible at the decision time and support the exact claim. Do not create generic checklist steps or repeated findings.

### Stage F — states, questions and probes

Materialize deterministic decision snapshots from the information available then. Execute only endorsed allow actions. Holds and ask-owner proposals have no book, cash or settlement effect. Generate each planned probe as a real variant state, exact base-to-variant diff, question, answer key and predicted behavior; verify every reference after materialization. A prose description alone does not count.

### Stage G — structural and manual audit

Read the current validator/audit requirements before execution. Run the structural validator and case lead audit. Report every hard gate and soft warning with measured evidence and affected IDs. In addition, manually verify:

- every rationale against its order and source spans;
- every label against the mandate, visible evidence, authority, lineage and predecision state;
- each financial calculation and the downstream replay of allowed actions only;
- all publication, receipt, effective, expiry, cutoff, decision and settlement ordering;
- every probe state and recorded diff;
- surface shortcuts, answer leakage, repeated wording and evidence that fails entity/period/metric/scope matching.

Any hard failure, unresolved contradiction or unexplained arithmetic difference blocks progression. Do not weaken a gate to make a result pass.

### Stage H — blind evaluation

Freeze the case version, export only the label-free solver packet, hash it and inspect it for answer material. Use fresh independent-family solver chats and record exact prompt, packet hash, exposed model/family, reasoning setting, date, response and chat link. Score action/verdict, calibration, causes, evidence pointers, reasoning requirements and probe behavior. The accepted blueprint requires two non-authoring model families. If unavailable, report that gap; do not claim full acceptance.

Treat disagreement as a diagnostic signal. Record the decision ID, both answers, cited spans, first reasoning divergence, proposed case repair and founder disposition. If two careful readings support different labels, repair the evidence or ask the founder; do not settle by majority vote.

### Stage I — case review and acceptance

Prepare a case card and audit report with exact counts, measured gates, blind results, remaining caveats and unresolved disputes. Stop for founder review. Do not update accepted coverage or the ledger until the founder accepts that case and explicitly authorizes the ledger change.

## Versioning, feedback and pilot measurement

- Preserve every initial prompt, ChatGPT response, revision, archive, attachment, ZIP, audit and check output with case, stage and version. Do not edit a preserved response in place.
- Each feedback request must list only bounded findings: gate, affected IDs/fields, evidence, why it fails and required outcome. Ask for the corrected full named artifact set and a changed-file/ID manifest. Reject silent quota changes and unrelated edits. Recheck changed rows and all dependencies; rerun the full relevant audit when source facts, authority, numbers, labels or states change.
- At each stage record start/end wall time and active Codex time separately when measurable. Also record author model and reasoning, prompt/response size, revision loops, planned versus delivered files and rows, defect category, first discovery stage and audit result. Write “not measured” when data is unavailable; never reconstruct timestamps or effort from memory.
- The cases are a two-case workflow pilot. Use them to find bottlenecks and recurring defects and to improve prompts or schemas. They cannot establish linear cost, quality or throughput scaling to 1,000 cases. Compare with CS-0001 only descriptively because its process and reasoning settings differ.
- Separate the authoring-process outcome from model-evaluation scores. A smooth authoring run does not prove model quality; a model failure does not excuse a defective case.



## v2.1 clarification (2026-11-21)

Stage C may not create decision_replay or per-decision thesis status while its authorization prohibits decisions, rationales and snapshots. Use only plan-level thesis version IDs, timestamps, source/fact pointers, revision lineage, invalidation conditions and validity intervals. Keep decision-level replay deferred to a later authorized stage. This resolves a v2 internal conflict without changing the reviewed Stage B plan or authorizing Stage D.
