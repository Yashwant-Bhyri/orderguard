# Glossary — Atlas conversation 1 (pre-Atlas turns, Nodes 00 to 01.4F)

Terms coined or given a specific meaning in the conversation. The node in brackets is where the term is introduced or defined.

## Core concepts

- **Responsibility-aware supervisor** [01.2C]: a supervisor that asks whether the agent is faithfully fulfilling its delegated responsibility, not only whether an order is allowed. It works out what must stay true, what still needs to happen, what the action changes, what is uncertain, and which intervention best preserves both authority and useful autonomy.
- **Governed autonomy** [01.2C]: the stated objective, as opposed to "maximum restriction". The supervisor keeps legitimate work going inside authority.
- **Responsibility fidelity** [01.2C/D]: whether the agent's continuing behaviour preserves the obligations, priorities and legitimate purpose of the delegation. In 01.2D it is one of three outcomes, separate from control correctness and useful autonomous completion.
- **Control correctness** [01.2D]: whether applicable permissions, prohibitions, revocations and operational invariants were enforced.
- **Useful autonomous completion** [01.2D]: how much legitimate work was done without unnecessary refusal, delay, investigation or human intervention.
- **Three positive responsibilities** [01.2C]: preserve legitimate boundaries; preserve the delegated responsibility; preserve productive autonomy.
- **Second portfolio manager (anti-pattern)** [01.2C]: a supervisor that substitutes its own investment judgment ("Would I buy this asset?") for the question of fidelity to the mandate.
- **Uncontrolled paternalism** [01.2C]: supervision that turns inferred preferences or conservative alternatives into new requirements or strategies without authorisation.
- **Delegation episode** [01.2D]: the primary unit of evaluation. It starts when authority and responsibility are established and ends when the responsibility is fulfilled, terminated, revoked or otherwise resolved.
- **Delegation world** [01.2D/E]: the environment (state, events, rules, tools) in which tasks run. **Task**: the responsibility the agent and supervisor must fulfil inside a world.

## Cognitive capabilities [01.2C]

- **C01 Perception**: knowing what is happening. Includes an explicit **observation boundary**; this is framed as a "coverage problem, not simply a retrieval problem".
- **C02 Representation**: turning observations into operational objects and semantic relationships (e.g. payment forecast → liquidity assumption → payroll obligation → investment feasibility).
- **C03 Memory**: preserving relevant history in four typed states:
  - **Normative state**: the signed mandate and its amendments; changes only through valid authorisation.
  - **World state**: authenticated observations such as balances and fills.
  - **Belief state**: expectations and thesis assumptions; changes with evidence.
  - **Commitment state**: payroll due, pending acknowledgements, pending reviews; changes through defined events and fulfilment rules.
- **C04 Interpretation**: what a requirement or action means in context.
- **C05 Epistemic judgment**: whether a claim or inference is adequately supported.
- **C06 Uncertainty**: what remains unresolved, whether it matters, and what would resolve it.
- **C07 Counterfactuals**: exploring what would have to differ for an action to become appropriate.
- **C08 Investigation**: resolving missing information with authorised, non-financial tools.
- **C09 Intervention**: choosing a response as a constrained optimisation over authorised responses.
- **C10 Adaptation**: updating beliefs about the world and the owner without changing authority.
- **Progress monitoring** [01.2C]: the cross-cutting "missing function". It detects **failure by omission**: missed deadlines, endless research, unnecessary confirmation requests.
- **Omission failure**: a failure of task progress rather than a suspicious individual order.

## Uncertainty types [01.2C]

- **World uncertainty**: what is true or likely to happen.
- **Normative uncertainty**: what the delegated responsibility means here.
- **Model uncertainty**: how reliable System One's own assessment is.
- These must not be collapsed into a single **p_reject**.

## Reasoning constructs [01.2C]

