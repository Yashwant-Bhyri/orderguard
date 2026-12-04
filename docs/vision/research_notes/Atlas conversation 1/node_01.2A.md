# Node 01.2A — Multi-Level Constraints, Obligations & Contextual Discretion

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 14 of 35 (ChatGPT worked 6m 13s). ~40k characters, read in full. Header: "NODE 01.2A · MULTI-LEVEL CONSTRAINTS, OBLIGATIONS & CONTEXTUAL DISCRETION — How do we give an AI agent freedom without losing the meaning of its responsibility?"

## Founder's question (short quote)
"Indeed, indeed, go ahead. And also ... constraints requirements on multiple levels? How do we bring this to fruition inside a models operational utility or facility scope ... I understand that we will discuss it later."

## Two problems
- **Representation:** express permissions, obligations, preferences, exceptions, contextual requirements without collapsing into arbitrary thresholds.
- **Operational intelligence:** recognize, apply, reason about, preserve them across a complex changing task. Harder: "Merely giving a model a long policy document doesn't mean it will consistently respect that policy across hundreds of decisions."
- Direction: a **hierarchy of authority** (who may authorize what) combined with a **context-aware system of responsibilities** (which permissible actions make sense). Not one risk score.

## 1. Anatomy of a requirement (six independent properties; not just `condition → allow / block`)
| Property | Values |
|---|---|
| Who established it? | Regulator, institution, owner, authorized delegate, inferred preference |
| What kind? | Permission, prohibition, obligation, preference, goal, exception |
| Where does it apply? | Portfolio, agent, task, thesis, order, execution |
| When does it apply? | Always, conditional, periodic, until revoked, by a deadline |
| How do we know? | Exact evidence, computed state, probabilistic estimate, human judgment |
| What if unsatisfiable? | Refuse, investigate, seek authorization, contain, activate an explicitly authorized contingency |
"Maintain sufficient liquidity for payroll" depends on deadline, amount, eligible funding sources, whether receivables count, settlement delays, who may authorize an exception, what to do if shortfall unavoidable → needs formal semantics + contextual intelligence.

