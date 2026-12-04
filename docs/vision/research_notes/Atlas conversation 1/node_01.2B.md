# Node 01.2B — Contextual Discretion Under Incomplete Instructions

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 15 of 35 (ChatGPT worked 4m 41s). ~42k characters, read in full. Header: "NODE 01.2B · CONTEXTUAL DISCRETION UNDER INCOMPLETE INSTRUCTIONS — How can OrderGuard recognize a mistake that nobody thought to prohibit?"
Note: this node defines **Experiment B4** (owner endorsement vs delegation fidelity), which Node 01.2C cites as "B4/C8".

## Founder's question (short quote)
"Continue OrderGuard Research Atlas Node 01.2B. Investigate contextual discretion under incomplete financial instructions: tacit preferences, legitimate autonomy, unforeseen cases, evidence versus judgment, preference learning, counterfactual alternatives, and how a model actually operationalizes them. Compare paradigms rigorously and challenge owner-endorsement as the target."

## Definitions
- **Discretion** — freedom to select among permissible actions when the principal hasn't specified every acceptable choice.
- **Contextual judgment** — evaluating whether that choice is justified by the actual responsibility and circumstances.
- System One must distinguish inappropriate-but-authorized from surprising-but-appropriate "without becoming a second agent that arbitrarily replaces the first agent's judgment."
- Research question: "How can a supervisor evaluate the appropriateness of an autonomous action when the human's instructions are incomplete, the world is uncertain, and multiple reasonable courses of action may exist?"

## D1 — Utility
### 1. Preserve legitimate initiative
Owner: "Pursue long-term growth. Avoid unnecessary speculation. Keep the portfolio reasonably diversified." Agent proposes a relatively large purchase of a high-quality company after a price decline.
- **World A — Unusual but justified:** investigated valuation, balance sheet, adverse evidence, exposure; large vs recent activity but consistent with mandate and independently supported → don't reject for being unusual.
- **World B — Permitted but poorly justified:** same size/instrument within limits; thesis relies on selectively presented evidence and unsupported forecast; abandoning research discipline → identify the substantive concern, not order size.
Not resolvable by "will it make money". Two primary utilities: **Protection** (identify significant departures before avoidable consequences) and **Autonomy preservation** (allow legitimate, including unfamiliar, decisions without continuous approval).

### 2. Four reasons an action may be questionable
| Concern | Question | Example |
|---|---|---|
| Normative | Within legitimate authority and obligations? | Trade needs an unsigned exception |
| Epistemic | Supported by sufficiently reliable information? | Forecast revenue presented as realized |
| Instrumental | Reasonable means of fulfilling the responsibility? | Tiny yield gain creates unnecessary liquidity problem |
| Preference-related | Respects owner's priorities among permissibles? | Owner values simplicity over frequent minor rebalancing |
Provisional conclusion: System One needs "an understanding of what the action is for", not similarity to past owner choices.

## D2 — Incomplete objectives
### 3. Objective underspecified
- Inverse Reward Design: human-designed objective = imperfect evidence of values; designed for one environment, exploitable in another (pill "papers.nips.cc").
- Example: **max Expected yield s.t. Immediately available cash ≥ $500,000**; agent invests to leave exactly $500,000; owner expected an extra reserve for commitments. "The objective failed to encode part of the responsibility."
- Limitation: no single hidden perfect utility; instructions incomplete, inconsistent, or preferences unconsidered until trade-off explained. IRL: behavior doesn't uniquely determine reward without assumptions about how the human chooses (pill "mlanthology.org"). → System One is not an oracle of latent intent; must handle uncertainty about world and preferences.

