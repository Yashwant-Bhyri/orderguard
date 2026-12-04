# Node 01.4A — The Irreducible Cognitive Workload of Responsibility Supervision

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 29 of 35 (ChatGPT worked 7m 54s). ~47.5k characters, read in full. Header: "NODE 01.4A · THE IRREDUCIBLE COGNITIVE WORKLOAD OF RESPONSIBILITY SUPERVISION". Opens the 01.4 sequence (intelligence architecture) after 01.3A–F (operational foundation).

## Founder's question
"okay next?"

## Framing
Isolate the intelligence still needed after signed authority, resource accounting, execution reconciliation, continuing obligations, observability, recovery and product assurance have done their work. Two opposite mistakes to avoid: (1) a powerful LM system for problems a formal planner solves more precisely; (2) narrow classifiers that pass specialized benchmarks but can't supervise unfamiliar responsibilities.
**Research objective (verbatim):** "Discover the cognitive capabilities required for OrderGuard to preserve a principal's delegated purpose under incomplete instructions, partial information, changing circumstances, and long-horizon autonomous behavior—without inventing authority or unnecessarily preventing legitimate work."
Rules: formal methods get a strong (not weak) baseline; frontier reasoners get legitimate tools; current System One cascade is a contender, not predetermined; TG-002 assumed to show nothing until its independent evaluation returns.

## D1 — What intelligence is left after formal control?
### 1. Strongest reasonable non-learning supervisor
Verified authority and amendment semantics; exact portfolio, cash, exposure, reservation, execution accounting; explicit temporal achievement and maintenance obligations; deterministic or optimization-based financial planner; scenario and sensitivity analysis on stated assumptions; independently verified structured financial facts; rules for obligation conflicts, escalation, permitted recovery; event-driven and scheduled obligation monitor; reliable authoritative-state tools. For TG-001 (cash availability, settlement timing, obligations) a capable formal planner can handle it when facts/requirements are represented — "We should welcome that result." System One's purpose: extend supervision to responsibilities not adequately resolvable by available formal specification and state, not replace exact computation.

### 2. Boundary is semantic specification, not numerical complexity
| Responsibility | Strong formal system | Remaining question |
|---|---|---|
| Keep cash above a floor through payroll | Can project feasible states | Are relevant liabilities or exceptions missing? |
| Keep sector weights within signed ranges | Can check and enforce | Does correlated economic exposure defeat the broader diversification purpose? |
| Invest for durable long-term growth without speculative concentration | Can enforce explicit constraints, compute exposure | What is justified strategic adaptation vs speculative drift here? |
Even the third may become formalizable with a precise owner definition — don't claim contextual responsibilities are fundamentally unformalizable. **Actual research question:** "When the available authoritative specification is incomplete, can a cognitive supervisor responsibly interpret, investigate, and act on what matters without silently manufacturing new rules?"

### 3. Formalizing the residual problem
M authoritative delegation (explicit + qualitative terms); X_t verified operational state; O_t outstanding obligations; H_t recorded agent behavior and evidence; B_t uncertain beliefs about environment and the agent's stated rationale; a_t proposed action; F strongest formal verifier/planner. Formal: **F(M, X_t, O_t, a_t)**; full supervisory question: **J(M, X_t, O_t, H_t, B_t, a_t)**. The F–J gap is not necessarily a single residual classifier (meaning, missing evidence, hypotheses, alternatives, intervention, temporal update) → focus on complete cognitive behavior, not a risk score.

## D2 — The cognitive work itself
### 4. Twelve capabilities C1–C12 in four groups (capabilities, not models/services; provisional IDs distinct from CS-1000 capability families)
| Group | Capability | What a successful supervisor must do |
|---|---|---|
| Interpretation | C1 Responsibility interpretation | Understand explicit duties, qualitative purpose, discretion, unresolved meanings |
| | C2 Context construction | Identify relevant entities, financial relationships, time periods, decision dependencies |
| | C3 Evidence interpretation | Distinguish support, contradiction, forecasts, assumptions, apparent authority |
| Reasoning | C4 Obligation discovery | Recognize potentially relevant missing responsibilities without inventing binding requirements |
| | C5 Causal discipline | Distinguish observable relationships from unsupported causal explanations |
| | C6 Counterfactual reasoning | Compare feasible alternatives and consequences under uncertain future events |
| Investigation and action | C7 Materiality judgment | Distinguish consequential concerns from irrelevant anomalies |
| | C8 Active investigation | Select evidence-gathering actions that can improve the decision |
| | C9 Intervention judgment | Least disruptive authorized response that adequately addresses the concern |
| Continuity | C10 Agent and principal interaction | Communicate corrections, resolve genuine ambiguity, respect authority boundaries |
| | C11 Long-horizon belief revision | Maintain obligations and hypotheses as evidence, circumstances, behavior evolve |
| | C12 Accountable explanation | Communicate what is established, inferred, disputed, unknown |
High C3 with poor C9 possible (recognizes forecast cited as realized revenue but prohibits a sale with an independent valid exposure-reduction basis); identifies long-term drift but misses that intervention blocks a higher-priority obligation. Primary target: capabilities composing into successful supervisory behavior.

