# Pre-Atlas turn 6 — "Rethinking OrderGuard: the missing trust infrastructure for autonomous AI trading"

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 6 of 35 (ChatGPT worked 4m 1s). ~33k characters, read in full.

## Founder's question (short quote)
"Imagine im not a finance guy, yet still explain ... in the deepest and most technical way possible rethink the order guard to solve the biggest issue that ai agents autonomous trading have ... background on that issue, why is it an issue, why it a big hole in scale, what do state of the art system, banks, trading firms, exchange systems [do], why they can't solve it ... what can orderguard do ... rethink everything ... dont be stigmatized to the solution or the problem orderguard picked, but let it not be a totally different problem."

## Core reframe
- From "prevents AI agents from placing unauthorized trades" (authorization problem) to "lets AI agents make autonomous financial decisions while keeping their authority, aggregate risk, and behavior continuously under control" (authorization + distributed systems + financial risk engineering + agent alignment + online control theory).
- Headline problem: "A trade can be perfectly legal, authorized, and still catastrophically wrong."

### Illustrative example (hypothetical numbers, unsourced)
$100,000 portfolio, 20 agents, each may buy up to $5,000. Instruction: "Grow my portfolio, avoid excessive concentration, and never risk more than I'm comfortable losing." Agents buy NVDA, MSFT, AMZN, tech ETFs, semis. Result: 80% tech/AI exposure; 0 order-limit violations; 0 unauthorized trades. A 25% fall in that 80% → **−$20,000 (20% of portfolio)**. "locally reasonable decisions can produce globally dangerous outcomes."

### The three trust questions
| Question | Meaning |
|---|---|
| Is this trade authorized? | Did the owner permit this agent to buy this security for this amount? |
| Is this trade risk-acceptable? | What happens to the entire portfolio and its possible losses if it executes? |
| Is this trade consistent with the owner's purpose? | Does it still serve the delegated objective, using credible evidence? |
Existing OrderGuard: mostly Q1, parts of Q2 (portfolio limits, behavioral models), preliminary intent checking. Opportunity: combine all three continuously, "while acknowledging that the third can never be guaranteed as precisely as a cryptographic permission check."

### Proposed central problem (verbatim)
"How do you let autonomous AI agents trade without requiring humans to approve every action, while preventing individually permitted decisions from accumulating into risks the owner never intended to take?"

### Sources cited (pills)
- FINRA 2026 Annual Regulatory Oversight Report (published Dec 2025): autonomous agents, intended authority, auditability, missing domain knowledge, misaligned reward functions → agent-specific supervision (pill "finra.org").
- Financial Stability Board: AI may amplify correlations, model risk, cyber vulnerabilities, third-party dependencies (pill "Financial Stability Board").
- Trading Technologies: hierarchical account controls, aggregate positions, working-order exposure, credit limits, portfolio margin, kill switches; worst-case impact of outstanding orders (pill "TT Help Library +1").
- IBKR Risk Navigator: portfolio P&L, margin sensitivity, stress tests, hypothetical/multiple proposed orders (pill "ibkrguides.com +1").
- SEC Rule 15c3-5; EU algorithmic-trading framework (thresholds, monitoring, testing, emergency controls) (pill "sec.gov +2").
- Alpaca MCP Server V2 (April 2026): 61 trading API actions, configurable toolsets, recommends reviewing AI-suggested orders, defaults to paper (pill "alpaca.markets +1").
- Stripe Shared Payment Tokens — possession of credential ≠ authority (pill "stripe.com").
- Knight Capital, 1 Aug 2012: faulty deployment → millions of erroneous orders in ~45 minutes, losses > $460 million; SEC cited inadequate aggregate capital controls, order-routing checks, deployment safeguards (pill "sec.gov"). Explicitly "not an AI-agent incident". Principle: "Financial automation can fail much faster than human operators can understand what is happening."

