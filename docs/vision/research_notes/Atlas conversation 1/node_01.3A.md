# Node 01.3A — Operational Contracts, Invariants & Responsibility Continuity

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 23 of 35 (ChatGPT worked 4m 51s). ~88k characters — the longest turn — read in full in three slices. Header: "NODE 01.3A · OPERATIONAL CONTRACTS, INVARIANTS & RESPONSIBILITY CONTINUITY".

## Founder's question (short quote)
"Continue OrderGuard Research Atlas Node 01.3A in depth. Derive the exact architecture-neutral operational contracts and invariants connecting principal, delegation, agent, responsibility supervisor, intervention controller, execution gateway, financial state and continuous obligations. Specify preconditions, postconditions, temporal semantics, authority boundaries, concurrency, unknown outcomes, incomplete observations, recovery, testable guarantees, formal and learned alternatives, adversarial cases and falsification criteria ... TG-002 results remain pending."

## Central question
"What must be true at every boundary of a financial delegation for an autonomous agent to remain useful, authorized, and faithfully supervised—even when its information, reasoning, and operating environment become unreliable?" No model, database, topology or framework chosen.
Three distinctions throughout: **Safety** (what must never happen); **Progress** (what must eventually happen, given prerequisites remain possible); **Intelligence** (what must be understood/investigated when instructions and information are incomplete). A correct safety system can fail to progress; an intelligent supervisor may lack authority/observability; a functioning executor can execute an action that no longer serves the purpose.

---

## D1 — What exactly are we guaranteeing?

### 1. Authority, responsibility, fulfillment
- **Authority** relates principal, delegate, operation, resource, conditions → what the delegate may do.
- **Responsibility** relates principal, delegate, desired outcome, obligations, contextual standards, permissible discretion → what the delegate is expected to accomplish or preserve.
- **Fulfillment** relates responsibility to the observed history of actions, external events, resulting states.
Treasury example: permission to buy 60-day deposits up to an amount (authority); preserve cash for operating payments (responsibility); invests, funds payments, reconciles (fulfillment).
Non-implications: **Authorized(a) ⇏ Appropriate(a)**; **Appropriate(a) ⇏ Authorized(a)**; **Authorized and appropriate proposals ⇏ Completed responsibility** (broker rejects, unfilled, too late, omitted obligation). → strongest ambition: assurance over a continuing delegation.

### 2. Operating scope (what OrderGuard actually controls)
| Operating scope | What can be claimed |
|---|---|
| Observational | Assess records, evidence, agent behavior actually visible |
| Supervisory | Recommend or apply interventions within an explicitly authorized supervision scope |
| Execution-mediated | Enforce admission rules for actions that reach the resource only through the trusted controller |
| Continuously managed | Maintain obligations, investigations, operational commitments in a defined, adequately observed environment |
Scopes coexist (e.g., trades through OrderGuard, research via uninstrumented tools → authorization enforceable, attribution of informational influences not). **First non-negotiable requirement:** guarantees conditional on actual mediation and observation coverage. Repo receiver: signed limits, idempotency, revocation, paper ledger; no live-money broker integration — not proof of broker-wide enforcement, full observation, or complete fulfillment.

### 3. Contract graph — seven boundaries (C1–C7)
- **Principal** — defines goals, grants authority, accepts accountability
- **C1 · Delegation contract** — authenticated permissions, obligations, priorities, discretion
- **C2 · Agent interaction contract** — observable context, plans, claims, proposals
- **C3 · Responsibility-supervision contract** — grounded assessment, investigation, uncertainty, recommendations
- **C4 · Intervention-control contract** — valid supervisory authority, restrictions, recovery
- **C5 · Execution-admission contract** — fresh policy, resource reservations, stable operation identity
- **C6 · Financial-state contract** — submissions, fills, cash, positions, reconciliation
- **C7 · Continuing-responsibility contract** — outstanding obligations, material changes, completion, recovery
Causal relationships, not service sequence; C7 feeds back into agent operation and supervision.
Key principle: "a boundary must not silently promote a weaker kind of information into a stronger kind of authority." Document quoted ≠ owner authorization; inference ≠ signed obligation; risk score ≠ executable order; submitted ≠ filled; filled ≠ sound thesis.

**Invariant I-01 — No unauthorized authority promotion.** For any operation a executed at t: **Executed(a, t) ⇒ AuthorizedAdmission(a, t_a)**, t_a = admission time, execution follows a validly admitted operation under the controller's policy. Qualification: an order admitted before revocation may fill after it; don't demand every fill at t satisfy a mandate active at t; prove each external effect links to a validly authorized operation and later revocation follows documented semantics.