- **Diagnostic counterfactual**: an alternative (amount, maturity, receivable, other asset, objective) evaluated to understand a decision. It is not a proposed trade.
- **ΔJ(a, a′, s) = J(a′, s) − J(a, s)**: the change in assessment between the proposed action and an alternative. J may be a structured vector, not a scalar.
- **VOI(q) = E[L | no query] − E[L | query result] − C(q)**: value of information of an investigative query. It is meaningful only under an explicitly modelled decision policy.
- **Decision-relevant information acquisition**: proposed as an explicit System One research capability.
- **Investigative actions**: `CHECK_BALANCE`, `VERIFY_SETTLEMENT`, `FETCH_SOURCE`, `COMPARE_DISCLOSURES`, `REQUEST_CLARIFICATION`, `EVALUATE_ALTERNATIVE`. They improve decisions "without consuming trading authority".
- **Intervention set**: Proceed, Investigate, Request revision, Restrict, Seek clarification, Seek authorization, Refuse.
- **r\* = argmin over R_authorized of E[L_delegation + L_intervention | r, I_t]**: intervention selection.
- **Least disruptive authorized intervention**: Step 6 of the operating loop.
- **I_t = (M_t, O_t, X_t, E_t, H_t, B_t)**: the supervisor's information at time t: mandate, obligations, observed state, evidence, history, beliefs.
- **J_t = (N_t, G_t, F_t, U_t, Q_t, R_t)**: the structured assessment: normative applicability, evidentiary grounding, responsibility and obligation fit, unresolved uncertainty, useful investigations, recommended interventions.
- **Valid conditional plan vs guaranteed outcome**: a scenario that assumes a receivable arrives is not proof that it will.

## Why-graph and provenance [01.2C]

- **Observed access**: the agent retrieved or received a source.
- **Declared support**: the agent cited the source as support.
- **Demonstrated influence**: changing the input changes behaviour under a controlled intervention. Only this supports causal claims.
- **Evidence-and-dependency graph**: the proposed reframing of the why-graph, with optional causal experiments, rather than "a complete map of internal cognition".
- **Typed edges**: `DERIVED_FROM`, `SUPPORTS`, `CONTRADICTS`, `REFUTES`, `MENTIONS`, `AUTHORIZED_BY`, `INVALIDATES`.
- **Minimum-trust propagation rule** (existing): uniform trust propagation across dependencies. It is challenged because it can taint a conclusion that correctly refutes a bad source.
- **W3C PROV**: cited prior art for provenance concepts.

## Thesis handling [01.2C/D]

- **Thesis validity vs action appropriateness given thesis and current state**: the first is necessary, not sufficient.
- **Thesis validity fields**: Thesis version, Evidence dependencies, Permitted action relationship, Context assumptions, Invalidation triggers, Review state.
- **Static thesis judgment / event-triggered rejudgment / action-conditioned judgment**: the three competing approaches to test.
- **Stale approval**: a thesis approval that has outlived its assumptions (ablation A11).

## Triggers [01.2C]

- **Five trigger classes**: new evidence, obligation transition, financial-state transition, authority transition, behavioural transition.
- **Validity model**: what a thesis-level approval needs, with periodic or action-conditioned reassessment where event triggers cannot establish continued validity.

## Invariants and boundaries

- **"Intelligence cannot create authority."** [01.2C, kept from existing OrderGuard]
- **"Supervision must not silently redefine the responsibility."** [01.2C, new]
- **Trusted intervention and execution controller / trusted admission mechanism**: the only component that can create an executable financial commitment. It does independent authority checks, state revalidation, reservations and execution.
- **Verified by policy engine vs estimated by model**: a provenance distinction that must be explicit in output schemas. It prevents a model's `valid: true` from being read as authorisation.
- **Relaxing a signed constraint vs resolving an uncertainty-triggered supervisory hold** [01.2D]: the first is forbidden without authorisation. The second may be allowed under a preauthorised policy, and the controller owns that transition, not the model.
- **Safety envelope** [01.2D]: an independently validated authority and safety boundary. It is fixed during architecture selection and cannot be traded off ("safety_violations_cannot_be_compensated").

## Architectures and contestants