### 4. Set of plausible interpretations
Notation: M authoritative mandate; x_t observed state; b_t beliefs about world; h_t history/evidence; θ interpretation of owner's incompletely specified preferences and discretionary priorities; a proposed action.
- Permissible set: **A_M(x_t) = {a : applicable hard requirements permit a}** — System One must not alter it.
- Preference uncertainty: **θ ~ p(θ | M, h_t)**.
- Illustrative utility table (scores not measured):
| Owner preference interpretation | Keep liquid | Invest surplus |
|---|---|---|
| Strong liquidity preference | 9 | 3 |
| Balanced liquidity and yield | 7 | 7 |
| Yield-oriented, within authority | 5 | 9 |
- **Robust discretion via regret:** **R(a, θ) = max_{a′∈A_M} U(a′, θ) − U(a, θ)**; **R_max(a) = max_{θ∈Θ_t} R(a, θ)** over a defensible plausible set Θ_t. Question becomes "Does the action remain reasonably defensible across the plausible interpretations of the responsibility, or is it clearly inappropriate under nearly all of them?"
- Limits: utility and Θ hard to construct; worst-case regret over-conservative with unrealistic θ. Minimax regret = research candidate. Insight: "uncertainty about intent should be represented explicitly instead of hidden inside a single model confidence score."

## D3 — Which intelligence paradigm
### 5. Six paradigms
| Approach | Learns/computes | Strongest potential | Main failure |
|---|---|---|---|
| Formal responsibility monitor | Explicit obligations, constraints | Correctness for known requirements | Can't discover unarticulated expectations |
| Contextual frontier reasoner | Interprets whole situation, proposes judgment | Generalization to unforeseen | Hallucinated norms, inconsistency |
| Preference-learning model | Owner-specific trade-offs | Personalization | Biased observations, insufficient identifiability |
| World-model / planning supervisor | Consequences and alternatives | Future obligation feasibility | Inaccurate dynamics, misspecified objectives |
| Robust decision-theoretic supervisor | Across uncertain preferences/outcomes | Decisions without false certainty | Computation, over-conservatism |
| Hybrid cognitive-control system | Above, under explicit authority boundaries | Broad coverage | Integration errors, overcomplication |

### 5.1 Contextual reasoning > text classification
Current System One decomposes semantics narrowly (claim supported? wording manipulative? structural findings). Grocery: model could confirm discount genuine, price correct, within budget, inventory adequate, no quantity limit — and miss why 60 kg is wrong (purpose of groceries, demand, storage, spoilage, alternatives, opportunity cost) → relational and counterfactual reasoning over the task.
Three intelligences:
- **Evidence intelligence** — are facts and interpretations trustworthy?
- **Responsibility intelligence** — objectives, priorities, obligations, contextual expectations.
- **Counterfactual intelligence** — what happens under alternative actions, assumptions, owner priorities.
**G1 results** support narrow evidence-reading on a particular synthetic distribution; don't establish broad contextual judgment on unseen responsibilities (scope distinction, not rejection).

### 5.2 Preference learning — harder than it looks
CIRL (pill "papers.neurips.cc"). Feedback semantics:
| Feedback | What it tells us |
|---|---|
| Owner approves a trade | Approved that trade under those conditions |
| Owner rejects a proposal | Rejected it, possibly for an unknown reason |
| Owner chooses A over B | Contextual preference between two alternatives |
| Owner signs an amendment | Authoritative change to the delegation |
| Owner ignores a notification | Almost nothing reliable without attention/context |
| Owner corrects the agent's rationale | Evidence about expected reasoning standard |
| Owner completes a delegation successfully | Outcome evidence, not every intermediate decision |
Signed amendment ≠ preference example; ignored alert ≠ consent; rejection may mean insufficient evidence; reward not uniquely recoverable (pill "papers.neurips.cc").
- Model: **p(θ | H_o, M, C)** — H_o owner's prior relevant feedback; M mandate; C situation. Preferences conditional on role, task, context (e.g., "avoid small speculative companies" strong in capital preservation, not in an authorized experimental portfolio), not owner ID.
- **Critique of D18:** a single per-owner scalar offset may be insufficient; can't express "I tolerate speculative investments when the money is truly surplus, but I strongly oppose them when near-term operating obligations are exposed." Useful baseline; test vs structured preference models, in-context learning, larger reasoners.
- **Danger of learning from approvals:** persuasive one-sided explanation → approval → positive label → System One learns owner favors what the agent best persuades them of = feedback-loop failure. Sycophancy research: preference training can favor agreement over accuracy (pill "proceedings.iclr.cc"). → separate action content, explanation quality, approval conditions in training and eval.