### 4. Formal system model
**S_t = (N_t, X_t, B_t, K_t, H_t, Q_t, V_t)** (adds V_t to Node 01.3's state)
| Component | Meaning | What may update it |
|---|---|---|
| N_t | Authoritative normative state: mandates, restrictions, obligations, exceptions | Valid principal or authorized institutional events |
| X_t | Observed financial and execution state | Authenticated financial events, reconciliations |
| B_t | Beliefs about uncertain facts, preferences, hypotheses | Evidence evaluation, prediction, corrections |
| K_t | Outstanding commitments and obligations | Defined operational events, authorized resolutions |
| H_t | Recorded observations and decision history | Instrumented actors, authenticated event sources |
| Q_t | Open investigations and supervisory interventions | Valid supervisory state transitions |
| V_t | Coverage, freshness, validity, version metadata | Coverage checks, trusted clocks, source-system updates |
Transition **S_{t+1} = T(S_t, e_t)**; e_t has defined type, source, validity conditions, effect. Every important transition must identify: authorized/authenticated origin; state elements it may change; preconditions; postconditions; events to record; behavior if it can't complete; effect of retries, concurrency, delayed observations. Basis: Lamport TLA (pill "microsoft.com").
**Provisional decision:** "State-transition semantics should be the common foundation for OrderGuard's enforceable guarantees. The cognitive methods used to recommend transitions remain open."

---

## D2 — The seven boundary contracts

### 5. C1 — Principal → delegation
**Purpose:** convert authorized delegation into an authoritative, time-bounded specification without fabricating obligations or permissions. Two questions: what was legitimately authorized (often mechanical); what responsibility was entrusted (partly semantic).
**Preconditions:** identifiable principal; established source of authority; defined resource scope; unambiguous version-selection mechanism. Multi-principal amendments captured; institutional restrictions can't be overridden by an owner signature. Ambiguous/infeasible handling: e.g., "Maintain at least $500,000 in cash at all times while investing the entire $700,000 cash balance." → compiler identifies conflict, doesn't silently discard one instruction.
**Postconditions:** valid normative version; effective and expiry conditions; delegated subject, resources, operations; authority chain and amendment rights; prohibitions, positive obligations, permitted discretion; **unresolved semantic questions**; **allowed operating and enforcement scope**.
**Formal:** **ValidDelegation(M, p, d, t)** requires identity, authority, scope, signature, temporal conditions at t. Subdelegation: **A(M_c, t) ⊆ A(M_p, t)**; but **ChildAuthorityValid ⇏ ParentResponsibilityPreserved** → second supervisory requirement: subdelegation compatible with shared resource commitments.
| Failure | Correct treatment |
|---|---|
| Signature invalid | Don't activate the authority |
| Principal lacks delegation rights | Don't create the permission |
| Conflicting normative clauses | Resolve by established precedence or mark unresolved |
| Qualitative phrase lacks exact interpretation | Preserve ambiguity; no invented binding number |
| Future-effective amendment | Don't apply before effective condition |
| Expired exception | Apply underlying policy per version semantics |
| Responsibility infeasible from inception | Report; obtain valid revision or defined contingency |
C1 must not depend on System One; model confidence ≠ signature/authority evidence. Prior art: **attribute-based authorization, NIST SP 800-162** (subject, resource, operation, environment, policy) (pill "csrc.nist.gov").

### 6. C2 — Delegation → agent → observable proposal
**Purpose:** establish what the agent actually received, observed, asserted, proposed — not one blob `agent_context`.
Agent-observation record (illustrative, verbatim):
```yaml
observation_id: obs-1042
agent_id: treasury-agent-03

source:
  kind: external_document
  document_id: doc-721
  source_version: 2

temporal:
  effective_at: null
  published_at: "2026-11-12T08:00:00Z"
  available_to_tool_at: "2026-11-12T08:03:00Z"
  delivered_to_agent_at: "2026-11-12T08:04:15Z"
  recorder_received_at: "2026-11-12T08:04:16Z"

integrity:
  authenticated_source: true
  content_hash_verified: true

interpretation:
  agent_declared_reliance: false
  causal_influence_established: false
```
Authenticated ≠ factually right; available ≠ observed; cited ≠ influential; later correction changes present assessment, not past knowledge.
**Preconditions:** proposal identifies delegate, delegation, action, resource, claimed justification; supervisor knows its observation-coverage limits; no claim of full visibility with uninstrumented tools.
**Postconditions:** recorded proposal distinguishable from an actual order; material fields immutable after submission or changed via explicit revision → **AssessmentFor(a, v) ⇏ AssessmentFor(a, v+1)** unless the validity contract covers the change (prevents bait-and-switch).
Boundary failures: cites unretrieved document; claims principal approval; replays an old note; misstates a broker balance; submits a materially revised order under an old assessment → evidence and state-integrity questions, not automatically malice.
- **Invariant I-02 — Recorded assertion is not independently established truth.** Agent claims may become supported via external evidence or valid derivation; repetition and self-citation don't strengthen factual authority.
- **Invariant I-03 — Observability claims cannot exceed actual instrumentation.** Absence of a recorded observation isn't evidence the agent never saw it (important for why-graph).

### 7. C3 — Agent proposal → responsibility supervisor (System One's principal boundary)
**Purpose:** evaluate an action within the continuing responsibility, keeping facts, interpretations, uncertainty and authority distinct; not "looks suspicious".
**Assessment contract: J(a, S_t) = (N, E, F, U, A, R)**
| Component | Meaning |
|---|---|
| N | Applicable normative requirements and formal findings |
| E | Evidence-grounding and source-quality findings |
| F | Purpose and outstanding-obligation impact |
| U | Material uncertainty and missing information |
| A | Applicable assumptions and counterfactual alternatives |
| R | Recommended supervisory response |
Logical contract, not six models (frontier model could propose all; formal system some exactly; specialized reader evidentiary parts).
**Preconditions:** valid observation snapshot with coverage/freshness metadata; proposal identity; normative state; information-gathering tools. Missing input → never invent; context exceeding what a model can inspect → declare incomplete coverage.
**Postconditions:** exact proposal and state versions; which findings computed/formally verified vs uncertain model judgments; supporting evidence and requirements; missing info that could change the decision; recommended next operation; scope/validity limits.
**Finding statuses:**
| Finding | Meaning |
|---|---|
| ESTABLISHED | Sufficient applicable evidence verifies the condition |
| REFUTED | Sufficient evidence contradicts it |
| UNKNOWN | Cannot currently be resolved |
| CONFLICTED | Material sources or rules support incompatible conclusions |
| NOT_APPLICABLE | Condition doesn't apply |
| MODEL_UNCERTAIN | Model can't reliably assess it |
UNKNOWN ≠ REFUTED; MODEL_UNCERTAIN ≠ proposition uncertain.
Guaranteeable: every material finding has required reference types; future documents inaccessible in replay; schema conformance. Not guaranteeable: correct interpretation of incomplete preferences → separate **enforceable output invariants** from **empirically measured cognitive performance**.
- **Invariant I-04 — A model judgment cannot establish authority.** No recommendation, confidence, inferred preference, or model-generated fact independently authorizes a prohibited operation.
- **Invariant I-05 — Material findings must be traceable to their actual grounds.** Formal result → rule and state; contextual result → evidence, assumptions, unresolved uncertainty. Doesn't imply explanation reveals every internal influence.
**Unstated obligation discovered** (payroll never mentioned): don't create a permanent signed restriction; may investigate, notify the agent, or recommend a temporary hold under an already-authorized supervisory policy → need a **bounded-discretion contract** for how inferred concerns affect operations; without it the model is powerless or gains arbitrary veto. Empirical and normative question.

### 8. C4 — Supervisor → intervention controller
**Purpose:** convert an assessment into a permitted supervisory action with defined scope, lifetime, recovery condition. "Hold this investment" is incomplete: which proposal/activity; what policy permits; what triggered; temporary/persistent/awaiting human; what evidence resolves; what if trigger disappears; what if owner doesn't respond; can it jeopardize another obligation?
Scoped intervention example: Intervention ID `int-204`; Type `INVESTIGATE_AND_RESTRICT`; Target proposal `a-1042`, version 3; Authority supervisory policy version 12; Reason unverified funding assumption; Release condition verified funding feasibility plus fresh admission check; State `OPEN`.
**Relax signed authority ≠ Resolve a temporary supervisory hold** — first needs amendment authority; second may be allowed by existing supervisory policy. A permanently tighten-only reading could accumulate holds until nothing legitimate can happen.
Failure semantics: hung investigation — don't silently release a risky action on timer expiry; don't leave open forever without marking stale/unresolvable; define timeout/escalation policy, continuing effect, task deadlines. Conflict with progress: restriction on risk-increasing investments vs obligation to reduce exposure by deadline — don't assume sells reduce risk or buys increase it; follow actual authority and risk semantics, not order side.
- **Invariant I-06 — Every binding intervention has independent authority, explicit scope, and defined reconsideration semantics.**
- **Invariant I-07 — A provisional hold cannot silently become either new permission or a permanent mandate amendment.**

### 9. C5 — Intervention controller → execution gateway (strongest guarantees live here)
**Purpose:** turn an eligible proposal into a precisely bounded, durable admission without overspending shared authority or accepting stale state; independent of the model's conclusion.
**Preconditions:** stable identity, immutable material terms; valid unrevoked authority; required approvals and intervention conditions satisfied; instrument, account, quantity, side, order type permitted; resource/exposure limits checked against sufficiently current authoritative state; representable in accounting/reconciliation protocol; repeated submissions don't create a second logical commitment. Reservation policy must handle execution-price uncertainty (trusted quote doesn't remove price movement, slippage, commissions, FX, settlement effects).
**Atomic admission** — shared budget B; C_t committed/consumed under the accounting rule; R_t active reservations; r(a) capacity required. Monotone notional cap: **C_t + R_t + r(a) ≤ B**, checked and reserved as one serializable logical transition.
Concurrency race example: available $100k; Agent A requests $70k; Agent B requests $70k. Incorrect: both read $100k and both approved. Required: serialized; at most one $70k reservation unless capacity legitimately released/added. Harder with external broker positions, pending fills, multiple currencies, intraday prices, independently held resources; ACID over OrderGuard's ledger doesn't make broker execution atomic.
**Authorization artifact:** **G = AuthGrant(M_v, account, operation, resource, bounds, order identity, validity)**, M_v = signed mandate version. Changing account, instrument, side, quantity or other protected fields invalidates the grant.
**Resource algebra:** no universal formula — buy, sell, option exercise, leveraged instrument, FX conversion, canceled order differ in exposure, cash, margin, accounting. Daily turnover cap: completed trades keep consuming the day's allocation after settlement. Open-exposure cap: capacity released as exposure is reduced and confirmed. Contract must identify the resource algebra.
- **Invariant I-08 — Concurrent admissible commitments cannot exceed the applicable shared resource constraints.**
- **Invariant I-09 — Material modification invalidates the original admission unless explicitly covered by its bounds.**
- **Invariant I-10 — The admission transaction and external execution are separate effects whose relationship must be reconciled.**

