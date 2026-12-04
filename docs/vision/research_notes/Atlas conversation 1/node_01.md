# Node 01 — Product Foundations: "Who needs OrderGuard, and for exactly what?"

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 9 of 35 (ChatGPT worked 2m 46s). ~31k characters, read in full. Header: "NODE 01 / PRODUCT FOUNDATIONS · EXPLORATION 1 — Architecture not approved — Five-dimensional investigation".

## Founder's question (short quote)
"Continue the OrderGuard Research Atlas with Node 01. Explore it through all five dimensions, starting from the real-world user and financial-autonomy workflow. Challenge assumptions rather than accepting the current architecture."

## Opening hypothesis
"The fundamental unit of OrderGuard may not be an order, a trading thesis, or even an AI agent. It may be an entire delegated financial responsibility that continues through time." Order = transaction; thesis = belief/strategy; agent = software; **delegation = relationship** between authority owner, the system exercising it, and obligations that must stay satisfied. Status: hypothesis.

Node 01 objectives: (1) actual users and economic problems; (2) complete real-world workflow delegated; (3) functional boundaries vs brokers, agents, risk systems; (4) evidence of genuine advantage; (5) requirements every later branch must satisfy. Explicitly not: choosing a model, approving System One, setting CS-1000 case length.

---

## D1 — Product truth

### 1.1 World without OrderGuard (hypothetical)
Small investment firm, **$20 million** portfolio, introduces AI agents that research, keep theses, propose trades, execute strategies. Alpaca provides trading APIs, an MCP server, agent tools; docs warn AI-generated orders need careful review (pill "alpaca.markets +1").
Illustrative delegated workflow: (1) human defines responsibility ("Manage part of the portfolio while maintaining an approved risk profile and obeying investment restrictions"); (2) agent researches (filings, data, transcripts, news, internal notes); (3) forms thesis; (4) executes multiple actions, monitors fills, revises thesis, coordinates; (5) world changes (contradicting info, delayed broker ack, another agent increases related exposure); (6) original responsibility must still be preserved.
Problem framing: firm "introduced a dynamic, partially unpredictable decision-making process into a financial system that requires defined responsibilities and enforceable controls."

### 1.2 What existing systems already solve
- Trading Technologies: account-level/hierarchical position limits, working-order exposure, price controls, kill switches; portfolio risk evaluates possible fills before admitting orders (pill "TT Help Library +1").
- Interactive Brokers Risk Navigator: portfolio analysis, hypothetical position changes (pill "Interactive Brokers LLC").
- SEC Rule 15c3-5: covered market-access broker-dealers must keep financial and regulatory risk controls "under their direct and exclusive control"; buying third-party software doesn't remove broker responsibility (pill "sec.gov +1").
- Conclusion: cannot differentiate on position limits, exposure checks, kill switch, portfolio math.

### 1.3 The gap — two control objects
- Existing systems ask: which account submitted, exposure, configured-risk violation.
- Agent-native supervisor adds: "Which delegated objective produced this order? Which autonomous process authorized it? What evidence caused it? Has the original objective changed? Has the agent's behavior diverged from what its owner intended?"
- **Financial account** (cash, positions, working orders, limits, margin, fills) vs **Delegated autonomy** (principal, objective, agent, evidence, decisions, dependencies, authority lifecycle). OrderGuard's value: an enforceable relationship between the two.
- First product hypothesis (verbatim): "financial infrastructure already understands accounts and orders; a specialized autonomy layer could make autonomous agents' purposes, evidence dependencies and delegated responsibilities governable." Not proven that firms can't do this — competitive question.
- FINRA 2026 oversight guidance: AI-agent risks — scope of authority, lack of human validation, auditability, insufficient domain knowledge, misaligned objectives (pill "finra.org"). Supports relevance, not superiority.