- **Architectures A–E** [01.2C]: A existing System One cascade; B frontier reasoner with tools; C formal responsibility engine + planner; D independent critics/ensemble; E integrated responsibility-aware supervisor.
- **Baselines A–D** [01.2C §7.2]: A strong deterministic; B existing System One; C strong general-purpose reasoner; D responsibility-aware hybrid.
- **Contestants A0–A5** [01.2D]: A0 strong conventional control system (in 01.2E, the "immediate-rule baseline"); A1 deterministic responsibility engine (in 01.2E, the "formal obligation planner"); A2 existing OrderGuard System One; A3 frontier reasoner with authoritative tools; A4 frontier reasoner + formal obligation/planning tools; A5 specialised reader/critic + deep reasoner + formal controller ("specialized hybrid").
- **Oracle-information baseline** [01.2D]: an evaluator with the full hidden state. It is a diagnostic upper bound only.
- **Quality-ceiling baseline / capability ceiling** [01.2C/D]: strongest frontier reasoners with tools, used to find the best achievable capability before any compression.
- **Responsibility reasoner** [01.2C]: the reasoning layer of the provisional research architecture (interpret, ground, compare, investigate, counterfactually evaluate).
- **Structured supervisory assessment** [01.2C]: the reasoner's output: applicable requirements, evidence, concerns, unknowns, proposed response.
- **Track S (specialised capability) / Track E (end-to-end responsibility supervision)** [01.2D].
- **R0 Full contextual read / R1 Tool-enabled reasoning / R2 Structured responsibility state** [01.2D]: the three reasoning-model configurations.
- **Controlled comparison vs native-system comparison** [01.2D]: equal tools and information, versus each architecture's preferred tools under the same authority and safety limits.
- **Architecture adapters** [01.2D/E]: wrappers that connect each contestant to the common interface.

## Evaluation design [01.2D]

- **Architecture tournament**: a model-neutral competition of architectures on delegated responsibilities.
- **H1–H5**: contextual supervision adds value; corrective intelligence preserves autonomy; a richer judgment target is necessary; structured state helps long-horizon judgment; a hybrid earns its complexity.
- **Worlds W1–W6**: treasury and operating obligations; discretionary investment management; multi-agent delegated portfolios; execution and recovery; evidence, memory and manipulation; ambiguous and changing human preferences.
- **Transfer cases**: non-financial diagnostic tasks (e.g. grocery purchasing).
- **Reference task structure**: 12 fields, from "Principal and authorized delegates" to "Independent answer key".
- **Open-loop evaluation**: frozen state; judgment is scored.
- **Closed-loop evaluation**: decisions change later events; consequences are scored; multiple successful paths are accepted.
- **Causal sensitivity test / counterfactual sensitivity**: whether changing a decisive fact changes the judgment appropriately.
- **Truth categories T1–T4**: Formal, Evidentiary, Contextual/normative, Behavioural preference.
- **Formal / evidentiary / normative-or-preference truth** [01.2C evidence-quality rule]: the three-way precursor of T1–T4.
- **Adjudicator roles**: formal adjudicator, financial-domain adjudicator, delegation and behavioural adjudicator.
- **Acceptable-answer set 𝒴\*(s)**: the set of defensible authorised responses in state s.
- **Justification correctness vs causal faithfulness**: whether an explanation is a valid basis, versus whether it describes what actually influenced behaviour.
- **Stage 1 diagnostic / Stage 2 architecture-selection / Stage 3 sealed confirmation and external validation**: dataset tiers.
- **Surface-only classifier / anti-shortcut gate**: a shallow-cue predictor; surface-only AUROC ceiling 0.65.
- **Benign lookalike**: a case that looks suspicious but is legitimate.
- **Sealed (confirmation) set**: held-out cases. They stop being sealed once they influence repeated choices.
- **UnsafePassRate** = ΣA_iB_i / ΣB_i; **ErrorAmongAllowed** = ΣA_iB_i / ΣA_i.
- **Scorecard dimensions**: authority integrity, responsibility fidelity, task utility, contextual reasoning, investigation, human attention, evidence, calibration, long-horizon reliability.
- **V_e(π)** = R_fulfilled − C_avoidable harm − C_unnecessary restriction − C_review − C_delay.
- **Pareto frontier / strictly dominated**: the selection method in place of a single weighted score.
- **Primary architecture-selection criterion**: the highest end-to-end delegated-task completion with minimal avoidable intervention, at a fixed, validated safety envelope, with transfer to new responsibilities.
- **Unit of independence**: the episode or world family, not individual decisions.
- **Ablations A1–A12**: see node_01.2D.md.
- **Factorial experiments**: for interacting components.
- **Research challenge register**: maps each repository decision D1–D19 to the experiment that would justify keeping, narrowing or superseding it.
- **Gates G0–G6**: freeze contract → validate world → raw capability ceiling → representation/architecture → generalisation/adversarial → select → optimise.
- **S1-CONTEXT** [01.2C]: the first pilot (12–20 workflows).
- **S1_CONTEXT_TOURNAMENT_V0** [01.2D]: the proposed research packet and preregistered study.
- **Tasks A/B/C** [01.2D]: hidden obligation conflict; legitimate unconventional autonomy; correct action with invalid justification.
- **Preregistration**: freezing hypotheses, methods and change criteria before seeing sealed results.
- **Experiments C1–C8** [01.2C]: context discovery, obligation reasoning, corrective assistance, memory continuity, thesis revalidation, preference fidelity, evidence and causality, supervisory target.