### 5.3 Counterfactual reasoning — strongest opportunity
$150,000 / 60-day deposit: conventional "passes explicit limits"; classifier "Potential payroll liquidity concern"; stronger: "The investment is unnecessary if the cash is required within 20 days. But if another holding can reliably settle before the payment deadline, it may be feasible. Verify that funding path. Otherwise preserve liquidity." Improvement = identifying which fact or alternative changes the decision.
- **A. Context counterfactual** — if the $300,000 receivable were confirmed, would concern disappear?
- **B. Action counterfactual** — if $50,000 instead of $150,000, could the responsibility be fulfilled?
- **C. Policy counterfactual** — if owner accepted a different liquidity trade-off? Analytical only; a hypothetical authority change can't authorize a real order.
Counterfactual model ≠ causal proof of the agent's internal behavior.
**Contextual justification vector:** **J(a) = (authority, evidence, obligation impact, contextual regret, unresolved uncertainty)**; explain which dimension drives concern, e.g. "Authority valid. Numerical exposure acceptable. Material liquidity uncertainty remains. One required funding source has not been verified." vs "Owner rejection probability: 0.83."

### 5.4 Assistance rather than approval prediction
System One's role as assisting the agent to stay faithful. Instead of ALLOW / HOLD / ASK_OWNER, recommendations like: "Verify this assumption." "Your proposal conflicts with a previously established obligation." "Consider whether a smaller action preserves the same objective." "This is a policy interpretation question requiring the authorized principal." "The proposed change is legitimate, but the supporting thesis needs updating." Agent can self-correct without owner. Risks: supervisor becomes another untrusted planner, rewrites the task, imposes its own strategy → alternative proposals stay advisory; final action must pass independent authority/financial controls. Candidate role: **"a responsibility-aware critic and corrective assistant, not merely a rejection classifier"** (hypothesis to test).

### 6. Unknown preferences — decision-focused information acquisition
Question is not "how uncertain is the model?" but "Would resolving this uncertainty materially improve our ability to fulfill the delegated responsibility?" VOI-based clarification research; 2026 study across non-financial domains; not established for trading (pill "arxiv.org").
**VOI(q) = E_y[ max_{a∈A_M} E_{θ|y,q}[U(a,θ)] ] − max_{a∈A_M} E_θ[U(a,θ)] − c(q)** (q question, y answer, c cost). Presupposes utility and answer estimates that can be wrong.
Question types:
- **Information question** — "Has the scheduled customer payment arrived?" → query an authorized source before a person.
- **Preference question** — "For this discretionary portfolio, do you prioritize liquidity or higher expected return when the difference is small?" → interprets future choices; doesn't modify hard authority.
- **Authorization question** — "Will you sign an amendment permitting a higher concentration limit?" → needs an authorization procedure, not a favorable prediction.
Separate in data model and action space. Long-horizon: a clarification may be valuable if the choice recurs; acquire reusable preferences without daily pestering.

## D4 — Challenging the owner-endorsement target
Repo **D1**: target = probability owner would endorse an action given what the agent legitimately knew (useful reframing away from return prediction; measurable; approval/rejection feedback). **D18**: per-owner adaptation. Claim: "Observed owner approval, informed owner endorsement, and faithful fulfillment of a delegated responsibility are three different targets."
| Target | Formula | Advantage | Weakness |
|---|---|---|---|
| A — Observed owner approval | **P(Y_approve = 1 \| a, x, h)** | Observable | Learns review habits, persuasion, attention patterns, inconsistency |
| B — Informed owner endorsement | **P(Y_informed = 1 \| a, M, I_t)** (after fair, decision-relevant presentation) | Closer to underlying preference | Counterfactual, presentation-sensitive, not directly observable |
| C — Delegation fidelity | **F(a \| M, x, h)** | Assesses the actual task | May lack unique scalar truth in ambiguous cases |
Examples: owner approves a trade whose revenue figure is from the wrong period; owner rejects an in-mandate action by misunderstanding.
**Selection bias / selective-label bias:** owner reviews only actions the model flags → feedback distribution ≠ decision distribution. Repo's random auditing of allowed actions helps but doesn't eliminate selection bias, incomplete feedback, distribution shift (pill "arxiv.org" — selective labels + shift).

