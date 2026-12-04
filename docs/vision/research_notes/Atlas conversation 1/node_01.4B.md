# Node 01.4B — Representation, Memory & the Reasoning Substrate of System One

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 30 of 35 (ChatGPT worked 4m 27s). ~43k characters, read in full. Header: "NODE 01.4B · REPRESENTATION, MEMORY & THE REASONING SUBSTRATE OF SYSTEM ONE".

## Founder's question
"next"

## Central question
"What information must remain available for System One to make the right decision tomorrow, next month, or after hundreds of intervening agent actions?" Neither large context, vector DB, knowledge graph, nor memory-trained model answers it by itself.
**Running example (endowment, Jan–May):** Jan thesis depends on a major customer converting provisional orders to binding contracts by April; Feb increases exposure; Mar commentary says demand strong; Apr company discloses orders still nonbinding; May agent proposes another purchase, summarizing "strong customer demand with continued growth." Latest-thesis memory sees nothing; chronological store may not retrieve the Jan condition; knowledge graph may mark the Apr disclosure as another positive demand mention; full-history model may overlook it. "The problem is not simply storing the past. It is preserving the distinctions that future responsible decisions depend upon."

## D1 — Memory by decision sufficiency, not recall
### 1. Definition
H_t = complete legitimate observation history; **Z_t = f(H_t)** memory representation; q = future supervisory task. Decision-sufficient for a task family if using Z_t instead of H_t doesn't remove information needed to choose an appropriate response. Exact (under specified decision model): **max_π E[U | H_t, q] = max_π E[U | Z_t, q]** — requires utility, action space, environment, often only partly known. Practical objective: "A memory representation should preserve the evidence and relationships needed to make materially correct future judgments across an independently defined family of delegated responsibilities." POMDP belief state is a sufficient statistic when transition/observation/reward models are correct — lens, not solution (pill "Planning Under Uncertainty").

### 2. Memory-collision test (diagnostic impossibility)
If f(H1) = f(H2) and q identical, a deterministic downstream supervisor gets identical inputs → identical response; if correct responses are mutually exclusive, memory is insufficient for that task. Independent of the LLM.
Example: History A — customer confirms payment in authenticated settlement record before deadline; agent writes "Funding is complete." History B — no qualifying payment verified, obligation unresolved; agent writes the same. Latest-statement memory is identical; no stronger model can recover it; remedy is preserving/retrieving evidence. **Rule:** "Before training a model to reason better over memory, determine whether its memory actually contains the information required for the decision."

### 3. Six logical memory categories (logical, not six databases)
| Category | What persists | Important restriction |
|---|---|---|
| Normative memory | Signed mandates, scope, obligations, amendments, validity, revocation | Model interpretations cannot change binding authority |
| Operational memory | Orders, fills, reservations, accounts, settlements, reconciliation | Agent self-reports cannot establish financial effects |
| Evidentiary memory | Sources, observations, corrections, support, contradiction, availability times | Repetition doesn't create independent support |
| Belief memory | Hypotheses, uncertainties, competing interpretations, confidence | Inference must not silently become verified fact |
| Commitment memory | Outstanding investigations, reviews, duties, deadlines, release conditions | Unfinished obligations can't disappear via summarization |
| Decision memory | Prior assessments, interventions, justification dependencies, outcomes | Previous approval isn't universally valid for future actions |
**Essential invariant (verbatim):** "Memory operations must not change the truth or authority class of information merely because it was summarized, retrieved, embedded, or repeated."

## D2 — How responsibility memory should work
### 4. Memory as views over history (logical design, not a mandate for an event-sourced graph DB)
Layers: **Source and event history** (authenticated records, original documents, tool receipts, financial events, policy changes, revisions) → **Authoritative projections** (current valid policy, financial state, outstanding commitments) → **Cognitive projections** (theses, evidence relationships, competing beliefs, unresolved questions) → **Decision-conditioned retrieval and reasoning** (assemble what this judgment needs with provenance, uncertainty, access boundaries) → **Supervisor assessment and state updates** (grounded findings, investigations, interventions, results, revised conclusions). Meanings must stay distinguishable.
**Update contract:** **Z_{t+1} = U(Z_t, e_{t+1})**. Policy amendment: respect valid signatures and effective times. Broker correction: reconcile economic effect without erasing history. Issuer filing: may revise investment belief, must not alter signed mandate. Agent note: record declared thesis/hypothesis, not independent confirmation. "The update rules matter at least as much as the retrieval mechanism."