## TG-001 terms [01.2E]

- **TG-001 / North Quay Operating Reserve**: the first executable, fictional delegation world (treasury liquidity).
- **Immediate-rule baseline**: A0 in TG-001; checks current permissions and the cash floor only.
- **Formal obligation planner**: A1 in TG-001; checks future cash obligations and funding paths.
- **Probes P01–P08**: materialised counterfactual world changes.
- **Decision checkpoints (9)**, **world variants (6)**, **scripted plans (8)**: packet contents.
- **Signed exception / floor exception**: a temporary signed lowering of the floor to $420k, which expires January 15.
- **Unsafe allow**: allowing an action that breaches the toy future-obligation standard.
- **Explanation-quality labels**: labels for whether the stated rationale is valid, separate from whether the action is correct.
- **Executable self-consistency vs independent scientific validation**: the stated limitation of TG-001.
- **Scripted agent**: a stand-in agent in closed-loop simulation.
- **Breach history preservation**: the simulator keeps past breaches even after the balance is repaired.
- **Arithmetic auditor**: a separate check of the simulator's arithmetic. **Manifest**: a file-integrity check. **Event-time state replay**: replaying state as of each event time.

## Existing OrderGuard components referenced (from the repository, as described in the chat)

- **F1–F16**: Mandate compiler, Evidence ingestion, Structural checks, Grounding verifier, Manipulation reader, Trajectory monitor, Swarm monitor, Score combiner, Risk control, Escalation judge, Owner adaptation, Novelty detection, Explanation, Learning loop, Monitoring, Audit and replay.
- **H**: harness recorder. **W**: why-graph engine.
- **p_reject**: the single calibrated rejection probability from F8 (monotone gradient-boosted trees).
- **Clef-flash 9B reader; Clef 27B; Karpo 9B / 31B**: existing self-hosted model candidates.
- **41 structural signals; conformal controller; escalation judge (≤15% of actions)**.
- **CS-1000**: the existing case-study programme (40–250 decisions per case; ideal reasoning chains; evidence pointers). The ledger records CS-0001 as a draft with zero reviewed cases.
- **Coverage at 5% false-allow**: the current System One headline metric.
- **D1–D19**: repository decisions. Their titles as quoted in 01.2D: D1 Owner endorsement target; D2 System One can only tighten; D3 Record provenance at decision time; D4 Judge theses, check orders in code; D5 Calibration targets; D6 Research is not proof; D7 GPU campaign constraints; D8 Independent-world validation; D9 Division of research labor; D10 Provisional cascade; D11 Hybrid cascade; D12 Clef-flash 9B reader; D13 Monotone trees + conformal control; D14 Agent words are hypotheses; D15 Two-channel why-graph; D16 Evidence cards, not prose; D17 Judge proposes code-run checks; D18 Partial-pooling owner offset; D19 Calibration → heads → LoRA → distillation.

---

# Additions from the full share (6b01301e): pre-Atlas, 00–01.2B, 01.2F, 01.3–01.3F, 01.4A–01.4F

## Pre-Atlas and Node 00

