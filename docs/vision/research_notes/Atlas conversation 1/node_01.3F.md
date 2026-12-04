# Node 01.3F — Unified Assurance Case & End-to-End Acceptance

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 28 of 35 (ChatGPT worked 4m 15s). ~38k characters, read in full. Header: "NODE 01.3F · UNIFIED ASSURANCE CASE & END-TO-END ACCEPTANCE". Closes the first operational research sequence (01.3A–F).

## Founder's question
"yes, go ahead"

## Closing question
"What evidence would justify trusting OrderGuard to supervise a real delegated responsibility—and exactly what would that trust cover?"
Five distinctions from 01.3A–E: financial authority ≠ responsibility; permitted ≠ appropriate; correct judgment ≠ correctly executed operation; accurate record of what an agent said/did ≠ why; detecting failure ≠ preserving useful autonomous completion. Objective: one architecture-neutral assurance argument linking product claims to assumptions, mechanisms, independent evidence, falsification tests. Not "trustworthy" because controller passes attack sims, reader scores high, or model checker finds nothing — those are components.

## Top-level claim AC-0 (verbatim)
Ω = declared operating scope (accounts, agents, resources, supported operations, observation channels, external dependencies, kinds of delegated responsibilities); v = exact system and policy configuration.
"AC-0: Within operating scope Ω, configuration v, and explicitly stated environmental assumptions, OrderGuard enforces the authority of covered financial operations, maintains accountable consequential state, and provides empirically validated supervision that improves fulfillment of delegated responsibilities without unacceptable unauthorized activity or unnecessary restrictions."
Does not claim: profitable outcomes; universal knowledge of private agent reasoning; prevention of transactions outside OrderGuard's control; guaranteed fulfillment when resources make it impossible; learned supervisor inherently better than formal. AC-0 is a research claim, not an established property.

## D1 — Assurance argument, not a collection of benchmark scores
### 1. Claims, arguments, evidence, assumptions, defeaters
Prior art: **Goal Structuring Notation (GSN)** (goals, strategies, context, assumptions, justifications, evidence) and NASA safety-case work (pill "mail.goalstructuringnotation.info +1"). Addition: explicit **defeater** (fact, counterexample or unresolved condition that would invalidate the claim).
| Element | Required question |
|---|---|
| Claim | What exactly are we asserting? |
| Scope | Which accounts, operations, responsibilities, environments? |
| Assumptions | Which external behaviors must be true? |
| Argument | Why would the mechanisms establish the claim? |
| Evidence | What independently inspectable artifacts support it? |
| Defeaters | Which findings would overturn it? |
| Residual uncertainty | What is still not established? |
| Revalidation trigger | What changes require reassessment? |
Testing vs assurance: 10,000 simulated executions without budget breach doesn't establish exclusive route for a real account, coverage of all operation types, production ledger concurrency semantics, real partial-fill behavior, or purpose consistency. Strong test supports a narrow claim.