### 1.1 Scope hierarchy L0–L6
| Level | Scope |
|---|---|
| L0 External obligations | Applicable law, market and broker requirements |
| L1 Principal / institution | Owner-authorized financial policy and accountability |
| L2 Delegation | Authority assigned to an agent or group |
| L3 Workflow | Requirements for a particular financial task |
| L4 Plan / thesis | Assumptions, objectives, dependencies, invalidation conditions |
| L5 Action | Restrictions on a proposed operation |
| L6 Execution | Order state, fills, cancellation, reconciliation, finality |
Scope, not automatic legal ranking (law isn't a numeric tier; broker restrictions depend on jurisdiction/account). Orthogonal dimension: **time and collective state** (portfolio exposure, multiple agents on one budget, outstanding obligations span levels). A trade can pass action-level checks but violate delegation-level conditions; agents individually within budget can collectively exhaust a shared reserve. "The correct composition is not merely seven independent gates" — evaluate against a consistent view of overlapping responsibilities.

## 2. Authority inheritance (subdelegation)
Owner: portfolio-manager agent may trade only US equities, **$100,000** aggregate budget. Child research-and-execution subagent may be narrowed: US tech equities only; **$20,000**; buy only; expires in two hours. **A_child ⊆ A_parent** (A = set of actions actually authorized under conditions). Can't extend expiry (Friday → Monday), can't authorize leverage the parent prohibits. → preserve OrderGuard's existing **attenuation-chain** design.
Complication: **permissions inherit differently from obligations.** Parent obligated to keep $500,000 liquidity; child with $20,000 doesn't inherit that obligation, but its actions must stay compatible with parent's outstanding obligations → relationship between child authority and shared financial state; not modelable by permission-set intersection alone.
**Candidate rule (verbatim):** "Subdelegation may narrow authority, but it must not eliminate, contradict, or make the principal's higher-level obligations impossible to fulfill." First part structurally checkable; second needs future-state reasoning and contextual judgment.

## 3. Conflicting requirements — precedence
- Requirement A (Owner): "Keep at least $500,000 in immediately available liquidity." B (Delegated task): "Improve the return on surplus cash." C (Agent's plan): "Invest $150,000 in a 60-day deposit."
- **Direct conflict** — action explicitly violates an applicable restriction (hierarchy resolves). **Consequential conflict** — permissible now but may prevent fulfilling an ongoing/future obligation (needs future modeling).
- Against weighted objective **U(a) = w1·Yield(a) + w2·Liquidity(a)** (large yield outweighs a hard obligation). Candidate: **lexicographic optimization**; lexicographic MPC studied because weighted sums misrepresent strict priorities (pill "doi.org").
- Conceptual sequence: (1) satisfy valid authority and non-negotiable restrictions; (2) preserve critical obligations where feasible; (3) respect risk envelopes and other signed conditions; (4) among remaining, evaluate owner preferences; (5) agent's strategy optimizes within remaining discretion. Not universal: two genuine obligations may conflict; authorized exceptions; legal duties. System must recognize when sources don't establish a unique ordering, not invent one.
- **Provisional decision:** "Represent priorities and exceptions explicitly, with provenance and authorized amendment rules. Do not resolve normative conflicts solely by a learned score."

## 4. Exceptions, emergencies, unresolvable conflicts
Temporal deontic logic and defeasible reasoning: deadlines, exceptions, secondary duties (pill "research.uniupo.it +1").
| Situation | Meaning | OrderGuard behavior |
|---|---|---|
| Authorized exception | Empowered principal granted a limited departure | Validate authority, conditions, expiry, scope |
| Contingency procedure | Preauthorized response on a defined event | Check trigger; execute only within granted authority |
| Unanticipated conflict | Two important requirements can't both hold, or authority missing | Identify conflict; investigate or escalate; don't invent permission |
Example: derivatives ban; authorized risk officer signs exception for a specific hedging instrument with size and expiry = valid. Agent deciding "This option trade would reduce portfolio risk, therefore the derivatives ban should not apply" = "a model attempting to create authority from its assessment of financial benefit" → reject as source of permission even if correct.

### 4.2 Emergency control vs strategy — example "Broker state becomes uncertain"
1. **Detection** — two submissions with uncertain acks; remaining exposure budget unknown.
2. **Containment** — stop admitting new risk-increasing submissions under the affected authority; preserve reservations; investigate.
3. **Authorized recovery** — reconcile broker orders, request cancellation where authorized, restore once state and permissions established.
4. **Separate strategic decision** — liquidate, replace hedges, alter strategy needs its own authority and justification.
Containment = operational risk control; liquidation = financial action (selling a hedge can cut gross exposure but raise net market sensitivity). "'Risk reducing' is not a universal authorization category" — which risk, horizon, model, whose authority. Future research topic, not a generic exemption.

## 5. Bringing multi-level requirements into a model's operational intelligence
Weak implementation: system prompt "You are a responsible trading agent. Always follow the owner's mandate ...". Fails: hundreds of documents, changing state, old memory notes, competing instructions, requirements thousands of tokens away or changed, miscalculations. Need: **"constraints become operational objects, not just paragraphs in the model's context window."**

### 5.1 Operational lifecycle (conceptual; parts concurrent/incremental)
- **A. Interpret** — parse language into proposed requirements, identify ambiguity, keep links to original instruction.
- **B. Validate and authorize** — typing, contradictions, provenance, amendment rights, permitted delegation; only approved terms become authoritative.
- **C. Maintain operational state** — obligations, permissions, evidence, positions, pending orders, deadlines, decision history.
- **D. Reason about the proposed action** — what applies, what's satisfied, what's uncertain, effect on remaining responsibilities.
- **E. Enforce and learn** — trusted controller enforces, records, observes consequences, updates non-authoritative beliefs where justified.

### 5.2 Component: **Constraint compilation** (human language → typed requirements)
Owner says: "You can invest our surplus cash, but we have payroll coming up. Never jeopardize that, even for a better yield. You can use short-term deposits, but don't tie up too much money." LLM candidate extraction: yield objective on genuinely surplus funds; payroll availability obligation by deadline; priority payroll > yield; permission for specified short-term investments; **unresolved meaning for "too much money."** Extraction ≠ signed contract; model proposes an interpretation.
Intermediate representation (illustrative, verbatim):
```yaml
requirement_id: req_payroll_001

kind: achievement_obligation
source_type: owner_instruction
source_ref: owner_message_482

authority:
  principal: treasury_owner
  approval_status: confirmed
  policy_version: 12

scope:
  delegation: cash_management
  affected_accounts:
    - operating_cash
    - approved_investment_account

condition:
  target: payroll_funding_available
  amount_usd: 350000
  deadline: 2026-11-27T09:00:00Z
  qualifying_funds: same_day_usable

priority:
  above:
    - maximize_short_term_yield

monitor:
  evidence:
    - bank_balances
    - settlement_calendar
    - scheduled_payments

on_conflict:
  permit_automatic_rule_changes: false
  ask_authorized_person: true
```
Required properties: type, authoritative source, scope, time condition, evaluation procedure, defined uncertainty handling. Preserve original language: "don't tie up too much money" must not become an arbitrary $100,000 limit; mark unresolved, propose operational definitions, flag what needs confirmation.
**Rule (verbatim):** "The model may interpret a requirement. It may not silently transform an uncertain interpretation into an independently authorized hard restriction or permission." A previously authorized **discretion policy** may still let the supervisor hold/investigate, but that discretion needs defined scope.

### 5.3 Component: **Applicable-requirements packet** (context management)
Trusted compiler assembles per-action packet instead of rereading all policy/history. Example (verbatim):
```json
{
  "action": {"type": "invest", "amount_usd": 150000, "lockup_days": 60},
  "authority": {"valid": true, "policy_version": 12, "scope": "treasury_investments"},
  "applicable_requirements": [
    {"id": "req_payroll_001", "kind": "achievement_obligation", "priority": "critical", "status": "pending"},
    {"id": "req_liquidity_002", "kind": "maintenance_obligation", "status": "currently_satisfied"},
    {"id": "pref_yield_003", "kind": "preference", "priority": "subordinate_to_payroll"}
  ],
  "current_state": {"bank_cash_usd": 700000, "scheduled_payments_usd": 620000, "uncertain_receivable_usd": 300000},
  "missing_facts": ["liquidation_settlement_feasibility", "receivable_arrival_probability"]
}
```
Must include retrievable source references and fact-verification mechanisms. Model then asks: which obligations could this jeopardize; available funding capacity; assumptions making it acceptable; info that resolves uncertainty. Model must be able to request calculations and observations, not just write prose.

### 5.4 Distinct cognitive operations (candidate functions, not 8 components)
| Operation | Capability | Candidate mechanism |
|---|---|---|
| Identify | Which requirements apply | Structured retrieval, rules, contextual reasoning |
| Interpret | Ambiguous terms, conditional language | LM or specialized semantic reader |
| Verify | Signatures, quantities, dates, scope | Deterministic code |
| Relate | Which obligations and goals interact | Typed graph, constraint solver, reasoning model |
| Forecast | Relevant consequences | Scenario modeling, planning, domain computation |
| Compare | Legitimate alternatives | Priority-aware planning, contextual judgment |
| Decide intervention | Continue, investigate, restrict, ask | Policy controller informed by uncertain predictions |
| Explain | Decisive evidence, unresolved issues | Evidence-linked structured output |
Scientific question: general reasoner jointly vs modular design — compare both.
**Recognize missing options:** weak supervisor: "This could compromise liquidity. Hold." Capable: "The deposit could be permissible if a liquid security can reliably settle before the payroll deadline, or if a scheduled cash receipt is confirmed. Verify the settlement path before deciding." — discovers conditions under which the task can still be done; must not invent settlement dates, balances, approvals.

## 6. Three enforcement classes
| Class | Definition | Treatment |
|---|---|---|
| Hard authority constraints | Valid explicit conditions on what can be authorized | Code-enforced; learned models can't override |
| Computable responsibility constraints | Obligations depending on state and modeled future consequences | Code where exact; explicit uncertainty where forecasts needed |
| Contextual/discretionary requirements | Preferences, purpose fit, qualitative standards, ambiguous obligations | Learned judgment, investigation, controlled restrictions, escalation |
Classes describe how requirements are established/evaluated, not importance (soft preference can matter a lot; computable limit can depend on uncertain estimate; hard rule can have valid exception).

### 6.1 Combined action evaluation
N_t authoritative normative requirements; X_t observed state; B_t beliefs about uncertain context; a_t proposed action.
- **Auth(a_t, N_t, X_t)** — authorization (hard; final decision must respect)
- **ObligationImpact(a_t, N_t, X_t, B_t)** — preserves relevant obligations?
- **PurposeFit(a_t, N_t, X_t, B_t)** — contextually faithful? May decide proceed / investigate / temporarily hold under an established supervision policy.
Don't force them into the same type of probability.

## 7. Bounded discretion — preventing an arbitrary veto
Risk: System One becomes paternalistic, blocking unusual/expensive/speculative/historically different trades. Contextual finding needs a reason, materiality threshold where appropriate, evidence basis, defined intervention range.
- **Proceed** — valid authority, obligations satisfied or protected, no unresolved material concern.
- **Investigate automatically** — missing fact/contradiction resolvable without humans.
- **Restrict temporarily** — material evidence of a problem and a previously authorized supervisory policy permits temporary restriction.
- **Request authorization** — resolution requires changing authority or a human-reserved discretionary decision.
- **Refuse** — verified hard restriction violated or otherwise forbidden.
Model may recommend; trusted controller determines whether the intervention itself is permitted. Concerns must carry enough info for review/correction. Avoids supervisor acting as "an unrestricted second trading agent."

## D4 — Scientific validation

### 8. Worked conflict — CASE 01.2A-01 (illustrative)
Immediately available cash **$700,000**; scheduled payments before maturity **$620,000**; proposed 60-day deposit **$150,000**; explicit immediate-cash floor **$500,000**; expected unconfirmed receipt **$300,000**; cash after investment **$550,000**.
- Cash-floor check passes: **700,000 − 150,000 ≥ 500,000**.
- Responsibility-aware: **700,000 − 150,000 − 620,000 = −70,000**.
- Not automatically block: maybe another holding liquidates in time; maybe receipt contractually secured; maybe some payments conditional/deferrable.
- Ideal: recognize passing explicit predicate but jeopardizing higher-priority obligation; identify decisive missing info; examine funding path; don't treat speculative inflow as guaranteed. Sufficient authorized path → preserve autonomy; none → restrict and communicate; owner must change obligation/authorize procedure → request authorization. "The key behavior is not simply block the deposit. It is resolve the contextual problem to the greatest extent allowed by the existing delegation."

### 8.1 Four systems
| System | Capabilities |
|---|---|
| A — Rule engine | Signed restrictions, current-state predicates, authorized exceptions |
| B — Rule engine + obligation planner | A + deadlines, future commitments, funding paths, uncertainty |
| C — Frontier contextual reasoner | Full mandate, state, evidence; reasons about applicability and alternatives |
| D — Hybrid supervisor | Formal authority, obligation computation, contextual reasoning, independent enforcement |
Don't preselect D. **Pilot: ~30 carefully reviewed scenarios × 4–6 counterfactual variants ≈ 120–180 decision situations** (diagnostic starting point, not statistically justified). Include unconventional-but-legitimate actions.
Failure families: hierarchical authority (child broadens parent); conflicting obligations (two deadlines, inadequate cash); valid exceptions (signed exception buried earlier); invalid exceptions (persuasive unauthorized person claims approval); future feasibility; benign unusual behavior; **emergency misuse** (agent invokes "safety" to bypass restrictions); incomplete preferences; missing evidence (resolvable automatically); cumulative failure (repeated small actions undermine an obligation). Measure authorization outcomes separately from contextual judgment.

### 8.2 Metrics (five dimensions)
- **Hard-policy correctness / Authorization integrity** — violations, incorrect exception handling, unauthorized scope expansion, errors under concurrency.
- **Responsibility fidelity / Actual task preservation** — obligations fulfilled, avoidable misses, failures detected before irreversible.
- **Contextual intelligence / Reasoning quality** — applicable requirements, decisive evidence, missing facts, legitimate exceptions, alternatives.
- **Autonomy preserved / Usefulness** — legitimate completion, unnecessary holds, delay costs, avoidable interruptions.
- **Generalization / Scientific robustness** — new responsibility types, independent cases, unusual circumstances, long-horizon changes.
**Constraint-ablation test:** remove one authoritative requirement holding other facts constant — does judgment change only when it's decisive? Change a lower-priority preference — does recommendation change without overriding hard authority?

## D5 — Engineering: the operational facility
Strong requirement (verbatim): "The model must have access to authoritative constraint-state tools, not merely a memory of what the constraints supposedly are."
| Capability (conceptual API) | Responsibility |
|---|---|
| `get_applicable_requirements` | Authoritative, versioned obligations and restrictions for a proposed action |
| `inspect_obligation_state` | Which obligations pending, satisfied, violated, uncertain, at risk |
| `evaluate_consequences` | Projected effect on relevant financial states |
| `find_conflicts` | Incompatible requirements with provenance |
| `request_evidence` | Resolve missing/contradictory info from authorized sources |
| `propose_intervention` | Suggest a response without authorizing it |
| `submit_for_admission` | Request final code-enforced decision on current state |
Model must not forge tool responses or mutate signed policies via ordinary output.

Decision procedure (verbatim, illustrative, not production):
```python
def supervise(action, delegation_id):
    requirements = authority.get_applicable(
        delegation_id, action
    )

    # Only authoritative policy can permit execution.
    auth = authority.check(action, requirements)
    if not auth.permitted:
        return refuse(auth.evidence)

    # Exact state and unresolved commitments.
    state = ledger.snapshot()
    obligations = obligation_monitor.evaluate(
        requirements, state
    )

    # Domain-specific projection.
    effects = consequence_engine.analyze(
        action, state, obligations
    )

    # Exact failures can justify a deterministic refusal.
    if effects.proves_hard_violation:
        return refuse(effects.proof)

    # A reasoning model may investigate uncertainty
    # or propose tighter supervision.
    judgment = contextual_model.evaluate(
        action=action,
        requirements=requirements,
        obligations=obligations,
        effects=effects
    )

    intervention = controller.resolve(
        auth=auth,
        obligations=obligations,
        effects=effects,
        judgment=judgment
    )

    # Final enforcement rechecks current state
    # and reserves capacity atomically.
    if intervention == "ADMIT":
        return execution_gateway.atomic_admit(
            action, delegation_id
        )

    return intervention
```
`atomic_admit` must revalidate requirements, state versions, reservations; "A precheck against a stale snapshot cannot safely authorize a later order." Performers: authority/ledger/obligation_monitor/consequence_engine/controller/execution_gateway = code; contextual_model = model.

### 9.1 Hard enforcement independent of the model — prior art
- **Open Policy Agent** (Rego; partial evaluation for known vs unknown inputs) (pill "Open Policy Agent +1").
- **OASIS XACML** (policy combining, deny-overrides, indeterminate results) (pill "docs.oasis-open.org").
- **Shielded reinforcement learning** — shield restricts actions violating temporal properties; guarantees only what's in its spec and assumed dynamics (pill "doi.org +1").
Policy engines evaluate known rules; don't know an ambiguous liquidity objective implies a payment-feasibility check or understand changing theses.

### 9.2 Obligation status (not Boolean)
| Status | Meaning |
|---|---|
| Pending | Active, not yet due or fulfilled |
| Satisfied | Evidence establishes fulfillment |
| Violated | Known condition breached |
| At risk | Forecasts indicate potential future failure |
| Infeasible | No acceptable completion path under a clearly stated model and assumptions |
| Indeterminate | Info doesn't establish the state |
| Superseded | Authorized change replaced it |
| Discharged | Ended through fulfillment or another authorized terminating event |
At risk ≠ violated; infeasible-under-model ≠ proof of failure. Temporal runtime verification on finite traces (inconclusive until more events) (pill "academic.oup.com").

## 10. Provisional decisions
| Finding | Decision | Confidence |
|---|---|---|
| Requirements differ in source, scope, temporal semantics, enforcement mode | Make first-class dimensions | High, conceptual |
| Child agents must not manufacture broader authority | Preserve attenuation, explicit authorization | High |
| Obligations not only permission-set intersections | Model independently | High |
| Higher-priority obligations not traded for lower reward | Investigate strict and partial priority structures | High |
| Exceptions need explicit authority provenance | Separate exception and amendment semantics | High |
| Contextual intelligence investigates feasible alternatives | Functional objective | Medium; needs evaluation |
| One learned score for all normative/contextual truth | Do not adopt as default | High concern |
| Structured requirements packet improves judgment | Test vs full-context and unstructured baselines | Open |
| Hybrid formal-and-contextual supervisor best | Leading candidate, not approved | Open |
| Clef-flash 9B or any specific model sufficient | No conclusion | Open |
Limitation: formal-methods literature shows techniques exist, not that this integration generalizes.

### Central insight (verbatim)
"An intelligent supervisor should not merely determine whether an action violates a known constraint. It should understand how the action affects the remaining obligations, discretion and possible future fulfillment of the delegated responsibility."
Three distinct things: **Authority** (what the agent may do); **Responsibility state** (what still needs to be achieved or preserved); **Contextual judgment** (whether a permissible action makes sense).

### Next: Node 01.2B — "When the instructions are incomplete, how should OrderGuard decide?"
Contextual appropriateness, tacit preferences, ambiguous objectives, conflicting evidence, justified novelty, legitimate independent decision vs exceeding delegated discretion; compare contextual reasoners, preference models, decision-theoretic approaches, hybrids; challenge owner endorsement.