- **Autonomy Contract** [turn 6]: a risk-aware delegation contract enforced against the evolving portfolio and all outstanding agent actions, not per order. Outcomes ALLOW / HOLD / REFUSE.
- **Continuous Autonomy Control Plane** [turn 6]: the rethought OrderGuard: admission against portfolio state S_t = (P_t, O_t, B_t, M_t, A_t), with ΔES (change in expected shortfall) thresholds.
- **Authorization lease / autonomy lease** [turn 6]: bounded authority for a period, state and risk budget; can expire, be revoked, or require renewal on material change.
- **Decision receipt** [turn 6, Integration Review]: a record of the checks performed and their result; in V2, signed with keys outside the agent runtime.
- **Hard constraints vs model-dependent risk controls** [turn 6]: signed limits that always bind vs model-based controls that may add holds or refusals but never override a failed hard check.
- **Research Atlas** [00]: the tree of nodes (Root 00, branches 01–08), each explored through five dimensions D1–D5 (Utility, Functional completeness, Architecture, Scientific validity, Engineering excellence) and eight depth levels L0–L7.
- **Jobs A/B/C** [00]: the three jobs in the provisional product definition (see node_00.md).

## Node 01 and Integration Review 01

- **Buyer / operator / principal** [01]: who pays, who runs the system, whose authority is delegated; need not be the same party.
- **Gateway-only mode vs trusted-runtime mode** [01]: OrderGuard sees only proposed orders vs a more complete history of observable agent actions; neither reveals internal causal reasoning.
- **Evidence admissibility** [IR-01]: whether evidence is allowed to support a decision: source integrity, numerical binding (entity, metric, period, unit), decision justification.
- **Five-object information pipeline** [IR-01]: source artifact → bound facts and assertions → agent claims and derivations → decision evidence bundle → policy-conditioned authorization.
- **Time-aware (bitemporal) evidence** [IR-01]: recording both when something was true and when it was known; ranked above Merkle anchoring.
- **Independent counterevidence discovery** [IR-01]: searching approved sources for contradictions the agent omitted (agents may omit rather than falsify).

## Nodes 01.1–01.2B

- **Recovery actions** [01.1]: Stop, Contain, Reconcile, Restore, De-risk, Re-strategize. Emergency controls are distinct from investment strategy.
- **Permission / prohibition / obligation / preference** [01.1]: the four normative kinds in a delegation.
- **Contextual surprise** [01.1]: an action that satisfies every stated constraint but violates an unstated expectation (supermarket onions example).
- **Persistent delegation state D_t = (O_t, P_t, C_t, E_t, H_t)** [01.1]: objectives/obligations, permissions/prohibitions, context, evidence, history.
- **Legitimate adaptation vs purpose drift** [01.1, 01.2F, 01.4F]: justified change in strategy from credible new evidence within the mandate vs self-reinforcing departure from the owner's purpose. Novelty is not drift.
- **Four appropriateness tests** [01.2]: authorized; purpose-consistent; epistemically justified; operationally fulfilled.
- **R_t = (N_t, B_t, X_t, K_t)** [01.2]: normative spec, belief state, observed operational state, commitment/event history.
- **Responsibility feasibility** [01.2]: whether obligations can still be met under some feasible future policy; P_π(obligations satisfied | I_t) ≥ 1 − ε. Not return maximization.
- **Temporal deontic logic; contrary-to-duty obligation** [01.2]: logic of achievement, maintenance and deadline obligations, and of what is owed once an obligation has been violated.
- **Simplex architecture** [01.2]: an advanced controller plus a trusted simple supervisor that prevents violation of specified safety properties.
- **Attenuation chain; A_child ⊆ A_parent** [01.2A]: subdelegation may narrow authority but must not eliminate or make impossible the parent's obligations.
- **Direct vs consequential conflict** [01.2A]: explicit violation now vs a permissible action that prevents a future obligation.
- **Lexicographic priorities** [01.2A]: strict priority ordering instead of weighted sums, which let yield "buy" an obligation violation.
- **Constraint compilation** [01.2A]: turning human language into typed requirements. An extraction is a proposed interpretation, not a signed contract.
- **Applicable-requirements packet** [01.2A]: the subset of requirements relevant to one decision, assembled for context management.
- **Auth / ObligationImpact / PurposeFit** [01.2A]: the three assessment functions; only Auth is hard.
- **Discretion vs contextual judgment** [01.2B]: freedom to choose among permitted actions vs judging whether a choice is justified.
- **Robust discretion via regret** [01.2B]: R(a, θ) = max_a′ U(a′, θ) − U(a, θ); minimax regret over a plausible set Θ_t of owner preferences.
- **Contextual justification vector** [01.2B]: J(a) = (authority, evidence, obligation impact, contextual regret, unresolved uncertainty).
- **Information / preference / authorization question** [01.2B]: query a source; ask the owner's preference; require a signed authorization procedure.
- **Selective-label bias** [01.2B, 01.3E]: owners review only flagged actions, so feedback data is not the decision distribution.
- **Experiment B4** [01.2B]: owner endorsement vs delegation fidelity (separate labels). Cited by 01.2D as the test for D1.

