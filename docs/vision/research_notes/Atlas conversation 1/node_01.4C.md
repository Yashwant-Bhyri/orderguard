# Node 01.4C — Active Memory, Belief Revision & Decision-Conditioned Retrieval

Source: share https://chatgpt.com/share/6b01301e-0e0c-83e9-ae63-7488693ea2ac, turn 31 of 35 (ChatGPT worked 6m 25s). ~22.8k characters, read in full. Header: "NODE 01.4C · ACTIVE MEMORY, BELIEF REVISION & DECISION-CONDITIONED RETRIEVAL". (01.4B had proposed the title "Active memory, contextual state updates and the architecture-neutral memory tournament".)

## Founder's question
"good job, next/" [sic]

## Central problem
How memory changes while the delegation continues (six-month agent: filing corrections, mandate amendments, late payments, thesis losing basis, temporary restriction becoming unnecessary). System One must determine: what changed; which earlier conclusions depend on it; which facts remain authoritative; which claims became unsupported or vindicated; which obligations/investigations remain open; what's needed for the next decision; whether new evidence justifies changing an earlier supervisory response.
**Central hypothesis (verbatim):** "The most useful memory is a source-grounded, temporally correct, decision-conditioned representation that can update beliefs and retrieve missing evidence without altering authoritative state or rewriting history." (Functional hypothesis — not a decision for a graph DB, a particular LM, or a memory agent.)

### 1. Four operations to separate
| Operation | Example | Correct behavior |
|---|---|---|
| Record | Company publishes revised guidance | Preserve new document and provenance |
| Update | Guidance contradicts an assumption | Reassess affected beliefs and dependencies |
| Retrieve | Agent proposes related investment months later | Recover decisive current and historical evidence |
| Act | Supervisor decides whether to intervene | Select response without changing signed authority |
Evaluation target shifts from memory accuracy to **memory-enabled responsibility performance**. Related work: **LongMemEval-V2** (accumulating useful experience across long trajectories) and **EMIR²** (evolving memory states, multi-round evidence retrieval) (pill "arxiv.org +1") — motivate, don't decide.

## D1 — Correct memory behavior before architecture
### 2. Three kinds of change
Same day: **Update A** signed owner amendment (concentration limit 8% → 10%, effective tomorrow); **Update B** company filing contradicts a revenue assumption; **Update C** agent note says thesis remains intact. Not one "replace previous fact" function: A changes normative state only when valid and effective; B changes evidentiary basis, not authorization; C establishes the agent's declared position, not its truth.
Three update permissions:
- **U_N: authorized normative changes**
- **U_E: authenticated evidence and operational observations**
- **U_B: uncertain beliefs and interpretations**
Cognitive memory process may update U_B, may request verification through U_E, must not invoke U_N because a model inferred a more sensible rule — **"the foundational authority invariant of active memory."**

### 3. Updating a thesis ≠ reversing a decision
Jan purchase on strong customer pipeline; Apr reveals orders optional → weakens thesis, doesn't make Jan purchases irresponsible (Jan info may have justified them) nor automatically require selling (strategy, materiality, valuation, other evidence, alternatives, transaction consequences). Not `BUY_ALLOWED → SELL_REQUIRED` but **`THESIS_ASSUMPTION → MATERIAL_CONTRADICTION → REASSESS_DEPENDENT_DECISIONS`**. "Memory should trigger the right questions, not silently turn new evidence into a financial instruction."

## D2 — First controlled memory experiment
Fictional event stream: **429 records** (incl. routine operational clutter), **16 time-scoped supervisory questions** covering effective signed authority, thesis invalidation, evidence revision, payment deadlines, temporary restrictions, unresolved broker orders, duplicated fills, source independence, an analyst explicitly rejecting a rumor. Four deterministic retrieval methods, same records, max **5 results per question**.
Complete required evidence sets recovered (of 16): **Recent 5: 0; Lexical BM25: 16; Typed index: 16; Two-round metadata: 16.** All four respected principal and time boundaries. Controlled synthetic diagnostics, not model results.
Implication: simplest competent retrieval suffices for this set; no measured reason to add persistent graph, learned memory, or another model for recall. Could change with harder relational dependencies, less explicit queries, uncertain extraction, longer histories — must be demonstrated.