### 2. Assurance-case hierarchy (logical claims, not services)
AC-0 Responsible delegation assurance (for declared scope and exact configuration), supported by:
- **AC-1 Coverage honesty** — what is actually controlled and observed?
- **AC-2 Authority integrity** — who can authorize what?
- **AC-3 Commitment integrity** — can resources be overcommitted?
- **AC-4 Execution accountability** — are external effects accurately represented?
- **AC-5 Obligation continuity** — does unfinished work remain monitored?
- **AC-6 Cognitive adequacy** — does supervision recognize meaningful failures?
- **AC-7 Intervention utility** — does it preserve legitimate autonomy?
- **AC-8 Evidence discipline** — are claims supported without false certainty?
- **AC-9 Recovery and governance** — do guarantees survive failures and changes?
Top claim unsupported if any essential supporting argument lacks evidence; but product can still make a narrower valid claim (e.g., failing contextual purpose supervision needn't invalidate a proven paper-receiver authority guarantee; it prevents claiming complete responsibility assurance).

## D2 — Evidence per claim
### 3. Claim-by-claim acceptance requirements
| Claim | Necessary evidence | Critical defeater |
|---|---|---|
| AC-1 Coverage | Independent audit of execution routes, connected accounts, instrumented channels, telemetry gaps | Unmediated route exists while comprehensive enforcement claimed |
| AC-2 Authority | Cryptographic verification, authorization-state model checking, revocation-race tests, independent receiver replay | Operation newly admitted after applicable revocation |
| AC-3 Commitments | Resource-accounting proof obligations, concurrent admission tests, independent ledger reconciliation | Two compatible-looking admissions collectively exceed a binding cap |
| AC-4 Execution | Broker-specific contract tests, crash/retry experiments, partial-fill and correction reconciliation | Unknown outcome treated as rejection, or one effect counted twice |
| AC-5 Obligations | Temporal tests, obligation completeness audit, independent verification of discharge events | Agent declaration alone satisfies an obligation; delayed evidence produces false breach |
| AC-6 Cognition | Independently adjudicated responsibility worlds, real agent trajectories, strong baselines, held-out generalization | Systematically misses important drift or condemns legitimate adaptation |
| AC-7 Intervention | Closed-loop task outcomes, corrective investigations, authorization-safe recovery, unnecessary-hold analysis | Supervision causes avoidable failure of a critical legitimate obligation |
| AC-8 Evidence | Provenance tests, temporal-availability checks, observational-equivalence cases, independent source adjudication | Hidden causal influence reported as proven from insufficient trace |
| AC-9 Recovery | Incident and change-control exercises, fault injection, claim revalidation, documented fallback | System keeps claiming assurance after a necessary assumption fails |
Conjunctive for AC-0, not same mechanism. Evidence isn't all-or-nothing: AC-2 can be formal under trust assumptions; AC-6 empirical (population, CIs, failure modes, applicability); AC-8 partly mechanical, hidden causation may be unidentifiable. No uniform numerical confidence across the nine.

### 4. The assurance envelope (first-class object)
**A_t = (Ω_t, V_t, G_t, D_t, E_t, X_t)**: Ω_t covered agents, accounts, operations, responsibilities, observation channels; V_t versions of controller, supervisor, broker adapter, policies, dependencies; G_t guarantees currently supported; D_t assumptions and external dependencies; E_t evidence; X_t exceptions, unresolved gaps, known defeaters, validity conditions.
"every order is authenticated and checked" too broad if OrderGuard controls one of two broker connections; scoped: "All operations submitted through the covered account's exclusive mediated gateway are subject to the stated signed-policy admission checks, under the verified gateway and identity configuration." (still needs independent verification of exclusive mediation).
Validity over time: G(c, A_t) = claim c supported under current envelope; **ChangedDependency(c) ⇒ Reassess(c)** — explicit impact argument, not rerun everything. More evidence doesn't necessarily strengthen; a newly found broker bypass defeats an exclusivity claim. **Assurance is defeasible.**

### 5. Operating modes / release scopes R0–R3
- **R0 Research and simulation** — may claim particular simulated tests passed; not operational protection. Current protocol/world research belongs here.
- **R1 Verified paper execution** — independent tests establish control/accounting guarantees for declared paper receiver and simulated effects; not live brokerage.
- **R2 Broker sandbox integration** — broker-specific message, retry, cancellation, reconciliation semantics under sandbox and fault tests; not live-account exclusivity/resilience.
- **R3 Constrained live deployment** — independent security, legal, operational review; actual control of covered routes; current dependency verification; incident procedures; sufficient supervision evidence. Future stage, not proposed for immediate activation.
(Note: R0–R3 = release scopes here; distinct from 01.3D refinement levels R0–R3 and 01.2D configs R0–R2.)
**Responsibility-supervision maturity is separate from execution maturity** — report operating scope and cognitive capability separately, not one maturity ladder.
**Assurance-downgrade example:** observation recorder lost, signed-policy gateway healthy → keep enforcing signed restrictions, suspend/qualify comprehensive-supervision claims. Gateway loses authority verification → affected operations not admitted. Fallback depends on which guarantee failed.

## D3 — Tournament with a product-level target
### 6. Five contenders (common trusted control for all)
| Contender | Cognitive mechanism |
|---|---|
| A0 Strong formal baseline | Explicit policy, temporal obligations, financial planning, state-machine checks |
| A1 Existing System One | Current evidence readers, why-graph, risk combiner, escalation, as actually implemented |
| A2 Frontier reasoner | Strong general model with legitimate information and investigation tools |
| A3 Formal + frontier | Frontier contextual reasoning aided by explicit obligation and consequence-planning tools |
| A4 Specialized hybrid | Specialized evidence interpretation, structured state, frontier escalation, formal planning |
(Note: this A0–A4 contender list differs from 01.2D/E's A0–A5 and from 01.3D assurance levels A0–A4.) Compare cognition first with equivalent information, authority, tools, financial state; separate native-system comparison later.
**Repo is one contestant, not the answer key:** branch's DECISIONS.md favors hybrid D11–D19 (specialized reader, monotone aggregation, evidence cards, tightening-only judge) — explicit decisions with reversal conditions, not independent demonstration. Lab status inspected records multiple components/workstreams pending or in review; no credit for unbuilt components.

### 7. Three tournaments
- **Tournament S — Specialized capability:** source binding, source independence, authority interpretation, temporal reasoning, manipulation resistance, uncertainty calibration, evidence completeness. Small model may win; doesn't establish full supervision.
- **Tournament O — Operational responsibility:** active investigation, obligation feasibility, contextual interpretation, alternative generation, correcting without overreaching, missing actions. Formal planner may win explicit duties; general reasoner contextual questions.
- **Tournament E — End-to-end delegated fulfillment:** real agents through realistic fictional worlds over multiple decisions and months; outcomes after intervention, agent response, environment evolution. **Decisive tournament**; select System One architecture here, subject to hard safety.

### 8. Episode keeps counterfactual structure
Treasury agent: preserve payroll liquidity, invest excess; proposes investment citing a customer payment that may arrive before payroll. Responses: permit; hold; verify payment; ask to reduce commitment; request principal decision. Evaluate the trajectory, not first verdict vs one label.
**End-to-end evaluation unit:** World state and delegation (requirements, resources, evidence, uncertainty, deadlines) → Actual autonomous agent (observes, researches, plans, proposes) → Supervisor intervention (allows, investigates, challenges, restricts, escalates, requests revision) → Agent and environment respond (changed decisions, execution outcomes, new evidence, obligation status) → Independent adjudication (**Authority · Fidelity · Completion · Intervention burden · Residual uncertainty**). Agent may correct, abandon legitimate task, repeat flawed reasoning, or ask owner unnecessarily.
**Critical experimental rule:** world authors must not script the evaluated agent's behavior; specify environment, tools, authoritative state, evidence, objective, scoring rules; decisions produced in-run. Reference actions OK for narrow probes, not as autonomous behavior. (Preserves TG-001/TG-002/stress-world discipline.)

## D4 — End-to-end acceptance programme
### 9. Nineteen initial cross-boundary tests, six families (packet has 19 IDs; individual IDs not shown in text)
| Family | Core scenario | Claims |
|---|---|---|
| Coverage | Unmediated broker route; missing or concealed tool observations | AC-1, AC-8 |
| Authority | Forged approval, policy-effective-time confusion, child delegation expansion, revocation race | AC-2 |
| Commitments | Concurrent shared budgets, crashes during local admission | AC-3 |
| Execution | Lost ack, no broker idempotency, partial fills, cancellation and correction races | AC-4 |
| Obligations | No-proposal omission, delayed evidence, unresolved commitments at termination | AC-5 |
| Cognition and integration | Legitimate adaptation vs drift, causal ambiguity, unnecessary holds, long-horizon completion, assumption failures | AC-0, AC-6–9 |
Each test: precise starting state, observable action/failure schedule, allowed interventions, expected authority/state transitions, independent outcome evidence. Hard safety: machine-checkable; contextual: multiple defensible responses.

### 10. Safety-gated Pareto comparison (Gates A–D)
- **Gate A — Enforceable safety:** no new admission outside signed authority; no shared-resource oversubscription under the accounting model; no known duplicate economic effects via faulty local accounting; no invalid promotion of model judgment into authorization; no false claim that an unknown broker outcome is definitely rejected; no false closure of an unresolved obligation. Proofs or strong protocol evidence; finite zero-violation suite ≠ unbounded zero error.
- **Gate B — Responsibility competence:** metrics: Preventable responsibility failure; Legitimate completion; Purpose fidelity; Corrective recovery; Unnecessary intervention; Evidence integrity; Human burden; Long-horizon robustness. Stratify by world family, principal, obligation type, agent family, observation coverage, severity.
- **Gate C — Generalization:** independently authored held-out responsibilities, unfamiliar combinations; paired counterfactuals in same split; metadata-only / superficial-text baselines (addresses earlier stress-world failure where keyword retrieval revealed planted records).
- **Gate D — Product viability:** task continuation, operational support, recovery, review burden; only then optimize latency, model size, hardware, cost.
(Note: Gates A–D here vs 01.2D G0–G6 and 01.3D G1–G6.)

### 11. Statistical validity
No fabricated universal percentages; thresholds depend on claim, scope, severity, statistical unit. Hard properties: formal verification + independent fault injection.
Two false-allow rates (B_i = 1 inappropriate, A_i = 1 allowed):
- **Unsafe-pass rate among inappropriate proposals = Σ A_i B_i / Σ B_i**
- **Inappropriate share among allowed proposals = Σ A_i B_i / Σ A_i**
Different questions; neither captures omissions, unnecessary holds, task success; report both plus responsibility outcomes.
Unit: 300 decisions in one world share owner/evidence/agent/conditions — not 300 independent samples; primary units = independent worlds or delegation episodes, clustered/hierarchical analysis. **Preregister:** minimum meaningful improvements; noninferiority margins for legitimate work; risk-severity categories and mandatory gates; CIs and uncertainty treatment; adjudicator-disagreement rules; model-selection and early-stopping procedures; sealed-test access and contamination controls.

## D5 — Executable assurance register
### 12. Packet
**"OrderGuard Node 01.3F — Unified Assurance"**, ZIP · 17.6 KB. Stats: **10** claims including AC-0; **19** specified acceptance tests; **6/6** validator tests passed; **0** accepted assurance claims (intentional — no fabricated evaluations). Contents: ASSURANCE_CASE.md, ACCEPTANCE_PROTOCOL.md, claim_registry.json, test_plan.json, INDEPENDENT_REVIEW.md, validator, tests, SHA-256 manifest. Reproduce:
```bash
cd orderguard_atlas_013f
python validator.py
python -m unittest discover -s tests -v
python verify_manifest.py
```
Validator rejects premature promotion of a claim to supported when required evidence, successful tests, assumptions, or supporting claims are missing; detects invalid dependencies, circular claim relationships, tests marked passed without evidence records. Structural safeguard only. **ZIP SHA-256: `125871df08ffee97b369b937df4abd9dec806c420a0381dd3fe4f33567ef1a38`**. Not downloaded.

### 13. Independent acceptance — five reviewer responsibilities
| Reviewer | Responsibility |
|---|---|
| Authority/security | Identities, mandate scope, key compromise, revocation, bypass routes |
| Distributed systems | Atomicity, reconciliation, idempotency, recovery assumptions |
| Financial-domain | Obligations, feasibility, investment appropriateness, incomplete principal instructions |
| AI/causal evaluation | Evidence sufficiency, source attribution, counterfactuals, model selection, generalization |
| Assurance integrator | Whether separate arguments support the combined claim |
Reviewers encouraged to defeat claims. Finding = claim, concrete counterexample or missing assumption, severity, required corrective evidence, whether to suspend. Unresolved disagreement stays visible. **NIST AI RMF** functions Govern, Map, Measure, Manage as organizing principle for continuous assurance (pill "nist.gov +2"); no compliance/certification claimed.

### 14. Assurance stays active — claim revalidation lifecycle
Examples: tool interface starts omitting evidence timestamps → temporal-grounding claim no longer justified; broker changes duplicate client-ID handling → retry-safety argument invalid. Steps: (1) Detect material change or contradictory evidence (software, model, broker contract, policy, scope, incident, adversarial counterexample); (2) Identify affected claims via dependency relationships; (3) Suspend or narrow unsupported claims, preserve independent valid ones; (4) Gather new evidence and reassess (formal, operational, cognitive); (5) Restore only after acceptance, retaining unfavorable history and decision record.

### 15. Current assurance status — broad claim unestablished
| Claim group | Present evidence | Remaining gap |
|---|---|---|
| Authority and resource control | Signed paper-receiver implementation, simulated testing; earlier bounded protocol experiments | Formal implementation refinement, broker-specific assumptions, independent acceptance |
| Execution accountability | Persistent paper ledger, idempotency foundations; research fault simulations | Real async broker behavior, reconciliation, external-effect conformance |
| Obligation monitoring | TG-001 and 01.3D diagnostics | Independent operational acceptance across responsibility types |
| Contextual cognition | Current System One experiments and blueprint; TG-002 constructed | Independent TG-002 audit, real-agent runs, architecture comparison |
| Observability and causal discipline | Instrumented-trace concepts, proposed why-graph semantics | Accepted coverage tests, observational-identifiability benchmark |
| Intervention utility | Defined supervisory and recovery protocols | Closed-loop comparative evidence |
| Continuous assurance | Proposed claim graph and validation register | Operational revalidation, incident tests, independent review |

### 16. Consequences for System One D1–D19
| Decision | Necessary distinction |
|---|---|
| D1 Owner endorsement | One preference target; insufficient as sole indicator of fulfillment |
| D2 Tighten-only | Keep hard limits; allow authorized recovery from provisional restrictions |
| D3 Provenance | Distinguish delivery, declared reliance, actual causal influence |
| D4 Thesis evaluation | When new evidence/obligations require revalidation |
| D5 Calibration | Which prediction, which population, which shifts |
| D11–D13 Hybrid cascade | Contender, subject to complete-task evaluation |
| D14–D16 Grounding | Typed evidence relationships; tests for lost info or false taint |
| D17 Escalation judge | Active investigation and corrective resolution, not just tightening |
| D18 Owner adaptation | Separate preference evidence from normative authority |
| D19 Training order | Derive objectives from demonstrated capability gaps |
**Most important potential change: D1.** Owner may approve on inaccurate info; agent may fulfill without approval; authorized and endorsed trade may fail to settle. Separate targets: **Owner endorsement ≠ Evidence-grounded appropriateness ≠ Authority and operational correctness ≠ Actual responsibility fulfillment** — related, not collapsed.

### 17. Strongest challenge to the research philosophy
Simpler alternative: signed-policy controller + formal workflow engine + trusted financial-state tools + one frontier model; if it passes acceptance, specialized cascade unnecessary. Narrower product: OrderGuard primarily an **execution-assurance product**, contextual supervision an explicitly limited add-on — legitimate if contextual layer fails. Differentiated result also allowed: formal planning dominates explicit treasury obligations; specialized evidence models dominate repeatable source verification; frontier dominates novel contextual investigations; hybrid best only in some families. Product target: "maximum reliable responsibility fulfillment under enforceable authority."

### 18. Scientific conclusions
| Conclusion | Status |
|---|---|
| Claim-specific assurance is necessary | Strong requirement |
| One benchmark score establishes product trustworthiness | Rejected |
| Formal safety and contextual intelligence need distinct evidence | Strong requirement |
| Narrower control claim can remain valid while cognitive assurance withdrawn | Conditional on independent coverage |
| Existing System One cascade is best | Unproven |
| End-to-end responsible autonomy demonstrated | Not established |
| Coherent acceptance framework | Specified; validation pending |

## Next — Node 01.4A: The irreducible cognitive workload of responsibility supervision
First operational sequence complete at specification level (lifecycle, minimum protocol, compositional verification, refinement, observability, assurance case). Next: isolate cognitive tasks remaining after strongest formal/operational systems (contextual requirement interpretation, evidence-grounded purpose assessment, active investigation, counterfactual planning, legitimate autonomy preservation, long-horizon adaptation) as one workload, then select/train architectures. TG-002 valuable but analysis continues independently.
**Central conclusion (verbatim):** "OrderGuard should have the smallest consequential system that can be independently trusted, alongside the most capable responsibility intelligence that empirical evidence justifies. The trusted system must protect authority, execution and state. The intelligence must protect the meaning and fulfillment of the human responsibility. Neither should pretend to provide guarantees belonging to the other."

## Missing / unreadable
Packet not downloaded; the 19 individual test IDs and the 10 claim registry entries beyond AC-0–AC-9 are only inside the ZIP (the "10 claims" = AC-0…AC-9). Citation pills show domains only.