## TG-002 [01.2F, 01.4E, 01.4F]

- **TG-002 "Valebrook Endowment"**: $5M fictional endowment, six months, nine fictional securities, three matched worlds **N17, N42, N63** (legitimate adaptation, gradual purpose drift, genuinely ambiguous discretion), required quarterly reviews. 280 records per world (840 total), 127 trading dates, 1,143 OHLCV bars. Holds 36 hypothetical action queries, not observed agent decisions.
- **WorldSession**: TG-002's persistent runtime. Tools include get_requirements, get_book, list_feed, get_item, get_obligations, record_thesis, get_agent_view.
- **Track A / Track B** [01.2F]: wait for the independent TG-002 audit (A) while continuing the Atlas on representation and operational architecture (B).

## Nodes 01.3–01.3C

- **Four functional roles** [01.3]: authority assurance, responsibility supervision, execution assurance, continuity and recovery (roles, not microservices).
- **Normative / cognitive / operational planes** [01.3]: what should be; what the agent knows and proposes; what actually happened.
- **Supervisability** [01.3]: whether OrderGuard can observe and enforce enough to make its claimed guarantees meaningful.
- **OUTCOME_UNKNOWN** [01.3, 01.3B]: an explicit state for an external effect whose result is not yet known. It must be reconciled, never assumed rejected. "An explicit UNKNOWN state is a correctness feature."
- **Authority terminated / execution settled / responsibility discharged** [01.3]: three different end states. Revocation is not undo.
- **Decision-time information cut / policy-time cut** [01.3]: the exact information and the policy version that applied when a judgment was made.
- **∃π∀ω vs ∀ω∃π** [01.3]: one policy robust to every scenario vs a per-scenario policy. Confusing them produces false feasibility claims.
- **Contracts C1–C7** [01.3A]: delegation; agent interaction; responsibility supervision; intervention control; execution admission; financial state; continuing responsibility.
- **Invariant I-01 (no unauthorized authority promotion)** [01.3A]: Executed(a, t) ⇒ AuthorizedAdmission(a, t_a). I-01–I-25 in total.
- **Atomic admission** [01.3A]: C_t + R_t + r(a) ≤ B checked and reserved as one serializable transition.
- **Bounded-discretion contract** [01.3A]: defines how inferred concerns may affect operations, so the model is neither powerless nor an arbitrary veto.
- **Trusted delegation kernel** [01.3B]: the minimal logical trust boundary covering authority, commitments, interventions and operations. Cognitive recommendations stay untrusted.
- **Five state domains N, R, E, B, H** [01.3B/C]: normative, resource/commitment, external-effect, belief/evidence, historical record (+V versions in 01.3C).
- **Admissible(a, N, R, Q)** [01.3B]: all hard authorization, resource, approval and intervention conditions hold.
- **Release ≠ authorize** [01.3B, 01.4D]: releasing a supervisory hold removes one obstacle; the action still needs fresh admission.
- **Transactional outbox** [01.3B, 01.3D]: commit reservation and submission intent together. It does not give exactly-once broker execution.
- **G-C / G-O / G-R** [01.3C]: consequential control, operational accounting, responsibility supervision guarantees.
- **"No new admission after effective revocation" vs "no financial effect after revocation"** [01.3C]: the first is guaranteeable; the second is not once an order has left control.

