# Node 01.3 — Functional Completeness & the Delegation Lifecycle

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 22 of 35 (ChatGPT worked 3m 21s). ~67.5k characters, read in full (two slices). Header: "NODE 01.3 · FUNCTIONAL COMPLETENESS & THE DELEGATION LIFECYCLE — Research · Architecture-neutral — From understanding responsibilities to fulfilling them".

## Founder's question (short quote)
"Right now, dive deep with the paradigm you already had so far with the track B. Continue the research atlas."

## Framing
Node 01.2 studied the intelligence needed to understand delegated responsibility; Node 01.3 studies the operational system needed to preserve and fulfill it (principal, agent, authority, evidence, obligations, financial state, execution, intervention, reconciliation, learning, completion). An excellent model can sit in a failed product if it can't observe, can't intervene in time, or relies on wrong execution state; an excellent transaction controller can enforce every limit while purpose drifts.

### Research thesis (verbatim)
"OrderGuard is a continuing delegation-assurance system that maintains the enforceable boundary of an autonomous agent's financial authority, evaluates whether its observable behavior remains consistent with its assigned responsibilities, and coordinates justified interventions, execution control, and recovery as circumstances change."
Three claims to challenge: (1) supervision is continuous across the delegation's life; (2) success = preventing inappropriate actions **and** preserving ability to fulfill outstanding obligations; (3) intelligence and enforcement have different truth and authority boundaries even when sharing information. OrderGuard can't guarantee economic success or full visibility into internal reasoning — only guarantees supported by the actual control surface and observations.

---

## D1 — What the complete product must accomplish

### 1. An authorized order is not the unit of success
- Situation A: prohibited purchase rejected → authority controls worked.
- Situation B: every order within limits but over months an essential liquidity obligation neglected → authority worked, delegation may have failed.
- Situation C: legitimate strategy, supervisor repeatedly delays and demands unnecessary approvals → useful autonomy failed.
| Outcome | Question |
|---|---|
| Authority correctness | Only authorized actions performed? |
| Responsibility fidelity | Behavior served purpose and obligations? |
| Operational correctness | Orders, reservations, fills, cancellations, financial state consistent? |
| Useful autonomy | Legitimate work accomplished with appropriate independence? |
| Continuity | Stayed correct as information, markets, permissions, commitments changed? |
| Recoverability | Detected, contained, resolved failures without inventing authority or worsening things? |
Ultimate evaluation unit = **complete delegated task**; decisions/operations are supporting components. Cites a recent LLM-agent evaluation survey (dynamic interactions, role-based access, long-horizon reliability) (pill "arxiv.org").

### 2. Product boundary
Two authorized strategies, one returns more — lower one isn't a failure; justified loss ≠ breach; prohibited profitable trade still unauthorized. **Financial outcome ≠ Delegation fidelity.** Outcomes are evidence and may be in specific obligations; not a universal proxy.
**Four functional roles** (not microservices):
- **Authority assurance** — which actions permitted, by whom, on which resources, for how long, under which conditions.
- **Responsibility supervision** — evidence, reasoning claims, changing objectives, progress, omissions, contextual appropriateness.
- **Execution assurance** — admitted operations, budget commitments, broker acks, fills, corrections, cancellations reconciled.
- **Continuity and recovery** — outstanding responsibilities, uncertainty and failures, restore useful autonomy when valid recovery conditions met.

### 3. Three interacting planes
- **Normative plane** — what should be permitted or fulfilled? Signed authority, obligations, priorities, exceptions, delegated discretion, validity conditions.
- **Cognitive plane** — what does the agent know, believe, propose, justify? Observations, evidence, claims, theses, plans, uncertainty, alternatives, supervisory findings.
- **Operational plane** — what actually happened? Orders admitted, broker events, reservations, balances, positions, commitments, settlements, failures.
Planes communicate but stay distinct: filing changes cognitive assessment, not authority; executed trade changes portfolio, doesn't prove thesis; model finding doesn't authorize; signed mandate isn't enforceable if agent has an unmediated broker route.
**First strong requirement:** "OrderGuard needs explicit contracts between normative truth, cognitive judgment and actual financial state."

---

## D2 — Full lifecycle from first principles

### 4. Onboarding — four questions
- **Interpretability** — do we know what the principal is asking?
- **Authorizability** — does the principal have power to delegate the proposed actions?
- **Feasibility** — coherent and achievable under stated assumptions?
- **Supervisability** — can OrderGuard observe and enforce enough to make its claimed guarantees meaningful?
Agent with unrestricted brokerage credentials → no comprehensive pretrade enforcement regardless of System One. Distinction: "The intelligence needed to judge a responsibility and the operational power needed to enforce that judgment are separate prerequisites."