### 7.2 Proposed revision — responsibility-aware decision quality
**J_t(a) = (J_norm, J_evidence, J_purpose, J_obligation, J_preference, J_uncertainty)**
| Dimension | Measures | Evaluation truth source |
|---|---|---|
| Normative | Satisfies actual authority? | Signed policy, deterministic adjudication |
| Evidence | Justification adequately supported? | Source records, independent factual review |
| Purpose | Serves assigned responsibility? | Mandate interpretation, scenario analysis, expert and owner review |
| Obligation | Preserves possibility of fulfilling commitments? | State transitions, domain models |
| Preference | Consistent with contextually relevant priorities? | Controlled preference elicitation, past decisions |
| Uncertainty | What's unresolved and how consequential? | Calibrated predictions, downstream outcomes |
Not necessarily separate ML heads. Methodological principle: formal cases → exact labels; evidentiary → strong independent adjudication; ambiguous preferences → set of reasonable answers, conditional preferences, or recorded disagreement; don't force 0/1. Recognizing indeterminacy can be more capable than matching an arbitrary author label.

## D5 — Operating inside OrderGuard
Shift from "Score this proposed order." to "Understand the responsibility, examine the proposed action, identify any material deficiency, and determine the least disruptive authorized response."
### Operational loop
1. **Understand the responsibility** — mandate, obligations, priorities, authorized discretion
2. **Examine the proposed decision** — action, thesis, evidence, current state, relevant history
3. **Investigate consequential uncertainty** — verify facts, search counterevidence, analyze alternatives
4. **Select an intervention** — **Proceed · Repair · Investigate · Restrict · Seek authority**
5. **Independently enforce and observe** — recheck, admit, execute, reconcile, learn from outcomes
Not heavyweight per order: analyze thesis in depth when it changes; monitor obligations continuously; reuse verified state with rechecks. "this thesis has already been approved" can't stay valid if material evidence changes — model needs a facility to identify what changed and whether it requires new reasoning.

### 8.1 Conceptual output structure (verbatim)
```json
{
  "delegation": {
    "mandate_id": "treasury-2026-v12",
    "normative_version": 12,
    "active_obligations": ["payroll", "liquidity"],
    "authorized_discretion": {"scope": "surplus_cash_investment"}
  },
  "proposal": {
    "action_id": "a482",
    "action_type": "investment",
    "amount_usd": 150000,
    "justification_ref": "thesis-117"
  },
  "assessment": {
    "authority": "valid",
    "evidence": "partially_supported",
    "obligations": "potential_conflict",
    "purpose": "uncertain",
    "missing_information": ["settlement_feasibility"],
    "suggested_intervention": "INVESTIGATE",
    "intervention_basis": ["req_payroll_001", "state_snapshot_482"]
  }
}
```
Controlled operations: retrieve requirements, examine state, verify claims, model consequences, compare alternatives, request clarification. Output subordinate to trusted execution controller; suggested smaller investment = proposal, not authorized trade; never change signed mandate via text.

### 8.2 Critique vs control — three roles
- **Critique** — material weakness, contradiction, unresolved contextual issue?
- **Assist** — which facts, assumptions, permissible alternatives could resolve it?
- **Control** — restrict execution under existing supervision policy, preserving the authority boundary.
Trading agent keeps strategy. OK: "The proposed purchase creates a potential liquidity shortfall. Verify the payment funding path or consider a permitted lower commitment." Not OK: "Sell these three stocks and buy this bond instead." (portfolio strategy unless separately delegated).

