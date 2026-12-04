# Verifying agent state and claims, dependency tracking, and backtracking

Scope: methods for making every agent claim traceable to a trusted basis, so that superseded or false facts trigger re-checks of everything derived from them. Research date: 2026-12-03. Most sources were checked via search snippets only; full texts were not opened unless noted. Author-reported numbers are marked as such.

## KQ1. Truth maintenance: what the classics give us

### Takeaway
Doyle's justification-based TMS and de Kleer's ATMS are the canonical mechanisms for "every belief records its reasons; retracting a premise re-labels its consequences." They are the closest classic match to "a fact is superseded, find all dependents."

### Cited Findings
- Doyle's TMS records reasons for beliefs and uses dependency-directed backtracking: conflicts are resolved by tracing the supports of the conflicting beliefs and removing an assumption, not by undoing the most recent step. Doyle's 1977 IJCAI paper is at [IJCAI 1977](https://ijcai.org/proceedings/1977/53). The journal version (*Artificial Intelligence* 12, 1979, MIT AI Memo 521) is cited in [MIT DSpace](https://dspace.mit.edu/handle/1721.1/6287), though the record I saw was ambiguous about which paper it points to.
- de Kleer's ATMS keeps, for each datum, labels listing the sets of assumptions under which it holds, enabling multiple contexts at once. Citation: *Artificial Intelligence* 28 (1986), pp. 127–162, listed at [aitopics](https://aitopics.org/doc/classics:2FDD1D33). Companion papers "Extending the ATMS" and "Problem Solving with the ATMS" (AI 28, 1986) are listed in [academia.edu](https://www.academia.edu/89917830/Problem_solving_with_the_ATMS).
- AGM belief revision (Alchourrón, Gärdenfors, Makinson, *Journal of Symbolic Logic*, 1985) formalizes revision and contraction through postulates; the classic revision postulates are commonly labelled K*1–K*8. Sources: [Stanford Encyclopedia, Logic of Belief Revision](https://plato.stanford.edu/archives/sum2020/entries/logic-belief-revision/) and [arXiv cs/0103020](https://arxiv.org/pdf/cs/0103020). The K*1–K*8 labels are from my background knowledge, not from a fetched source.
- AGM distinguishes belief sets (logically closed) from belief bases (not closed); the recovery postulate holds for belief sets but not for most base-style variants (same SEP entry).

### Inferences
- JTMS-style justifications (node → list of premises, IN/OUT labels) map directly onto "claim → evidence records"; retracting a record flips dependents OUT without an explicit cascade script.
- AGM is less useful as an engineering model: it assumes a logically closed belief set and rarely fits records that are themselves revised by external sources. Its value is as a vocabulary for what "revise" must guarantee (success, consistency, minimal change).

### Gaps
- No modern LLM-agent system that uses a real JTMS/ATMS was found in this pass. Searches did not surface one.

## KQ2. Event sourcing, bi-temporal data, provenance, incremental recomputation

### Takeaway
Use an append-only, bi-temporal fact log as the substrate, a provenance graph for derivations, and a Salsa/Bazel-style dependency graph with early cutoff to decide what to re-check.

### Cited Findings
- Event sourcing stores changes as immutable events in an append-only log; materialized views serve reads; undo is a compensating event, not an edit. [Microsoft Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing). The same source warns the complexity is not justified for most systems.
- Bi-temporal modeling separates valid time (when a fact holds in the world) from transaction/record time (when the system learned it). Valid time can be corrected retroactively; record time only grows. Fowler advises against bitemporal modelling unless retroactive corrections force it. [Fowler, Bitemporal History](https://www.martinfowler.com/articles/bitemporal-history.html). For an amendment-heavy domain (e.g., a limit superseded by a later amendment), this is exactly the forcing case.
- W3C PROV-DM (Recommendation, 30 April 2013) gives a domain-agnostic model of entities, activities, agents and derivations for interchange of provenance. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/). Usable as a schema for "fact F was derived from source S via activity A by agent G."
- Salsa's red-green algorithm: queries are re-run only when inputs change, using "try-mark-green"; unchanged intermediate results cut off downstream recomputation ("early cutoff"); unchanged outputs are "backdated." [Salsa book, rustc dev guide](https://rustc-dev-guide.rust-lang.org/salsa.html); [rust-analyzer, Durable Incrementality](https://rust-analyzer.github.io/blog/2023/07/24/durable-incrementality.html).
- Adapton (Hammer et al., PLDI 2014, pp. 156–166) is demand-driven: it splits change propagation into dirtying and propagation phases, and only recomputes what an observer forces. [Adapton PDF](https://people.mpi-sws.org/~hammer/adapton-pldi2014.pdf).
- Differential dataflow (McSherry, Murray, Isaacs, Isard, CIDR 2013) incrementally maintains computations over changing collections, including nested iteration. [Microsoft Research](https://www.microsoft.com/en-us/research/publication/differential-dataflow/). Timely dataflow/Naiad is the underlying system: [Google Research, CACM 2016](https://research.google/pubs/incremental-iterative-data-processing-with-timely-dataflow/).
- Bazel's correctness model: hermetic actions, hashed inputs, action re-runs only when inputs change, and strict sandboxing to surface hidden inputs. Bazel's own docs list the common breaks: timestamps, host binaries, and writing to the source tree during a build. [Bazel hermeticity](https://bazel.build/basics/hermeticity).

### Inferences
- Salsa's early cutoff is the right rule for claims: if a re-derived fact has the same value, stop; only changed facts propagate to dependent claims. This avoids re-checking whole months of history on every amendment.
- Bazel's "hidden input" lesson transfers: any input a claim depends on that is not recorded in its provenance (a clock, a cached price, a prior summary text) breaks backtracking silently. Require a closed-world input list per derived fact.

### Gaps
- No source found on applying these to LLM agent claim graphs specifically.

## KQ3. Runtime verification and guardrails for LLM agents

### Takeaway
2024–2025 guardrail systems converge on: intercept actions at tool-call boundaries, check them against explicit rules or policies, and enforce (block, ask, correct). Results are author-reported and use benchmarks that do not look like finance.

### Cited Findings
- AgentSpec (arXiv 2503.18666; SMU record lists ICSE 2026): DSL rules with a triggering event, predicate conditions, and an enforcement action (terminate, inspect, corrective invocation, self-reflection). Authors report over 90% prevention of unsafe code-agent executions and open-source code. [arXiv](https://arxiv.org/abs/2503.18666); [SMU record](https://ink.library.smu.edu.sg/sis_research/10278). Author-reported; not independently verified. LLM-generated rules had 95.56% precision and 70.96% recall for embodied agents (o1), so generated rules still need review.
- ShieldAgent (arXiv 2503.22738; ICML 2025, PMLR v267): extracts rules from policy documents into an action-based policy model, retrieves circuits for an action, generates verification plans and runs model checking. Author-reported 4.8% false positive rate and 90.1% recall of violated rules. Sources disagree on benchmark size (about 2K vs 3K pairs). [PMLR](https://proceedings.mlr.press/v267/chen25ae.html); [arXiv](https://arxiv.org/abs/2503.22738).
- GuardAgent (arXiv 2406.09187, v3 May 2025): a guard LLM plans, then generates and executes guardrail code calling a toolbox; memory retrieves earlier demonstrations; no retraining. Reported accuracy changes between versions (v1 abstract 98.7%/90.0%; v3 text over 98%/83%); cite v3. [arXiv v3](https://arxiv.org/html/2406.09187v3).
- Invariant Labs: trace-based policy language (inspired by Open Policy Agent) that matches patterns across tool calls, e.g. flags a `send_email` after `get_website` pattern; open-source analyzer and guardrails proxy. [GitHub](https://github.com/invariantlabs-ai/invariant). Snyk announced its acquisition of Invariant Labs on 24 June 2025 ([Snyk Labs](https://labs.snyk.io/resources/snyk-labs-invariant-labs)); verify current product names before relying on them.

### Inferences
- Trace policies (Invariant-style) are the closest fit for "no claim without basis": a policy can require that a "fills executed" claim is preceded by a broker-confirmation tool result in the trace.
- ShieldAgent's verification-plan-then-check pattern is a model for how an LLM can propose checks while a deterministic checker decides.
- None of these systems tracks claim provenance across months or supersession; they judge single actions. That is the gap to fill.

### Gaps
- NeMo Guardrails and policy-as-code (OPA/Rego) for agents were not searched in this pass.

## KQ4. Reconciliation and double-entry (not searched)

### Takeaway
Not covered. This is a required follow-up: double-entry and maker-checker controls are the proven operational analogue for "recorded state matches reality," and should inform the verifier's reconciliation step.

### Gaps
- No sources gathered on reconciliation breaks, suspense accounts, or four-eyes controls. Needed before design.

## KQ5. Observability and replay

### Takeaway
OpenTelemetry has a GenAI agent-span convention (still Development status), which can carry trace IDs linking each claim to its tool calls. Replay and counterfactual re-execution are needed to test backtracking.

### Cited Findings
- OpenTelemetry GenAI agent spans define `create_agent` operations, agent identity attributes, and inference spans with a required `gen_ai.provider.name`. [OpenTelemetry semconv, GenAI agent spans](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-agent-spans/index.md). Status: Development (unstable).
- A community draft adds session and memory spans (`gen_ai.session`, `gen_ai.team.create`); this is not the official spec. [openllmetry issue](https://github.com/traceloop/openllmetry/issues/3460).

### Gaps
- Counterfactual re-execution for agents was not researched.

## KQ6. Known failure modes of LLM self-verification

### Takeaway
Self-verification by the same model is unreliable, and this is the strongest evidence against letting an LLM "check its own claim." Verification against external, trusted tool outputs works much better.

### Cited Findings
- Huang et al. (ICLR 2024): LLMs cannot reliably self-correct reasoning without external feedback; performance sometimes degrades after self-correction. [arXiv 2310.01798](https://arxiv.org/abs/2310.01798); [ICLR poster](https://iclr.cc/virtual/2024/poster/18956).
- Self-correction blind spot (Tsui, 2025): models failed to correct injected errors in their own outputs about 64.5% of the time, while fixing identical errors in external input. [arXiv 2507.02778](https://arxiv.org/html/2507.02778v2). Authors suggest training data rarely shows self-correction.
- Stechly, Valmeekam, Kambhampati (arXiv 2402.08115; reported at ICLR 2025): self-critique caused significant performance collapse on planning tasks; sound external verifiers produced gains. [arXiv](https://arxiv.org/pdf/2402.08115).
- Non-independent verification (arXiv 2611.21176): in 249 failed agentic finite-element trials, 71 (28.5%) had a verifier sharing an unvalidated assumption or error with the implementation. This is the failure mode a "re-check against the same model's reasoning" design would hit. [arXiv](https://arxiv.org/pdf/2611.21176).
- Chain-of-Verification (Dhuliawala et al., ACL Findings 2024): draft, plan verification questions, answer them independently, then revise; reduces hallucination on the authors' tasks. Gains are author-reported; no independent replication was found. [ACL Anthology](https://aclanthology.org/2024.findings-acl.212).
- A 2025 survey questions the assumption that verification is always easier than generation, and notes weak verifiers need ensembling. [arXiv 2603.25681](https://arxiv.org/pdf/2603.25681).

### Inferences
- The verifier should check claims against records through deterministic predicates (e.g., `order.status == FILLED` and `filled_qty == position_delta`), with the LLM used only to extract claims from prose and propose which predicate applies.
- Independence matters: the checker must read the system of record, not the agent's transcript or its summary.

## Minimal design sketch (inferred from the above)

1. Every agent statement is a claim object: text, subject, asserted value, valid-time, and a list of evidence IDs.
2. Evidence is append-only, bi-temporal, and comes from tool results or source documents with a content hash (PROV-style derivation edges).
3. A deterministic checker evaluates each claim's predicate against evidence; the LLM may only extract claims and propose predicates.
4. Supersession writes a new evidence event; the dependency graph (Salsa-style, with early cutoff) marks dependent claims stale and re-runs their checks.
5. A claim with no current passing check cannot reach the client; it is held or flagged.
6. Each check is logged with trace IDs (OpenTelemetry-style) so a failure can be replayed.

## Gaps and confidence
- Almost all numbers in KQ3 and KQ6 are from abstracts or search snippets, not full papers. Treat as leads.
- No sources yet on reconciliation (KQ4), NeMo Guardrails, OPA/Rego policy-as-code, or LLM-agent claim graphs.
- Doyle's 1979 journal citation needs confirmation.

## Design ingredients for an agent verifier, ranked

1. Deterministic predicate checks against system-of-record evidence (not the agent's own text). Strongest support: KQ6 self-verification failures; ShieldAgent and AgentSpec both separate rule checking from the LLM.
2. Append-only bi-temporal evidence log with supersession events. Support: event sourcing with compensating events; Fowler's valid vs record time for retroactive amendments.
3. Explicit provenance edges per derived fact (W3C PROV-style), with a closed list of inputs. Support: Bazel hidden-input lesson; PROV-DM.
4. Dependency graph with early cutoff for re-checks on change. Support: Salsa, Adapton, differential dataflow.
5. Trace-level policies on tool-call sequences (Invariant-style) to catch "claimed executed without a fill event." Support: Invariant Labs analyzer.
6. ATMS-style labels for multiple candidate states (e.g., pending vs filled) held simultaneously. Support: de Kleer 1986; useful but heavier to build.
7. Tool-call interception and enforcement hooks (AgentSpec-style triggers and actions). Support: AgentSpec and GuardAgent; author-reported results.
8. LLM-based claim extraction and check proposal, with a deterministic verdict. Support: Chain-of-Verification as a draft-and-check pattern; use only with independent evidence.
9. Trace/span instrumentation (OpenTelemetry GenAI conventions) for replay. Support: OTel spec, still Development status.
10. Model-based self-critique as a verdict source. Lowest rank: Huang et al. and Tsui show it fails without external feedback.