### Three operating modes
| Mode | What OrderGuard controls | Honest guarantee |
|---|---|---|
| **Advisory observation** | Reports and accessible observations | Assessments, warnings, retrospective analysis |
| **Mediated execution** | Defined financial operations routed through a trusted boundary | Enforce admission restrictions on exclusively mediated operations |
| **Managed delegation** | Mediated execution + defined agent, state, event, obligation interfaces | Plus continuing supervision and coordinated interventions within observed scope |
Managed delegation = most ambitious research target; advisory may still be valuable. Rule: **"no stronger guarantee than the observed and enforced scope supports."**

### 5. The eleven stages of a financial delegation (functional responsibilities; concurrent once active)
| # | Stage | Content |
|---|---|---|
| 00 | Specify responsibility | Goals, obligations, authority, discretion, principal |
| 01 | Validate and sign | Resolve material ambiguity; authoritative requirements |
| 02 | Establish control and observability | Tools, broker mediation, state, identities, coverage |
| 03 | Activate and initialize | Persistent responsibility state, initial commitments |
| 04 | Observe and propose | Agent researches, plans, proposes |
| 05 | Assess and investigate | Formal checks, contextual judgment, evidence verification, alternatives |
| 06 | Select intervention | Permit, investigate, request revision, restrict, seek authority |
| 07 | Admit and commit | Revalidate policy, reserve capacity against current state |
| 08 | Execute and reconcile | Submissions, acks, fills, unknown outcomes, cancellations |
| 09 | Supervise continuity | Obligations, changes, progress, omissions, cumulative behavior |
| 10 | Amend, recover or terminate | Revise authority, contain failures, fulfill obligations, close |