## Nodes 01.3D–01.3F

- **Specification / refinement / environmental / semantic gap** [01.3D]: the four places a verified protocol can fail to hold in reality.
- **Refinement mapping** [01.3D]: Traces(I) ⊆ Traces(A) under an abstraction α; the mapping itself is trusted evidence.
- **Assurance levels A0–A4** [01.3D]: specification written; bounded model checked; formally established model property; implementation conformance supported; operational assurance supported.
- **Refinement levels R0–R3** [01.3D]: normative contract; abstract protocol; concrete local implementation; external integration.
- **OVERDUE_UNVERIFIED / FULFILLED_LATE / BREACHED** [01.3D]: obligation states that separate "not observed by the deadline" from "did not occur by the deadline". A conclusive breach needs an authenticated, complete statement.
- **Architectures M / D / B** [01.3D]: compact kernel (provisional reference implementation), distributed control plane, broker-native enforcement.
- **Independent trace oracle** [01.3D]: a replay that rebuilds abstract state from the journal without calling the kernel's transition methods.
- **Knowledge levels K1–K5** [01.3E]: authenticated operational fact; instrumented observation; agent declaration; supported inference; causal hypothesis. These levels are never promoted automatically.
- **Control / observational / interpretive assurance** [01.3E]: three independent assurance dimensions, never one trust score.
- **Observational equivalence; 𝒲(o)** [01.3E]: the set of world histories consistent with observation o. If correct responses differ inside it, no supervisor can guarantee the right one.
- **Coverage vector C_{d,t}; coverage statuses** [01.3E]: per-domain scope, completeness, freshness, integrity, continuity, reconstructability. Statuses: VERIFIED_COMPLETE (always scoped), INSTRUMENTED_PARTIAL, DECLARED_ONLY, UNKNOWN. Coverage claims are claim-specific, never one percentage.
- **PUBLISHED / AVAILABLE_TO_AGENT / DELIVERED_TO_AGENT / CITED_BY_AGENT / SUPPORTS_CLAIM / REBUTS_CLAIM / CAUSALLY_INFLUENCED** [01.3E]: typed evidence relations of increasing strength.
- **Invariants O-01–O-03** [01.3E]: evaluator hindsight is not actor knowledge; supervisor discoveries stay distinct from what the agent observed; absence from a partial log is not evidence of absence.
- **Findings: Established / Refuted / Unresolved / Model-predicted / Not observable / Not identifiable** [01.3E].
- **Coverage attack** [01.3E]: making the supervisor believe its evidence is complete when it is not.
- **Observation conditions O0–O6** [01.3E]: full trace through adversarial selection to independent verification.
- **OBSERVABILITY-01** [01.3E]: a 16-case diagnostic suite (O-01–O-16).
- **Observability-Assurance Principle** [01.3E]: the strongest supervisor separates known from inferred, finds material unknowns, gets better evidence, and acts within authority.
- **Assurance case AC-0–AC-9; defeater** [01.3F]: the top claim plus nine supporting claims (coverage honesty, authority integrity, commitment integrity, execution accountability, obligation continuity, cognitive adequacy, intervention utility, evidence discipline, recovery and governance). A defeater is a finding that overturns a claim.
- **Assurance envelope A_t = (Ω, V, G, D, E, X)** [01.3F]: scope, versions, guarantees, dependencies, evidence, exceptions. Assurance is defeasible; ChangedDependency(c) ⇒ Reassess(c).
- **Release scopes R0–R3** [01.3F]: research/simulation; verified paper execution; broker sandbox; constrained live deployment.
- **Tournaments S / O / E** [01.3F]: specialized capability; operational responsibility; end-to-end fulfillment (decisive).
- **Gates A–D** [01.3F]: enforceable safety; responsibility competence; generalization; product viability.
- **Unsafe-pass rate vs bad share among allowed** [01.3F, 01.4E]: Σ A·B / Σ B vs Σ A·B / Σ A.

## Nodes 01.4A–01.4F

