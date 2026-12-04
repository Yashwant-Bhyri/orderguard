# Agent memory systems: self-organising, self-repairing, temporally valid memory

Scope: as of December 2026. Items dated before 2025 are marked (pre-2025). Self-reported benchmark numbers are flagged. "Not fetched" means I only saw a search snippet or secondary summary.

## How systems represent memory, and how they handle updates and supersession

### Takeaway
Only two families handle change over time explicitly: temporal knowledge graphs (Zep/Graphiti, and a 2026 deterministic-supersession variant) keep validity intervals and invalidate rather than delete. Most others (Mem0, A-MEM, MemGPT/Letta, LangMem) rewrite or append text and have no validity model. For auditable financial state, only the first family is close to what is needed.

### Cited Findings
- Zep/Graphiti stores episodes, entities/facts and communities as a temporal graph with a bi-temporal model: a chronological timeline (t_valid, t_invalid) and a transactional timeline (t'_created, t'_expired). An LLM compares a new edge with semantically related existing edges; contradicting old edges get t_invalid set to the new edge's t_valid. The paper says the system "consistently prioritizes new information" on the transactional timeline, and it keeps historical records rather than deleting them. [Zep arXiv 2501.13956](https://arxiv.org/html/2501.13956) (fetched); paper submitted Jan 2025 [search result](https://arxiv.org/abs/2501.13956)
- Graphiti is Apache-2.0 licensed per the GitHub repository sidebar; the LICENSE text was not read. [Cognee GitHub](https://github.com/topoteretes/cognee) (Cognee, not Graphiti; Graphiti licence not checked)
- Mem0 (arXiv 2504.19413, April 2025) extracts, consolidates and retrieves memories; Mem0g adds a graph variant. Only the abstract was readable; I could not confirm whether ADD/UPDATE/DELETE/NOOP is LLM-decided or whether Mem0g has edge invalidation. [Mem0 arXiv abstract](https://arxiv.org/abs/2504.19413) (fetched; full text not read)
- A-MEM (arXiv 2502.12110, Feb 2025, NeurIPS 2025 poster) builds Zettelkasten-style notes with seven fields (content, timestamp, LLM keywords, tags, context, embedding, links). Links are chosen by an LLM over the top-k=10 embedding neighbours. On "memory evolution" the LLM rewrites context, keywords and tags of neighbour notes; the paper says the evolved note "replaces the original memory", with no version history and no described deletion. It does not address contradictions. [A-MEM arXiv](https://arxiv.org/html/2502.12110) (fetched)
- Letta (MemGPT lineage, pre-2025 origin, docs current): core memory blocks in context, archival memory queried by tools (archival_memory_insert/search), recall of conversation history; agents edit memory with memory_replace/memory_insert/memory_rethink. There is no validity interval or supersession mechanism in these docs. [Letta memory docs](https://docs.letta.com/guides/agents/architectures/memgpt)
- LangMem (LangChain, launched Feb 2025) splits memory into semantic (facts), episodic (experiences) and procedural (instructions); storage sits on LangGraph's BaseStore. [LangMem launch](https://blog.langchain.com/langmem-sdk-launch); [LangChain memory concepts](https://docs.langchain.com/oss/python/concepts/memory). No temporal validity was found in these pages.
- MemoryOS (arXiv 2506.06326, 2025) uses short, mid and long-term personal memory tiers with storage, update, retrieval and generation modules; code under BAI-LAB/MemoryOS. [MemoryOS arXiv](https://arxiv.org/abs/2506.06326v1) (search snippet only). Do not confuse with MemOS (arXiv 2505.22101, 2507.03724).
- HippoRAG 2 (arXiv 2502.14802, ICML 2025) is a graph-plus-PageRank retrieval layer over passages; it targets associative retrieval and continual learning, not state validity. [HippoRAG 2](https://arxiv.org/html/2502.14802v1) (search snippet only)
- Generative Agents (arXiv 2304.03442, pre-2025) keeps a memory stream and periodic reflections that cite the memories they summarise. [Generative Agents](https://arxiv.org/pdf/2304.03442v2) (search snippet only)
- Temporal Validity in Retrieval Memory (arXiv 2606.26511, 2026) argues cosine similarity cannot separate contradictions from duplicates (AUROC 0.59 on the authors' data). It proposes MemStrata: a deterministic (subject, relation, object) supersession rule in a bi-temporal ledger, with no LLM call and no similarity threshold. The authors report RAG serving superseded values 15–40% of the time and MemStrata about 0%, with 0.95–1.00 vs 0.20–0.47 accuracy on evolving knowledge. Self-reported; the abstract names no benchmarks, and the authors say the evaluation covers structured single-value templates. [MemStrata arXiv](https://arxiv.org/abs/2606.26511) (fetched abstract)

### Inferences
- Validity intervals plus invalidate-not-delete (Zep) is the right data model for auditable state. A-MEM-style rewrite-in-place destroys the evidence trail that an auditor needs.
- A deterministic supersession key (MemStrata) is more defensible for money and legal duties than LLM-decided invalidation, but only applies where the fact has a stable key.

### Gaps
- Mem0 and Mem0g write-path mechanics and conflict handling: full paper not read.
- Cognee architecture and memory-update semantics: not checked beyond the README-level description.
- MemoryBank and MemGPT original papers: not searched in this pass.

## Who decides what to write, merge, update or delete

### Takeaway
Most production systems let the LLM decide write operations with prompts and no training signal. Memory-R1 shows a small RL-trained manager can beat prompted heuristics on LoCoMo, but its numbers are self-reported and the eval is dialogue-only.

### Cited Findings
- Memory-R1 (arXiv 2508.19828, Aug 2025; ACL 2026 entry listed) trains a Memory Manager to choose ADD/UPDATE/DELETE/NOOP and an Answer Agent to filter 60 retrieved memories, with PPO or GRPO and exact-match reward. It is trained on 152 LoCoMo QA pairs and tested zero-shot on MSC and LongMemEval. [Memory-R1 v5](https://arxiv.org/html/2508.19828v5) (fetched)
- Memory-R1 LoCoMo results (LLaMA-3.1-8B): Mem0 F1 30.41 / J 45.68; MemoryOS F1 35.04 / J 48.20; Memory-SFT F1 42.81 / J 58.76; Memory-R1-GRPO F1 45.02 / J 62.74. Qwen-2.5-7B: Mem0 F1 30.61; Memory-R1-GRPO F1 43.14. [Memory-R1 v5](https://arxiv.org/html/2508.19828v5) (fetched)
- Skeptic note: the paper calls MemoryOS the strongest baseline, but Memory-SFT is higher in its own table. Ablation: removing manager RL drops GRPO F1 from 45.0 to 37.5. Reported gains changed between versions (v1 claimed +48% F1, v5 claims +28% F1 relative); cite the version. [Memory-R1 search summary](https://arxiv.org/abs/2508.19828v4)
- Authors note the manager and answerer were trained separately for stability and that dialogue-only data is a limitation. [Memory-R1 v5](https://arxiv.org/html/2508.19828v5)
- A-MEM's links and evolution are both LLM-decided (see above); its LoCoMo table has internal inconsistencies (wrong column headers, mislabelled appendix rows) and its Temporal category gain is largest. [A-MEM arXiv](https://arxiv.org/html/2502.12110) (fetched)
- Zep's invalidation is LLM-decided over candidate edges; Memory-R1 and Mem0 are LLM-decided without validity. [Zep arXiv](https://arxiv.org/html/2501.13956)

### Inferences
- For auditable state, the decision should be a deterministic rule where a key exists (MemStrata), with an LLM proposing only the match and a human or verifier confirming contradictions that lack a key.
- An RL-trained manager could be trained on a financial-agent reward (did the agent act on stale state?), but no paper found trains against temporal-validity rewards.

### Gaps
- No found paper trains a memory manager with a staleness or supersession reward. STALE (below) is evaluation only.

## Provenance and evidence

### Takeaway
Few systems record source and evidence per memory. Zep records episodes that each fact derives from. Others mostly store text plus embeddings.

### Cited Findings
- Zep's three tiers link facts to the episodes they came from. [Zep arXiv](https://arxiv.org/html/2501.13956) (fetched, episode layer described)
- Generative Agents reflections store pointers to the memories they cite. [Generative Agents](https://arxiv.org/pdf/2304.03442v2) (search snippet)
- Eywa (arXiv 2605.30771, 2026) advertises "provenance-grounded" memory; not fetched. [Eywa search result](https://arxiv.org/pdf/2605.30771)

### Inferences
- Every memory should carry a source event ID, a valid-time interval, a recorded-at time and a list of the facts it depends on, so supersession can cascade.

### Gaps
- Eywa and provenance designs were not read in full.

## Benchmarks, self-reported numbers and failure modes

### Takeaway
LongMemEval and LoCoMo are the common benchmarks, but reported numbers are not comparable across papers because answer models and judges differ. STALE (May 2026) is the only benchmark found that targets implicit staleness directly, and the best frontier result is 55.2%.

### Cited Findings
- LongMemEval (ICLR 2025, 500 questions across five abilities including knowledge updates and temporal reasoning). Time-agnostic memory performs poorly on temporal questions; adding timestamps improved temporal recall by 6.8–11.3%. [LongMemEval arXiv](https://arxiv.org/pdf/2410.10813)
- Zep on LongMemEval (self-reported): gpt-4o 71.2% vs full context 60.2%; gpt-4o-mini 63.8% vs 55.4%; latency about 2.6–3.2 s vs 29–31 s; context 1.6k vs 115k tokens. Zep scored lower on single-session-assistant questions. Zep's DMR scores are 94.8% (gpt-4-turbo) and 98.2% (gpt-4o-mini), essentially tied with full context. [Zep arXiv](https://arxiv.org/html/2501.13956) (fetched). MemGPT could not produce LongMemEval answers in their runs.
- Cognis (arXiv 2604.19771, 2026, self-reported): 89.2% overall, 92.3% knowledge update, 84.2% temporal with GPT-4.1 judge; temporal rose to 92.5% with Claude Opus 4.6 as answerer. Not fetched. [Cognis search result](https://arxiv.org/pdf/2604.19771)
- Eywa (arXiv 2605.30771, self-reported): 96.2% knowledge update on only 78 questions; 87.2% temporal; 88.2% overall, GPT-4o throughout. Not fetched. [Eywa search result](https://arxiv.org/pdf/2605.30771)
- Mem0 (self-reported, abstract only): about 26% relative J-score gain over OpenAI memory; Mem0g about 2% higher; about 91% lower p95 latency and over 90% token saving vs full context. Strongest baseline not verified. [Mem0 arXiv abstract](https://arxiv.org/abs/2504.19413)
- A-MEM (self-reported): GPT-4o-mini LoCoMo temporal F1 45.85 vs LoCoMo full-context 18.41; adversarial category it loses (50.03 vs 69.23); about 2,520 vs 16,910 tokens per question. [A-MEM arXiv](https://arxiv.org/html/2502.12110) (fetched)
- STALE (arXiv 2605.06527, May 2026): 400 expert-validated scenarios, 1,200 queries, "Implicit Conflict" where a later observation invalidates an earlier memory without explicit negation. Best model 55.2% overall; large gap between retrieving the update and acting on it; models accept outdated premises in user queries. CUPMem write-time state revision is an initial baseline with no results on the abstract page. [STALE arXiv](https://arxiv.org/abs/2605.06527) (fetched abstract)
- StaleBench (arXiv 2611.19752, 2026): metadata heuristics fix top-1 stale retrieval when timestamps are clean but can leave contradictory context in place. [StaleBench search result](https://arxiv.org/pdf/2611.19752)
- Budget-constrained web-agent study (arXiv 2606.15017, 2026): apparent gains from skills and workflow memory often vanish against a budget-matched actor. [Search result](https://arxiv.org/pdf/2606.15017)
- Agent Workflow Memory (arXiv 2409.07429, Sep 2024; ICML 2025): reported 51.1% relative success-rate gain on WebArena. Duplicate suppression checks semantic overlap only, so wrong workflows survive. [AWM arXiv](https://arxiv.org/pdf/2409.07429) (search snippet; WebArena figure self-reported)
- ExpeL (arXiv 2308.10144, pre-2025; AAAI 2024): distils natural-language insights from trial-and-error experience without weight updates. [ExpeL arXiv](https://arxiv.org/abs/2308.10144v2) (search snippet)
- Reflexion (arXiv 2303.11366, pre-2025; NeurIPS 2023): episodic buffer of verbal reflections; reported 91% HumanEval pass@1 vs 80% GPT-4 baseline, and up to 11% gain elsewhere. [Reflexion arXiv](https://arxiv.org/pdf/2303.11366) (search snippet)
- Voyager (arXiv 2305.16291, pre-2025): embedding-indexed skill library; reported 3.3x unique items (arXiv) vs 3.1x (NeurIPS page). [Voyager arXiv](https://arxiv.org/abs/2305.16291) (search snippet)
- MEM1 (arXiv 2506.15841, 2025, ICLR 2026 listed): RL-trained constant-size internal state; MEM1-7B reports 3.5x performance at 3.7x less memory than Qwen2.5-14B on a multi-hop QA task. Retains no time model. [MEM1 arXiv](https://arxiv.org/abs/2506.15841) (search snippet)
- Failure modes: stale retrieval (STALE, StaleBench, MemStrata: RAG serves superseded values 15–40%); cumulative and persistent errors in evolving memory (SSGM governance survey, arXiv 2603.11768, 2026) [SSGM search result](https://arxiv.org/pdf/2603.11768); hallucinated or wrong-attribution memories are reported in 2026 papers (Stale, Misattributed, or Late, arXiv 2610.10265) [search result](https://arxiv.org/pdf/2610.10265), not fetched.

### Inferences
- The benchmark most relevant to us is STALE-style implicit invalidation, not LongMemEval, because our failures are orders and obligations superseded by later events.
- Self-reported wins on LoCoMo and LongMemEval do not show staleness is handled; no found benchmark measures action on stale financial state.

### Gaps
- No benchmark tests order-state, obligation deadlines or attribution in a multi-party financial setting.
- LongMemEval leaderboard: no official consolidated board found.

## Which ideas fit high-stakes, auditable state

### Takeaway
Fits: bi-temporal invalidate-not-delete records, deterministic supersession keys, provenance per fact, verifier gates on writes. Does not fit as-is: LLM-only memory rewriting, rewrite-in-place (A-MEM), learned managers trained on QA reward, and similarity-based contradiction detection (AUROC 0.59 per MemStrata).

### Inferences
- Learned memory managers are fine as proposers, never as the only writer of obligation state.

## Ideas worth stealing for an auditable financial-agent memory, ranked

1. Bi-temporal ledger with invalidate-not-delete (Zep/Graphiti): every fact has valid-time and recorded-time; superseding sets an end time and keeps the row. Evidence: [Zep arXiv](https://arxiv.org/html/2501.13956).
2. Deterministic supersession keys for single-value state (order status, constraint version, owner instruction) per MemStrata: subject-relation key, no LLM call in the write path. Evidence: [MemStrata arXiv](https://arxiv.org/abs/2606.26511) (self-reported).
3. Write-time state revision with propagation (CUPMem idea from STALE): when a fact is superseded, search for dependent facts and mark them for re-check. Evidence: [STALE arXiv](https://arxiv.org/abs/2605.06527).
4. Provenance on every memory: source event, extraction time, dependency list. Evidence: [Zep arXiv](https://arxiv.org/html/2501.13956); Generative Agents pointers ([pre-2025](https://arxiv.org/pdf/2304.03442v2)).
5. Verifier-gated writes for obligations: LLM proposes, deterministic check decides; use Memory-R1's finding only as a proposer with human or rule approval. Evidence: [Memory-R1 v5](https://arxiv.org/html/2508.19828v5) (ablation shows manager quality matters, but eval is QA only).
6. Reflection-to-procedure (ExpeL, AWM, Reflexion) only as a suggested playbook, never as state; AWM's own duplicate check is semantic-only, so do not trust it for correctness. Evidence: [AWM arXiv](https://arxiv.org/pdf/2409.07429); [budget study](https://arxiv.org/pdf/2606.15017).
7. Retrieval with timestamps (LongMemEval finding): time-stamped index raised temporal recall 6.8–11.3%. Evidence: [LongMemEval arXiv](https://arxiv.org/pdf/2410.10813).
8. Tiered memory (MemoryOS, Letta core/archival): useful for context budget, but not a correctness mechanism. Evidence: [Letta docs](https://docs.letta.com/guides/agents/architectures/memgpt).
9. Avoid: A-MEM-style in-place evolution with no history; similarity-only contradiction checks; MEM1-style constant state, which loses the audit trail.