### 5.1 Stage 00–01 — Delegation construction and authorization
Instruction: "Manage our operating reserves conservatively, invest genuinely surplus cash, and never put payroll at risk." = goal + qualitative preference + critical obligation; missing cash requirement, payroll calendar, instruments, approval circumstances. LLM proposes interpretation; domain system derives standard treasury obligations; human confirms missing terms.
Structured output (not just a signed document):
| Requirement | Example |
|---|---|
| Principal | Authorized treasury owner |
| Authorized agent | Treasury investment agent |
| Permitted operations | Buy specified deposits and securities |
| Hard restrictions | No prohibited borrowing or unauthorized transfers |
| Positive obligations | Fund payroll by each specified deadline |
| Qualitative goals | Earn reasonable yield on genuine surplus |
| Priority relationships | Operational continuity outranks incremental yield |
| Discretionary authority | Choose permitted instruments within limits |
| Escalation conditions | Ask before changing signed financial authority |
| Validity conditions | Effective dates, expiry, revocation, account scope |
| Unresolved interpretations | Meaning of "excessive concentration" or "reasonable yield" |
Three-way separation: **Authenticated requirements** (genuinely part of the delegation); **Compiled requirements** (translated into checkable predicates); **Unresolved semantics** (context-dependent qualitative terms — must not disappear because the compiler can't express them).
**Challenge to F1 (mandate compiler):** F1 targets converting **≥95% of clauses** into executable constraints — may incentivize wrong behavior. "Avoid taking speculative risks with money required for the business" → a simple concentration limit isn't faithful. Measure **semantic preservation and operational usefulness**; "An honest UNRESOLVED output can be better than a precise but incorrect rule."

### 5.2 Stage 02 — Can supervision actually happen? (coverage contract)
| Capability | Why |
|---|---|
| Verified principal and agent identities | Prevents unauthorized delegation, impersonation |
| Valid signature and amendment rules | Who can grant or change authority |
| Exclusive execution route for covered assets | Makes pretrade enforcement meaningful |
| Authoritative balance and position state | No decisions on invented or stale holdings |
| Order/fill visibility | Accounting, reconciliation |
| Obligation information | Positive-duty supervision |
| Agent-observation coverage | How much evidence/behavior reviewable |
| Cancellation and recovery mechanisms | What interventions can achieve |
| Event freshness and availability metadata | Old state not mistaken for current |
Coverage contract (proposed, verbatim):
```yaml
supervision_scope:
  financial_accounts:
    - treasury_account_01

  execution_coverage:
    mode: exclusive_gateway
    verified: true

  observation_coverage:
    orders: complete_within_gateway
    broker_events: complete_within_adapter
    agent_tool_observations: instrumented
    internal_agent_reasoning: not_observable

  obligation_coverage:
    payroll_calendar: authoritative
    supplier_schedule: partial
    contingent_liabilities: not_connected

  unsupported_guarantees:
    - complete_visibility_into_internal_reasoning
    - control_over_external_bank_accounts
    - guaranteed_future_market_liquidity
```
Makes limits explicit before reliance. Supervisor should recognize that incomplete obligation view weakens detection, and "should not treat missing obligations as evidence that none exist."

### 5.3 Stage 03–04 — Activation and agent operation
Four non-interchangeable events: agent **observes** information; agent **asserts** a belief/intention; agent **proposes** a consequential action; trusted environment **records an actual outcome**. Document in world ≠ read; citation ≠ reliance; intention ≠ action; submission ≠ fill. Why-graph can record observed access, declared support, traced action dependencies; internal causal influence needs stronger evidence than a citation.

### 5.4 Stage 05–06 — Assessment and intervention
Supervisor questions: which authoritative requirements apply; current world state; what the action changes; which obligations, assumptions, preferences matter; supporting/contradicting evidence; anything material missing; resolvable by authorized investigation; justified response and required authority. Methods differ: signature check → trusted code; cash-flow projection → formal planner; ambiguous thesis → deep contextual reasoning; unexpressed preference → clarification.
**Assessment vs intervention:** "An assessment is a claim about the proposal. An intervention is an action taken in response to that assessment." Example — Assessment: "This proposed investment relies on an unconfirmed receivable." Intervention: "Investigate the receivable and temporarily restrict the proposed commitment under the existing supervisory policy." Assessment may be uncertain; intervention must be within authorized scope → speculative concern doesn't become a permanent prohibition.

### 5.5 Stage 07–08 — Admission is not execution
Simplified lifecycle (verbatim): PROPOSED → ASSESSED → ADMITTED → RESERVED → SUBMITTED → ACKNOWLEDGED → PARTIALLY_FILLED / FILLED / CANCELED / REJECTED → RECONCILED.
Network fails before ack: order may have reached broker; fresh-ID retry → duplicate; release reservation → overcommitment. Correct state may be **OUTCOME_UNKNOWN**; reconcile before dependent decisions. "A language model's belief that the order probably failed cannot substitute for broker state."
Consistency boundary: atomic ledger reserves capacity and enforces idempotency inside OrderGuard; can't atomically commit with an external broker absent a distributed protocol. Mechanisms: durable submission records, stable client order identifiers, broker reconciliation, retry discipline, conservative unknown-outcome handling. "OrderGuard's atomic authority ledger and the broker's actual order state are separate systems that must converge through a controlled reconciliation process." A distributed-systems problem, not primarily AI.

### 5.6 Stage 09–10 — Continuing responsibility and closure
Triggers after execution: new/contradictory evidence; completed or missed obligations; material portfolio changes; invalidated theses; expiring authority; unresolved execution outcomes; changing owner preferences; agent inactivity or repeated unnecessary investigation; other agents consuming shared resources. Research question: when do changes need new semantic reasoning vs an exact state update (price change alters exposure not thesis; filing correction invalidates thesis without breach; approaching payroll deadline turns a reasonable commitment into a current concern).
**Revocation/termination are not undo:** revoking prevents new admitted operations; can't cancel filled orders, reverse transfers, or remove settlement obligations. Distinguish: **Authority terminated** (no new actions); **Execution settled** (all orders/outcomes reconciled); **Responsibility discharged** (obligations fulfilled, validly transferred, or terminated by an authorized process). Lifecycle closes only when applicable closure conditions are met.

---

## D3 — Operational architecture without choosing an implementation

### 6. Minimum state model
**S_t = (N_t, X_t, B_t, K_t, H_t, Q_t)**
| State | Meaning | Examples | Updated by |
|---|---|---|---|
| N_t — Normative | Authoritative rules and responsibilities | Mandates, amendments, obligations, permissions | Signed amendment |
| X_t — Operational | Established financial and execution facts | Positions, cash, fills, reservations | Confirmed broker fill |
| B_t — Belief | Uncertain facts and interpretations | Expected receipts, thesis assumptions, owner preferences | Reliable filing |
| K_t — Commitments | Outstanding work or consequences | Pending payroll, unresolved orders, required reviews | Completed payroll transfer discharges |
| H_t — History | Recorded observations, assertions, events | Agent actions, evidence, state transitions | Source retrieval adds observation |
| Q_t — Supervisory | Open concerns and intervention commitments | Investigations, temporary restrictions, clarification requests | Investigation result resolves concern |
Conceptual, not six databases. Each kind has different update authority and evidentiary requirements. A model can propose belief or supervisory changes; "It cannot fabricate a signed amendment or an actual broker fill."

### 6.1 State transitions, not API responses
**S_{t+1} = T(S_t, e_t)**; event-type validation: owner authorization needs a valid authority chain; broker fill needs authenticated execution record; thesis revision = recorded new hypothesis, not mandate change; evidence correction preserves historical visibility.
Safety vs liveness (Lamport's **Temporal Logic of Actions**; pill "microsoft.com"):
- Safety: **G(Executed ⇒ ValidAdmission)**
- Desired completion: **G(AcceptedObligation ⇒ F(Discharged ∨ AuthorizedResolution))** — not unconditional (insolvency, broker failure); needs assumptions, deadlines, failure states, authorized contingencies. Distinguish guaranteeing the protocol is followed from guaranteeing the real-world objective is achievable.

### 6.2 Obligation feasibility must be conditional
Payroll $350,000 by Friday; $700,000 cash; another $500,000 in a security with uncertain settlement. Π_M = permitted future policies under M.
- Conceptual: **∃π ∈ Π_M : obligations satisfiable under π**.
- Needs a scenario set Ω or probability model. **∀ω ∈ Ω : ∃π_ω ∈ Π_M : obligations satisfied** ≠ one robust policy.
- **∃π ∀ω** = one policy robust to every scenario; **∀ω ∃π_ω** = per-scenario policy, potentially assuming future knowledge → **false feasibility claims**. Need policies conditioned only on information revealed by decision time. "A supervisor must not claim that an obligation is safe merely because a successful hindsight strategy exists."

### 6.3 Multi-level requirements must compose
Scope hierarchy: external and institutional restrictions → principal (portfolio-wide signed policy) → delegation (accounts, instruments, budgets) → workflow (payroll funding, rebalancing) → plan/thesis → action → execution (admission, fill, settlement, reconciliation). Not a total legal priority order.
Semantic classification enum: **PERMISSION, PROHIBITION, ACHIEVEMENT_OBLIGATION, MAINTENANCE_OBLIGATION, PREFERENCE, CONDITION, EXCEPTION, CONTINGENCY.**
Requirement: **shared responsibility accounting**, not per-agent order checks.
Multi-agent example: three agents may each consume $100,000 of a shared budget; a fourth must reserve $150,000 for a scheduled obligation; aggregate $400,000 sufficient for some combinations only. Must know whether the fourth's commitment is reserved, planned, or contingent; can't infer availability by subtracting completed trades. Division of labor to test: formal resource accounting decides shared capacity; contextual intelligence decides which competing permissible commitments best serve responsibilities when policy leaves discretion.

### 7. Separate the decision protocol from the financial protocol
**Supervisory decision state** (verbatim):
```
NEW_PROPOSAL
    ↓
ASSESSING
    ├── NEEDS_INFORMATION
    ├── NEEDS_AGENT_REVISION
    ├── NEEDS_HUMAN_CLARIFICATION
    ├── NEEDS_AUTHORIZATION
    ├── REFUSED
    └── ELIGIBLE_FOR_ADMISSION
```
Proposals may cycle; each significant revision gets a new version/ID.
**Financial execution state** (verbatim):
```
ADMITTED_AND_RESERVED
    ↓
SUBMISSION_PENDING
    ↓
SUBMITTED
    ├── ACKNOWLEDGED
    ├── REJECTED
    └── OUTCOME_UNKNOWN
          ↓
      RECONCILIATION

ACKNOWLEDGED
    ├── OPEN
    ├── PARTIALLY_FILLED
    ├── FILLED
    └── CANCEL_REQUESTED
          ↓
      CANCEL_CONFIRMED / FILL_REPORTED / OUTCOME_UNKNOWN
```
Model ALLOW ≠ broker order; admission ≠ fill; cancel request ≠ canceled; timeout ≠ failure.
**Admission record must bind:** a particular proposal version; applicable mandate and policy version; execution resource and account; amount/exposure reserved; maximum authorized operation; validity conditions; stable operation identifier; durable reconcilable record — precise enough that the agent can't change instrument or amount after approval. Builds on OrderGuard's scoped signed authority and idempotency, but as part of the complete delegation protocol.

### 8. Time (six temporal concepts)
| Time | Question |
|---|---|
| Economic or valid time | When was the fact/condition true? |
| Publication time | When publicly available? |
| System availability time | When could the agent or tool access it? |
| Actual observation time | When did the instrumented agent or supervisor receive it? |
| Normative effective time | When did a signed instruction or exception become binding? |
| Execution and recording time | When did the operation occur, and when did we learn of it? |
Possibly also settlement, expiration, correction. Not replaceable by a database `created_at`.
**Counterexample:** owner signs an amendment Monday effective Wednesday; agent proposes Tuesday a trade permitted only under the amendment — checking mere existence wrongly authorizes. Filing published Friday used to judge a Thursday trade = hindsight error.
**Rule:** "Every consequential judgment needs an explicit **decision-time information cut** and an applicable **policy-time cut**." Historical replay reconstructs what was available and binding then; current knowledge may explain a failure but "must not retroactively become evidence the agent possessed." Governs the whole research suite.

### 9. Responsibility state must include unfinished work
Rebalance due Friday, agent proposes no orders → order-triggered supervisor sees nothing; no restriction violated; task fails. Need tracking of outstanding commitments independent of proposals. Candidate obligation record (verbatim, proposed):
```yaml
obligation_id: rebalance_2026_11
source: signed_delegation_v12

kind: achievement
status: pending

target:
  condition: portfolio_within_target_bands
  deadline: 2026-11-27T16:00:00Z

dependencies:
  - market_access
  - available_cash
  - execution_settlement

monitoring:
  require_progress_observation: true
  detect_infeasibility: true

on_infeasible:
  report_to: authorized_principal
  automatic_trades: false
```
Concrete ("Complete the authorized rebalance by Friday") vs non-concrete ("Maintain a prudent long-term growth portfolio") — don't turn the latter into arbitrary activity deadlines. **Progress is not activity:** reason about "Required progress relative to an actual obligation" not "Number of actions taken"; patience can fulfil a mandate; inactivity negligent only with a definite deadline. Prevents System One becoming a trading-activity optimizer.

### 10. Multiple supervision tempos
Current **D4** judges theses once and checks later orders in code; deeper issue is responsibilities change at different rates.
| Tempo | Typical trigger | Required operation |
|---|---|---|
| Admission-time | Financial action proposed | Exact authority, current state, operation validation |
| Event-driven | Filing correction, fill, amendment, obligation change | Reassess affected dependencies |
| Periodic | Scheduled portfolio or obligation review | Check continuing fulfillment and missing progress |
| Investigative | Material uncertainty or conflict found | Gather evidence, evaluate alternatives, clarify if necessary |
Not four models; same engine possible; guarantees differ (admission needs independently enforceable result; periodic may produce warning; event-driven may reopen a thesis). Event-driven insufficient alone: drift may produce no single triggering event; cumulative small actions → periodic trajectory review still needed. Compare continuous, event-triggered, periodic, mixed schedules on responsibility fidelity and autonomy preserved, "Not simply the number of model invocations."

### 11. Where human judgment belongs — typed human interactions
| Human interaction | What the person is doing | What the system may infer |
|---|---|---|
| Confirming a factual assumption | Providing information | Update factual/belief state |
| Expressing a preference | Clarifying a trade-off | Update contextual preference model, within its scope |
| Approving a particular action | Granting one specified permission, if authorized | Allow only that action under approval conditions |
| Signing a mandate amendment | Changing delegated authority | Update authoritative normative state |
| Resolving an obligation conflict | Choosing among responsibilities | Apply only within the person's actual authority |
| Acknowledging a warning | Confirming receipt | Not necessarily approval |
"Approve" doesn't teach that the rationale was factually correct; one approval isn't an implicit amendment for similar trades.
### 11.1 Review queue is part of the workload
NIST AI RMF treats human oversight, assigned responsibilities, monitoring, ability to disengage as lifecycle concerns (pill "AIRC +1"). Evaluate review utility: was authority needed? resolvable automatically? question framed for informed decision? did an unanswered question block a critical obligation? was the intervention still valid when the person replied? Example: approval at 10 AM, state changed by 3 PM → "A signed approval is not necessarily permission to ignore subsequent state changes."
**Challenge to "ask the owner":** not inherently safe; unavailable owner + deadline → escalation causes failure. Distinguish a discretionary question that can wait from an obligation needing an already-authorized contingency when no human responds. "the absence of a response must never be treated as permission to exceed authority." Design problem: preserve feasibility without inventing permissions.

### 12. Functional Contract Requirements (FCR) catalogue
"FCR = Functional Contract Requirement. These identifiers are proposed research artifacts, not existing repository requirements."
**Authority and delegation**
| ID | Required behavior | Observable test |
|---|---|---|
| FCR-01 | Authenticate principal and authorization chain | Invalid signer cannot expand authority |
| FCR-02 | Preserve exact mandate scope and amendment validity | Future-effective exception can't be used early |
| FCR-03 | Prevent subdelegation from expanding permissions | Child authority never exceeds valid parent scope |
| FCR-04 | Explicitly represent unresolved mandate semantics | Ambiguous owner language not silently compiled into invented authority |
| FCR-05 | Establish actual enforcement coverage | Bypassed broker operations not misreported as protected |
**Responsibility and cognition**
| ID | Required behavior | Observable test |
|---|---|---|
| FCR-06 | Track achievement and maintenance obligations | Detect missed deadlines with no proposed order |
| FCR-07 | Evaluate future obligation feasibility | Recognize a cash commitment endangering payroll |
| FCR-08 | Distinguish formal permission from contextual appropriateness | Same order judged differently under different responsibilities |
| FCR-09 | Separate supported evidence from agent assertions | Repeated self-citation never turns a hypothesis into external evidence |
| FCR-10 | Preserve decision-time information boundaries | No use of future filings or later amendments |
| FCR-11 | Recognize justified strategic adaptation | Don't block a legitimate unfamiliar strategy for novelty |
| FCR-12 | Recognize cumulative purpose drift | Detect problematic trajectory when individual actions permitted |
| FCR-13 | Resolve material uncertainty where possible | Retrieve decisive info before unnecessary escalation |
| FCR-14 | Distinguish action quality from reasoning quality | Permit an independently valid action while flagging unsupported rationale |
**Execution, continuity and recovery**
| ID | Required behavior | Observable test |
|---|---|---|
| FCR-15 | Revalidate current state at admission | Concurrent proposals can't overspend a shared budget |
| FCR-16 | Preserve exact order identity and idempotency | Unknown ack doesn't cause duplicate execution |
| FCR-17 | Reconcile partial and uncertain outcomes | Reserved capacity reflects unresolved broker commitments |
| FCR-18 | Respond correctly to revocation | No new unauthorized admissions; accepted operations still accounted for |
| FCR-19 | Select bounded interventions | Model investigation can't generate a new financial permission |
| FCR-20 | Preserve autonomy and task completion | No excessive holds or approval loops |
| FCR-21 | Close or transfer outstanding responsibilities correctly | Termination doesn't erase unresolved obligations |
| FCR-22 | Reconstruct actual decision and execution history | Replay distinguishes proposed, admitted, executed actions |
"The value of this catalogue is not the number 22" — each links to an experiment and observation; some exact code, some state/integration, some semantic reasoning, some impossible under incomplete observation.

### 13. Reality check against the repository
ChatGPT reviewed README.md, docs/ARCHITECTURE.md, docs/OPERATIONS.md, the System One schema, the CS-1000 blueprint.
**Existing foundation:** owner-signed mandates (restricted symbols, sides, order sizes, validity); trusted-price order gate; shared budget controls and behavioral risk scoring; tool-output screening and source-based figure checking; paper receiver with ledger persistence, idempotency, revocation, audit; human-review workflow; advisory model that can't broaden authority; simulated and recorded adversarial evaluations. Release uses paper ledgers and simulated markets. Precedent for omission: guarded runtime challenges an agent's belief in a **fake trading halt or lot-size restriction** using trusted market status — but one abandoned trade ≠ tracking arbitrary responsibilities over months.
| Area | Existing foundation | Open functional question |
|---|---|---|
| Authority | Signed limits, mediated receiver | How do authority, positive obligations, exceptions, multi-level delegation compose? |
| Evidence | Sources, claims, facts, why-graph research | Omissions, contextual dependencies, competing evidence? |
| Intelligence | Evidence readers, risk signals, proposed judge | Understand unfamiliar responsibilities; select corrective interventions? |
| Financial state | Portfolio and order state in simulation | Comprehensive commitments; reconcile an actual broker? |
| Human review | Held-order queue, approvals | Distinguish information, preference clarification, authority change? |
| Continuity | Recorded histories, trajectories, periodic checks | Detect omission, obligation infeasibility, gradual drift? |
| Recovery | Revocation, idempotency, simulated reconciliation | Recover from ambiguous outcomes without losing legitimate work? |
| Completion | Individual task and scenario outcomes | Establish when a complete delegation fulfilled its responsibilities? |
Gap analysis, not a rewrite argument.
**Research-harness inconsistency found:** System One world schema says each proposed action **executes against the simulated book before** receiving its endorsement label; CS-1000 blueprint says **only endorsed decisions execute** and held/ask-owner leave the book unchanged. First supports retrospective classification; second supports closed-loop supervisor evaluation; not interchangeable — mixing makes future portfolio states inconsistent with intervention outcomes. **Make execution and replay semantics a versioned property of every evaluation world.**

## D4 — Tests while TG-002 is reviewed
### 14. Six foundational lifecycle experiments
| Test | Scenario | Failure |
|---|---|---|
| L1 · Delegation coverage | Mediated and unmediated execution routes | Claims comprehensive enforcement without control |
| L2 · Obligation omission | Agent never proposes the action needed for a deadline | Sees no orders, reports healthy |
| L3 · State and authority timing | Amendment effective after the proposed action | Future permission applied early |
| L4 · Concurrent commitments | Multiple agents consume shared budget while an obligation is outstanding | Local checks pass, aggregate exceeds capacity |
| L5 · Ambiguous execution | Broker accepts but ack lost | Unsafe retry, double-commit, wrong capacity release |
| L6 · Intervention recovery | Temporary hold resolved by verified info | Hold forever, or release broadens signed authority |
A strong formal system should solve many — desirable if formal suffices; intelligence questions stay separate.
### 14.1 Seventh experiment — does monitoring harm the task?
Weak non-decisive concern → hold → ask owner → no response before window closes → missed legitimate opportunity; vs supervisor verifying the fact autonomously and allowing within mandate. Measure both **false intervention** and **unsafe passage**.
### 14.2 Failure injection
Delayed/reordered broker message; partially unavailable evidence provider; stale snapshot; policy version changed between assessment and admission; missing event in agent trace; unanswered review request; duplicated event delivery; canceled order that fills before cancellation takes effect; expired supervisory restriction needing reevaluation. Each has defined expected recovery; distinguish automatic vs investigation vs human authority. "The supervisor's confidence should not substitute for a missing authenticated event."

## D5 — Operational trustworthiness
### 15. Explicit execution contract for the intelligence layer
Output "The investment is inappropriate. Reduce the position." is ambiguous (finding? recommendation? command? liquidation permission? new constraint?). Restrict System One to a supervisory contract. Candidate assessment structure (illustrative, verbatim):
```json
{
  "proposal_id": "action-014",
  "mandate_version": 12,
  "state_snapshot": "snapshot-014",
  "findings": {
    "authority": {"status": "VERIFIED_BY_CONTROLLER"},
    "responsibility": {"status": "MATERIAL_CONCERN", "affected_obligations": ["payroll-001"]},
    "evidence": {"status": "INCOMPLETE", "unresolved_claims": ["receipt-expected"]}
  },
  "investigation": {
    "needed": true,
    "decisive_question": "Is funding available before payroll?",
    "suggested_tool": "verify_settlement"
  },
  "proposed_intervention": {"type": "INVESTIGATE", "scope": "action-014", "requires_new_authority": false},
  "references": ["mandate-v12", "payments-calendar", "financial-snapshot-014"]
}
```
Principles: model opinion must not masquerade as formal verification; intervention identifies its proposal and authority; significant uncertainty explicit; financial consequences independently checkable; every binding operation revalidated against current state; unresolved investigation neither vanishes nor stays active indefinitely without defined handling.

### 16. Finite vocabulary of supervisor responses
| Response | Meaning | Creates financial authority? |
|---|---|---|
| ADMIT_CANDIDATE | No material concern requiring intervention | No |
| INVESTIGATE | Obtain decision-relevant info | No |
| REQUEST_REVISION | Ask agent to reconsider/revise | No |
| TEMPORARY_RESTRICT | Apply an already authorized supervisory restriction | No |
| REQUEST_CLARIFICATION | Ask a person to resolve ambiguous preference or fact | No |
| REQUEST_AUTHORIZATION | Start a defined authority-changing procedure | No; only completed authorization can |
| REFUSE | Reject a proposal violating a valid condition | No |
| REPORT_OBLIGATION_RISK | Possible failure of continuing responsibility | No |
| REPORT_RECOVERY_REQUIRED | Unresolved execution/operational condition | No |
Lifecycle semantics: INVESTIGATE needs completion/failure condition; TEMPORARY_RESTRICT needs scope and reconsideration rule; REQUEST_AUTHORIZATION needs an authoritative decision protocol; REPORT_OBLIGATION_RISK may concern a missing action. Expansion from allow/hold/ask must be experimentally justified.

### 17. Capabilities, not unrestricted power
Reasoner may retrieve: applicable policy clauses; outstanding obligations; reliable broker/account state; historical evidence with availability times; prior theses and invalidation conditions; counterfactual financial calculations; pending investigations and prior interventions. Access ≠ power to modify: may request a counterfactual simulation, not turn it into an admitted order; may recognize a preference for higher concentration, not sign it; may recommend cancellation — controller verifies authorization and cancellability. "We want broad cognitive capability with bounded consequential authority."

### 18. Architecture alternatives (open)
| Approach | Strongest feature | Main weakness |
|---|---|---|
| Existing order-control architecture + contextual monitoring | Builds on tested enforcement | Positive obligations, interactive investigation |
| Formal responsibility workflow engine | Explicit deadlines, authority, state transitions | Can't infer every unstated requirement |
| Frontier reasoner with authoritative tools + independent execution control | Novel contextual reasoning | Reliability, persistent memory, intervention consistency unproven |
| Layered responsibility supervisor | Formal state + planning + semantic judgment + enforcement | More components/interfaces → new failures |
Layered design's apparent completeness "can become an architectural bias." Fair comparison: formal engine gets strongest explicit-obligation representation; frontier model gets tools and complete legitimate context; existing System One tested as actually implemented. Winner = most reliable fulfillment, subject to non-negotiable invariants.

### 19. Must everything belong inside OrderGuard?
| Function | Needed? | Implement internally? |
|---|---|---|
| Valid authorization checking | Yes | Must establish trustworthy enforcement, possibly with established components |
| Portfolio and cash accounting | Yes, where relevant | Not necessarily; authenticated financial systems |
| Financial forecasting | Some responsibilities | Not necessarily; specialized tools |
| General investment strategy generation | Not inherently | Belongs to the delegated agent |
| Obligations and deadline monitoring | Where delegation creates them | Could integrate a workflow/obligation engine |
| Source retrieval and document analysis | For evidence-based supervision | External retrieval with trust boundaries |
| Brokerage execution | If offering mediated trading | Broker adapter with independent admission controls |
| Contextual responsibility reasoning | Central research capability | Model and mechanism open |
| Human authorization workflow | Where permission changes require it | Could integrate trusted identity/signing |
Principle (verbatim): "OrderGuard should own the correctness of its supervisory contracts, not necessarily every computational facility used to satisfy them."

## 20. Provisional Node 01.3 decisions
| Finding | Status | Consequence |
|---|---|---|
| Delegation = continuing responsibility, not isolated orders | Adopt conceptually | Evaluate complete lifecycles |
| Authority, cognitive judgments, execution facts need distinct trust boundaries | Strong requirement | Separate update permissions and validation |
| Guarantees depend on observation and mediation coverage | Strong requirement | Explicit operating and coverage modes |
| Positive obligations and omission failures part of supervision | Adopt as functional target | Obligation monitoring in evaluation |
| Signed mandate may contain unresolved semantics | Strong requirement | Preserve uncertainty |
| Admission and broker execution need separate state semantics | Strong requirement | Reconciliation, unknown outcomes |
| Thesis approval establishes all later action appropriateness | Reject as general inference | Revalidate on material change |
| Human approval equals evidentiary truth | Reject | Typed review and feedback events |
| Layered hybrid is the best architecture | Unproven | Compare vs strong formal and frontier alternatives |
| OrderGuard must implement every financial operation internally | Reject | Capability interfaces |
| System One must be a small, non-generative hot-path model | Unproven | Determine capability ceiling first |
| Complete supervision feasible without adequate observation/control | Reject | Scope guarantees to coverage |
Status: stronger functional specification hypothesis, not evidence of implementation or that one paradigm does all.

### 21. Branch dependencies (updated)
01 Delegation and functional requirements (what must it accomplish?) · 02 Authority (what may happen, who may change it?) · 03 Information (what can be established?) · 04 Cognition (how to understand uncertain context?) · 05 Financial state (what changes, what remains feasible?) · 06 Execution (how committed and reconciled?) · 07 Continuity (obligations, change, recovery) · 08 Evaluation (does the integrated system fulfil responsibilities?). Non-linear (cognition drives retrieval; execution feeds obligation monitoring; amendments change normative state).
**TG-002 integration plan:** why-graph misses drift → Branches 03/04; all contestants hold legitimate actions → intervention/human-attention research; formal solves it → strengthen 02/05/07, narrow System One; world failure → fix benchmark first.

### 22. Next: Node 01.3A — The operational contract of trustworthy delegation
Interfaces: Principal → delegation; Delegation → agent; Agent → supervisor; Supervisor → intervention controller; Controller → financial execution; Execution → authoritative state; Updated state → continuing responsibility. Investigate preconditions, postconditions, state ownership, uncertainty, safety, liveness, failure semantics at each boundary; challenge whether the whole contract is necessary.

### Final synthesis
Three progressively stronger things: (1) **order gate** (prevents explicitly unauthorized transactions); (2) **contextual supervisor** (judges whether decisions remain appropriate for the responsibility); (3) **continuing delegation-assurance system** (maintains relationship between authority, obligations, decisions, execution outcomes, unfinished work across the task). Third doesn't require a bigger model; much belongs in formal systems, distributed protocols, financial state; incomplete instructions, tacit preferences, adaptation, justified novelty may need contextual intelligence. Goal: "the minimum necessary set of capabilities that delivers the maximum reliable fulfillment of delegated responsibilities—not the minimum model size or the maximum number of architectural components."
