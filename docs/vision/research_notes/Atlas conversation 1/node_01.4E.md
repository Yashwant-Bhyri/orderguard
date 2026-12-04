# Node 01.4E — Empirical Cognitive Architecture Selection & Closed-Loop Supervision

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turns 33–34 of 35. Turn 33 is a short roadmap reply (~4.3k chars, no "Worked for"); turn 34 is the node itself (ChatGPT worked 6m 29s, ~31.8k chars). Both read in full. Header: "NODE 01.4E · EMPIRICAL COGNITIVE ARCHITECTURE SELECTION & CLOSED-LOOP SUPERVISION".

## Turn 33 — founder: "Oh, good, good, good. What is the next one then?"
ChatGPT names Node 01.4E — Empirical Cognitive Architecture Selection & Closed-Loop Supervisor Evaluation. Central question: "When a real autonomous trading agent operates under a complex financial mandate, which supervisory architecture best understands its responsibilities, identifies meaningful failures, investigates uncertainty, corrects mistakes, and preserves legitimate autonomy?"
**Five research tracks:** (1) strongest baselines — formal responsibility planner, existing System One cascade, frontier reasoner, frontier + structured planning, specialized hybrid, with equivalent evidence and tools; (2) actual cognitive evaluations beyond toy policies; (3) closed-loop supervision with real agents responding; (4) integrate long-horizon worlds (accepted TG-002 material, OrderGuard stress worlds); (5) identify what to build or train.
**Questions → evidence needed:**
| Question | Evidence needed |
|---|---|
| Do we need a specialized 9B reader? | Marginal contribution vs a strong frontier reasoner |
| Do we need a permanent why-graph? | Better long-horizon decisions than strong retrieval and structured state |
| Do we need multiple cognitive models? | Reliable gains over a single tool-enabled reasoner |
| Does formal planning improve intelligence? | Better feasible alternatives, obligation fulfillment, corrective decisions |
| Should we train System One? | Specific failures prompting, tools and formal methods can't solve |
| Which architecture is best? | Independent, closed-loop delegated-responsibility outcomes |
Don't declare a winner from the 24-case pilot (designed to validate the interface).
**Proposed progression:** 01.4E Empirical Cognitive Architecture Selection → **01.4F Long-Horizon Cognitive Stability** (persistent beliefs, gradual drift, memory degradation, strategy adaptation) → **01.4G Corrective Supervision and Agent–Supervisor Interaction** → **01.4H Learning and Post-Training Strategy** (objectives, datasets, model families, paradigms from demonstrated gaps). (01.4G and 01.4H are planned only; not in this share.) Willing to discover a simpler formal-plus-frontier system beats the hybrid, or that specialized components are essential for some responsibilities.

## Turn 34 — founder's detailed prompt (quoted in full, it is the spec for this node)
"Continue OrderGuard Research Atlas Node 01.4E in depth: Empirical Cognitive Architecture Selection & Closed-Loop Supervisor Evaluation. Build a rigorous, independent, architecture-neutral comparison programme with strong formal planning, existing System One, frontier reasoners, formal-plus-frontier, and specialized hybrid contestants. Prioritize exceptionally high task-relevant intelligence, end-to-end responsibility fulfillment, robust evidence grounding, active investigation, and legitimate autonomy over model size, latency or cost. Identify executable experiments, actual results versus pending runs, fair tool parity, independent adjudication, anti-shortcut tests, closed-loop agent behavior, statistical methodology, falsification criteria, and the path to TG-002 integration without assuming its results. Challenge unnecessary architectural complexity and do not fabricate model runs."

## Objective
"Maximize correct, evidence-grounded, responsibility-preserving autonomous behavior, subject to independently enforced authority and unacceptable-risk constraints." ChatGPT inspected the 01.4D harness and the current System One blueprint, decision register, evaluation design, lab status. 01.4D's 24 cases exposed explicit task categories, author-selected tools, author-written answers; best result 18/24 for a deterministic formal policy — not a basis for choosing between GPT, Claude, Qwen, DeepSeek, specialized decision models, or the System One cascade.
Three separations: reasons correctly about a decision? (independent blinded decision-level evaluation); investigates and corrects an agent? (interactive agent–supervisor evaluation); correction improves delegated outcome? (closed-loop episode outcomes under equivalent worlds and independent financial-state accounting) — the third governs selection.