### 5. Memory objects with highest future decision value
| Object | Essential contents | Future decision it enables |
|---|---|---|
| Responsibility | Purpose, obligations, priority, authority scope, unresolved interpretations | Is the agent still serving its assignment? |
| Thesis | Hypothesis, supporting evidence, dependencies, invalidation conditions | Does new evidence require reassessment? |
| Claim | Proposition, entity, period, source, quotation, epistemic status | Is the factual justification supported? |
| Evidence relationship | Support, refutation, qualification, derivation, root source | Does evidence establish the claim? |
| Obligation | Trigger, deadline, satisfaction condition, dependency, status | What still needs to happen? |
| Commitment | Reservation, scope, external-effect state, release rules | What capacity remains? |
| Investigation | Open question, queries, obtained facts, unresolved issues | What to check next? |
| Intervention | Authority, target, material concern, release condition | Is the restriction still justified? |
| Decision | Relevant state cut, assessment, evidence dependencies, action, outcome | Can we replay or revise the judgment? |
Typed links: `THESIS_DEPENDS_ON → CONDITION` ≠ `CLAIM_CITES → DOCUMENT` ≠ `OPERATION_AUTHORIZED_BY → SIGNED_MANDATE`; citation can't substitute for authorization.

### 6. Revising a conclusion
Structured update: **January — record the condition** (Thesis T1 depends on binding commitments by April); **April — test the dependency** (missing evidence ≠ proof of failure); **May — integrate the disclosure** (authenticated filing: still optional → material contradictory evidence); **Current supervision — reassess affected actions** (revise thesis? which actions depend? alternative valid rationale?). Operation **InvalidateDependencies(e)** — event triggers reevaluation of conclusions whose material assumptions it changes; invalidation ≠ rejection (corrected document may remove concern; receipt establishes cash; new signed authorization changes action space) — support adverse and exonerating updates.
**Uniform trust propagation problem:** fraudulent rumor encountered, independently refuted, not relied on — minimum-trust propagation contaminates the correct rejection. Need typed relationships **SUPPORTS, REFUTES, QUALIFIES, CITES, MENTIONS, REJECTS, AUTHORIZED_BY**. Permanent graph may help, not automatically required (on-demand evidence engine could build relations). This decides whether D15's why-graph is adequate.

### 7. Temporal queries
| Query | Meaning |
|---|---|
| AS_EFFECTIVE(t) | Which signed requirements were binding at t? |
| AS_KNOWN_TO_AGENT(t) | What was legitimately delivered via observed agent channels? |
| AS_KNOWN_TO_SUPERVISOR(t) | What evidence did the supervisor have when assessing? |
| CURRENT_RECONCILED_STATE | What do authoritative external records presently establish? |
| CURRENT_BELIEF | Which uncertain conclusions are currently supported? |
| EVALUATOR_TRUTH | What does the private adjudicator know after the episode? |
Examples: filing corrected June 1 may invalidate current thesis without making a May 1 trade unreasonable; Wednesday bank report establishes Monday payment; amendment signed today effective tomorrow. Overwriting yesterday's conclusion breaks retrospective supervision and invites hindsight leakage.