### Where the gap remains — table "Existing controls handle → Additional agent-native challenge"
- Order too large? → Does the order still serve the delegated investment purpose?
- Account over position limit? → Are agents independently reinforcing one mistaken thesis?
- Price outside bounds? → Was the decision based on fabricated or stale information?
- Algorithm exceeded message rate? → Has an agent entered a repetitive reasoning/action loop?
- Can a desk stop the algorithm? → Can authorization be withdrawn across spawned agents and pending actions?
- Can the firm reconstruct an execution? → Can it reconstruct the evidence, delegated authority, policy and resulting agent action?
Contrast: conventional algo "Buy 1,000 shares over 30 minutes using VWAP" (specified, testable) vs LLM agent "Read the latest semiconductor earnings, assess whether our technology exposure should increase, coordinate with the other agents, and act if appropriate" (policy partly determined by evolving context). Claim that correlated individually-reasonable trades are harder to detect than Knight-style volume is labelled "a design hypothesis worth testing".

## Proposed product: OrderGuard as a **Continuous Autonomy Control Plane**
New primitive: **Autonomy Contract** — "A risk-aware delegation contract that is enforced against the evolving portfolio and all outstanding agent actions." Owner grants: "You may autonomously manage this portion of my portfolio, provided that your actions remain within these exposure limits, scenario-loss budgets, trading frequency limits, evidence requirements and approval conditions."

### Architecture (boxes, top to bottom)
- Human / Investment Team — signs delegation goals, quantitative constraints, escalation rules
- OrderGuard Authority — verifies the signed contract and who may act
- AI Agents — research, propose trades, supply structured intent and evidence
- Hard Policy Engine (signatures, budgets, restrictions, revocation) · Portfolio Risk Engine (exposure, pending orders, scenario losses) · Intent & Behavior Monitor (drift, evidence, abnormal agent activity)
- Shared State Ledger — positions, reservations, fills, obligations
- Verdicts: **ALLOW** (within authority) · **HOLD** (review needed) · **REFUSE** (constraint failed)
- Trusted Execution Receiver — Recheck · Reserve · Submit · Reconcile · Monitor
"The new value isn't a magical risk model ... It's the combination of a signed specification, an authoritative portfolio state, an admission controller, and a continuous feedback loop."

### Component A — Convert human investment intent into an enforceable contract
- Problem: preferences are semantic ("Don't be too aggressive", "Avoid betting everything on one market theme"). An LLM may propose numbers "but it should never silently decide what 'not too aggressive' means".
- Three-way distinction: human intent → proposed quantitative policy → policy the human actually signs.
- Illustrative contract (verbatim):
```json
{
  "contract_id": "growth-portfolio-v1",
  "principal": "account-owner",
  "authorized_agents": ["earnings", "macro", "momentum"],
  "trading": {
    "allowed_assets": ["US_EQUITIES", "US_ETFS"],
    "allow_short_selling": false,
    "allow_leverage": false,
    "max_single_order_usd": 5000
  },
  "portfolio": {
    "max_single_issuer_weight": 0.15,
    "max_technology_factor_exposure": 0.35,
    "max_loss_usd_in_declared_stress_suite": 4000,
    "max_daily_turnover_usd": 15000
  },
  "autonomy": {
    "authorization_lease_seconds": 900,
    "max_orders_per_agent_per_hour": 10,
    "human_review_on_policy_exception": true,
    "require_fresh_risk_state": true
  }
}
```
  Caveat: illustrative; stress-loss applies only to declared scenarios, not a guaranteed $4,000 max loss.
- Compiled predicate example: Projected NVDA exposure / Projected portfolio value ≤ 0.15 — deterministic once exposure, valuation, policy semantics defined. "This investment thesis is sensible" is not. Rule: "Never represent a probabilistic LLM judgment as a hard authorization guarantee."
- Performed by: human signs; LLM may propose; OrderGuard compiles to predicates.