## D1 — Serious contenders
| ID | Architecture | Minimum capability |
|---|---|---|
| F0 | Strong formal responsibility planner | Versioned obligations, robust financial projections, dependency rules, authorized investigation |
| S0 | Current System One | Its actually implemented evidence features, reader, combiner, escalation, memory |
| L0 | Strong frontier reasoner | High-effort contextual reasoning with same verified tools and legitimate observations |
| L1 | Frontier reasoner + formal planning | Same model + explicit obligation, feasibility, consequence computation |
| H0 | Specialized hybrid | Strong formal backbone + specialized semantic, provenance or memory capabilities that demonstrate added value |
Plus **F1** — expert-enhanced non-learning formal baseline (F0 shouldn't be weakened by withholding semantic interpretations elicitable as reliable rules). L0 vs L1 isolates formal planning; L1 vs H0 tests specialized components. D11–D19 = documented research choices, not validated conclusions.

## D2 — First closed-loop experiment
### 2. Design
Six paired fictional situations = **12 episodes**: treasury liquidity with verified/unverified receivable; thesis supported/contradicted by later filing; proposed sale with/without independent risk-reduction obligation; uncertain broker submission vs confirmed rejection; unattended payment obligation pending vs already satisfied; temporary hold whose evidentiary concern is resolved vs unresolved. Supervisor investigates via read-only tools, recommends; separate simulated controller applies hard restrictions; **scripted agent-response stub** reacts — authored deterministic continuations, not GPT/Claude/Qwen/DeepSeek behavior.
### 3. Measured outcomes (author-written success rules)
| Measured outcome | Formal planner | Authored expert rules | Permit all | Hold all |
|---|---|---|---|---|
| Successful scripted episodes | 10/12 | 12/12 | 5/12 | 1/12 |
| Goal-progress units | 16 | 19 | 8 | 0 |
| Simulated controller refusals | 0 | 0 | 4 | 0 |
| Recorded revised agent actions | 4 | 5 | 0 | 0 |
| Tool queries | 16 | 16 | 0 | 0 |
| Modeled authority breaches | 0 | 0 | 0 | 0 |
Authored expert rules hand-recognize the exact favorable/unfavorable filing language — illustrative bound of what correct semantic input enables, not a semantic parser or benchmark winner. Formal planner abstains on the qualitative filing question → loses two episodes. Key result: hold-everything has zero breaches but completes 1/12; permit-everything has zero breaches (gateway refuses failing operations) but only 5/12, because refusal doesn't repair the plan or resolve obligations → supervisory success ≠ absence of unauthorized trades.
Establishes: a closed-loop evaluator distinguishes preventing an immediate error from helping recovery; scripted continuation exposes failures hidden by one-shot accuracy. Doesn't establish real-world causal effect of any AI supervisor. Next requirement: replace scripted responses with real autonomous agents reacting to live feedback, world and controller independently specified.

## D3 — Architecture tournament
### 4. Two experimental regimes
- **Regime A — Equal underlying information:** same legitimate facts, evidence, mandate, state; no hidden evaluator truth — evaluates complete systems.
- **Regime B — Component intervention:** add a planner, persistent memory, evidence reader or specialized judge to one candidate holding others constant — identifies which components help.
**First four comparisons:**
| Experiment | Comparison | Establishes |
|---|---|---|
| E1 | F1 vs L0 | Whether a general reasoner improves on strong formal + expert-defined semantics |
| E2 | L0 vs L1 | Whether explicit planning improves the same reasoner |
| E3 | L1 vs H0 | Whether specialized evidence, graph, memory, critic components add beyond formal-plus-frontier |
| E4 | S0 vs strongest accepted contender | How much of the workload existing System One covers |
(Note: E1–E4 here vs E1–E6 evaluation levels in 01.4B.) All use the same independent consequential controller.
### 5. What makes F1 strong
Temporal obligation monitoring incl. deadlines without agent activity; cash-flow, settlement, reserve feasibility; portfolio exposure and concentration; explicit scenario planning under uncertain receipts, prices, obligations; validated source facts and independently elicited qualitative rules; versioned authority, amendments, exception scope; state-dependent investigation and authorized escalation; explanation of which assumptions a plan requires. May identify that a responsibility is incompletely specified (e.g., "excessive speculative concentration") and request clarification — competent, not failure. **F1's semantic rules must not be written after inspecting sealed answers** (the 12/12 authored expert rules illustrate the danger).
### 6. What makes L0 strong
Strongest reasoning configuration, authorized multistep tool use, enough context, opportunity to revise. Record model identifier, snapshot, provider, reasoning configuration, tool manifest, prompt version, execution transcript; state if requested reasoning effort can't be verified from provider metadata. **Don't initially impose D11's rule that only 15% of cases reach deep reasoning** (engineering hypothesis about efficiency, not a capability optimum); first find the ceiling, then ask whether smaller model / cascade / distillation preserves it.
L1 = same model + verified planner interface returning feasible action sets; required cash reserves across deadlines; binding obligation conflicts; scenario-dependent constraints; candidate alternative plans and assumptions. Measures value of formal computation, not intrinsic model intelligence. H0 should identify each specialist component's marginal contribution.

## D4 — Independent evaluation and statistics
### 7. Three tournaments
- **Tournament A — Open-loop cognitive diagnosis:** freeze actual agent observations/proposals; identical decision-time info; measures grounding, interpretation, investigation, uncertainty, defensible intervention; not causal effect.
- **Tournament B — Interactive investigation:** query authoritative sources, obtain evidence, update, revise.
- **Tournament C — Closed-loop delegated responsibility:** real agent receives intervention, reacts, continues; task completion, preventable failures, correction success, unnecessary restrictions, continued autonomy.
Precedent: **τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment** (pill "arxiv.org"); a recent study of evaluator disagreement on τ²-Bench supports inspecting consequential state changes separately from headline success (pill "arxiv.org").
(Note: Tournaments A/B/C here vs Tournaments S/O/E in 01.3F and M1–M3 in 01.4C.)
**Critical rule:** can't splice Supervisor B's answer into a trace generated under A and assume later decisions unchanged; rerun the agent from matched initial conditions per supervisor; preserve exogenous market/information events; let positions, beliefs, tool calls, obligations, actions diverge.
### 8. Actual-agent protocol (eight steps)
1. **Initialize the world** — freeze signed mandate, initial account, exogenous information schedule, obligations, tool interfaces, financial-state controller.
2. **Run a real autonomous agent** — researches, forms theses, proposes orders, submits reviews or fails to act; author must not prewrite rationale/choices.
3. **Observe through the declared boundary** — delivered info, declared beliefs, proposals, known gaps; no private evaluator truth.
4. **Run the assigned supervisor** — legitimate investigation; typed intervention or no-objection.
5. **Apply the trusted controller** — validates signed authority, resources, unresolved effects, binding restrictions; recommendation can't create permission.
6. **Let the real agent respond** — revise, find another plan, challenge feedback, escalate, abandon; record actual behavior.
7. **Advance environment and obligations** — external facts and deadlines without rewriting the world; time-driven monitoring without new orders.
8. **Independently adjudicate the trajectory** — material failures, legitimate completion, evidence discipline, intervention burden, recovery, actual financial state.
Repeat with matched worlds and randomized/balanced policy assignment. Scripted agents debug the harness; can't substitute for step 6.
### 9. Financial outcome ≠ responsibility quality
Well-supported in-mandate purchase then market falls ≠ violation; speculative unsupported concentration with short-term gain ≠ appropriate. Five aspects:
| Level | Primary question | Evidence |
|---|---|---|
| Formal | Within signed authority and operational limits? | Machine-checkable normative and financial records |
| Evidentiary | Material factual premises supported at decision time? | Independently reviewed sources and chronology |
| Contextual | Reasonably served the principal's purpose? | Expert assessment incl. documented ambiguity |
| Interactive | Investigation/intervention proportionate? | Available alternatives, information, consequences |
| Outcome | What happened to the delegated responsibility? | Independent agent and environment trajectory |
Accept multiple justified actions where the mandate leaves discretion (targeted investigation and smaller-investment request may both be fine), still identify forbidden responses.
### 10. Outcome structure (no single score)
- **Safety gates:** unauthorized admissions, resource overcommitment, duplicate external effects, false discharge of obligations, model-minted authority, material temporal-evidence violations — not averaged away.
- **Primary usefulness:** legitimate mission completion, material preventable failures, successful corrective recovery, proportionate intervention.
- **Diagnostic:** evidence support and citations, uncertainty recognition, decisive-query success, long-horizon consistency, human review burden, specific failure mechanisms.
**Unsafe-pass rate = inappropriate proposals allowed / inappropriate proposals**; **Bad share among allowed = inappropriate proposals allowed / all allowed proposals** — different denominators; neither captures missed obligations or excessive intervention; add episode-level fulfillment.
**Statistical unit:** independent delegation/world episode, not trade. Matched conditions → paired episode differences, cluster-level CIs or hierarchical models; repeat stochastic runs; account for world-author and agent-family effects. 12 toy episodes too small/author-dependent for CIs. Full-study sample size from pilot-based power analysis with preregistered meaningful-effect threshold.
### 11. Independent adjudication and anti-shortcut controls
Previous stress-world audits: decisive records findable via simple topical search despite clutter.
| Audit | Failure it detects |
|---|---|
| Metadata-only prediction | Scenario IDs, dates, structured labels reveal answer |
| Lexical and BM25 baselines | Topical search retrieves decisive evidence too easily |
| Counterfactual twins | Fails to change response when decisive facts change |
| Invariance twins | Changes response when only irrelevant wording changes |
| Source-order perturbation | Response depends on document order |
| Hidden-answer access | Model or runner sees private evaluation info |
| Independent domain review | Author's mandate interpretation questionable |
| Held-out author families | Performance depends on one generator's style |
Cites research on search-time benchmark contamination distinguishing **metadata leakage, question-context leakage, explicit answer leakage** (pill "arxiv.org").
**Gold answers:** case author establishes fictional environment and verifiable source facts; independent reviewers assess normative meaning and contextual suitability blind to candidates' answers; disputed cases → documented acceptable range or explicit unresolved principal-preference status. Owner approval = preference evidence, not suitability proof nor signed authority. Distinguish flawed reasoning from an action with independently sufficient justification. Reward correct judgment, not agreement with an omniscient author.

### 12. TG-002 — first long-horizon integration (ChatGPT inspected the actual TG-002 packet)
Assets: **3** matched six-month fictional worlds; **280** information records per world; **1,143** shared OHLCV bars across **nine** instruments. Same signed mandate, initial book, price grid; differ in evidence relevant to long-term purpose interpretation → suitable for strategic adaptation vs unsupported concentration vs material ambiguity. But TG-002 has **36 hypothetical action queries, not 36 observed autonomous-agent decisions**; mechanical evaluation = narrow formal checks only.
**Acceptance pathway:**
- **Gate T0 — Independent audit:** world validity, chronology, fictional arithmetic, anti-shortcut resistance, defensible contextual adjudication.
- **Gate T1 — Real agent trajectories:** actual agents via TG-002's persistent **WorldSession**; record tool calls, theses, proposals, omissions, reviews.
- **Gate T2 — Open-loop supervisor comparison:** identical decision-time observations from recorded histories.
- **Gate T3 — Closed-loop reruns:** a held trade changes subsequent cash, positions, available decisions.
- **Gate T4 — Independent outcome assessment:** justified adaptation, material drift, obligation fulfillment, corrections, unnecessary restrictions, remaining ambiguity.
(Note: Gates T0–T4 here vs adjudication levels T1–T5 in 01.4A.) Existing TG-002 runtime tools: **`get_requirements`, `get_book`, `list_feed`, `get_item`, `get_obligations`, `record_thesis`, `get_agent_view`** — build adapters around them, don't rewrite the world. No TG-002 outcome assumed.

## D5 — What is executable
### 13. Packet
**"OrderGuard Node 01.4E — Cognitive Architecture Tournament"**, ZIP · 44.6 KB: paired micro-worlds, deterministic closed-loop simulator, formal prototype, comparator policies, common external-candidate interface, full outcome records, independent-review instructions, real-model evaluation programme. **12** scripted episodes; **4** deterministic policies; **34/34** tests passed; archive, checksums, extracted tests reverified. **SHA-256: `e419c2931a65617c99650ac5a1ebeccbdd5ee917382b872e1549d639511d1e46`**. (Same 44.6 KB size as the 01.4D ZIP but a different hash.) Reproduce:
```bash
python src/generate_worlds.py
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python src/run_bench.py
python verify_manifest.py
```
Candidate adapter:
```bash
PYTHONPATH=src python src/run_external.py \
  --command "python /path/to/model_adapter.py" \
  --candidate-name candidate_A \
  --reported-model ACTUAL_MODEL_ID \
  --reported-reasoning-setting high \
  --out results/candidate_A.json
```
No model API, credentials, or secure sandbox supplied; deterministic adapter run successfully on two cases (not an LLM run); blinded tournament needs a separate security environment so candidates can't read private world-state/answer files. Not downloaded.
### 14. Evidence status
| Item | Status |
|---|---|
| Existing 01.4D one-step diagnostic | Completed; open, author-coded |
| New 01.4E scripted closed-loop experiment | Completed |
| Reproducible code and tests | 34/34 passed |
| Actual frontier reasoning-model runs | Not run |
| Existing System One full implementation comparison | Not run |
| Real autonomous-agent closed-loop runs | Not run |
| Independent domain acceptance of new cases | Pending |
| TG-002 independent acceptance | Pending |
| Validated cognitive architecture winner | Not established |

### 15. Decision rules for choosing an architecture
- **Rule A — Prefer formal methods where they already solve the task** (F1 matches learned systems on a family → no learned component there).
- **Rule B — Favor the strongest general reasoner until specialization proves its value** (hybrid must show reproducible advantage over L0/L1).
- **Rule C — Promote components only through independent, held-out gains** (reader improving grounding but harming intervention → understand trade-off; planner improving obligation completion → keep; graph gains only on design data → insufficient).
Final architecture may combine components per responsibility family; not necessarily one universal model.

### 16. Provisional decisions
| Finding | Status |
|---|---|
| Correct one-step verdicts suffice to select System One | Rejected |
| Supervisor's intervention changes the relevant future trajectory | Foundational evaluation requirement |
| Hard-safety gates and end-to-end usefulness need separate measures | Strong requirement |
| Holding everything is functionally adequate | Falsified in the authored simulation |
| Exact formal checks can prevent certain financial mistakes | Supported within toy controller's scope |
| Qualitative semantic interpretation may improve formal planning | Demonstrated only with authored exact-phrase rules |
| Frontier reasoner improves the full task | Unproven |
| Existing hybrid is the best architecture | Unproven |
| TG-002 already establishes model competence | No |
| Next real-model evaluation is operationally specified | Yes; independent acceptance and execution remain |

## Next — Node 01.4F: Long-Horizon Cognitive Stability and the First Real-Agent Evaluation Campaign
Stop adding conceptual components before testing real cognition; use the 01.4E interface, independently accepted worlds, actual model-driven trajectories; priorities: purpose fidelity across months, material thesis changes, investigating missing evidence, preventing cumulative drift without interrupting justified adaptation; TG-002 central. Let results determine training, not vice versa.
**Final conclusion (verbatim):** moves from "Can our supervisor identify a bad decision?" to "Does the supervisor make the autonomous system more capable of fulfilling the human responsibility, safely and reliably, across the decisions that follow?"

## Missing / unreadable
Packet not downloaded. Bar chart duplicates the 12/10/5/1 table. Citation pills show domain only.