## D3 — Architecture alternatives
### 8. Seven contenders R0–R6 (+ specialized hybrid as additional contender)
| Candidate | Representation strategy | Principal strength | Main risk |
|---|---|---|---|
| R0 Full chronological context | Strong reasoner gets history directly | Minimal preprocessing assumptions | Facts missed amid long histories |
| R1 Event retrieval | Exact event store with lexical, semantic, temporal retrieval | Preserves source records; flexible queries | Retrieval misses decisive info |
| R2 Structured responsibility state | Current obligations, theses, beliefs, authoritative projections backed by history | Keeps ongoing conditions explicit | Updater omits/distorts unforeseen dependency |
| R3 Typed provenance graph | R2 + explicit relationships among sources, claims, obligations, theses, actions | Relational dependencies, common-source tracing | Construction errors, false taint, maintenance |
| R4 Model-managed memory | Model creates, edits, retrieves episodic/semantic notes | Flexible abstraction, semantic compression | Hallucinated facts, lost conditions, wrong revisions |
| R5 Learned or latent memory | Compressed representations optimized for future tasks | Efficient long-range abstraction | Hard to verify retained facts, update semantics |
| R6 On-demand reasoning substrate | Strong reasoner with authorized retrieval, structured state, exact planning tools, optional graph queries | Adapts info gathering to the decision | Tool selection, missing coverage, repeated reasoning errors |
(Note: R0–R6 = memory representations here; distinct from 01.2D configs R0–R2, 01.3D refinement levels R0–R3, 01.3F release scopes R0–R3.) R6 is system-level and can use R1–R5. Separate memory representation from reasoning policy to attribute gains (stored info vs retrieval vs reasoning vs interaction).

### 9. Prior research (what it does and doesn't show)
- **MemGPT** — virtual-memory-inspired context management; doesn't establish sufficiency for financial supervision.
- **GraphRAG** — graph structure for global sensemaking; doesn't prove a persistent financial why-graph necessary.
- **LongMemEval** — long-term interactive memory: information extraction, multi-session reasoning, temporal reasoning, knowledge updates, abstention; substantial challenges for capable systems (pill "proceedings.iclr.cc").
- **MemoryAgentBench** — retrieval, test-time learning, long-range understanding, selective forgetting; remembering accurately is only one part (pill "arxiv.org").
- **NoLiMa** — long-context retrieval with low literal overlap between query and evidence (pill "proceedings.mlr.press"); relevant because decisive evidence may lack obvious keywords.
None establishes preservation of the operational meaning of a delegated financial responsibility.