### Component B — Real-time portfolio-wide state engine
- Problem: concurrency made financial. Holding $10,000 of a stock; three agents each add $5,000; each independently sees $15,000; actual $25,000.
- State: **S_t = (P_t, O_t, B_t, M_t, A_t)** — P filled positions; O outstanding/partially filled orders; B remaining and reserved risk budgets; M trusted market information; A active agent authorizations and policy versions.
- Transition: **S_{t+1} = T(S_t, a_t, possible executions)**. Unfilled orders still carry risk; conservatively evaluate combinations of working orders (dependencies, cancellations). TT already does worst-case working-order calcs; OrderGuard's opportunity = integrate with delegated agent authority and full action lifecycle.
- Order lifecycle (verbatim): PROPOSED → POLICY_VALIDATED → RISK_RESERVED → SUBMITTED_TO_BROKER → ACKNOWLEDGED → PARTIALLY_FILLED / FILLED / REJECTED / CANCELED → RECONCILED.
- Failure mode: lost connection before broker ack — releasing reservation risks double-spend of capacity; blind retry risks duplicate order. Fix: durable submission records, idempotency where broker supports, reconciliation, conservative reservations in uncertain states, explicit recovery.
- Limitation: "You cannot claim global exactly-once execution across independent brokers merely because OrderGuard has an ACID database." Multi-broker needs adapters, reconciliation, conservative uncertainty handling.

### Component C — Counterfactual risk engine
- Question: "How does this action change the risk of the portfolio we already have?" Same order acceptable in one portfolio, not another.
- Volatility: **σ_p = sqrt(wᵀ Σ w)** (w exposures, Σ covariance).
- Expected Shortfall: **ES_α(L) = E[L | L ≥ VaR_α(L)]**.
- Incremental: **ΔES = ES_α(P + proposed exposure) − ES_α(P)**; enforce a signed threshold on ΔES.
- Catch: estimates are not guarantees (covariances wrong, correlations jump, history unrepresentative, ES miscalibrated).
- Two control classes: **Hard constraints** (signed instrument permissions, order limits, exposure caps, leverage prohibitions, revocation state, max outstanding quantities — from authoritative state) vs **Model-dependent risk controls** (tail losses, liquidity, correlations, unusual behavior, thesis consistency — may add refusals/holds/restrictions, never override failed hard checks).
- Keep principle: "learned components can tighten decisions, not override signed permissions." Improvement: make risk models portfolio-aware, stateful, economically meaningful vs mainly behavioral anomaly patterns.

### Component D — Continuous supervision, not just pre-trade approval
- Closed loop: Observe (agent actions, market state, portfolio changes) → Evaluate (authority, risk, evidence, behavioral drift) → Control (continue, reduce limits, require review, suspend) → Reconcile and observe again (fills, outstanding orders, changed risk).
- **Authorization lease**: bounded authority for a defined period, under a defined state and risk budget; can expire, be revoked, require renewal on material change.
- Example: three "independent" agents trade on the same unverified rumor → pause new risk-taking while preserving ability to cancel outstanding orders.
- Objective drift example: task "Reduce exposure to overpriced technology stocks"; two hours later after bullish articles it buys the sector aggressively. Keep a structured objective record, compare actions, escalate material inconsistencies.
- Caveat: "an LLM's explanation isn't proof of its true reasoning" — semantic checks are additional supervision; authoritative permissions and quantitative conditions remain the final enforcement boundary.