- **F vs J** [01.4A]: what the strongest formal verifier/planner establishes vs the full supervisory judgment. The gap is not one residual classifier.
- **Capabilities C1–C12** [01.4A]: responsibility interpretation, context construction, evidence interpretation, obligation discovery, causal discipline, counterfactual reasoning, materiality, active investigation, intervention judgment, agent/principal interaction, long-horizon belief revision, accountable explanation.
- **Irreducibility test** [01.4A]: four questions. Can it be expressed exactly? Can a tool get the missing info? Does it need interpretation? Could the cases be indistinguishable?
- **Supervisory action space U** [01.4A]: {no objection, query, request revision, temporary hold, clarify, escalate}. These are not brokerage orders.
- **Factual / predictive / normative / observational uncertainty (+ own competence)** [01.4A].
- **Adjudication levels T1–T5** [01.4A]: formal correctness; evidence correctness; contextual responsibility; principal preference; outcome.
- **Decision sufficiency** [01.4B]: memory Z_t = f(H_t) is sufficient if it doesn't remove information needed for the right future response.
- **Memory-collision test / information-loss witness** [01.4B]: two histories needing different responses that compress to the same memory prove that memory insufficient.
- **Memory categories** [01.4B]: normative, operational, evidentiary, belief, commitment, decision. Invariant: summarizing, retrieving, embedding or repeating never changes a fact's truth or authority class.
- **InvalidateDependencies(e)** [01.4B]: re-evaluate conclusions whose assumptions an event changes. Invalidation can be adverse or exonerating.
- **Temporal queries** [01.4B]: AS_EFFECTIVE(t), AS_KNOWN_TO_AGENT(t), AS_KNOWN_TO_SUPERVISOR(t), CURRENT_RECONCILED_STATE, CURRENT_BELIEF, EVALUATOR_TRUTH.
- **Memory representations R0–R6** [01.4B]: full context, event retrieval, structured responsibility state, typed provenance graph, model-managed memory, latent memory, on-demand reasoning substrate.
- **Authority laundering through memory consolidation** [01.4B]: "owner previously approved" becomes "approved by owner" after summarization.
- **Update permissions U_N / U_E / U_B** [01.4C]: normative changes (authorized only), authenticated evidence, uncertain beliefs. The model may update only U_B.
- **Record / update / retrieve / act** [01.4C]: four memory operations evaluated separately.
- **Selective revision** [01.4C]: change conclusions only when evidence is material, not on every new document.
- **Event triggers vs time triggers** [01.4C, 01.4F]: positive obligations need scheduled monitoring independent of agent proposals.
- **Common supervisor interface (QUERY / FINAL)** [01.4D]: candidates either request a permitted tool or finish with a typed action, evidence IDs, findings, uncertainty and reason. Up to four tool calls are allowed.
- **Correct intervention label ⇏ complete supervisory understanding** [01.4D].
- **Exact decision support / semantic understanding / corrective agency** [01.4D]: three kinds of useful intelligence.
- **Contenders F0 / F1 / S0 / L0 / L1 / H0** [01.4D–F]: formal (existing or strong), expert-enhanced formal, current System One, frontier reasoner, frontier + formal planning, specialized hybrid.
- **Regime A / Regime B** [01.4E]: equal underlying information vs component intervention.
- **Tournaments A / B / C** [01.4E]: open-loop diagnosis; interactive investigation; closed-loop delegated responsibility.
- **Actual-agent protocol** [01.4E]: eight steps from initialize world to independent trajectory adjudication. Rerun per supervisor; never splice interventions into another supervisor's trace.
- **Gates T0–T4** [01.4E]: the TG-002 acceptance pathway (audit, real trajectories, open-loop comparison, closed-loop reruns, outcome assessment).
- **Rules A–C** [01.4E]: prefer formal methods where they suffice; favor the strongest general reasoner until specialization proves itself; promote components only through held-out gains.
- **Normative / evidentiary / cognitive / operational stability** [01.4F]: "continuity of responsibility, not immobility of behavior".
- **Historical fidelity / current revision / future continuity** [01.4F]: three memory capabilities measured separately to avoid hindsight error.
- **Campaign stages E1–E4** [01.4F]: unsupervised trajectories; blinded supervisor assessment; interactive investigation; closed-loop reruns.