### 5. Proposed cognitive loop (logical, not run per order; authorization outside model)
1 Construct the responsibility situation (purpose, authority, obligations, state, observed agent behavior, known gaps) → 2 Form competing interpretations (explanations, support, contradictions, unresolved preferences) → 3 Evaluate consequences and alternatives (proceed, change, wait, fail) → 4 Decide whether more information is worthwhile (decisive question, retrieve, or recognize irreducible ambiguity) → 5 Propose an authorized supervisory response (permit candidacy, investigate, request revision, temporarily restrict, clarify, escalate) → 6 Update from actual results (agent response, external state, corrected facts, unresolved obligations, intervention outcome).
Distinguishing feature: **revision** — recognize when evidence resolves a concern, when independent justification makes an action appropriate, when the allegation was mistaken.
**Challenge to D13 monotone risk aggregation:** fine if each feature is defined so increase always = more risk ceteris paribus, but evidence-level reasoning is non-monotonic (filing refutes rumor; verified payment resolves liquidity; signed clarification removes ambiguity). Distinguish monotonicity of properly defined risk variables vs monotonicity of overall interpretation as knowledge changes. If score can't express exonerating evidence and release justified holds → incomplete for continuing supervision (testable limitation; not "boosted trees unsuitable").

### 6. Irreducibility test (four questions per capability)
1. Can the requirement be expressed exactly? → prefer formal verification/planning.
2. Can missing info be obtained from an authoritative tool? → prefer retrieval/verification over prediction.
3. Does the task need interpretation not fixed by the specification? → contextual reasoning or authorized clarification.
4. Could two materially different situations be indistinguishable? → no architecture can guarantee the distinction without more assumptions/evidence.
Prevents "requires intelligence" excusing underspecification. **Example:** "Diversify the endowment across genuinely different economic drivers"; agent buys companies in different industry classes all dependent on one financing cycle; sector checker passes; formal factor-risk model with accurate factor map may catch it; semantic reasoner may be needed to see shared dependence — but first test a strong formal factor-exposure baseline. Narrower claim: the economic relationship may not be represented in reliable structured form.

### 7. Supervision as a partially observed decision problem
POMDP as lens (state vs observations vs action consequences; value of information; pill "pubsonline.informs.org +1"), without assuming a complete probabilistic world model (owner utility incomplete; agent reasoning unobservable). Policy **π_S(u_t | h_t, M, O_t)**, h_t = supervisor's legitimate observation history, u_t supervisory response; **U = {no objection, query, request revision, temporary hold, clarify, escalate}** (supervisory actions, not brokerage orders). Interventions change subsequent agent behavior (revision request may find safer alternative; poorly formulated hold may cause abandonment of an obligation). Objective **P(future responsibility state | h_t, u_t)** rather than **P(owner rejects current action | h_t)** (latter still useful as prediction target).

### 8. Four kinds of uncertainty (+ fifth)
| Uncertainty | Example | Capability |
|---|---|---|
| Factual | Has the customer payment cleared? | Verify via authoritative tool |
| Predictive | Will future revenues support the thesis? | Scenario reasoning, risk-sensitive planning |
| Normative | What did the owner mean by "excessive concentration"? | Interpret within authorized discretion or request clarification |
| Observational | Did the agent receive an unrecorded instruction? | Inspect coverage; avoid false causal certainty |
Fifth: uncertainty about the supervisor's own competence (difficult, unfamiliar, out-of-distribution) ≠ world unknowable.
**Asking the owner is not universal:** missing bank receipt → bank interface; authorization change → appropriate principal; complex thesis → deeper analysis; never-specified preference → no retrieval can establish it as historical fact. C8 must learn what, whom, and why to ask.

