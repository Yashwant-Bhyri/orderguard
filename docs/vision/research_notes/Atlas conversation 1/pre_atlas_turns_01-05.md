# Pre-Atlas turns 1–5 — product review, website review, Stripe-style launch, gaps

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac ("Branch · OrderGuard overview"), turns 1–5 of 35. Read 2026-11-21 in the built-in browser.
These turns come before the Research Atlas starts. They are not Atlas nodes but they set the founder's framing (product vs research, launch site). First turn is timestamped "Monday 5:09 AM".

---

## Turn 1 — "pull up orderguard, whast the oroduct abt? any good?" (web search, 1m 4s)

ChatGPT web-searched and found **four unrelated products named OrderGuard**:

| Product | What it does |
|---|---|
| OrderGuard — AI commerce security | AI agents shop; deterministic authorization checks before payments |
| OrderGuard — Safe AI Trading | Multi-agent trading research, backtesting, risk controls using Alpaca |
| OrderGuard — LLM reliability | Reduces LLM judges/tool selectors changing decisions when options are reordered |
| OrderGuard — Order management | Tracks e-commerce purchases, inventory, deliveries, resale profits |

It reviewed the **AI commerce security** one (not the founder's): Python · FastAPI · React · MCP · Razorpay; agent → OrderGuard ("Re-reads merchant state · Checks 13 rules · Issues single-use execution permission") → restricted payment executor ("Razorpay test-mode order · 9 post-payment checks · Audit evidence"). Agent never gets the payment credential; replay protection, idempotency, signed authorization records. Repo reports 811 passing tests. Sources: pills "Glama +1", "GitHub".
Gaps table: real-money deployment not demonstrated (test mode only); one internal test merchant; no production auth; no multi-tenancy; no independent evaluation; no adoption evidence; execution isolation within one process.
Ratings (qualitative): engineering prototype 8/10; production readiness 3/10; commercial validation 2/10.
Point made: "authorization at the execution boundary, rather than trying to make the agent itself incapable of mistakes" is the contribution; authorization gates, capability tokens, idempotency, audit trails are established techniques — moat must come from integrations, policy expressiveness, adoption, stronger guarantees in realistic adversarial deployments.
Alpaca trading OrderGuard (source pill "Starfield Labs"): multi-agent strategy discovery, backtests, adversarial agent, deterministic risk layer (position, buying-power, drawdown, market-session) before paper trades — "AI quantitative trading research platform", not reusable authorization infrastructure.

## Turn 2 — founder gives https://yashwant-bhyri.github.io/orderguard/ (2m 8s)

ChatGPT's review of the **founder's OrderGuard**: "A pre-trade authorization and risk-control system for autonomous AI trading agents." AI TRADING INFRASTRUCTURE · OPEN SOURCE · RESEARCH PROTOTYPE.
- Core concept: "you don't need to trust an AI agent to make financially safe decisions. You need to control the authority it has to execute them."
- Combines signed trading mandates, deterministic enforcement, shared risk budgets, behavioral ML, human review, auditable execution. Paper ledgers and simulated/recorded data only.
- Standout: deterministic authorization + agent-specific behavioral risk detection. Example: ten agents each submit a $9,000 buy under a $10,000 per-order limit → collectively a $90,000 position. Shared budgets/portfolio limits; risk model looks for coordinated purchases, rapid orders, repeated near-limit trading.
- Three good design decisions: (1) **models can restrict authority but cannot expand it** (classifier may hold a permitted trade, cannot override signed constraints); (2) **order valuation independently grounded** (poisoned "10-for-1 split" news → trusted reference price used); (3) **receiver independently checks authorization before committing** (strong "provided the receiver is genuinely the sole execution path").
- Reported results (repo, not rerun): **0/180** attack goals reached vs **7/180** bare model; **99.78%** bad notional stopped (held-out synthetic swarms at selected operating point); **0/334** hard red-team breaches (two low-cost attacker models); **140k** decisions/s (eight-process benchmark, one laptop).
- Red-team report admits attackers executed millions of dollars of simulated orders *inside* signed mandates — not hard breaches but financial exposure / budget consumption.
- Market context: Trading Technologies offers account/user limits, position & credit controls, price reasonability, monitoring, kill switches; SEC Rule 15c3-5 pre-trade obligations (pills "Trading Technologies +1"). So differentiation can't be "stopping orders that exceed limits". Proposed positioning: "An agent-native trust and risk layer that sits between autonomous decision-making systems and existing financial execution infrastructure." Targets prompt injection, fabricated tool output, model-intent drift, coordinated agents, human-delegated authority.
- Challenges table: no live venue; trusted-price tests use simulated sources; behavioral model generalization unknown; "independent auditor" is in-project code, not external audit; agent budget starvation documented; no customer validation.
- Most important unresolved problem: **boundary between authorization safety and economically safe behavior** — agent can obey every mandate and still trade terribly, starve others' budgets, or emit individually permissible but collectively harmful orders.
- Next proof: shadow deployment beside a realistic broker stack, measuring *incremental* protection over established pre-trade controls.
- Ratings: problem significance 9/10; architecture 8.5/10; prototype completeness 8.5/10; methodology/transparency 8/10; production readiness 3/10; commercial validation not established.

## Turn 3 — "does the website ... showcase any substance ... or is it just like fluff?" (1m 11s)

ChatGPT read the site source (HTML, JS, data), not a visual walkthrough.
| Website feature | Provides | Judgment |
|---|---|---|
| Swarm Theater | Animated replay of 1,000 simulated agents, orders, attacks, refusals, approvals | Substantive |
| Decision tape | Recorded orders: price, enforcement layer, verdict, explanation | Substantive |
| Trained models | Links to weight files, training details, eval results | Substantive |
| Proof charts | Benchmarks, attacks, scaling, risk detection, market scenarios linked to source | Substantive |
| Policy packs | Four policy templates: budgets, position caps, price bands, approval thresholds | Usable |
| Integration docs | Python, Node SDK, HTTP API, MCP for local use | Usable |
| Five-chapter film | Guided explanation | Presentation |
- Charts populated from generated `data.json` tied to committed results; rebuild script + consistency tests.
- Missing: can't connect brokerage, sign a live mandate in a hosted app, send own orders to a public backend, or run a new experiment in browser. Swarm Theater and decision tape are replays.
- Ratings: engineering/research showcase 9/10; usable online product 3/10.
- Proposed hero: interactive "Try an order" form (illustrative): AAPL, quantity, agent's claimed price, trusted price $222.70, "Check against $10,000 mandate" → "REFUSED — Order exceeds mandate. Agent's stated value: $9,812. Trusted value: $97,988." (Illustration only checks order-value cap.)

## Turn 4 — "if there is a marketing/launch website for Stripe's for a similar functionality ... how would they have done it?" (1m 52s)

Real Stripe examples cited (pill "AI-powered Fraud Detection Solution +3"): **Stripe Radar** "Stop fraud without stopping growth."; **Stripe Issuing** "Enable your agents to spend on the internet."; **Stripe Agentic Commerce Suite** (scoped payment tokens, credential protection, seller control).
- Key difference = order of presentation. OrderGuard says "eight-layer system with signed mandates, learned risk models...". Stripe-like: "Let AI agents trade. Keep control of every order."
- Hypothetical hero: "PRE-TRADE INFRASTRUCTURE FOR AI AGENTS — Give agents the freedom to trade. Keep the authority to decide. Signed permissions, real-time risk checks, and one auditable path to execution." CTAs "Try the sandbox" / "Read developer docs". Card: SIGNED MANDATE Verified, max order $10,000, allowed AAPL; INCOMING AGENT ORDER Refused, Buy 440 AAPL, claimed $9,812, verified $97,988; "No money moved · Decision recorded".
- Three capabilities instead of eight layers: "Set the rules once. Enforce them on every order."; "Catch risks that individual limits miss."; "Know why every order was allowed, held or refused."
- Integration paths table: Python (wrap agent loop), HTTP API (check proposed orders), MCP (guarded tools), Receiver + Node SDK (enforce at paper-ledger boundary).
- Evidence up front: **0/180** attack goals vs 7/180; **132/138** honest tasks completed vs **113/138** unguarded agent (synthetic). Caveat line: "Measured in controlled research environments. No live brokerage executions."
- Restructure table (today → redesign): headline → customer promise; animated swarm hero → interactive authorization demo; film early → short optional video; six questions → three customer problems; four model descriptions → three capabilities; many charts → 2–3 outcomes + evidence page; dev instructions at bottom → quickstart prominent; limitations at bottom → research-preview status near CTAs. Keep Swarm Theater as advanced demo: "See how OrderGuard protects 1,000 agents working together."
- Launch as three experiences: product website; developer experience; research & trust center. CTAs "Run the sandbox" / "Explore the API".
- Suggested positioning: "Autonomous agents. Human-defined limits." Secondary: "A thousand agents. One signed mandate." Rule: "make the first 30 seconds radically simpler, the first two minutes interactive".

## Turn 5 — "explain, what it lacks then?"

Seven gaps ranked:
| Priority | Gap | Why |
|---|---|---|
| Critical | 1. Hands-on product experience | can't try the authorization engine online |
| Critical | 2. Clear customer value | technology before customer problem |
| Critical | 3. Real-world validation | no live brokerage integration, deployments, external benchmarks |
| High | 4. Clear differentiation | why not conventional pre-trade risk software |
| High | 5. Focused user journey | all audiences get the same dense material |
| High | 6. Product-oriented demos | can't configure mandates and see fresh outcomes |
| Medium | 7. Production trust story | little on operations, reliability, integration readiness |
- Sandbox flow: choose mandate → submit simulated order → change price/qty/agent → see actual decision + explanation → try collusion or replay attack.
- Site numbers quoted: 140,302 decisions/s; zero hard breaches; 99.78% bad notional stopped.
- Buyer questions: reduces exposure? integrates with existing pre-trade controls? how many legitimate orders delayed? what if a service crashes? test without changing execution stack?
- Needed comparative claim: "Conventional pre-trade controls allow this dangerous agent behavior. OrderGuard detects or prevents it, with a measurable cost to legitimate activity."
- Over-promising copy: headline "Let the agent be wrong. Only the right orders come out." is misleading (can't guarantee economic correctness). Proposed: "Agents can make mistakes. Your execution limits stay enforced." "Holds at exchange scale" must be distinguished from real exchange deployment (laptop simulations).
- Three audiences: prospective brokerage customer (weakest served), developer (reasonable), researcher/security reviewer (strong).
- First three changes: (1) live interactive authorization playground against isolated simulated backend; (2) concise hero and narrative; (3) one comparative demo — realistic multi-agent failure passing ordinary controls, caught by OrderGuard, with false positives and legitimate work preserved measured.
- Status: research evidence strong for a prototype; product demonstration partial; commercial proof not established.