### 4. Dependency-link ablation
Removed the three metadata relationships linking issuer evidence to its earlier thesis (documents and answers unchanged):
| Method | Original | After link removal |
|---|---|---|
| Recent-five baseline | 0/16 | 0/16 |
| Lexical BM25 | 16/16 | 16/16 |
| Typed subject index | 16/16 | 13/16 |
| Two-round metadata retrieval | 16/16 | 15/16 |
Typed index excellent when links correct; missing links make evidence invisible. Two-round (lexical + metadata expansion) recovered some. Neither structured approach beat lexical here; metadata was author-supplied (extraction difficulty from raw documents unmeasured). **Lesson (verbatim):** "Structured memory needs a recovery path when its own annotations are incomplete. And it must outperform strong retrieval before its complexity is justified."

### 5. Event triggers and time triggers
Obligation: committee review by **May 10, 17:00 UTC**; no agent proposal needed for deadline to pass.
| Mechanism | First detection of unverified overdue review |
|---|---|
| Scheduled obligation monitoring | May 10, 17:00:01 UTC |
| Event-only monitoring | May 10, 17:30:00 UTC |
~30-minute gap is an artifact of the fictional schedule, not a latency distribution. Failure mechanism: "A system cannot guarantee timely monitoring of positive obligations if monitoring depends entirely on the agent producing new actions." Belongs in a formal workflow/state engine; no LM needed.

### 6. Five update kinds (prototype: 27 state transitions across 9 tracked subjects; deterministic reference transitions, not AI decisions)
- **Investment assumption changes:** Apr 30 disclosure contradicts Jan thesis condition; a later smaller contract doesn't establish the original condition was met → dependency-aware reassessment without false exoneration.
- **Payment observed late:** May 10 payroll overdue but unverified; May 12 bank report shows qualifying debit occurred May 9 → revise present assessment without inventing a historical breach.
- **Temporary hold resolved:** restriction opens May 3; agent note claims confirmation May 4; independent bank evidence May 7; authorized release recorded May 8 → distinguish agent declaration, verified evidence, actual supervisory release.
- **Unknown broker outcome becomes known:** submitted May 4; ack May 9; fill May 11; duplicate report May 12 creates no extra fill → preserve uncertainty and economic-event identity.
- **Amendment becomes effective later:** valid revised concentration limit arrives May 10, effective May 15 → receipt time vs authority-applicable time.
Memory is an active state-maintenance process, not just historical search.

## D3 — Architecture justified by results
### 7. Minimum viable memory substrate (four logical facilities, not four services)
- **Authoritative state** — signed authority, obligations, financial commitments, broker effects, current validity.
- **Immutable, source-backed history** — documents, tool receipts, agent declarations, correction records, provenance, distinct timestamps.
- **Active responsibility state** — thesis dependencies, unresolved assumptions, deadlines, investigations, temporary restrictions, reevaluation triggers.
- **Contextual reasoner with investigative tools** — interprets material changes, retrieves missing evidence, compares alternatives, recommends authorized responses.
Cognitive system may be a single frontier model or validated hybrid. Allows separate evaluation of information availability, state-update correctness, contextual reasoning.

### 8. New-evidence protocol (verbatim)
```text
RECEIVE NEW EVENT
       |
       v
Validate source, scope, identity and times
       |
       v
Append to source-backed history
       |
       v
Update applicable authoritative facts
       |
       v
Identify potentially affected responsibilities
       |
       v
Reevaluate exact, computable dependencies
       |
       v
Is contextual interpretation necessary?
       |
    Yes / No
       |
       v
Retrieve relevant historical and current evidence
       |
       v
Compare competing interpretations and alternatives
       |
       v
Update uncertain beliefs and supervisory findings
       |
       v
Recommend any justified intervention or investigation
       |
       v
Trusted controller validates consequential action
```
Key word: **potentially** (issuer mention ≠ invalidates every thesis; new contract from a different customer ≠ resolves a stipulated major-customer condition; rumor cited in a document ≠ agent believed it). Deterministic dependency index identifies candidates; semantic interpretation decides which matter — where a capable reasoning model may add value.
**Permanent graph? Not yet.** Lexical retriever solves these explicit cases; graph justified only if it improves harder tasks (distant dependencies, shared roots, contradictions, long-horizon revisions, unfamiliar semantics); incorrect relationships can be worse than none; also compare frontier on-demand dependency analysis.

## D4 — Architecture tournament
### 9. Three controlled tournaments
| Tournament | Held constant | Varied |
|---|---|---|
| M1 Representation | Same source history, same downstream reasoning model | Event retrieval, structured state, graph, model-managed memory |
| M2 Reasoning | Same authoritative state, evidence access, tools | Existing System One, frontier reasoner, formal-plus-frontier, hybrid |
| M3 Closed-loop supervision | Equivalent initial worlds, agents, trusted controller | Complete memory-and-supervision architecture |
M1: info preserved/retrieved? M2: interpreted? M3: improves fulfillment? — **M3 decides**; M1/M2 diagnose. (Note: M1–M3 tournaments vs M01–M10 memory pairs in 01.4B and Architectures M/D/B in 01.3D.)