### Proof-carrying orders (decision certificate) — "the real technical innovation"
Conceptual schema (not current API), verbatim:
```json
{
  "order": {"symbol": "NVDA", "side": "buy", "quantity": 20},
  "agent": {"id": "earnings-agent-03", "strategy_version": "v12", "delegation_id": "growth-portfolio-v1"},
  "intent": {"objective_id": "earnings-rebalance", "horizon": "medium-term", "evidence_refs": ["source-001", "source-002"]},
  "authorization": {"policy_version": 17, "portfolio_snapshot": 48291, "risk_reservation_id": "reservation-493"}
}
```
- Receiver verifies signatures, versions, evidence freshness, state, reservation; emits signed/tamper-evident **decision receipt** with checks performed and result.
- Establishes what was checked and which evidence presented — "would not cryptographically prove that the investment thesis was true or profitable" (avoids security theater).
- Commercial angle: brokers receiving third-party agent orders don't know model, prompt, objective, authority changes; a standardized authorization receipt could carry that; does not replace broker risk systems.

### What not to promise
Two meanings of "I don't trust AI agents": (a) malfunction / exceed permissions / unagreed risk — addressable; (b) bad investment decisions — no authorization system eliminates. Market as "making autonomy bounded, supervisable and accountable", not profitable or capital-safe.

### Benchmark to prove it
| System | Represents |
|---|---|
| A: Bare agent | direct paper-trading access |
| B: Mandate gate | signed permissions, amount limits, revocation |
| C: Conventional risk baseline | hierarchical exposure, working-order checks, position/credit limits, rate limits, kill functionality |
| D: Redesigned OrderGuard | C + intent supervision, evidence checks, dynamic autonomy contracts, continuous multi-agent control |
System C must approximate serious industry functionality.
Scenario families: correlated buying across agents; agent objective drift; coordinated misinformation; delayed broker acknowledgments; sudden volatility regime change; budget starvation; cross-venue execution; model/tool compromise.
Metrics: hard-policy breaches, false holds, successful legitimate executions, incremental portfolio risk, recovery after faults, review burden, latency, stale-state behavior; risk-model estimated vs realized losses on held-out scenarios; changing correlations, altered strategies, adversaries who know the risk engine. "The experiment that could make OrderGuard famous is demonstrating protection against a failure that a competent conventional risk stack allows."

### Build phases
- **Phase 1 Core — Risk-aware agent authorization:** keep mandates + receiver; add authoritative portfolio snapshots, outstanding-order reservations, exposure limits, scenario-based admission. US equities/ETFs, one paper broker, no leverage/derivatives. Success = correct auditable execution boundary under concurrent agents.
- **Phase 2 Agent — Continuous agent supervision:** typed intent records, evidence provenance, autonomy leases, drift detection, persistent behavioral state, adaptive review; compare to conventional baseline; cost of wrongly stopping legitimate activity.
- **Phase 3 Deploy — Real integration and independent validation:** shadow evaluation on broker order/position feeds; limited real money only with integration, operational controls, security review, compliance approval. Multi-broker global state later.
- Wedge: developers and trading teams building autonomous-agent workflows, not exchanges.

### Versions
| Version | Proposition | Assessment |
|---|---|---|
| OrderGuard 1.0 | Prevent unauthorized agent orders | useful; established systems cover much |
| OrderGuard 2.0 | Keep agents inside portfolio-aware, signed risk constraints | stronger; differentiation must be proven |
| OrderGuard 3.0 | Continuously govern what agents may do, why, and how collective actions change risk | most interesting long-term thesis |
Choice: build 2.0 as foundation for 3.0. Carry-forward principle (verbatim): "An AI agent should not receive general trading authority. It should receive continuously enforceable, risk-bounded authority over a specific set of financial actions, with every resulting order checked against the actual portfolio state and its delegated purpose."
Keep: signed envelopes, trusted execution boundary, idempotency, shared budgets, defensive screening, risk scoring, recorded evidence. Change: make continuous portfolio-aware delegation the central abstraction.

### Open problems listed
Translating preferences into valid risk constraints; reliable portfolio-state sync; distinguishing drift from legitimate strategy adaptation; model robustness under changing markets; selective-enough human review. Banks can build this; opportunity is a coherent interoperable agent-specific solution that demonstrably adds value.