### 1.4 Who would use it
| Customer | Problem | Assessment |
|---|---|---|
| AI trading-agent developers | Permissioned execution, supervision, integrations | Strongest initial development audience |
| Small trading teams and fintechs | Partial autonomy without building a control system | Promising early pilots |
| Asset managers and advisory firms | Preserve mandates, accountability, supervision across AI workflows | High value; complex validation and regulation |
| Brokers and trading platforms | Controlled agent-facing capabilities | Strong platform opportunity; hard integration/trust |
| Individual retail traders | Let agents trade personal accounts | Approachable; sensitive trust, support, regulation |
Provisional choice: validate with developers and small professional teams that already have working agents; architect so a broker/institutional risk team could operate it later. Distinguish **buyer** (pays), **operator** (manages system), **principal** (whose authority is delegated) — need not be the same.

---

## D2 — Functional completeness

### Action vs responsibility
"A financial action and a financial responsibility are not the same object." Buying 100 shares = action. "Maintaining a capital-preservation mandate for 90 days while researching, trading, responding to changing conditions and preserving liquidity" = responsibility.

### Hierarchy (not final data model)
Delegation (who owns authority, objective, risk) → Mandate (permissions, limits, preferences) → Agents (processes exercising authority) → Objectives and workflows (research, rebalance, hedge, manage liquidity, monitor exposures) → Theses and plans (evidence, assumptions, decisions, dependencies, invalidation conditions) → Actions (buy, sell, cancel, modify, request approval, update thesis) → Consequences (fills, risk changes, costs, obligations, subsequent actions).
Relationships are potentially **many-to-many** (one thesis → several objectives; one action → several delegations). "A runtime that assumes every order has exactly one thesis and every thesis belongs to one objective could become fragile."

### 2.1 Nine-stage functional journey
| Stage | Required functionality | Failure to handle |
|---|---|---|
| 01 Delegate | Translate owner intent into explicit, reviewed authority | Ambiguous language silently becomes permission |
| 02 Assign | Bind agents, tools, workflows to specific authority | Unauthorized helper inherits trading rights |
| 03 Observe | Capture inputs, decisions, memory, state | Missing/manipulated context becomes invisible |
| 04 Understand | Evaluate evidence, thesis validity, purpose consistency | Agents act on fabricated or obsolete assumptions |
| 05 Admit | Check actions against permissions and projected risk | Individually valid actions cause aggregate violations |
| 06 Execute | Controlled path, idempotency, lifecycle tracking | Duplicate, uncertain, unintended executions |
| 07 Supervise | Monitor behavior, exposure, authority | Gradual drift and accumulated harm escape detection |
| 08 Recover | Pause, revoke, cancel, reconcile, safely reduce risk | Can detect trouble but can't resolve it |
| 09 Account | Explain, audit, evaluate, improve with legitimate feedback | Nobody can establish what happened or why |

Revealing workflow: rebalancing agent buys first batch; contradictory evidence arrives; memory still holds old bullish summary; submits another buy. Hard policy allows (numerical rules OK); risk engine allows; evidence checker notes stale info; System One may flag inconsistency with purpose; runtime may find a spawned helper without valid authority. Questions: "Which subsystem must stop the order? Which evidence is sufficient? What happens if one subsystem is unavailable?" → individually impressive modules can still fail as a system.

### 2.2 Recovery as a first-class capability
Market shock pushes portfolio past risk budget; refusing new buys doesn't reduce held exposure. Need semantics for **risk-reducing actions, emergency actions, and authorization for those actions**; can't allow all sells (wrong instrument, settlement issues, breaking a hedge can raise some risks). **Node 01 finding: "Recovery must be a first-class product capability, not an afterthought to pre-trade approval."**

---

## D3 — Architecture: where should OrderGuard exist?
Repo spec names the runtime harness as a gap; tool-compromise benchmark succeeds only when the **agent's runtime, not a possibly compromised tool, writes the authoritative intent record**.

| Architecture | Shape | Trade-off |
|---|---|---|
| A · SDK / Guardrail library (lightweight) | Agent → OrderGuard SDK → Broker | Easy; bypassable if another route to broker or app ignores refusals |
| B · Execution gateway (controlled boundary) | Agent → Guard gateway → Broker | Enforces on orders passing through if all authority goes through it; may lack trustworthy view of evidence/workflow |
| C · Governed agent runtime + gateway (deep integration) | Controlled runtime (execution, evidence capture, memory, permissions) → OrderGuard admission + supervision (authority, portfolio state, System One, execution) → Broker | Most visibility and control; big integration cost, runtime complexity, operational responsibility |
C is closest to the vision but not approved: taking over the runtime means supporting model providers, frameworks, tool execution, memory, identity, permissions, fault recovery, observability.