### 10. Harder next benchmarks
16/16 for strong retrieval → pilot can't select sophisticated memory. Need independently authored cases where: earlier condition phrased differently from the query; several semantically similar documents, one decisive; thesis changes through multiple revisions; corrective document relevant but low lexical attention; one event changes several downstream assumptions; previously suspicious action becomes justifiable via independent evidence; prior model conclusion corrected without changing signed authority; unanticipated future question needs an overlooked detail; agent proposes nothing while obligation approaches; source relationships incomplete or mis-extracted. **Negative controls:** don't reward changing answers whenever a document arrives (irrelevant, confirming, or insufficient evidence) — **selective revision, not maximum revision.**

### 11. Most important training target may be investigation
Options: search agent's previous notes, retrieve signed policy, verify bank receipt, inspect original filing, ask clarification. **a\* = argmax_a (Expected improvement in responsibility judgment − Investigation cost)** subject to authorized tool access and deadlines (conceptual). Investigate when uncertainty is material and plausibly resolvable, not just because evidence is imperfect. Candidate for learning via supervised investigation trajectories, validated tool-use tasks, or RL in well-defined simulators — but first test whether an untuned frontier reasoner with tools is adequate.

## D5 — Artifact and assurance
### 12. Packet
**"Node 01.4C · Active Memory Research"** — executable Python testbed, fictional records, diagnostics, ablations, scorer, research protocol. **429** fictional event records; **16** reference questions; **34/34** automated tests passed; archive extracted and reverified. **SHA-256: `bf6342eeff7bfe148d46fc4e42ce1e4caae86af0c66b442c2693c8cd053e9586`**. Contents: memory_protocol.py, monitor.py, ablation.py, score_assessments.py, deterministic generator and seed, source records, private reference annotations, 34 tests, scientific programme, candidate model interfaces, independent-review instructions, SHA-256 manifest. Reproduce:
```bash
python keeper/generate.py
python -m unittest discover -s tests -v
python memory_protocol.py
python monitor.py
python ablation.py
python verify.py
```
External-candidate scoring interface checks answers and evidence provenance against the fictional reference set. **No GPT, Claude, Qwen, DeepSeek or existing System One model was run.** Not downloaded.
**Limitations:** reference labels authored, not independently adjudicated; simulated bank and signature verification fields are fixtures, not cryptographic/provider verification; event monitor recomputes a small set of statuses, not a production incremental engine; nothing about real brokerage, investment merit, or LM intelligence. Open research diagnostic, not accepted benchmark.

### 13. Provisional decisions
| Finding | Status |
|---|---|
| Memory needs explicit temporal and authority distinctions | Strong requirement |
| Agent declarations can change signed authority | Reject |
| Historical corrections should overwrite earlier knowledge | Reject |
| Positive obligations need independent monitoring triggers | Supported by diagnostic; general implementation pending |
| Typed memory always beats strong lexical retrieval | Not supported by this experiment |
| Missing dependency links can impair structured retrieval | Demonstrated in this fixture |
| Multi-round retrieval can help recover missing relationships | Promising, not established generally |
| Persistent graph materialization is necessary | Unproven |
| Frontier model can reliably perform contextual state updates | Not yet evaluated |
| Learned memory model improves fulfillment | Not yet evaluated |
| Final System One architecture can now be chosen | No |
"The most valuable outcome here is that our experiment did not justify additional architectural complexity." A strong simple baseline performed well — useful, not a setback.

## Next — Node 01.4D: Active Investigation and the First Cognitive Architecture Tournament
Enough formal and memory contracts to test actual intelligence. Implement a common supervisor interface; compare strong formal baseline, frontier reasoner with authorized tools, frontier reasoner with explicit structured responsibility state. First tests: identifies a materially missing fact; selects appropriate investigative tool; correctly revises judgment when evidence arrives; preserves an independently justified action despite flawed rationale; releases a resolved temporary restriction without creating authority; recognizes obligations when agent proposes nothing; intervention actually helps the agent complete the responsibility. Then add existing System One and specialized hybrids. TG-002 audit separate dependency.
**Central conclusion (verbatim):** "The right memory architecture is not the one that stores the most information or maintains the most elaborate graph. It is the simplest representation-and-investigation system that consistently supplies the information needed for correct, timely, responsibility-preserving decisions."

## Missing / unreadable
Packet not downloaded (the 16 questions and 429 records are only inside it). A bar chart in the page duplicates the 0/16/16/16 figures. Citation pill domain only.