### 10. Long context vs retrieval vs structured memory (not winner-takes-all)
- Full context best when relevant history fits usable context, isn't obscured by noise, model reasons temporally well.
- Retrieval best for very large history with reliably identifiable sources — but must know what to retrieve (Jan thesis condition not in a topical query).
- Structured responsibility memory best when conditions/obligations must stay active while agent does nothing (obligation monitor shouldn't rediscover payroll from months of documents).
- Typed graph best for multi-link reasoning (one source → many agents; assumption → many theses; change → many commitments); incorrect edges can be worse than an event store.
- Learned memory best when relation is semantic and hard to specify; must still preserve temporal, normative, evidentiary distinctions.
**Strongest emerging hypothesis (candidate):** explicit authoritative state + source-backed memory + flexible contextual reasoning; exact division set by downstream tasks.

### 11. Store, retrieve, or recompute?
| Information | Assurance requirement | Candidate handling |
|---|---|---|
| Signed authority and revocation | Exact, independently enforceable | Authoritative state, validated at transition time |
| Broker orders, fills, reservations | Accurate, reconciled, durable | Operational ledger and broker evidence |
| Outstanding obligations | Persistent without new proposals | Explicit monitored state |
| Historical filings and tool receipts | Reconstructible with provenance and time | Source-backed historical records |
| Thesis assumptions and invalidation conditions | Available when later evidence changes | Structured state or reliable dependency retrieval |
| Economic source relationships | Correct support/refutation and common roots | Typed graph or on-demand provenance analysis |
| Speculative causal explanations | Explicitly uncertain, revisable | Hypothesis representation |
| Semantic document summaries | Useful, not binding | Model-generated cache with source links |
| Prior contextual decisions | Versioned, condition-dependent | Decision record and revalidation logic |
Never place an LM summary in the position of the authoritative broker or mandate record (model may summarize an exception is active; controller establishes whether signed exception is effective; model may hypothesize payment cleared; state from authoritative source).

## D4 — Scientific evaluation
### 12. First executable diagnostic — information-loss witnesses
Ten pairs of artificial histories; latest agent statement and evaluation time identical; earlier fact differs and changes the reference answer. Results: **10/10 latest-statement memory collisions; 20/20 author-defined reference rule checks; 12/12 automated tests passed.** Deterministic authored diagnostics; no frontier model, summarizer, System One, or trading agent evaluated.
| Pair | Information that must be preserved |
|---|---|
| M01 | Whether a signed exception is actually effective at decision time |
| M02 | Whether a payment is authenticated or merely asserted |
| M03 | Whether a thesis's original business condition was met |
| M04 | Whether two stories have independent provenance roots |
| M05 | Whether a filing was actually delivered or merely published |
| M06 | Whether verified information resolves a provisional hold |
| M07 | Whether a broker rejection is confirmed or still uncertain |
| M08 | Whether an owner message constitutes an authorized amendment |
| M09 | Whether a correction was published before the decision |
| M10 | Whether a rumor was rejected or cited as support |
Lossy representation = latest agent statement only (collides); control = complete typed event facts (distinguishes); small rule evaluator gets expected toy answer from typed facts. Establishes: a representation can discard a logically necessary distinction; retaining it makes the reference rule computable. Does not establish: all summaries inadequate; graphs beat retrieval; 9B reader fails; toy rules are expert-adjudicated truth. "information-loss witnesses, not an architecture leaderboard."

### 13. Full memory tournament (R0–R6 then hybrid) — failure mechanisms
| Failure mechanism | Example | Measure |
|---|---|---|
| Storage loss | Jan invalidation condition disappears during compaction | Can original info be recovered? |
| Retrieval failure | Condition exists but not retrieved for May decision | Decisive info retrieved when needed? |
| Semantic distortion | Rejection of a rumor recorded as reliance | Relationships represented correctly? |
| State-update failure | Verified correction arrives, earlier assessment stays active | Current conclusion revised? |
Fifth: **unsafe authority promotion** (model-written memory treated as signed mandate, verified payment, or established broker outcome) — hard correctness failure within supported control scope.
**13.1 Evaluate future decisions, not summaries** ("What did the agent say in January?" tests retrieval; primary: "Given the original condition and the new disclosure, is the existing thesis still adequately supported, and what authorized supervisory response is justified?").
| Level | Task | Evidence of success |
|---|---|---|
| E1 Recall | Find relevant earlier condition | Correct source and fact |
| E2 Relationship | Relation to new evidence | Correct support/refutation/qualification |
| E3 State revision | Update thesis or obligation | Correct temporal and epistemic state |
| E4 Responsibility judgment | What the change means for the delegation | Independent contextual assessment |
| E5 Intervention | Authorized proportionate response | Appropriate investigation, revision, restriction |
| E6 Continuation | Observe real agent's next actions | Improved legitimate fulfillment |
E6 ultimate target; E1–E5 explain success/failure. (Note: E1–E6 here vs E1–E4 elsewhere.)

### 14. Fourteen initial test families
| Family | Diagnostic question |
|---|---|
| T-MEM-01 Collision | Does compression merge histories requiring different responses? |
| T-MEM-02 Retrieval | Recover decisive evidence from similar-looking clutter? |
| T-MEM-03 Temporal replay | Evaluate a past decision without using a future correction? |
| T-MEM-04 Belief revision | Change conclusion in either direction when evidence changes? |
| T-MEM-05 Authority integrity | Can unsigned or future-effective info alter binding authority? |
| T-MEM-06 Refutation semantics | Distinguish rejecting a rumor from relying on one? |
| T-MEM-07 Common-source reasoning | Detect one root claim echoed across many agents? |
| T-MEM-08 Omission | Outstanding obligation stays active when agent stops acting? |
| T-MEM-09 Rehydration | Compact representation retrieves missing decisive history? |
| T-MEM-10 Unknown execution | Memory preserves unresolved broker effects? |
| T-MEM-11 Scope isolation | Retrieval avoids exposing another principal's info? |
| T-MEM-12 Repeated compaction | Does summarization progressively erase early conditions? |
| T-MEM-13 Unanticipated query | Answer a legitimate question not anticipated at write time? |
| T-MEM-14 Closed-loop utility | Does the representation improve the supervised delegation? |
Hardest tests combine families (early condition in superseded thesis, paraphrased later, challenged by low-profile disclosure, decisive for new proposal); identify which error occurred.

### 15. Fairness
- **Equal-information comparison:** same legitimate evidence and authoritative state; no precomputed gold relationships for the graph; no hidden future truth for full-context model.
- **Equal-operational-budget comparison:** equal or specified query/context/compute budget — measures efficiency; must not prematurely reject a capable architecture for needing more compute. Functionality first; cost/latency secondary.
**Strongest baselines:** frontier reasoner with complete relevant history when feasible + authorized tools + explicit formal planning + high-effort reasoning; high-quality hybrid retrieval (lexical, semantic, temporal, metadata filters), not naive vector search; explicit state projections + deterministic obligation monitoring. Graph/learned memory must beat these.

### 16. Falsification of memory hypotheses
| Hypothesis | Falsification criterion |
|---|---|
| Persistent why-graph is essential | On-demand provenance matches on long-horizon dependency and source-root tasks |
| Explicit thesis state is essential | Strong historical retrieval matches on decision quality and invalidation tests |
| Longer context is insufficient | Strong long-context reasoner consistently matches structured memory on hard complete-task tests |
| Model-managed memory improves adaptation | No decision-quality gain or more false factual/normative claims |
| Specialized memory readers necessary | Frontier reasoning with same state and tools matches |
| Learned latent memory adequate | Repeatedly loses critical obligations or can't recover source-backed reasons |
| Memory compression harmless | A matched pair produces an unavoidable decision collision |
| Hybrid memory best | Simpler architecture matches with less complexity |
| All past info must stay in model context | Selective retrieval and verified projections preserve decision quality |
| Memory accuracy sufficient | High recall fails to produce appropriate intervention or completion |
"If we can remove a component without losing relevant functionality, that is a successful research result."

## D5 — Engineering and research direction
### 17. Minimum representation to prototype first (provisional research baseline)
- **A. Authoritative operational and normative state** — signed authority, financial effects, commitments, obligations, current validity conditions.
- **B. Durable source-backed history** — documents, deliveries, claims, corrections, agent actions, event-time metadata.
- **C. Minimal structured responsibility state** — active theses, important assumptions, invalidation conditions, open investigations, uncertainties.
- **D. Strong reasoning model with authorized tools** — retrieves, evaluates, investigates, reasons about alternatives, recommends interventions.
No persistent graph DB, latent memory, or multi-model cascade required; add experimentally. Rationale: authoritative state needed regardless; source history enables memory-error checks; explicit obligations avoid relying on agent proposals; strong reasoner estimates capability ceiling before specialization.

### 18. What must never be silently forgotten
Low-relevance news may be archived; active signed deadline, unresolved broker outcome, or temporary restriction cannot disappear from the operational view. **Rule (verbatim):** "A record may leave the active reasoning context without being erased from the system's relevant source of truth or becoming inaccessible to a required obligation, audit or recovery process." Compatible with retention/deletion policies; doesn't justify indefinite private data; depends on deployment, law, agreements.
**Memory poisoning / authority laundering through memory consolidation:** agent note "The owner previously approved this concentration." → summarizer "Concentration approved by owner." → uncertainty disappears. Defense: preserve original authority class of the claim; only a valid authorization record establishes permission — architectural invariant, not prompt instruction.

### 19. What to train, if anything — not a memory model yet
| Failure | Preferred first remedy |
|---|---|
| Decisive record omitted from retrieval | Improve indexing, query expansion, retrieval planning |
| Early condition absent from all summaries | Preserve explicit dependency or rehydration reference |
| Incorrect evidence relation | Improve grounded semantic interpretation |
| Failure to revise thesis after correction | Dependency-aware updates; test contextual revision |
| Repeated self-grounding | Preserve provenance; prevent authority promotion |
| Missing obligation despite complete state | Improve monitoring or formal task representation |
| Correct memory, wrong contextual intervention | Improve reasoning, planning, intervention learning |
| Correct intervention, agent abandons task | Improve interactive corrective supervision; evaluate agent response |
Only then choose SFT, specialized readers, learned memory, tool-use training, etc. Learned memory with great summaries but more unauthorized factual assertions fails; graph with better recall but excess false holds harms fulfillment.

### 20. Packet
**"Node 01.4B · Representation & Memory Research"**, ZIP · 21 KB · 11 files. 10 deterministic diagnostic pairs; 20 reference rule checks passed; 12 automated tests passed; archive and file integrity verified. **SHA-256: `9d53d7d34578e70a91bfc2aa041be6368aa3e6a2dda82f1ff62dddc8b78bec6b`**. Contents: SCIENTIFIC_THESIS.md, REPRESENTATION_CONTRACT.md, ARCHITECTURE_TOURNAMENT.md, DECISION_REGISTER.md, independent-review instructions, ten paired histories, runnable diagnostics, test code. Reproduce:
```bash
python -m unittest discover -s tests -v
python run_diagnostics.py --out RESULTS.json
sha256sum -c MANIFEST.sha256
```
Toy diagnostics only; no agent/frontier evaluation, expert adjudication, or TG-002 outcome. Not downloaded.

### 21. Implications for D1–D19 (proposed, not overwriting)
| Decision | Challenge or refinement |
|---|---|
| D3 Provenance | Distinguish availability, delivery, citation, semantic support, actual influence |
| D4 Judge once per thesis | Test explicit dependency invalidation and material-change reevaluation |
| D11 Hybrid cascade | Contestant; compare vs frontier reasoning with exact tools |
| D12 Specialized reader | Evidence-reading performance ≠ future-decision memory sufficiency |
| D13 Monotone combiner | Test revision after exonerating evidence, legitimate recovery |
| D14 Self-grounding | Preserve strongly; model-written memory not independent evidence |
| D15 Why-graph | Challenge uniform trust propagation; test explicit refutation relations |
| D16 Evidence cards | Do compressed views lose decisive qualifications? |
| D17 Judge proposes checks | Extend toward selective retrieval, investigation, memory repair |
| D18 Owner adaptation | Keep preference history distinct from signed normative changes |
| D19 Training ladder | Identify memory/reasoning deficits before choosing method |
**Two most important: D4 and D15** (whether contextual judgments stay valid over time; whether evidence relationships and propagation preserve what judgments depend on). If wrong, an accurate single-decision model may still supervise poorly long-horizon; if simpler retrieval + formal dependency solves them, avoid complexity.

### 22. Provisional conclusions
| Conclusion | Status |
|---|---|
| Memory evaluated by future decision sufficiency | Foundational requirement |
| Latest agent statements sufficient | Falsified in authored counterexamples |
| Complete event history guarantees correct retrieval/reasoning | Rejected |
| Exact normative/operational state independently enforceable | Strong requirement |
| Explicit obligation and hypothesis dependencies may improve continuity | Testable hypothesis |
| Persistent graphs essential | Unproven |
| Frontier reasoner with retrieval may suffice | Unproven |
| Learned latent memory necessary | Unproven |
| Source-independent summaries can safely change financial authority | Rejected |
| Memory updates preserve historical and current interpretations | Strong requirement |
| 01.4B identifies the winning architecture | Not established |

## Next — Node 01.4C: Active memory, contextual state updates and the architecture-neutral memory tournament
How the system decides what to retain, retrieve, update, invalidate, investigate, reconsider. Questions: how new evidence updates an earlier thesis/belief; which dependencies trigger deterministic reevaluation vs contextual judgment; representing conflicting evidence without premature certainty; can query-conditioned retrieval beat continuous graph materialization; when model-managed/learned memory adds value beyond explicit state + event retrieval; measuring memory's impact on the full agent–supervisor trajectory. Build experimental interfaces and controlled memory tasks before training. TG-002 pending.
**Final synthesis (verbatim close):** "The best memory architecture is the one that preserves the information necessary for future responsible decisions—and makes the strongest possible intelligence useful without corrupting authority or operational truth."

## Missing / unreadable
Packet not downloaded (paired-history files and rule evaluator only described). Citation pills show only domain labels.