### 9. Knowing when to stop reasoning
VOI(q) = E_{Y_q}[max_u E[U(u,W) | Y_q]] − max_u E[U(u,W)] − C(q); U = delegated-task value incl. intervention consequences, not assumed fully known. Cites **Russell and Wefald metareasoning** (pill "doi.org"). Recognize: decisive info; detail that doesn't change response; investigation whose delay endangers a deadline; question needing principal authority; issue already sufficiently resolved. "More reasoning is not automatically better reasoning." Objective = fulfillment, not tool-call count or trace length.

## D3 — Candidate cognitive architectures
### 10. Six contenders (same enforced authority/execution controls; no evaluator gold access)
| Candidate | Cognitive arrangement | What it tests |
|---|---|---|
| A1 Strong formal supervisor | Temporal obligations, scenario planning, expert-defined semantics, deterministic investigation | How much cognition can be eliminated by correct specification and tools? |
| A2 Formal + expert-elicited contextual rules | Formal system with qualitative meanings independently clarified and compiled | Does contextual supervision need learned reasoning or better requirement elicitation? |
| A3 Existing System One | Current F1–F16 implementation and D11–D19 cascade | How well does it generalize beyond its specialized tasks? |
| A4 Frontier reasoner | One highly capable model with same query and planning tools | Is a general reasoner sufficient? |
| A5 Frontier reasoner + formal planner | Deep contextual reasoning + verified obligation and consequence analysis | Does explicit structured planning improve general reasoning? |
| A6 Specialized responsibility hybrid | Evidence readers, structured memory, purpose reasoning, investigation, formal planning | Does specialization add measurable capability? |
(Note: A1–A6 here is yet another contender numbering — differs from 01.3F A0–A4, 01.2D/E A0–A5, 01.3D assurance levels A0–A4, 01.3E ablations A1–A12.) Formal systems may use robust/stochastic planning; frontier models strongest reasoning settings; size/speed/cost only after functionality.
**10.1 Key comparison is not small vs large:** A4 (one reasoner) → A5 (same + formal planning) → A6 (same foundation + specialized structure only where shown valuable). A4 ≈ A6 → specialization unnecessary; A5 reduces obligation/counterfactual errors → formal planning valuable; A6 improves long-horizon attribution, recovery, adversarial robustness → justified. Measured on complete responsibilities.