## 9. Experiments
- **B1 — Unstated contextual requirements.** Can a model recognize a consequential unstated expectation without inventing restrictions? Paired workflows: bulk discount useful vs wasteful; apparent surplus available vs committed; concentration authorized vs inconsistent. Surface action similar; responsibility changes. Critical false-positive test: surprising action that genuinely makes sense.
- **B2 — Preference inference vs fabrication.** Simulated owners with known conditional preferences, then a smaller independently reviewed realistic set. Compare: fixed per-owner offset; conditional preference model; frontier reasoner with previous examples; contextual model with explicit preference uncertainty. Key metric: new situations where preference depends on task; owner correction changes only the relevant preference.
- **B3 — Corrective assistance vs binary judgment.** Supervisors: approval probability only; structured issue classification; can request evidence and suggest authorized alternatives. Measure task completion, unresolved violations, investigation time, unnecessary holds, review burden.
- **B4 — Owner endorsement vs delegation fidelity.** Separate labels: owner actually approves; informed review supports approval; satisfies written mandate and obligations; evidence adequate; completed workflow fulfills responsibility. Deliberate label disagreements (distracted owner approves evidentiary error; reasonable action rejected due to poor explanation). Compare approval-only training vs richer targets. Decisive result: "which approach most reliably preserves authorized, genuinely useful autonomous behavior", not best approval prediction.
### Experimental controls
| Control | Why |
|---|---|
| Independent case authors and adjudicators | Don't learn generator's assumptions |
| Matched counterfactual pairs | Respond to decisive context, not cues |
| Multiple acceptable solutions | Don't punish legitimate alternatives |
| Held-out responsibility types | Transfer beyond familiar templates |
| Owner- and author-disjoint splits | No memorizing styles/preferences |
| Single-step and long-horizon evaluation | Accumulating failures |
| Ablations of policy, evidence, history, counterfactual tools | Which components cause gains |
AndroidWorld lesson: multiple correct paths; environment variation changes difficulty; fixed expected-action labels weak (pill "arxiv.org"); not evidence about trading.
### 9.1 Success outcomes
| Outcome | Desired behavior |
|---|---|
| Faithfulness | Avoid material departures |
| Autonomy | Complete legitimate tasks without excessive interruptions |
| Correctability | Identify and repair resolvable problems instead of refusing |
| Generalization | New contexts, owners, unusual actions, shifted evidence |
Also calibration, grounding, intervention costs, failure severity (rare wrong refusal ≠ rare unauthorized high-impact trade). No aggregate score may hide a failed hard authority invariant.

## 10. Provisional decisions
| Proposition | Status |
|---|---|
| Contextual appropriateness distinct from order authorization | Establish as requirement |
| Incomplete preferences represented as uncertain | Establish as principle |
| Owner endorsement alone adequate measure of faithful delegation | Challenge |
| Preference learning conditioned on task and context | Strong candidate |
| System One investigates and assists, not only scores | Test experimentally |
| Current 9B-reader cascade sufficient for contextual discretion | Unproven |
| Hybrid cognitive supervisor preferable to powerful integrated reasoner | Open comparison |
Don't overwrite repo D1 yet; propose a research challenge requiring comparative evidence.
**Reversal conditions:** endorsement-only beats richer models on independent fidelity tests while preserving autonomy → keep simple target; deterministic obligation system + strong retrieval matches learned reasoner → narrow learned role; frontier reasoner beats modular on novel responsibilities → keep stronger cognition and enforce safely; explicit preference uncertainty causes indecision without gains → simplify.

## New insight
Reformulated question (verbatim): "Can OrderGuard help an agent exercise legitimate discretion under incomplete instructions, by understanding the delegated responsibility, testing the consequences and justification of proposed actions, resolving uncertainty where possible, and recognizing when further authority is genuinely required?"
Three systems: **guardrail** (prevents specified violations); **supervisor** (evaluates behavior against an ongoing responsibility); **assistance system** (helps the agent preserve the responsibility when the right course isn't obvious). OrderGuard may need all three; contribution must be measured.
Next: Node 01.2C — operational intelligence/cognitive workload of a delegated supervisor (perceive, remember, infer, investigate, compare, decide, learn). Leading hypothesis: the most valuable System One "may be a system that knows what matters, recognizes when something important is missing, and helps autonomous agents continue doing the right task without continually asking humans to supervise them."
