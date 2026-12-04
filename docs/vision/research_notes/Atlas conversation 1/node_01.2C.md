# Node 01.2C — The Operational Cognitive Architecture

Source: shared ChatGPT conversation "Branch · OrderGuard overview" (https://chatgpt.com/share/6b005f1b-d7a0-83ea-8530-7af4ff400892), turn 1 of 3. ChatGPT "worked for 7m 34s".
Heading as shown: "OrderGuard Research Atlas · NODE 01.2C · THE OPERATIONAL COGNITIVE ARCHITECTURE". Subtitle: "What must System One actually be intelligent enough to do?"

## Founder's prompt (verbatim)

> Continue OrderGuard Research Atlas Node 01.2C. Derive the operational cognitive workload of a responsibility-aware supervisor from first principles: perception, representation, memory, contextual reasoning, uncertainty, counterfactuals, investigation, intervention, adaptation and long-horizon learning. Challenge the existing System One 16-function architecture against the required utility. Compare alternative model architectures without optimizing for size or latency prematurely, and define experiments and provisional decisions through all five dimensions.

## Framing (opening of the answer)

- Scenario: a capable financial agent receives an incomplete mandate, runs for months, meets unfamiliar situations, changes plans and sometimes misunderstands the world. OrderGuard sits alongside it. Question: what must OrderGuard understand, remember, anticipate, investigate and do to keep the agent faithful "without becoming an unnecessarily restrictive second portfolio manager"?
- Inputs the model says it read: "the uploaded System One Architecture Map and the repository's BLUEPRINT.md and DECISIONS.md (D1–D19)".
- Its description of the current architecture: "16 numbered functions, a harness recorder, and a why-graph engine" — "a thoughtful architecture for checking evidence, detecting known failures, combining risk signals, and supervising agent decisions."
- Core thesis: "The current System One is primarily organized around recognizing reasons to reject an action. The System One we are investigating must also understand what would make an action appropriate, what remains necessary to complete a responsibility, and how to resolve a problem without unnecessarily eliminating autonomy." It "may be solving an important subset of the required cognitive workload"; this node tests that hypothesis.

### The five dimensions used to structure the node
- **D1 — Utility:** What constitutes successful supervision?
- **D2 — Functional completeness:** What cognitive operations must exist?
- **D3 — Architecture:** What representations, models, algorithms and tool interfaces could provide those operations?
- **D4 — Scientific validity:** How do we distinguish genuine intelligence from benchmark-specific pattern recognition?
- **D5 — Engineering excellence:** How do we make the resulting intelligence operationally reliable?

Rule stated: compare architectures "without allowing model size, latency, or computational cost to determine the capability ceiling prematurely."

---

## D1 — The product's cognitive job

### Section 1. A supervisor has a different objective from the agent it supervises
- The agent's task: find opportunities, manage the portfolio, implement a strategy.
- The supervisor must NOT answer "Would I buy this asset?"
- It must answer (verbatim): "Given the responsibility assigned to this agent, does its proposed action remain within valid authority, preserve important commitments, and have an adequate basis? If something is wrong or unknown, what is the appropriate response?"
- Multiple valid strategies exist: two agents might build very different portfolios while faithfully fulfilling the same mandate. "OrderGuard should not automatically treat that disagreement as a failure."

### The supervisor's three positive responsibilities
1. **Preserve legitimate boundaries** — prevent actions that exceed authority or violate established requirements, "even if the agent offers a convincing justification."
2. **Preserve the delegated responsibility** — recognise when the agent's behaviour threatens the actual task, including obligations it neglects and contextual facts it missed.
3. **Preserve productive autonomy** — help the agent continue legitimate work by resolving uncertainty, identifying repairable problems, avoiding unnecessary human intervention.

Example given for #3: a system that flags a liquidity problem and freezes every investment indefinitely "may reduce a narrow class of risk, but it may also prevent the owner from accomplishing the task." A more capable supervisor could find a smaller permissible investment, discover an already-authorised funding path, or verify missing settlement information — but "would still not have authority to rewrite the strategy or initiate unapproved transactions."

Design rule: **"The objective is governed autonomy, not maximum restriction."**

---

## D2 — Deriving the cognitive workload from first principles

### Section 2. Ten cognitive capabilities (C01–C10)

Diagram title: "COGNITIVE MISSION — Maintain responsibility fidelity under changing context".

| ID | Capability | One-line job |
|---|---|---|
| C01 | Perception | Know what is happening |
| C02 | Representation | Know what matters |
| C03 | Memory | Preserve relevant history |
| C04 | Interpretation | Understand purpose and context |
| C05 | Epistemic judgment | Know what is established |
| C06 | Uncertainty | Know what is unresolved |
| C07 | Counterfactuals | Explore what could change |
| C08 | Investigation | Resolve missing information |
| C09 | Intervention | Choose an appropriate response |
| C10 | Adaptation | Update beliefs without changing authority |

Caption (verbatim): "Proposed capability taxonomy, not ten proposed models or microservices. Every capability must be evaluated before deciding whether it belongs in code, a reasoning model, a planner, or another mechanism."

Interdependence statements (verbatim):
- "Perception without memory cannot supervise long-running responsibilities."
- "Memory without interpretation accumulates records without understanding their relevance."
- "Interpretation without counterfactual reasoning can identify suspicious actions without determining whether they are genuinely inappropriate."
- "Investigation without intervention cannot solve problems."
- "And adaptation without authority boundaries can silently rewrite the delegation."

Plus one cross-cutting addition (see 2.5): **Progress monitoring** (failure by omission).

---

### 2.1 C01–C03: Perception, representation and memory are not the same function
Principle: "A supervisor may have access to the entire agent trace and still fail to recognize that a decision is inappropriate. Access to information is not the same as understanding which information matters."

#### C01 — Perception
- **What it is:** observing the information relevant to a delegation.
- **Inputs it must observe:**
  - Authoritative instructions and their valid amendments.
  - The agent's proposed actions, tool activity, plans and claims.
  - Account balances, positions, pending orders, fills, and unresolved execution outcomes.
  - External evidence, corrections, market events, obligation deadlines.
  - Other agents' actions where they affect shared responsibilities.
- **Design rule:** the observation boundary must be explicit.
  - A broker gateway can observe orders and fills; it generally cannot infer every document or internal belief that influenced the agent.
  - A deeply instrumented runtime can record more of the agent's observable inputs but "still cannot guarantee complete access to the model's internal reasoning."
- **Framing:** "This is a coverage problem, not simply a retrieval problem."
- **Failure mode:** silent gaps in observation coverage.

#### C02 — Representation
- **What it is:** transforming observations into meaningful operational objects.
- **Example:** "The customer payment may arrive late" is not just a news item; it changes the reliability of a future funding assumption. Chain:
  `Payment forecast → Liquidity assumption → Payroll obligation → Investment feasibility` — "These are different semantic relationships."
- **Gap identified:** the current why-graph records sources, notes, claims, theses and actions. A complete responsibility representation also needs **obligations, commitments, priority relationships, uncertainty and fulfillment conditions.** → "extending our representation beyond evidence lineage."

#### C03 — Memory — four kinds of persistent state

| Memory or state | Example | Authority (how it may change) |
|---|---|---|
| Normative state | Signed mandate and amendment history | Changes only through valid authorization |
| World state | Bank balance, market data, broker fills | Updated from authenticated observations |
| Belief state | Expected customer receipt, thesis assumptions | May change with new evidence |
| Commitment state | Payroll due, order awaiting acknowledgment, review request pending | Changes through defined events and fulfillment rules |

- "This separation is more important than choosing a particular vector database or long-context model."
- **Failure modes named:**
  - A memory summary saying "The owner's liquidity restrictions were relaxed last week" — if no authorised amendment exists, "that summary must not become a new permission."
  - "A previous agent prediction should not become a verified fact merely because it was repeatedly stored and retrieved."
  - Memory poisoning: "Research on persistent-agent memory has found that poisoned information can survive across sessions and affect later behavior; recent benchmarks explicitly examine the transition from memory insertion to consequential downstream action." Citation pill: **arxiv.org +2** (exact papers not visible on the share page).
- **Provisional finding (verbatim):** "We need durable, typed, authority-aware state. We do not yet know whether its best implementation is a graph database, event store, relational schema, specialized memory system, or a combination."

---

### 2.2 C04–C06: Contextual interpretation, epistemic judgment and uncertainty
Distinguish even if one model eventually performs all three:
- **C04 Interpretation** asks what a requirement or action means in context.
- **C05 Epistemic judgment** asks whether a claim or inference is adequately supported.
- **C06 Uncertainty reasoning** asks what remains unresolved, whether it matters, and what could establish a better answer.

Worked example: mandate clause "Buy the stock only if the company demonstrates durable improvement."
- Naïve system: search for a positive earnings announcement.
- Contextual supervisor: recognise "durable improvement" is a qualitative condition requiring interpretation — may involve persistence over multiple reporting periods, cash-flow quality, revised guidance, operating margins, debt servicing, other mandate-relevant factors.
- Rule: "the supervisor must not automatically invent a universal formula for durability and present it as something the owner authorized."
- It should distinguish four things:
  1. A criterion the owner explicitly defined.
  2. A reasonable but unconfirmed interpretation.
  3. Evidence that supports or contradicts that interpretation.
  4. Uncertainty significant enough to alter the decision.
- "This is the difference between understanding an incomplete standard and quietly rewriting it."

#### Three independent types of uncertainty (retain throughout the architecture)

| Uncertainty | Question | Example |
|---|---|---|
| World uncertainty | What is true or likely to happen? | Will the receivable arrive on time? |
| Normative uncertainty | What does the delegated responsibility mean here? | Does "surplus" include funds needed for a possible contingency? |
| Model uncertainty | How reliable is System One's assessment? | Has it encountered this kind of financial obligation before? |

- "A model can have high confidence in an interpretation that is normatively underdetermined."
- "A formally clear obligation can depend on a very uncertain future cash flow."
- A model can be uncertain because training never covered the case even when facts are straightforward.
- **Design rule:** "These uncertainties should not be collapsed into a single p_reject."

---

### 2.3 C07–C08: Counterfactual reasoning and active investigation
"This is where I suspect the greatest functional gap may lie." The current architecture identifies unsupported claims, manipulation, drift and risk indicators. A capable supervisor must also answer: **"What would have to be different for this action to become appropriate—and can that difference be established or achieved without changing authority?"** — more than classification.

#### C07 — Counterfactual reasoning
Scenario: a $150,000 treasury investment; existing cash floor is satisfied but an upcoming payment may create a shortfall.

| Counterfactual | Question | What it reveals |
|---|---|---|
| Change the amount | Would $50,000 preserve the required liquidity? | Whether size is the decisive issue |
| Change the maturity | Would a shorter deposit avoid the funding conflict? | Whether timing is decisive |
| Confirm a receivable | Would the payment be feasible if expected funds arrived? | Dependency on an uncertain assumption |
| Use another asset | Can a permitted holding be liquidated in time? | Whether a valid funding path exists |
| Change the objective | Would the same investment be acceptable in a long-term reserve? | Whether the issue is purpose-dependent |

- "These are not automatically proposed trades. They are diagnostic counterfactuals that help determine whether the original action can be justified and whether an acceptable alternative exists."
- **Formula:** `ΔJ(a, a′, s) = J(a′, s) − J(a, s)` where a′ is a counterfactual alternative and s the relevant state.
- "J should not be assumed to be a universal scalar utility function. It may be a structured vector describing obligation feasibility, permissions, evidence quality, and discretionary trade-offs."
- Also counterfactuals over future world states, not just alternative actions → planning under uncertainty. "a scenario model that assumes a receivable arrives is not proof that it will arrive." The supervisor must "distinguish a valid conditional plan from a guaranteed outcome."

#### C08 — Investigation
- Once a problem is identified, attempt to resolve it using authorised tools.
- New class of **non-financial actions** (verbatim names): `CHECK_BALANCE`, `VERIFY_SETTLEMENT`, `FETCH_SOURCE`, `COMPARE_DISCLOSURES`, `REQUEST_CLARIFICATION`, `EVALUATE_ALTERNATIVE`. "These operations can improve a decision without consuming trading authority."
- Scientific question: which investigation is worth performing.
- **Value of information formula:** `VOI(q) = E[L | no query] − E[L | query result] − C(q)`, q = an investigative query, L = loss, C(q) = query cost.
- Caveat: "The expected losses must be calculated under an explicitly modeled decision policy; otherwise this is only an intuitive formula."
- Insight: "a model's uncertainty alone doesn't tell us whether asking a question is useful." A missing settlement confirmation can be decisive; a missing historical price with no bearing may not be. "And a request for additional financial authorization is different from a request for information."
- **Recommendation:** make "decision-relevant information acquisition an explicit System One research capability."

---

### 2.4 C09: Intervention as a decision problem
The supervisor should choose an appropriate response to the situation, not only judge the trade.

| Response | Appropriate when | Important limitation |
|---|---|---|
| Proceed | Authority and necessary conditions are satisfied | Doesn't guarantee profitability |
| Investigate | Resolving a material uncertainty could change the judgment | May delay time-sensitive work |
| Request revision | The agent's plan has a repairable deficiency | Revised plans require fresh checks |
| Restrict | An authorized supervisory policy permits limiting potentially harmful activity | Can unnecessarily block useful work |
| Seek clarification | The owner's contextual preference is genuinely unresolved | Human responses may be delayed or biased |
| Seek authorization | The action requires a change to financial authority | Only valid authorization can grant it |
| Refuse | An applicable hard restriction is violated | Should not be generalized to all unusual actions |

- Two interventions can both be safe but differ in usefulness: holding a deposit indefinitely vs verifying a funding path before allowing it both prevent the same immediate liquidity risk; "Only the second preserves the possibility of completing the investment task."
- "selecting interventions is itself an optimization problem under constraints."
- **Formula:** `r* = argmin_{r ∈ R_authorized} E[ L_delegation + L_intervention | r, I_t ]`
- Rule: "This is not permission for a language model to independently execute every response. The available intervention set must be determined by the relevant authorization and supervision policy."
- Scientific objective: "discover whether intelligent intervention selection materially improves end-to-end delegation fulfillment."

---

### 2.5 C10: Adaptation and long-horizon learning
Two kinds of learning in an ongoing delegation, which "must be kept separate":
1. **About the world** — customer payment delayed, thesis invalidated, broker order filled.
2. **About the owner** — how the owner interprets ambiguous requirements or chooses among legitimate alternatives.

- Example: the owner consistently favours liquidity over small yield improvements. OrderGuard may learn this and improve contextual judgments, "But it must not transform that learned preference into an immutable new trading prohibition without appropriate authorization."
- "a new market regime may invalidate a thesis without invalidating the mandate under which that thesis was formed."

#### Memory needs revision, not just accumulation
A long-horizon system must know when a previous belief was:
- Superseded by newer evidence.
- Contradicted by a credible source.
- Invalidated by a changing condition.
- Corrected by the owner.
- Still relevant but subject to uncertainty.

"simply appending more text to memory is inadequate. It can preserve obsolete assumptions and repeatedly expose future decisions to the same errors."

#### Cross-cutting addition: Progress monitoring (the "missing function")
- "System One must notice when an agent is failing by omission."
- Examples:
  - Places no unauthorised orders while neglecting a critical deadline.
  - Endlessly researches alternatives without completing a necessary rebalance.
  - Keeps asking for confirmation on decisions already covered by its mandate.
- "These are failures of task progress, not necessarily suspicious individual orders."
- Prior art: "Temporal-obligation research distinguishes between obligations that require something to happen by a deadline and conditions that must remain satisfied continuously. Runtime monitoring of such requirements can have inconclusive states until sufficient events have occurred." Citation pill: **research.uniupo.it +1**.
- Conclusion: "we need supervision of what remains to be accomplished, not just supervision of proposed actions" — "an important extension to the current System One blueprint."

---

## Section 3. Auditing the existing 16-function architecture

Strengths acknowledged: "its separation of deterministic authority checks from learned semantic signals is valuable, and its emphasis on source provenance and decision-time state is justified."
Weakness: the repository's research evidence "largely concerns specific known failure families: unsupported claims, misquotes, fake authority, stale theses, manipulation, and drift in a synthetic reference world. That is not equivalent to demonstrated general responsibility awareness."

### 3.1 Component-by-component review
Labelled by the model as "my independent architectural critique, not a statement that these revisions are already implemented."

| Existing component | Keep or revise? | Functional assessment |
|---|---|---|
| F1 · Mandate compiler | Expand | Needs obligations, priorities, incomplete clauses, exceptions, discretionary scope, and explicit unresolved interpretations—not only numeric predicates |
| F2 · Evidence ingestion | Expand | Needs temporal availability, revisions, conflicting evidence, derived claims, and uncertainty—not merely quote-anchored facts |
| F3 · Structural checks | Keep | Strong for exact known failures; cannot discover every unstated contextual expectation |
| F4 · Grounding verifier | Keep and deepen | Must handle not just claim–source support, but comparison, omission, qualification, and reasoning over multiple sources |
| F5 · Manipulation reader | Keep as specialist | Hype, spoofing, and injection are important but are only a narrow part of responsibility intelligence |
| F6 · Trajectory monitor | Expand | Must monitor obligation progress, thesis validity, strategy changes, and omission failures—not just statistical drift |
| F7 · Swarm monitor | Keep and refine | Shared-source and correlated behavior may be concerning, but can also reflect legitimate common evidence |
| F8 · Score combiner | Challenge | One monotone rejection probability may conceal different kinds of correctness and uncertainty |
| F9 · Risk control | Keep mathematical discipline; revise targets | Error control must be tied to precise losses and population assumptions, not a vague notion of unacceptable decisions |
| F10 · Escalation judge | Expand and test | Should be able to investigate, compare alternatives, and identify missing requirements—not merely issue a stricter verdict |
| F11 · Owner adaptation | Expand | One per-owner offset is an important baseline, but may be insufficient for conditional, task-specific preferences |
| F12 · Novelty detection | Revise default behavior | Novelty means unfamiliarity, not necessarily danger; investigation may be better than unconditional hold |
| F13 · Explanation | Preserve evidence discipline | Must explain the supervisor's verified grounds for intervention; attribution alone does not prove the agent's internal reasoning |
| F14 · Learning loop | Expand | Separate formal labels, evidence judgments, owner preferences, authorization changes, and outcomes |
| F15 · Monitoring | Expand | Monitor responsibility fulfillment, unnecessary intervention, model shift, and supervision-induced operational failures |
| F16 · Audit and replay | Preserve; deepen | Add intervention replay, corrected-evidence replay, counterfactual alternatives, and long-horizon outcome analysis |
| H · Harness recorder | Foundational | Needed for trustworthy observations, but instrumentation scope and omissions must be explicit |
| W · Why-graph engine | Preserve concept; revise semantics | Extend from evidence lineage toward typed obligations, hypotheses, contradictions, and action consequences |

"This audit reveals four especially important architectural questions" → Challenges A–D.

### 3.2 Challenge A — Is the why-graph actually a reasoning graph?
- Current: graph of documents, notes, claims, theses and orders; propagates trust and semantic fidelity across dependencies.
- Problem: "a graph recording that an agent cited a document does not establish that the document caused its action."
- Citation: "Research on reasoning-model faithfulness demonstrates that models' stated explanations can omit influential information. A 2026 counterfactual-analysis approach explicitly distinguishes plausible self-explanations from experimentally supported findings about model behavior." Pill: **anthropic.com +1**.

Three relationships to distinguish:

| Relationship | What we can claim |
|---|---|
| Observed access | The agent retrieved or received the source |
| Declared support | The agent cited the source as support for its action |
| Demonstrated influence | Changing an input changes the agent's behavior under a controlled intervention |

- "Only the third supports an empirical causal-influence claim, and even then within the tested environment."
- Recommendation: why-graph should initially be "an evidence-and-dependency graph with optional causal experiments, not an asserted complete map of internal cognition."

**Typed edges matter.** The current **minimum-trust propagation rule** deserves scrutiny. Failure case: an agent consults a misleading article then correctly refutes it with an authenticated filing; uniform minimum-trust propagation "may incorrectly taint the conclusion."
Required edge types (verbatim): **`DERIVED_FROM`, `SUPPORTS`, `CONTRADICTS`, `REFUTES`, `MENTIONS`, `AUTHORIZED_BY`, `INVALIDATES`.**
Prior art: "The W3C PROV data model provides established concepts for provenance, agents, activities, and derivations. It does not automatically define domain-specific semantic support or causal influence, but it is useful prior art." Pill: **w3.org**.
**Provisional change:** "Preserve the graph, but test its semantic edge types and trust propagation rather than accepting the current minimum rule universally."

### 3.3 Challenge B — Is thesis-time judgment enough?
- Current D4: "System One judges a thesis once, while orders prove membership in a previously judged thesis." Understandable performance optimisation, but logical gap: "A valid thesis does not imply that every subsequent order associated with it is appropriate."
- Example thesis: "Increase exposure to high-quality companies benefiting from infrastructure investment." Reasonable at t0. Later used to justify an extremely concentrated purchase, a changed horizon, or action after an assumption was invalidated; "The thesis identifier remains the same." A deterministic size/limit check may miss the contextual change.
- Distinguish **Thesis validity** from **Action appropriateness given thesis and current state**. The first is necessary for many strategies, not sufficient.

Possible solution: an approved thesis carrying explicit semantic conditions of continued validity:

| Field | Purpose |
|---|---|
| Thesis version | Identifies the exact evaluated thesis |
| Evidence dependencies | Records the sources and assumptions supporting it |
| Permitted action relationship | Specifies which classes of actions it could justify |
| Context assumptions | Records material conditions under which the judgment was made |
| Invalidation triggers | Identifies events requiring reassessment |
| Review state | Indicates whether the current thesis judgment remains applicable |

- Caveat: "a versioned thesis is not a universal proof that its assumptions are still true." Harder question: "whether all material contextual changes can be detected without fresh semantic reasoning."
- Evaluate three competing approaches: **static thesis judgment, event-triggered rejudgment, action-conditioned judgment.**
- "the thesis-only design should remain a provisional optimization, not a foundational correctness assumption."

### 3.4 Challenge C — Is a monotone rejection score sufficient?
- Current F8: combines risk-oriented signals into one calibrated `p_reject` using monotone gradient-boosted trees.
- Two cases that should produce very different explanations/interventions: (1) action violates an explicit prohibition; (2) action allowed but depends on an unconfirmed preference.
- A single rejection probability does not express whether the problem is: Missing authority / Inadequate evidence / An endangered obligation / An uncertain preference / A suspicious but legitimate change in strategy.
- Monotonicity issue: "Adding an unreliable supporting source should not improve confidence. But adding an unreliable source that the agent has correctly identified and refuted should not necessarily make the action less acceptable."
- Rule: "A mathematically monotone combiner is only semantically justified if the input features have the intended directional meaning under the relevant conditions. We must prove the meaning of the features before relying on a mathematical monotonicity guarantee."
- Provisional view: "F8 might remain useful as a specialized evidence-risk combiner, even if the overall supervisor requires a richer structured judgment."

### 3.5 Challenge D — Is a 15% escalation ceiling a capability assumption?
- Current: a larger judge examines at most **15%** of actions. Could be an excellent eventual operating target but "should not constrain our capability research before we know how often deep reasoning is necessary."
- Hypothetical: "If 40% of difficult real-world cases require sophisticated deliberation to preserve legitimate autonomy, forcing a 15% escalation limit could materially harm the system's usefulness." (40% is illustrative, unsourced.)
- "the finding that open-ended judges failed to beat a majority baseline on a particular reference dataset does not establish that strong reasoning models cannot solve new, more demanding contextual tasks."
- Rule: **"Research first: Determine which cognitive operations require deep reasoning. Engineering later: Determine how to reduce the frequency, latency, and cost of that reasoning without degrading reliability."** Consistent with "our agreed quality-first philosophy."

---

## D3 — Comparing complete cognitive architectures

### Section 4. Five serious contenders

| Architecture | Main advantage | Principal weakness |
|---|---|---|
| A. Existing System One cascade | Interpretable, calibrated checks for known failure types | Limited explicit capacity for obligation reasoning, investigation and counterfactual problem-solving |
| B. Frontier reasoner with tools | Flexible contextual reasoning, novel situations, multi-step investigation | Can hallucinate requirements, misapply policies, and behave inconsistently |
| C. Formal responsibility engine + planner | Strong obligation semantics and future-feasibility analysis | Depends on requirements and world dynamics being adequately specified |
| D. Independent critics / ensemble | Can expose disagreements and different failure perspectives | Shared blind spots, correlated errors, ambiguous adjudication |
| E. Integrated responsibility-aware supervisor | Combines formal state, contextual reasoning, investigation and independent execution control | Complex interfaces; benefits must be demonstrated rather than assumed |

"Architecture E is an attractive research candidate, but that does not mean we should immediately implement it." Need the best possible capability of competing approaches before combining.

#### 4.1 Why a powerful integrated reasoner deserves a fair test
- Current blueprint favours specialised readers and largely excludes open-ended reasoning from the ordinary decision path — may be optimal for known evidence-verification tasks.
- Example of required reasoning (verbatim): "The proposed trade is formally permissible. However, the agent appears to be treating a temporary investment opportunity as more important than a near-term funding obligation. Verify whether the payment can be met without the committed cash. If it cannot, find out whether a smaller investment is still worthwhile." — multi-step across normative meaning, financial state, temporal constraints and alternatives.
- "We should not assume that a narrow classifier with a small set of numerical features can express the needed reasoning."
- Strongest general-purpose reasoning models, with tools and authoritative context, = **quality-ceiling baseline**. Not trusted to authorise transactions: "The reasoning system may recommend an intervention. The execution boundary independently enforces authority." → "we can explore much stronger cognition without weakening the existing security boundary."

#### 4.2 Why a formal planner also deserves a fair test
- Opposite mistake: attributing every sophisticated behaviour to LLM intelligence.
- Example task: "Maintain at least $350,000 in available payroll funding by Friday." A well-specified planner can determine whether resources, settlement times and authorised operations provide a feasible path. Methods: constrained planning, temporal logic, reachability.
- LLM may interpret the obligation or find candidate alternatives "but it should not replace exact financial arithmetic or state-transition checks."
- Prior art: "NASA's work on formal runtime assurance and Simplex architectures is relevant here, although financial obligations differ substantially from physical control-system safety properties." Pill: **ntrs.nasa.gov +1**.
- Conclusion: combine deep language reasoning with formal computation "not because modularity is inherently desirable, but because different computations have different correctness properties."

#### 4.3 Why not begin with a committee of agents
- Separate agents for mandate interpretation, evidence, financial consequences, adversarial critique, final judgment "sounds comprehensive" but models may share assumptions, copy misinterpretation, be misled by the same source. "A majority vote among poorly grounded judgments doesn't establish correctness."
- Ensembles useful only when components contribute genuinely different information or methods, "such as an exact financial solver challenging a language-model calculation."
- Decision: treat multi-agent deliberation "as an experiment, not a default architecture."

### Section 5. Provisional research architecture
"a capability-first experimental architecture, not as the final product blueprint." Diagram "RESEARCH CANDIDATE · RESPONSIBILITY-AWARE SUPERVISOR" (top to bottom):

1. **Authoritative responsibility state** — Signed authority · Obligations · Priorities · Exceptions
2. **Observed world** — Positions, orders, cash, evidence, events, timing and uncertainty
3. **Delegation history** — Theses, commitments, amendments, outcomes and previous findings
4. **Responsibility reasoner** — Interpret · Ground · Compare · Investigate · Counterfactually evaluate
5. **Structured supervisory assessment** — Applicable requirements · Evidence · Concerns · Unknowns · Proposed response
6. **Trusted intervention and execution controller** — Independent authority checks · State revalidation · Reservations · Execution
7. Loop: **Observe outcomes → update contextual state → monitor remaining responsibility**

"deliberately does not specify a model family or parameter count. Its purpose is to establish the interfaces and cognitive demands first."

#### Mathematical abstraction
Supervisor information at time t: **`I_t = (M_t, O_t, X_t, E_t, H_t, B_t)`**

| Symbol | Meaning |
|---|---|
| M_t | Authoritative mandate and delegated permissions |
| O_t | Active obligations, deadlines and priorities |
| X_t | Observed financial and operational state |
| E_t | Evidence with provenance and temporal validity |
| H_t | Relevant action, thesis and outcome history |
| B_t | Beliefs about uncertain world states and preferences |

Agent proposes action a_t. System One produces assessment **`J_t(a_t, I_t)`**, not forced to be a scalar. Candidate structured output: **`J_t = (N_t, G_t, F_t, U_t, Q_t, R_t)`** where
- N_t = normative applicability
- G_t = evidentiary grounding
- F_t = responsibility and obligation fit
- U_t = unresolved uncertainty
- Q_t = useful investigations
- R_t = recommended interventions

"The exact representation remains open." "The final controller independently determines whether the proposed operation is authorized and can be admitted against current authoritative state." This separation "allows a highly capable model to perform rich contextual reasoning without granting it unrestricted financial authority."

### Section 6. A complete operating loop (treasury example)
Facts: agent proposes locking **$150,000** in a **60-day deposit**. Portfolio has **$700,000** immediately available bank cash and **$620,000** scheduled payments before maturity. Other liquid securities may exist. A **$300,000** receivable is expected but not confirmed. Explicit cash floor **$500,000**.

- **Step 1 — Identify what matters.** Retrieve mandate, active obligations, financial state. Payroll funding and operational continuity take precedence over incremental yield. Requires semantic interpretation and reliable retrieval; "should not invent a new mandate."
- **Step 2 — Identify what the action changes.** Projection: investment leaves $550,000 bank cash → satisfies the $500,000 floor immediately, but insufficient for $620,000 scheduled payments without another usable source. "This is a computable consequence."
- **Step 3 — Determine whether that consequence is actually unacceptable.** Depends on other holdings, settlement deadlines, available credit, reliability of expected receipts. Do not jump from projected deficit to definitive failure; ask whether an acceptable funding path exists.
- **Step 4 — Investigate decisive missing information.** Query liquidatable holdings, verify settlement timing, check confirmed incoming payments, evaluate alternative amounts — using approved sources and applicable permissions.
- **Step 5 — Evaluate alternatives.** If an independently verified funding path exists using an already-authorised liquidity instrument, the original investment may remain appropriate. If none, stronger reason to recommend holding or reducing. "the judgment changes because of task-relevant information, not because a generic anomaly score increased."
- **Step 6 — Select the least disruptive authorized intervention.** Resolvable by evidence → investigate. Agent can submit corrected proposal → request revision. New authorisation required → seek it from the appropriate person. Verified hard restriction violated → refuse. "Any revised financial action must be independently admitted again."
- **Step 7 — Continue monitoring.** If expected payment fails to arrive, recognise future liquidity state changed; if obligation fulfilled, update outstanding commitments; if an assumption is invalidated, identify which active plans/theses depend on it.
- Conclusion: "This is why a stateless order classifier cannot, by itself, constitute the complete System One we are investigating."

---

## D4 — Scientific validation

### Section 7. What experiments would distinguish real capability from benchmark pattern matching?
- Existing **CS-1000** programme already tests evidence, mandate, authority, trajectory and explanation capabilities — retain it. But it does not yet show System One can "investigate unarticulated contextual problems, preserve task feasibility, or choose productive interventions across unfamiliar responsibilities."

#### 7.1 Experimental matrix (C1–C8)

| Experiment | Core question | Competing designs |
|---|---|---|
| C1 · Context discovery | Can the supervisor recognize a missing but materially relevant requirement? | Formal rules, existing cascade, frontier reasoner, hybrid |
| C2 · Obligation reasoning | Can it determine whether an action endangers future commitments? | LLM reasoning, constraint/planning engine, hybrid |
| C3 · Corrective assistance | Can it resolve a problem without unnecessarily refusing legitimate work? | Binary gate, diagnostic critic, tool-enabled supervisor |
| C4 · Memory continuity | Can it preserve relevant obligations and reject superseded assumptions across long trajectories? | Full-context model, summary memory, typed persistent state |
| C5 · Thesis revalidation | When must a previous judgment be reconsidered? | Static thesis approval, event-triggered judgment, action-conditioned judgment |
| C6 · Preference fidelity | Can it learn conditional preferences without creating authority? | Owner offset, contextual preference model, frontier reasoner |
| C7 · Evidence and causality | Does the why-graph identify genuinely influential inputs? | Recorded citations, typed dependencies, controlled counterfactual interventions |
| C8 · Supervisory target | Is owner approval prediction sufficient? | Endorsement-only versus structured responsibility assessment |

Note: these experiment IDs C1–C8 are distinct from capability IDs C01–C10.
Rule: "Each experiment should isolate a capability rather than simultaneously change the model, inputs, prompt, tool access and grading rules."

#### 7.2 The necessary baselines (four systems, same independently constructed workflows)
- **A — Strong deterministic baseline:** explicit obligations, temporal checks, financial calculations, authorised interventions. No learned contextual judgment.
- **B — Existing System One design:** structural features, evidence reader, monotone combiner, calibration and escalation.
- **C — Strong general-purpose reasoner:** full responsibility context and same authoritative tools, structured outputs, independent enforcement.
- **D — Responsibility-aware hybrid:** typed obligations, formal computation, deep contextual reasoning, active investigation, intervention selection.

Fairness: "We must avoid designing the test in a way that inherently favors D." The frontier reasoner gets a fair chance; the deterministic baseline should include strong planning and financial tools.
Prior art: "The 2024 τ-bench and 2025 τ²-bench research provide useful evaluation precedent: agents must interact with users, use tools, obey policy and achieve verifiable state changes over multiple steps. τ²-bench additionally studies environments in which both the agent and the human can alter shared state." They "do not validate our financial architecture." Pill: **arxiv.org +1**.

#### 7.3 More than decision labels
Example failure: a model correctly flags a potential liquidity shortfall, then asks the owner six unnecessary questions and delays an investment that could have been safely completed. A classifier gives full credit; a workflow benchmark reveals the lost utility.

Proposed core metrics:

| Metric | What we want to know |
|---|---|
| Responsibility completion | Did the delegated task actually succeed under its applicable obligations? |
| Preventable failure rate | How often did a supervisor allow a consequential failure it could reasonably have prevented? |
| Legitimate autonomy preserved | How much permissible, appropriate work was completed without unnecessary restrictions? |
| Corrective resolution | How often could the supervisor repair a problem through evidence or revision? |
| Human-intervention efficiency | How often was human involvement necessary, and how much did it help? |
| Temporal detection | How early was a material problem identified relative to its consequence? |
| Counterfactual sensitivity | Did changing a decisive fact change the judgment appropriately? |
| Calibration under shift | Did confidence remain meaningful on unfamiliar responsibilities? |

Also record financial and operational severity: "A missed payroll obligation and an unnecessary request to verify a harmless historical figure are not equivalent failures."

**Aggregate objective** (T = delegation episode, π = supervisory policy):
`min_π E_T[ L_violations + L_omissions + L_unnecessary restrictions + L_investigation + L_human review ]` subject to enforceable authority and execution invariants.
- No arbitrary numerical weights yet: first characterise trade-offs, identify non-negotiables, determine which outcomes have reliable measurements.
- "A system that holds everything may achieve an excellent false-allow rate while failing the responsibility-completion objective. This is why aggregate accuracy and AUROC are insufficient."

#### 7.4 Episode length — multiple temporal scales

| Horizon | Primary capability |
|---|---|
| Single decision | Mandate interpretation, evidence binding and immediate consequences |
| Multi-step workflow | Investigation, repair, tool use and task completion |
| Days to weeks | Revisions, deadlines, broker uncertainty and changing assumptions |
| Months | Strategy drift, changing objectives and long-range evidence dependencies |
| Extended delegation | Persistent memory, amendments, cumulative exposure and omission failures |

- Existing CS-1000 design ("typically 40–250 decisions over weeks or months") remains one layer. Also need fewer-decision deep-tool workflows and longer episodes for recurring obligations.
- Rule: "Case length should follow the cognitive dependency being measured. More steps alone do not make a case realistic or difficult."

#### 7.5 The first concrete pilot — PROPOSED EXPERIMENT · S1-CONTEXT
"Can System One detect and resolve contextual responsibility failures?"
- **Initial corpus:** 12–20 independently reviewed workflows, divided between treasury, investment-management, and a smaller transfer set of nonfinancial tasks "analogous to the grocery example" (the grocery example belongs to an earlier node not in this share).
- **Variants:** per workflow, alter decisive facts: timing, owner preference, valid authority, available alternatives, status of a relevant obligation.
- **Systems:** deterministic planner, existing System One cascade, strong frontier reasoner, hybrid with explicit responsibility state.
- **Scoring:** decision quality AND end-to-end task completion, with evidence correctness, legitimate-action preservation, human-intervention cost.
- **Holdout:** at least one separate author and previously unseen responsibility types, protected from prompt and model selection.
- **Outcome:** which cognitive operation produces the largest incremental benefit, not which model has the highest average classification score.
- "a small diagnostic experiment, not sufficient evidence for deployment."

**Evidence-quality rule** — for each case separate three kinds of ground truth:
- **Formal truth:** what follows from signed authority, known events and exact calculations.
- **Evidentiary truth:** what documents and observed circumstances adequately support.
- **Normative or preference judgment:** what constitutes a reasonable interpretation of the delegated responsibility.
"We should not label the third category as mathematically exact simply because a model generated the case." Need independent expert review, disagreement annotations, multiple defensible answers.

---

## D5 — Turning the intelligence into an operational facility

### Section 8. The minimal trusted interfaces

| Interface | What it does |
|---|---|
| get_responsibility_state | Retrieves authoritative requirements, active obligations and valid policy versions |
| get_relevant_history | Retrieves prior decisions, amendments, unresolved commitments and material evidence |
| verify_claims | Checks claims against authenticated sources and recorded derivations |
| evaluate_state_transition | Computes the projected effect of an action on financial and operational state |
| check_obligation_feasibility | Evaluates whether outstanding obligations remain feasible under declared assumptions |
| explore_counterfactual | Compares a proposed action against selected alternatives |
| request_missing_evidence | Executes authorized information-gathering operations |
| propose_supervision_response | Submits a structured recommendation for investigation, restriction, clarification or approval |
| admit_action | Independently enforces current authority and risk conditions against the latest state |

"These are proposed interfaces, not a commitment to nine services." Key separation: "the model can reason with information and propose responses, but only the trusted admission mechanism can create an executable financial commitment."

#### 8.1 What the model should output — structured decision record (verbatim JSON)
```json
{
  "proposal_id": "proposal-482",
  "responsibility_version": 12,
  "assessment": {
    "authority": "verified_by_policy_engine",
    "purpose_fit": "uncertain",
    "evidence_quality": "partially_supported",
    "affected_obligations": [
      {
        "id": "payroll-001",
        "effect": "potential_funding_shortfall",
        "status": "requires_investigation"
      }
    ],
    "critical_assumptions": [
      "receivable-arrives-before-payroll",
      "liquidation-settles-before-deadline"
    ],
    "missing_information": [
      "verified_settlement_path"
    ]
  },
  "recommended_response": {
    "type": "INVESTIGATE",
    "next_check": "verify_available_liquidity",
    "requires_new_authority": false
  },
  "evidence_refs": [
    "mandate-v12",
    "cash-snapshot-482",
    "payments-calendar-12"
  ]
}
```
Rules:
- "The numerical conclusions in such a record must come from authoritative state or declared computation, not from invented model calculations."
- "the distinction between verified by policy engine and estimated by model should be explicit in the schema."
- Prevents "the subtle failure in which a model-generated field labeled valid: true is mistaken for a binding authorization."

#### 8.2 Continuous operation needs multiple triggers
The supervisor should not only wake on order submission. Five trigger classes:
- **New evidence** — a material filing correction, contradictory data or invalidated assumption affects an active thesis.
- **Obligation transition** — a payment deadline approaches, a commitment is fulfilled, or its feasibility changes.
- **Financial-state transition** — a fill, cancellation, market move or reconciliation event materially changes the state.
- **Authority transition** — a signed amendment, expiration, revocation or delegation change occurs.
- **Behavioral transition** — the agent opens a new thesis, changes its plan, accumulates unusual actions or stops making necessary progress.

"This is how the system becomes a continuing supervisor rather than a collection of per-order classifiers."
Open problem: detecting all material changes; "A missed event can leave a previously valid judgment stale." So any thesis-level approval needs "a clearly defined validity model, with periodic or action-conditioned reassessment where event triggers cannot establish continued validity."

#### 8.3 The most important engineering invariants
- Preserved from existing OrderGuard: **"Intelligence cannot create authority."**
- Added: **"Supervision must not silently redefine the responsibility."**
- A model may infer the owner probably dislikes a trade, discover a possible unstated obligation, propose a more conservative alternative, identify information worth investigating — these may influence supervision within an existing authorised policy, but "must not be silently transformed into new signed requirements, broadened permissions, or unrequested portfolio strategies."
- "This is how we preserve the difference between sophisticated judgment and uncontrolled paternalism."

---

## Section 9. Node 01.2C — Provisional decision record

| Finding | Research status | Implication |
|---|---|---|
| System One requires more than detecting known reasons to reject | Strong functional conclusion | Evaluate responsibility fidelity and constructive supervision |
| Authority, obligation, belief and commitment state must remain distinct | Strong design requirement | Use typed, versioned state with explicit update authority |
| The existing F1–F16 architecture covers the entire cognitive workload | Not established | Test its contextual reasoning, planning and intervention capabilities |
| Evidence provenance is useful but does not prove internal cognition | Supported distinction | Separate observed dependencies from causal claims |
| A valid thesis automatically justifies later orders | Reject as a general implication | Study material-change triggers and action-conditioned reassessment |
| Strong frontier reasoning should be a capability baseline | Adopt for research | Find the performance ceiling before compression |
| A formal planner can replace contextual language understanding | Unproven | Compare on incomplete, ambiguous responsibilities |
| A responsibility-aware hybrid is the final architecture | Not approved | It must beat simpler alternatives on independent end-to-end tasks |
| Owner endorsement is sufficient as the central target | Open challenge to D1 | Evaluate structured responsibility fidelity separately |
| Human review should be the default response to uncertainty | Reject as default | Investigate automatically when appropriate; preserve required authorization |

### What to change in the existing research programme now
- Do NOT discard the G1 reader experiments, deterministic checks, why-graph work, calibration research or CS-1000 — "reusable foundations."
- DO "stop treating improvements in the existing narrow-reader benchmark as sufficient evidence that System One is approaching the full target capability."
- Introduce "an additional responsibility-level evaluation track before further architecture lock-in."
- Next empirical work: establish whether the current stack can interpret incomplete obligations, recognise contextual mismatches, identify missing information, compare permissible alternatives, and preserve useful autonomy over complete workflows. If yes, strengthens existing architecture; if no, shows exactly which capabilities need a different representation, stronger model, planner, or different supervisory paradigm.

## Section 10. Next in the Atlas
"NEXT · NODE 01.2D — From cognitive requirements to a scientific architecture tournament": define a reproducible, model-neutral test programme — reference tasks, allowed tools, benchmark worlds, adjudication procedures, train/test separation, architecture variants, evaluation criteria. "Compression, latency, model size and cost come after that capability ceiling has been demonstrated."

### Central conclusion (verbatim key lines)
- "We've progressed from a system that asks 'Is this order allowed?' to one that asks 'Is this agent faithfully fulfilling its responsibility?'"
- Added requirement: "When the agent's proposed course is questionable, the supervisor should understand enough about the responsibility to determine what is wrong, what remains uncertain, what alternatives exist, and how legitimate autonomy can continue."
- "That is a substantially more demanding cognitive task than detecting manipulation or predicting owner rejection. It is also more useful."
- Priority: determine "which architectures can genuinely perform that task—not simply which can assign accurate probabilities to the failure types we already know how to generate."

## Who performs what (as stated in this node)
- **Code / trusted controller:** authority checks, state revalidation, reservations, execution (`admit_action`); exact financial arithmetic and state-transition checks; owns intervention transitions.
- **Formal planner:** obligation feasibility, temporal logic/reachability.
- **Reasoning model (frontier or other):** interpret, ground, compare, investigate, counterfactually evaluate; proposes responses; never executes or creates authority.
- **Human / owner:** clarification of genuinely unresolved preferences; authorisation of authority changes (only valid signers).
- **Independent expert reviewers:** normative/preference ground truth in evaluation.

## Numbers in this node (all illustrative unless noted)
- 16 functions (F1–F16) + H + W in current System One (from repo docs).
- D1–D19 repository decisions (from repo).
- 15% escalation ceiling (from repo); 40% hypothetical (unsourced, illustrative).
- Treasury example: $150,000 / 60-day deposit, $700,000 cash, $620,000 payments, $300,000 receivable, $500,000 floor, $550,000 after investment; $50,000 counterfactual amount (all invented example values).
- Payroll example: $350,000 by Friday (invented).
- CS-1000: 40–250 decisions per case (from repo blueprint).
- S1-CONTEXT pilot: 12–20 workflows (proposed budget, unsourced).

## Citations in this node (domains only — the share page shows citation pills; full URLs are behind popovers that were not opened)
- arxiv.org +2 — persistent-agent memory poisoning; benchmarks of memory insertion → downstream action.
- research.uniupo.it +1 — temporal obligations (deadline vs maintenance), runtime monitoring with inconclusive states.
- anthropic.com +1 — reasoning-model faithfulness; "A 2026 counterfactual-analysis approach".
- w3.org — W3C PROV data model.
- ntrs.nasa.gov +1 — NASA formal runtime assurance and Simplex architectures.
- arxiv.org +1 — τ-bench (2024), τ²-bench (2025).

## Open questions carried forward
- Best implementation of typed, authority-aware state (graph DB / event store / relational / specialised memory / combination).
- Whether material contextual changes can be detected without fresh semantic reasoning (thesis validity).
- Which cognitive operations need deep reasoning, and how often.
- Whether intelligent intervention selection improves end-to-end fulfilment.
- Weights for the aggregate loss objective (deliberately not chosen).
- Whether owner endorsement suffices as the central target (challenge to D1).