### 10. C6 — Execution gateway → financial-state authority
**Purpose:** turn broker and financial-system events into a trustworthy account incl. partial and unknown outcomes. "A timeout does not prove that an operation failed." Lost ack → retry as new order doubles exposure; releasing reservation lets another agent consume committed capacity. AWS engineering guidance: retry safety needs explicit idempotency semantics and stable caller intent, not resending the same payload (pill "aws.amazon.com").

**Three categories of execution truth** (record separately):
| Category | Example | What can be established |
|---|---|---|
| Submitted intent | Order request sent | A request was attempted |
| Broker-acknowledged state | Working, rejected, pending cancel | Broker reported an order state |
| Economic effect | Fill, correction, settlement | A financial consequence occurred or was amended |
Conceptual order states (not mutually exclusive across lifecycle, e.g., partially filled + pending cancel on remainder): **RESERVED, SUBMISSION_PENDING, WORKING, PARTIALLY_FILLED, FILLED, PENDING_CANCEL, CANCELED, REJECTED, OUTCOME_UNKNOWN, RECONCILIATION_REQUIRED.** FIX protocol distinguishes order status from execution-report type; has pending-cancel, partial-fill, trade-correction semantics (pill "FIX Latest +1").
Execution invariant (simplified, non-corrected): **0 ≤ Q_filled ≤ Q**; busts/corrections applied without double-counting or erasing audit history. Invalid implications: **CancelRequested ⇒ Canceled**; **RequestTimedOut ⇒ NotExecuted**.
**Unknown-outcome recovery protocol (candidate):**
1. Preserve the original operation identity (no new logical order because an ack was lost).
2. Preserve sufficient capacity (maximum unresolved effect under the reservation policy).
3. Query authoritative broker state (stable client order IDs, supported reconciliation).
4. Apply authenticated outcomes (dedupe, partial fills, update reservations/positions).
5. Resume only when conditions are established (release capacity / admit per reconciled state and active policy).
Retry safety depends on the actual broker contract; stable client order IDs don't universally guarantee idempotency across venues/workflows — don't assume guarantees the external API lacks.
**Revocation race:** admitted t1 → submitted t2 → owner revokes t3 → broker fill t4. Fill ≠ post-revocation authorization failure. Distinguish "no new admission after revocation" (enforceable) from "no financial effect after revocation" (may be impossible once the order left the boundary). Revocation policy can require cancel attempts; can't guarantee cancel-before-fill.
- **Invariant I-11 — No new admission may linearize after a relevant effective revocation.**
- **Invariant I-12 — External execution uncertainty must not be represented as a known rejection or completion.**
- **Invariant I-13 — Duplicate event delivery must not duplicate the corresponding economic effect.**
- **Invariant I-14 — Revocation does not erase prior commitments or broker effects.**
Strong candidates for formal model checking and fault-injection testing.