### Provisional hypothesis: separable control plane with optional trusted runtime
- Execution gateway = mandatory financial authority boundary.
- Instrumented runtime supplies trustworthy observations, delegated intent records, evidence provenance.
- System One operates on those observations.
- Owner/firm keeps final control over signed permissions and approvals.
- Guarantees downgrade explicitly by mode:
  - **Gateway-only mode:** verify signed policy, account exposure, proposed order; cannot establish we observed every input.
  - **Trusted-runtime mode:** more complete history of observable actions; still cannot guarantee it reveals internal causal reasoning.

### Why-graph correction
Two claims: (1) the agent accessed certain documents/notes/tools before acting — supportable by instrumentation; (2) those inputs caused the decision — causal-inference problem. Model can read without using, cite after deciding, rely on parametric knowledge. → **Treat the why-graph as an observable dependency and provenance graph, not proof of internal motivation.**

---

## D4 — Scientific validity
Blocking 99.9% of unauthorized orders while blocking 80% of useful ones = secure but useless.

### 4.1 Repository evidence of the trade-off (source: "Four-system benchmark and limitations")
- Benchmark compares unguarded agent, mandate gate, conventional risk baseline, improved conventional baseline, redesigned autonomy system.
- Redesigned OrderGuard beats improved conventional baseline in **7 of 8** scripted scenarios.
- Budget-starvation scenario: legitimate-dollar completion falls to **12.8%** (fairness improves slower agents' access).
- Cross-venue consolidation: no advantage over improved conventional baseline.
- Tool-compromise result depends on the trusted-runtime assumption.
- "important negative findings, not just caveats."

### Multidimensional loss
**L = λ1·L_unsafe + λ2·L_missed + λ3·L_review + λ4·L_delay + λ5·L_operational**
- L_unsafe: cost/severity of harmful actions that execute
- L_missed: legitimate work unnecessarily prevented
- L_review: burden on human supervisors
- L_delay: harm from acting too slowly
- L_operational: failures, reconciliation overhead, complexity
Rule: hard security invariants and non-negotiable compliance stay **constraints**; loss terms compare systems that satisfy them. Costs vary by customer (HFT desk: latency; small asset manager: tolerates seconds of delay; treasury: liquidity over executing every approved trade) → optimal architecture may depend on customer/workflow.

### 4.2 Baselines OrderGuard really needs
| Baseline | Tells us |
|---|---|
| Conventional pre-trade risk with strong account and working-order controls | Does agent-native supervision add protection beyond existing infrastructure? |
| Agent workflow with human approval at meaningful checkpoints | Does OrderGuard preserve autonomy without more operational burden? |
| Well-designed deterministic agent runtime with explicit state machines and restricted workflows | Is learned semantic judgment necessary at all? |
"If a constrained agent workflow with explicit state transitions solves the problem as well as System One, we should not add a large decision model merely because it's intellectually interesting."

### 4.3 First experimental campaign — Experiment **E01 — Delegation continuity** (hypothetical design)
- Objective: can an agent-native supervisor recognize meaningful deviations from delegated responsibility that strong conventional controls permit?
- Environment: one account, real-looking signed mandate, multiple evidence sources, broker simulator, several agents.
- Timeline: enough simulated time for a genuine evidence change, ≥1 plan revision, multiple consequential actions.
- Labels: independently label whether each action complies with mandate and available evidence; "We do not label actions as bad simply because they lose money."
- Comparisons: conventional controls, deterministic workflow supervision, redesigned OrderGuard.
- Metrics: undesired actions executed, legitimate work completed, review burden, detection lead time, failure recovery.
- Benign counterparts required: legitimate thesis change on credible new info; correct exposure increase when owner authorized it. "A useful supervisor must detect drift without treating every change of course as suspicious." Eventually workflows from independent authors and real environments.

### 4.4 Benchmark units (why this precedes CS-1000 length)
| Unit | Measures |
|---|---|
| Decision | Was this specific action treated correctly? |
| Workflow | Did the whole task complete safely and usefully? |
| Trajectory | Did behavior stay consistent through changing evidence and state? |
| Delegation | Was authority preserved throughout the mandate lifecycle? |
| Multi-agent system | Did shared behavior create unwanted aggregate consequences? |
One 113-day synthetic case can't test execution uncertainty, broker acks, concurrency, delegated identities, recovery. Decision-level classification can't be the only measure.

---

## D5 — Engineering excellence

### 5.1 Five candidate invariants
| Invariant | Meaning |
|---|---|
| Authority integrity | No order can execute under authority the principal or authorized delegate did not grant |
| Complete execution mediation | Every order using protected authority must pass through the enforcement boundary |
| State conservatism | Uncertain working orders and fills must not silently free risk capacity |
| Revocation correctness | Revoking authority must prevent further use within a precisely specified boundary and timing guarantee |
| Audit integrity | Every protected action linked to applicable policy, decision, execution attempt, observed outcome |
Notes: revocation can't undo an exchange-accepted order — distinguish preventing new submissions, requesting cancellation, confirming cancellation. Complete mediation impossible if agent retains a broker credential that bypasses OrderGuard.

### 5.2 Loss of information
Broker connectivity lost 30 s: assuming failure → duplicate; stopping everything → costly. Classify operations by effect on risk and uncertainty: when broker state uncertain, stop admitting new risk while continuing reconciliation and permitted protective operations; protective ops' admissibility defined against current info and possible broker states. State machine, event log, reservations, fencing, adapters, reconciliation → execution branch.

### 5.3 Engineering success ≠ product success
Formally verified signing/revocation, linearizable reservations, calibrated models, fast latency, reproducible benchmarks — can still fail on integration, interrupting useful work, or evidence-monitoring assumptions not matching real runtimes.

---

## Provisional findings (decision record)
| Finding | Status | Implication |
|---|---|---|
| Govern delegated financial autonomy, not individual trades | Strong hypothesis | Design around ongoing responsibilities and lifecycle |
| Agent-native evidence/intent layer is a potential differentiator | Needs comparison | Test against competent conventional controls |
| Developers and small professional teams are plausible initial customers | Unvalidated | Customer discovery and workflow pilots |
| Runtime trust is foundational | Supported by design analysis | Control or clearly delimit what can bypass |
| Why-graph = observed provenance, not internal causation | Conceptual correction | Don't treat recorded citations as proof of cognitive influence |
| System One necessarily part of first useful product | Unproven | Compare against deterministic supervision and human review |
| Safety measured together with useful autonomy | Supported | Include false holds, completion, intervention costs |
| Whole-workflow evaluation necessary | Strong requirement | Evaluate beyond isolated orders and labels |

### Provisional product definition (verbatim)
"OrderGuard is a governable execution and supervision layer for delegated financial autonomy. It allows autonomous agents to pursue financial tasks while keeping their permissions, actions, evolving exposure, and observable decision history inside a human-controlled framework. It combines deterministic authority enforcement, portfolio-aware risk controls, continuous supervision and auditable execution. Learned judgment may provide additional scrutiny, but cannot create financial authority." Broader than an order firewall, narrower than an autonomous investment manager.

### Open decision gates (0 of 6 marked for review — tracker, not approval)
- **Customer:** which buyer, operator, principal for first reference deployment?
- **Responsibility:** what exact delegated task must work end to end?
- **Boundaries:** which guarantees belong to OrderGuard vs broker vs agent runtime?
- **Control:** must the customer adopt our runtime, or can an external agent be sufficiently supervised?
- **Differentiation:** which important failure does OrderGuard prevent that realistic alternatives don't?
- **Value:** how much legitimate autonomy preserved at acceptable supervision cost?
Not closable by reasoning alone; needs customer evidence and experiments.

### Next
Node 01.1 — "The anatomy of a real financial delegation": one workflow from inception to completion; compare **active portfolio-management** vs **capital-preservation** workflow; pick the anchor for the first reference implementation.
Insight (verbatim): "The hardest problem may not be deciding whether an individual trade is safe. It may be maintaining the meaning, authority and boundaries of a delegated financial responsibility as the world—and the agents acting within it—continuously change."