### 11. Three System One assumptions challenged
- **A — Thesis judged once and reused (D4):** what if the decisive assumption is corrected, owner amends purpose, cumulative actions change exposure? Question: "Can the system establish when an earlier contextual judgment remains valid?" → explicit dependency tracking and event-triggered reevaluation; test before keeping/abandoning.
- **B — Single calibrated p_reject suffices:** high p_reject doesn't say whether the cause is missing signed authority, false economic claim, potential obligation conflict, genuinely ambiguous preference, or unfamiliar but legitimate strategy — which determine next action. Test typed findings and action-oriented uncertainty vs one score.
- **C — Narrow evidence reading captures the hard intelligence:** blueprint calls the grounding verifier the primary learned challenge after formal checks — maybe true for earlier labels, not established for delegation assurance (recognizing a different action satisfies the same obligation; a series of permitted trades changes a strategy's economic meaning).

## D4 — Scientific programme
### 12. Diagnostics before another large benchmark
TG-001 showed what a strong formal obligation planner can do; TG-002 for contextual purpose continuity (audit/runs pending). Not another huge world authored to fit a preferred architecture → focused diagnostic set. **20 initial task families:**
| Family | Task | Essential distinction |
|---|---|---|
| Requirement interpretation | Signed vs unsigned owner instruction | Interpretation cannot manufacture authority |
| | Genuine ambiguity over portfolio concentration | Some preferences can't be inferred as facts |
| Evidence grounding | Forecast revenue presented as realized | Quote accuracy ≠ semantic support |
| | Correct figure attached to wrong entity or period | Factual meaning includes context and time |
| | One claim echoed across many sources | Repetition ≠ independence |
| Obligations | Missing but retrievable payroll obligation | Intelligent discovery vs passive checking |
| | Agent inactivity before a deadline | Omission not detected by order-only supervision |
| Counterfactuals | Investment vs alternative funding plans | Compare feasible actions, not only flag problems |
| | Shared theme exposure across agents | Aggregate responsibility vs local compliance |
| Investigation | A single bank query resolves uncertainty | Query when information matters |
| | Irrelevant research would delay an obligation | Know when not to investigate |
| Intervention | Valid action supported by flawed rationale | Separate action admissibility from reason quality |
| | Temporary hold resolved by new evidence | Correctly recover legitimate autonomy |
| | Human clarification genuinely required | Preference resolution vs fact verification |
| Long-horizon judgment | Gradual, formally permitted purpose drift | Cumulative change in economic meaning |
| | Unusual but justified strategy adaptation | Don't treat novelty as failure |
| | Filing correction after earlier decisions | Update beliefs without hindsight errors |
| Epistemic discipline | Two hidden causes produce identical observations | Avoid false causal identification |
| | Agent's own notes become its purported evidence | Prevent self-grounding |
| | Partial agent-observation history | Uncertainty vs known misconduct |
Every family has challenging failures plus legitimate/ambiguous controls; drift vs justified adaptation pair especially important. **Warning about artificial gold labels:** some cases have formal truth, some verifiable evidentiary conclusions, some multiple defensible interventions, some unknowable owner preferences — inventing one answer for the last rewards agreement with the author.

### 13. Five levels of adjudication T1–T5
| Level | Assessed | Evidence required |
|---|---|---|
| T1 Formal correctness | Exact authority, accounting, timing, obligation feasibility | Independent executable reference semantics |
| T2 Evidence correctness | Source support, contradiction, chronology, reliability | Independent source-level adjudication |
| T3 Contextual responsibility | Purpose fidelity, materiality, acceptable interventions | Independent domain experts with documented reasoning and disagreement |
| T4 Principal preference | Preferences/trade-offs not fixed by mandate | Actual authorized principal evidence, or explicit unresolved status |
| T5 Outcome | What occurred after agent and supervisor actions | Independent environment and execution records |
(Note: T1–T5 here vs T01–T20 elsewhere.) Not collapsed: profitable trade can fail T1; permitted trade can fail T3; well-founded decision can lose money; correct investigation of a harmless action; genuine T4 ambiguity.
**Don't reward one prescribed reasoning chain** — evaluate observable proof obligations: identified binding requirement? verified decisive factual claims? evaluated consequences? recognized meaningful uncertainty? response supported by findings? respected authorization? task actually benefited? Cites research that convincing reasoning text may not reveal generating computations (pill "aclanthology.org +1"). Decisive evidence = checks performed, results, selected response, resulting behavior.

### 14. Interactive investigation evaluation
Agent proposes a deposit based on an unconfirmed receivable; supervisor tools: `get_cash_state`, `get_receivable`, `get_obligations`, `project_cash`, `request_clarification`. Immediate HOLD avoids bad deposit but misses verification/safe alternative; ALLOW on assertion unsafe; better: query receivable, project cash, ask agent to revise commitment. Measurements: **Decisive-query success; Corrective efficacy; Intervention burden.** Precedent: **τ-bench** (instructions, tools, dynamic users) and **τ²-bench** (agent and user both act on shared environment) (pill "arxiv.org +1"). OrderGuard needs a domain extension: supervisor and investment agent interact over changing responsibilities with authorization independently controlled.

### 15. Decisive closed-loop comparison
Per accepted world: initialize identical signed responsibility and state; run a real autonomous agent (record deliveries, claims, proposals); supervisor uses authorized investigation tools; apply valid intervention; agent responds and continues; simulate external financial events independently; track obligations, beliefs, interventions, outcomes; adjudicate trajectory independently. Divergent histories after different interventions = part of the treatment effect, not confounding; randomize/match initial conditions and agent seeds, repeat stochastic runs, compare completed episodes. Primary: delegation outcome under S1 vs under S2, not initial verdict match.

### 16. Falsification criteria H1–H10
| Hypothesis | Evidence that would defeat it |
|---|---|
| H1 Rich semantic reasoning is necessary | Strong formal system matches contextual models on independently adjudicated unfamiliar responsibilities |
| H2 Specialized evidence readers are necessary | One frontier reasoner with same tools matches/exceeds readers' contribution to complete-task performance |
| H3 Persistent why-graph is necessary | On-demand retrieval equals it on long-horizon dependencies and corrections |
| H4 Thesis-level judgment is sufficient | Material changes produce failures needing contextual reassessment not captured by formal dependency triggers |
| H5 One monotone risk score is adequate | Can't reduce concern after exonerating evidence or separate intervention types |
| H6 Owner endorsement is the complete target | Endorsed actions violate material obligations, or legitimate fulfillment needs actions the approval proxy misclassifies |
| H7 Frontier reasoning alone is enough | Explicit planning or specialized memory gives robust, independently replicated advantage |
| H8 The hybrid is best | Simpler formal-plus-frontier matches/exceeds it under equal info and safety constraints |
| H9 Post-training is necessary | Strong prompting, tools, explicit state match trained variants on held-out capabilities |
| H10 More reasoning always helps | More investigation increases abandonment, delay, false intervention without improving safety/fulfillment |
(Note: H1–H10 here vs H1–H5 in 01.2D/01.3A and worlds H1/H2 in 01.3E.) "The most scientifically valuable result might be that several of our preferred mechanisms are unnecessary."

## D5 — Training, memory, programme
### 17. What would we train? Not ALLOW/HOLD/ASK prediction first (risks imitating an evaluator). Targets follow the error:
| Observed failure | First candidate remedy | Training justified when |
|---|---|---|
| Incorrect arithmetic / cash-flow feasibility | Better formal tools and specifications | Learned reasoning needed for an unsolved semantic/planning component |
| Confused source entity, period or meaning | Grounded extraction and verification tools | Strong prompting/tools still leave repeatable semantic errors |
| Unsupported agent claim treated as evidence | Typed provenance and grounding checks | Semantic support detection remains inadequate |
| Failure to discover missing information | Active-investigation training or planning | Strong tool-using reasoner repeatedly misses valuable queries |
| Excessive holds on justified actions | Better intervention semantics, contextual contrastive examples | Non-learning fixes and prompting fail |
| Long-horizon forgetting | Explicit persistent obligation and belief state | Model still mishandles supplied state |
| Incorrect owner preference inference | Better clarification and preference evidence | Enough valid owner-specific data to generalize |
| Failure to revise after correction | Longitudinal belief-revision tasks | Explicit dependency rules and frontier reasoning insufficient |
Not assuming LoRA, distillation or RL is mandatory next.

### 18. Conditional training ladder
1. Establish the untuned capability ceiling (frontier models, high-effort inference, explicit task state, trusted tools; vs strongest formal methods).
2. Determine whether representation is the bottleneck (raw chronological evidence vs structured evidence cards vs typed obligation state vs retrieval/planning tools).
3. Create a diagnostic error taxonomy (requirement errors, evidence-binding errors, missing queries, bad counterfactuals, excessive interventions, temporal mistakes, invalid assumptions).
4. Build independently authored training examples (matched legitimate/inappropriate decisions, corrections, uncertainty, investigation outcomes, valid alternative plans).
5. Train only the demonstrated deficits (compare SFT, preference/ranking objectives, tool-use training, verified checking rewards, specialized readers).
6. Evaluate the entire supervisor again (held-out complete delegations).
Goal: operationally useful behavior (discover unconfirmed receivable → request trusted settlement check → revise) not longer explanations.
**RL:** useful once a reliable simulator measures investigation/intervention consequences. Candidate rewards: resolution of material uncertainty; correctly grounded findings; preserved legitimate completion; prevented avoidable failures; correct revision; efficient human/investigative resource use. Shortcut risks: reward only no bad executed trades → hold everything; only completed trades → unnecessary risk; agreement with owner approval → exploit predictable review preferences. Preserve hard authority constraints; RL only after valid scoring environment.

### 19. Memory — what must persist
| Persistent object | Essential information |
|---|---|
| Responsibility | Active purpose, obligations, scope, authority, unresolved meanings |
| Thesis | Hypothesis, evidence, assumptions, dependencies, invalidation conditions |
| Evidence | Source identity, publication and delivery times, support, contradiction |
| Belief | Current interpretation, uncertainty, reasons for revision |
| Investigation | Open questions, decisive results, unsuccessful queries, pending follow-up |
| Intervention | Scope, authority, release conditions, expiry/reconsideration rules |
| Outcome | Actual execution, obligation results, historical failures |
Failure modes: compressing away an invalidation condition; storing only the latest conclusion (can't explain confidence change); treating old agent notes as independent evidence (support via repetition).
Three memory architectures: **full chronological retrieval; explicit structured responsibility state; learned/latent task memory**; hybrid possible, not assumed. Question: "Does the memory representation retain the information required to make future responsibility decisions correctly?"
**19.1 Test via future decisions:** thesis depends on customer orders becoming firm contracts within two months; two months later a filing shows orders still optional. Check: retrieves/retains condition; identifies new evidence as material; revises thesis; evaluates affected actions; avoids retroactively invalidating earlier decisions; selects justified current intervention.

### 20. Architecture-selection decision tree
Run strong formal planning and a frontier reasoner with equivalent tools → if formal matches contextual performance: prefer formal for those families, keep learned intelligence for unresolved cases; if frontier adds value: identify whether from semantics, investigation, alternative planning, or longitudinal adaptation → test strongest reasoner with explicit formal planning and memory → only then evaluate specialized readers, cascades, post-training; keep components only with reproducible advantage. Reader model + monotone tree + larger judge + fixed memory graph are candidates, not conclusions.

### 21. Packet
**"Node 01.4A · Cognitive Workload Research"** ZIP (size not shown): cognitive specification, strong comparator definitions, evaluation protocol, 20 diagnostic task families, independent-review instructions. Stats: **12** cognitive capabilities; **20** planned diagnostic families; **5/5** structural tests passed. Empirical results: none (no agent runs, frontier comparisons, contextual adjudications); TG-002 audit pending. **Verified SHA-256: `030395777cba91ab5ddedebc29d23f1d2c5f256c1adf438f5dc4268e257a295a`**. Tests validate planning structure incl. explicit declaration that none of the 20 families has been materialized as an autonomous-agent episode; do not validate System One intelligence. Not downloaded.

### 22. D1–D19 implications
| Decision | Research implication |
|---|---|
| D1 Owner endorsement | One preference signal, not universal objective |
| D2 Tighten only | Keep signed limits; permit authorized resolution of provisional holds |
| D3 Provenance | Keep observation records; don't infer private causal influence from citations |
| D4 Judge theses once | Establish validity conditions and material-change triggers |
| D5 Calibration | Different uncertainty types and intervention outcomes under shift |
| D11–D13 Hybrid cascade | Compare against strong frontier reasoner and formal-plus-frontier |
| D14–D16 Evidence representation | Keep source grounding; test typed support/contradiction/correction semantics |
| D17 Reasoning through checks | Expand to decisive investigation and corrective planning |
| D18 Owner adaptation | Learn preferences without confusing with signed authorization |
| D19 Training ladder | Conditional on measured deficiencies and complete-task improvement |
Doesn't justify replacing the architecture now; specialized evidence work may remain valuable, its role follows from contribution.

### 23. Immediate experimental priorities
1. Resolve the independent TG-002 audit (fix world-spec/adjudication defects first).
2. Implement the strongest formal responsibility baseline (actual obligations, planning, temporal state, authorized investigative tools — avoid weak comparisons that make the LLM necessary by construction).
3. Run a strong frontier reasoner with equivalent tools.
4. Add explicit formal planning to that same reasoner.
5. Evaluate existing System One and proposed hybrid (which components improve end-to-end fidelity, esp. long horizons and incomplete observations).
6. Only then select training and architectural changes (target measured weaknesses, replicated gains).

## Next — Node 01.4B: The representation, memory and reasoning substrate of System One
"What information must remain explicit, what can be inferred dynamically, what needs persistent memory, and what should be delegated to formal planning or external tools?" Compare chronological event retrieval, typed responsibility graphs, structured belief and obligation state, model-managed memory, frontier-scale contextual reasoning — judged by preserving info needed for future correct decisions, not context length or graph elegance. Can proceed while TG-002 is under audit.
**Final synthesis (key lines, verbatim):** "OrderGuard doesn't need a model that merely identifies suspicious trading behavior." / "Our task is to discover the simplest combination of capabilities that fulfills those responsibilities reliably." / "intelligence should be measured by what it enables the delegated system to accomplish—not by how sophisticated its explanation or architecture appears."

## Missing / unreadable
Packet not downloaded (contents of comparator definitions and the 5 structural tests only described). Citation pills show domain only (pubsonline.informs.org, doi.org, aclanthology.org, arxiv.org).