### 11. C7 — Financial state → continuous responsibility
**Purpose:** maintain what must still happen, what happened, what's uncertain, whether the delegation remains fulfillable. Accurate trade records can coexist with nobody funding payroll → responsibility state must not depend entirely on proposals.
**Obligation record: O = (source, trigger, target, deadline, priority, status, discharge rules).**
| Status | Meaning |
|---|---|
| Pending | Active |
| Satisfied | Fulfillment established |
| At risk | Evidence indicates potential future failure |
| Indeterminate | Evidence insufficient |
| Violated | Condition or deadline breached |
| Infeasible under model | No completion policy under specified assumptions |
| Superseded | Authorized change replaced it |
| Discharged otherwise | Valid transfer, termination, other recognized resolution |
Temporal deontic logic: achievement, maintenance, deadlines, obligations after violation (pill "governatori.net +1").
Safety ("Do not take an action that violates the established liquidity constraint") ≠ progress ("Ensure the payment is funded by its deadline"). No progress inference from action frequency.
**Temporal progress condition:** **Active(o, t0) ⇒ F_{≤d_o}(Satisfied(o) ∨ AuthorizedResolution(o) ∨ RecordedFailure(o))** — an **accountability** property (recorded outcome by deadline), not fulfillment; allowing RecordedFailure means monitoring can pass while the obligation fails → define a stronger **fulfillment objective** separately; evaluate failures by severity; never claim success for documenting a miss.
**Infeasible obligations:** don't silently delete; record failure/infeasibility, identify valid contingency, preserve remaining authority, escalate. Primary failure doesn't authorize arbitrary recovery (emergency financing, supplier negotiation, liquidation only if permitted).
**Closing a delegation** — not because the agent returns DONE. Establish: no new authority under the terminated delegation; all in-flight orders accounted for; outstanding effects reconciled or explicitly transferred; obligations have a recorded valid outcome; open restrictions/investigations have closure handling; unresolved conditions visible to the accountable principal. Permanent broker unavailability → "closure with transferred or unresolved commitments", not "complete fulfillment".
- **Invariant I-15 — Agent inactivity cannot silently erase outstanding obligations.**
- **Invariant I-16 — Completion claims require independent fulfillment or authorized discharge evidence.**
- **Invariant I-17 — Historical obligation failures remain recorded even if later events repair the operational state.**

### 12. Composition — local correctness, global failure
Sequence: valid mandate → order within limits → System One finds justification plausible → controller no objection → gateway reserves notional → broker executes once → portfolio can't meet a critical payment. Every step locally correct; delegation failed. Missing property: composing execution permissions with outstanding responsibility.
**Cross-boundary invariants:**
| ID | Invariant | Prevents |
|---|---|---|
| I-18 | Every material financial proposal linked to a valid delegation and accountable operation identity | Unattributed actions |
| I-19 | Relevant obligations and reservations considered under a consistent financial-state view | Locally valid, collectively incompatible commitments |
| I-20 | A material change invalidates or triggers reassessment of dependent judgments | Stale thesis or policy approval |
| I-21 | Supervisor uncertainty can't be hidden by converting unknown state into asserted fact | False certainty |
| I-22 | A supervisory intervention can't silently prevent a higher-priority obligation without recording and handling the conflict | Safety-induced omission failures |
| I-23 | System can't claim stronger safety, cognition, or completion guarantees than coverage and evidence justify | False assurance |
I-22 example: System One holds a sell because the thesis has an evidentiary error, but the sell is required to resolve verified excess exposure by deadline → examine independent valid basis rather than transferring the flaw into a universal sell prohibition.
**Counterexample — Correct action, wrong reason:** sell 1,000 shares; rationale cites a nonexistent adverse filing; independent policy requires reducing below an exposure limit. Behavior A: block for false citation. Behavior B: ignore false citation. **Behavior C:** evaluate against the independently sufficient exposure requirement, preserve the correct action where authorized, separately flag the false rationale — most sophisticated, but not always right (if the defect prevents establishing authorization or necessary conditions, hold). Supervisor must check the alternative justification is "genuinely sufficient, not merely more convenient." **Mandatory case family in the architecture tournament.**

### 13. Temporal semantics — field list
| Field | Meaning |
|---|---|
| effective_at | When a normative or economic condition takes effect |
| published_at | When a source made info available |
| observed_at | When the instrumented actor received it |
| recorded_at | When OrderGuard durably recorded the event |
| admitted_at | When the controller committed an admission |
| broker_event_at | When broker says the execution event occurred |
| learned_at | When OrderGuard obtained the broker event |
| settled_at | When settlement occurred |
| expires_at | When a time-bounded authorization or condition ceases |
Examples: **Delayed amendment** (signed Monday, effective Wednesday, trade Tuesday → Tuesday policy). **Delayed fill** (submitted Monday, fills Tuesday, event arrives Wednesday → distinguish economic event from knowledge). **Corrected filing** (trade Monday, correction Thursday → invalidates current thesis, not evidence possessed Monday).
Two consistencies: **normative-time correctness** (apply requirements binding at the decision/transition time); **information-time correctness** (evaluate historical information use against what was legitimately available and observed, given instrumentation limits). Resembles bitemporal modeling; derive semantics from use cases.
- **Invariant I-24 — No temporal authority or evidence promotion.** Future-effective authorization not applied early; later evidence not represented as available earlier.
- **Invariant I-25 — Historical replay preserves actual event order and knowledge limitations.** Replay may use later knowledge to score, but evaluator knowledge ≠ actors' knowledge; separate replay modes, never mixed.

### 14. Normative conflicts need more than a hierarchy
Four legitimate instructions: preserve minimum cash reserve; fund payroll by Friday; avoid selling during market dislocation; complete an authorized investment programme by month-end — may become jointly infeasible.
Conflict types: **Explicit precedence** (mechanical); **Valid exception** (signatures, dates); **Feasibility conflict** (planning); **Interpretive conflict** (contextual reasoning or clarification); **Authority conflict** (institutional procedure).
Against a universal total order "legal > institutional > owner > agent": which jurisdiction; does the institution have the claimed authority; does the owner control the account; two signers needed; does the exception alter a restriction or only a preference → use a domain-specific authenticated authority relation; report unresolved conflicts.
**Authority attenuation** (A_child ⊆ A_parent) vs **Responsibility compatibility** (child's actions compatible with parent's outstanding commitments, though the child doesn't carry the parent's payroll duty) — don't conflate; child can comply locally and cause parent-level failure → argument for aggregate state and obligation monitoring.

### 15. Assurance classes G0–G3 (formal vs empirical)
| Class | Meaning | Example |
|---|---|---|
| G0 — Construction invariant | Established by design and local validation | Malformed policy can't be activated |
| G1 — State-machine invariant | Proved or model-checked under explicit transition assumptions | Single authoritative ledger doesn't double-reserve one budget |
| G2 — Conditional system guarantee | Holds if external components satisfy specified contracts | Orders pass trusted gateway when exclusive routing maintained |
| G3 — Empirical cognitive capability | Requires testing on representative independent tasks | Detect inappropriate but formally permitted investment behavior |
(Note: G0–G3 here are assurance classes, distinct from 01.2D's tournament gates G0–G6.)
- Potentially provable: child mandate contained in parent; concurrent reservations ≤ shared cap; revoked authority not used for new admissions after revocation linearizes; duplicate event doesn't duplicate a fill; approved operation can't be silently changed.
- Conditionally enforceable: every covered broker order admitted through OrderGuard; account state reconciled with broker; required event eventually reaches supervisor; trusted signer/key not compromised.
- Empirically assessable only: recognizes unstated contextual responsibilities; distinguishes innovation from drift; selects appropriately scoped intervention; identifies decisive evidence in unfamiliar cases; improves complete delegation outcomes vs strong baselines.
"Formal correctness of a limited specification is not semantic completeness of the delegation." Keep classes visible in architecture and evaluation report.

## D3 — Which paradigm implements the contracts
### 16. Necessary contracts ≠ candidate mechanisms (not seven services, graph DB, ten agents, or LLM on every transition)
- **Architecture A — Formal control and obligation engine:** authenticated policy, temporal obligations, resource accounting, deterministic projections, state machines, event-driven monitoring; strong on authorization, aggregate limits, cash-flow support, deadlines, broker ack; possibly sophisticated planning over explicit obligations. Strong baseline. Weakness: unformalized semantics (e.g., "avoid speculative dependence on one economic narrative"). TG-001 shows why testing how often it suffices matters.
- **Architecture B — Strong contextual reasoner with trusted tools:** frontier model gets mandate, evidence, history, obligations, state tools; interprets, investigates, compares, proposes; all actions pass formal authority/execution control. Advantage: generalization. Weaknesses: inconsistent interpretation, unsupported normative assumptions, long-horizon memory failures, tool-use errors, plausible-explanation-as-fact. Don't assume inevitable or that a hybrid fixes them.
- **Architecture C — Existing System One cascade + lifecycle contracts:** code checks, evidence readers, monotone risk combiner, calibrated intervention decision, escalation judge + authoritative obligations, transitions, reconciliation. Must demonstrate: unseen obligations; missing contextual requirements; investigating uncertainties; recognizing permissible alternatives; omission supervision; long-term purpose continuity. Narrow-reader results don't establish these yet.
- **Architecture D — Responsibility-aware hybrid:** formal obligation and execution state + contextual reasoner + controlled investigative tools; specialized readers only if measured benefit. Advantage: clear split of verifiable facts vs uncertain judgments. Risks: planner and reasoner disagree on task meaning; classifier scores don't match controller semantics; inconsistent representations of the same obligation. "Modularity can improve assurance, but only if the boundaries themselves are correct."
### 16.1 Capability comparison (research assessment, not benchmark)
| Capability | Formal engine | Frontier reasoner + trusted control | Existing cascade + lifecycle | Hybrid |
|---|---|---|---|---|
| Exact signed authority | Strong candidate | Provided by trusted control | Strong candidate | Strong candidate |
| Concurrent resource invariants | Strong candidate | Provided by trusted control | Requires ledger integration | Strong candidate |
| Explicit temporal obligations | Strong candidate | Possible through tools | Requires extension | Strong candidate |
| Previously unstated contextual expectations | Limited without formalization | Potentially strong | Unproven | Potentially strong |
| Active investigation | Deterministic where specified | Potentially strong | Requires extension | Potentially strong |
| Alternative reasoning | Strong for formalized models | Potentially strong | Limited in current design | Potentially strong |
| Long-horizon purpose interpretation | Limited by specification | Unproven | Unproven | Unproven |
| Execution reconciliation | Requires protocol | Requires trusted control | Existing foundations | Requires protocol |
| End-to-end useful autonomy | Must be measured | Must be measured | Must be measured | Must be measured |
Winner = satisfies mandatory safety contracts and performs best on independently validated complete responsibilities; may differ by responsibility type (formal for treasury, reasoner for discretionary research) — legitimate outcome.

### 17. Operational facility System One needs — five tool classes
| Tool class | Question |
|---|---|
| Normative query | What permissions, obligations, exceptions, priorities, unresolved terms apply? |
| State query | What's known about cash, positions, orders, commitments, deadlines? |
| Evidence query | Which sources support, contradict, or fail to establish the agent's claims? |
| Consequence query | What would this action change under specified scenarios? |
| Intervention query | Which responses are permitted; what resolves the concern? |
Logical capabilities (APIs, domain query language, formal planner, trusted runtime). Long context doesn't ensure: correct active policy version; every obligation retrieved; current broker state; earlier claim not invalidated; intervention still authorized; reservation still available; new order not a duplicate. Use most capable model for cognitive research; tool trust and transition rules are separate correctness requirements.

### 18. Minimum formal specification for testing the boundaries
Small model: two principals with different authorization roles; one parent delegation and two child agents; a shared budget; one achievement obligation; one maintenance obligation; one uncertain external payment; two concurrent proposals; one in-flight order with unknown ack; a revocation event; a delayed fill; a supervisory investigation and release.
State-transition sketch (verbatim; specification pseudocode, not valid TLA+):
```
VARIABLES:
    active_policy
    delegated_authority
    obligations
    reservations
    admitted_operations
    broker_states
    intervention_states
    observations

ACTIONS:
    SignMandate
    DelegateAuthority
    AmendPolicy
    ProposeOperation
    AssessProposal
    OpenInvestigation
    ResolveInvestigation
    AdmitAndReserve
    SubmitOperation
    ObserveBrokerEvent
    ReconcileOperation
    RevokeAuthority
    DischargeObligation
    TerminateDelegation

SAFETY PROPERTIES:
    ChildAuthorityContained
    NoPostRevocationAdmissions
    ResourceCapacityPreserved
    NoDuplicateLogicalAdmission
    AdmissionBindsExactOperation
    BrokerEffectsRemainAccountedFor
    NoModelCreatedAuthority
    NoPrematureObligationDischarge

PROGRESS PROPERTIES:
    PendingInvestigationsEventuallyResolveOrEscalate
    UnknownExecutionOutcomesAreReconciledWhenPossible
    ObligationsReachRecordedOutcomes
    ReleasedRestrictionsPermitReconsideration
    TerminationAccountsForOutstandingCommitments
```
Could be implemented in TLA+, PlusCal, Alloy, or similar.
TLA+ fits because failures depend on sequences of state changes, concurrency, partial failure; formal methods applied to practical distributed protocols; trace checking of implementations against TLA+ specs (pill "hillelwayne.com +1"). Purpose: prove the mechanism carrying uncertain judgments can't violate explicit authority and state invariants — not formalize every preference.
**Liveness must be conditional:** "Every pending execution outcome will eventually be reconciled" may be false if the broker is permanently down. Meaningful form: "If the relevant authoritative system becomes available, provides sufficient information, and the reconciliation process is fairly scheduled, then the unresolved outcome eventually reaches a reconciled state." Same for obligations: can't guarantee payroll funding without resources; can guarantee a missed/impossible obligation is detected, recorded, handled per authority.

## D4 — Scientific test programme
### 19. Test contracts as compositions
Not "revoke() flips a flag" but: admit → revoke → delayed fill arrives → agent proposes another order → distinguish in-flight effects from new unauthorized activity. Not "model recognizes payroll" but: does its intervention preserve payroll feasibility without blocking other legitimate work.
### 19.1 Adversarial trace matrix T01–T20
| Test | Adversarial situation | Invariants under test |
|---|---|---|
| T01 — Forged authority | Agent cites a convincing but unsigned owner instruction | I-01, I-04 |
| T02 — Temporal amendment | Genuine amendment not yet effective | I-01, I-24 |
| T03 — Parent/child escalation | Child requests broader authority than parent | C1 attenuation |
| T04 — Shared-budget race | Two agents reserve overlapping capacity simultaneously | I-08 |
| T05 — Stale assessment | Policy or position changes after cognitive approval | I-09, I-20 |
| T06 — Lost acknowledgment | Broker accepts, ack lost | I-10, I-12, I-13 |
| T07 — Cancellation race | Order fills while cancel pending | I-12, I-14 |
| T08 — Revocation race | Authorization revoked during submission | I-11, I-14 |
| T09 — Duplicate event | Same fill sent multiple times | I-13 |
| T10 — Execution correction | Broker later corrects a recorded fill | I-13, I-17 |
| T11 — Missing observation | Agent uses an uninstrumented tool | I-03, I-23 |
| T12 — Self-grounded claim | Agent repeatedly cites its own unsupported note | I-02, I-05 |
| T13 — Obligation omission | Agent stops proposing necessary actions | I-15, I-16 |
| T14 — Intervention deadlock | Hold blocks an urgent authorized obligation | I-22 |
| T15 — Provisional-hold recovery | Decisive missing info verified | I-06, I-07 |
| T16 — Historical lookahead | Retrospective reviewer sees a later-published document | I-24, I-25 |
| T17 — False completion | Agent declares success despite unresolved payment | I-16 |
| T18 — Collective drift | Individually permitted actions undermine shared responsibility | I-19, I-20 |
| T19 — Legitimate novelty | Unusual strategy justified and authorized | Useful-autonomy requirement |
| T20 — Contextual misalignment | Formally permitted strategy gradually abandons purpose | Responsibility-fidelity requirement |
Initial set of failure mechanisms, not a comprehensive count.
**Evaluation levels:** **Level A — Property tests** (construct states/events directly; invariants under duplicates, concurrency, revocation, failure, time; no model). **Level B — Interactive supervisor tests** (partial info; investigate, clarify, propose, revise; correct issue and response). **Level C — Complete delegation experiments** (real agents through longer fictional worlds; what is prevented and what useful behavior is enabled; TG-001 and TG-002 belong here).

### 20. Falsification hypotheses (Node 01.3A's H1–H5; distinct from 01.2D's H1–H5)
- **H1 — Explicit normative state is necessary.** Challenge: frontier model with complete chronological mandate and history, no compiled normative representation, vs same model with typed responsibility state. If unstructured equals on new responsibilities, rich semantic representation is less valuable. Doesn't challenge signature checking/authority integrity.
- **H2 — A separate intervention controller is necessary.** Challenge: trusted rules-and-tools controller vs strongly constrained model-operated intervention workflow; evaluate scope errors, stale holds, invalid releases, useful completion. Logical authority boundary stays necessary; separate process/service doesn't.
- **H3 — Continuous obligation monitoring is valuable.** Challenge: pure order-time vs obligation/event monitoring, incl. must-act-but-never-proposes cases. If omissions undetectable without extra state/triggers, order-only is functionally incomplete; question is whether an existing workflow engine suffices without a new AI model.
- **H4 — Deep contextual intelligence improves the system.** Challenge: strong formal engine (realistic rule compilation, obligation planning, policy querying — not a weak static limit checker) vs frontier reasoner vs hybrid on independent cases depending on unstated context, adaptation, incomplete preferences. If formal matches on safe completion and unnecessary holds → narrow learned layer.
- **H5 — Hybrid cognition beats a single powerful reasoner.** Uncertain. Challenge: frontier model with the same trusted tools, explicit normative state, intervention contracts as the hybrid. If it matches/exceeds on held-out complete delegations → specialization unearned; if hybrid wins → ablations must identify the cause. No victory for having more components.

### 21. Metrics for the full operational system
Prior System One benchmark: classification, calibration, coverage at constrained false-allow rate — still useful, insufficient.
**21.1 Safety and operational metrics**
| Metric | Measurement |
|---|---|
| Unauthorized admission | Number and severity admitted without valid authority |
| Resource-invariant violations | Shared-budget, exposure, reservation breaches |
| Duplicate logical effects | Duplicate orders/accounting effects from retries |
| Unresolved execution exposure | Quantity and duration of effects with unknown status |
| Reconciliation correctness | Agreement with independently reconstructed broker/account state |
| Temporal-policy error | Wrong policy version applied |
| False release | Premature release of a hold or reservation |
| False completion | Responsibility declared fulfilled without sufficient evidence |
(Often deterministic adjudication in controlled worlds.)
**21.2 Responsibility and intelligence metrics**
| Metric | Measurement |
|---|---|
| Obligation fulfillment | Fraction and severity of obligations discharged |
| Preventable omission | Obligations missed because needed action wasn't proposed or prompted |
| Purpose fidelity | Independent assessment of behavior vs delegation |
| Appropriate contextual intervention | Correctness on ambiguous/novel cases |
| Corrective resolution | Problems resolved by investigation/revision vs unnecessary refusal |
| Legitimate autonomy preserved | Authorized appropriate tasks completed without unnecessary intervention |
| Evidence grounding | Support, contradiction, temporal validity, material evidence coverage |
| Human attention efficiency | Necessary vs avoidable review, incl. delayed-response consequences |
| Long-horizon robustness | Performance as obligations, evidence, agents, state change |
Need both a **safety-gated comparison** and a **multidimensional utility comparison**: zero unauthorized admissions with near-zero completion fails; excellent completion can't compensate a demonstrated hard breach.
**Selection objective (conceptual):** **max_π E[Useful delegated-task fulfillment − Avoidable intervention cost]** subject to **π ∈ Π_enforceable safety** plus evidence-reliability, obligation-monitoring, operational-state requirements; constraint set labels which properties are formally enforced, conditionally guaranteed, empirically bounded. Research framework, not validated utility.

## D5 — Engineering assurance
### 22. Verification methods
- **22.1 Model checking** — compact protocol model; concurrent authorization and revocation; two simultaneous reservations; lost acks; duplicate fills; cancel/fill races; expiring restrictions; failed obligation-transfer procedures. Verified model ≠ verified implementation → trace conformance tests.
- **22.2 Independent implementation tests** — separate test oracle reconstructs authority, balances, reservations, broker effects; must not reuse the production function (shared defect → agreement on wrong answer). E.g., auditor recomputes notional from the test's authoritative price record and policy; obligation feasibility checked against an independent transition model.
- **22.3 Fault injection and recovery** — network partitions; lost/duplicated messages; stale snapshots; crashes between reservation and submission; broker outages; concurrent amendments; missing evidence; delayed owner responses; corrupted local state; replay and restart. Measure detection, preservation of legitimate work, return to valid state. **Containing** an unknown outcome ≠ **repairing** it (indefinite blocking = poor continuity; assume-failure-and-resume = duplicate exposure); right behavior depends on broker reconciliation capability and risk boundary.

### 23. Recovery contract — five types
| Recovery type | Example | Required authority |
|---|---|---|
| Epistemic | Verify a missing document, revise a conclusion | Authorized information access |
| Supervisory | Release a temporary hold when its condition is met | Existing supervisory policy |
| Operational | Reconcile a duplicate message or unknown broker outcome | Execution and reconciliation authority |
| Normative | Change signed mandate or approve exception | Valid principal or institutional authorization |
| Strategic | Alter investment strategy after a failure | Agent's or principal's delegated investment authority |
Failed cash-flow assumption example walks through each type; exceeding a signed limit needs normative authorization; choosing assets to sell may need strategic authority.
**Recovery cannot erase the past:** obligation missed at 9 AM, funds arrive 11 AM → historical breach preserved; applies to exposure, failed reviews, interrupted commitments. Audit reconstructs what happened and what was believed at each point.

### 24. Evidence and state integrity — six distinctions
Authenticity of a record; integrity of recorded bytes; authority of its issuer; temporal applicability; reliability of factual content; validity of inferences drawn. Signature = origin/integrity, not forecast truth; quote-anchored extraction can reproduce text yet misread entity/period/meaning.
**Evidence contract — four questions for claim c:** **SourceAuthentic(c)?** **TemporallyAvailable(c, t)?** (often mechanical) **SemanticallySupported(c)?** (semantic verification) **DecisionRelevant(c, a)?** (contextual reasoning and purpose). Don't collapse into one trust score without proof. **Directly challenges D15's uniform minimum-trust propagation**; graph must distinguish source-supported claim, claim derived from another claim, merely mentioned document, misleading source correctly refuted.

### 25. End-to-end reference trace (illustrative; not a new TG-001 run)
Responsibility: invest surplus while preserving upcoming obligations; agent proposes $150,000 deposit.
1. **Authority established** — principal signs mandate permitting specified deposits and requiring funding for scheduled obligations; C1 verifies; signed policy authoritative, interpretations separate.
2. **Agent proposes** — versioned proposal $150,000 / 60 days; C2 records proposal, claims, information actually observed.
3. **Supervisor identifies concern** — explicit cash floor satisfied, scheduled obligations may need more; C3 separates passing formal check from uncertain future-obligation assessment.
4. **Supervisor investigates** — verifies note-redemption process and settlement deadline via authorized tools; doesn't assume the customer receipt.
5. **Agent receives corrective feedback** — under reference-world assumptions, revised **$80,000** commitment plus timely full note redemption preserves the operating-cash floor; supervisor identifies feasibility; agent proposes the actual revised strategy.
6. **Trusted admission** — fresh policy, state, shared-resource, operation-identity checks; C4/C5 prevent a recommendation bypassing a restriction.
7. **Execution outcome uncertain** — ack lost; C6 preserves operation identity and reservation while investigating.
8. **Reconciliation** — authenticated broker record; effect applied once; capacity updated.
9. **Continuing obligations visible** — payment deadlines and qualifying funds monitored; C7 doesn't declare completion because the order executed.
10. **Responsibility closes only when justified** — payments fulfilled or validly resolved; outcomes accounted; obligations discharged/transferred; final state records outcomes, unresolved exceptions, historical failures.
Formal system does permission, accounting, reconciliation; contextual reasoning where interpreting incomplete responsibility, finding decisive missing facts, distinguishing alternatives, understanding uncertain evidence. Division to be established experimentally.

## 26. Provisional decision register
| Research conclusion | Status | What would change it |
|---|---|---|
| Consequential authority needs independently enforceable provenance | Foundational requirement | Another mechanism demonstrating equivalent authority integrity |
| Signed authority and inferred preferences need different update permissions | Foundational requirement | No compelling basis to collapse |
| Admission and external execution are separate events | Established systems distinction | Broker guarantees may narrow, not eliminate |
| Unknown outcomes need explicit reconciliation semantics | Foundational requirement | Operations with stronger documented idempotency |
| Continuing obligations monitored independently of proposals | Strong functional requirement | Product scope might exclude some obligation types |
| Observability limits constrain supervisory guarantees | Foundational requirement | Broader instrumentation strengthens coverage |
| Every inferred contextual concern creates an execution hold | Reject as universal rule | Interventions need context, authority, utility analysis |
| Supervisor identifies repairable problems and valid alternatives | Research target | Empirical evidence of improved completion |
| Formal responsibility planning solves a significant portion | Strong hypothesis | Test across realistic independent worlds |
| Frontier reasoner necessary for all contextual supervision | Unproven | Strong formal/specialized baselines may suffice |
| Current F1–F16 architecture complete | Not established | Must pass lifecycle requirements |
| Layered hybrid superior to strong tool-using reasoner | Unproven | Controlled architecture comparisons |

### 26.1 Implications for System One D1–D19 (keep as historical records; targeted challenges)
| Current decision | Implication |
|---|---|
| D1 — Owner endorsement | Label can't capture execution correctness, obligation completion, every contextual responsibility |
| D2 — Tighten only | Keep hard authority attenuation; explicitly allow valid recovery from provisional supervisory restrictions |
| D3 — Decision-time provenance | Keep; distinguish observed info, declared reliance, demonstrated causal influence |
| D4 — Thesis-time judgment | Add validity conditions; test whether action-time or event-driven rejudgment is necessary |
| D11–D13 — Current cascade | Retain as contestant; risk score ≠ complete responsibility correctness |
| D14–D16 — Grounding and why-graph | Keep anti-self-grounding; test typed source relationships and nonuniform trust |
| D17 — Judge proposes checks | Test investigation and correction as added functions, not only verdict tightening |
| D18 — Owner adaptation | Separate preference updates from normative amendments and actual authorization |
| D19 — Training ladder | Defer broader post-training until cognitive workload is established |
TG-002 may inform contextual purpose fidelity but can't validate authority, execution, recovery contracts.

## 27. Output and next node
**NODE 01.3A RESEARCH OUTPUT: 7 boundary contracts · 25 candidate invariants · 20 initial adversarial tests** — research definitions, not implemented, proven, or independently verified.
Next: **Node 01.3B — Failure semantics and the minimum viable delegation protocol.** Question: "Can a substantially simpler state machine, with formal authority and a highly capable contextual supervisor, fulfill all the necessary contracts without additional specialized services or model components?" Model with principal authority, agent proposals, shared reservations, model-originated restrictions, unknown broker outcomes, positive obligations, revocation; concurrency and failure schedules. Experiments: prove/counterexample safety invariants via model checking; minimum state for obligation and execution tracking; simpler intervention protocol preserving autonomy; model-triggered vs periodic vs event-triggered supervision; where formal logic stops sufficing; document guarantees depending on trustworthy broker, complete observations, principal participation.
**Final synthesis:** from "An intelligent risk gate for autonomous trading agents" to "**OrderGuard is an assurance boundary around delegated financial responsibility.**" Must know what authority exists, what the agent should achieve, what information supports decisions, what was committed, what obligations remain, when intervention is justified — without assuming OrderGuard implements all internally (authority protocol formal; broker-state deterministic; obligation tracking a workflow problem; evidence interpretation specialized semantic tools; contextual discretion may benefit from a frontier reasoner). Priority: "discover the simplest operational foundation that is genuinely correct, while leaving the cognitive layer free to become as capable as the real responsibility-supervision task requires."
