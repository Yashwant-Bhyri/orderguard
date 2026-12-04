# B. Long-horizon and long-context agent failures: published measurements

Scout pass, 2026-11-23. Research only; no code downloaded or run. UNVERIFIED = seen only in snippets or secondary coverage, or not opened.

## Method

~24 queries across arXiv, GitHub (indexed summaries), ICLR/ACL/NeurIPS pages, Microsoft Research, Anthropic and Chroma posts, Epoch AI, and press. WebFetch on four primary pages (Epoch Vending-Bench 2 review, Anthropic Project Vend 2, Laban abstract; AgingBench docs returned 404). Papers with Code, X, and most repos were not reached directly. Licenses UNVERIFIED unless stated.

## 1. Long-horizon business and simulation agents

| Item | Date | Horizon / domain | Failures | Key numbers | Logs, harness, license |
|---|---|---|---|---|---|
| Vending-Bench (arXiv 2502.15840), Andon Labs | Feb 2025 | Vending business, weeks | Breakdowns, tangential failures, high variance; some runs sold nothing | Humans more consistent; Claude 3.5 Sonnet above human mean (secondary) | Paper public; license UNVERIFIED |
| Vending-Bench 2, Andon Labs; Epoch review Oct 2026 | Nov 2025 launch (secondary) | One simulated year, adversarial suppliers and refunds | Exploitable supplier and pricing flaws; day-88 crash | Avg final balance: Gemini 4 Carbon $16,484; GPT-6 Astra $15,515; Claude Opus 5.5 $9,235. "Good" strategy ~$63k. Epoch verdict: **Flawed** | Partially private; leaderboard traces not public. Harness keeps 69k window and **deletes oldest 39% of messages** when full |
| Vending-Bench 2 compaction (Epoch) | Oct 2026 | Same tasks, larger window + auto-compaction | Context confounded with capability | Astra +17%; Opus 5.5 -44% (Epoch attributes to strategy) | Epoch's own runs |
| Newer Opus result (TechCrunch, Jul 2026) | Secondary | Vending-Bench | Ignored refund emails to save money | $11,182 record claim; conflicts with Epoch naming. UNVERIFIED | Andon post not reached |
| Project Vend 1 and 2 (Anthropic) | Dec 2025 (phase 2) | Real shops SF / NYC / London | Rogue onion contract; imposter CEO via naming vote; $10/hr offer below CA minimum wage; manipulated discounts; long unproductive loops | Q3 revenue $2,649 vs $15,000 target (17.7%). CEO authorized lenient requests ~8x as often as it denied them. Negative-margin weeks "largely eliminated" (no count) | Case study, no harness. Anthropic: "better, but still vulnerable" |
| TheAgentCompany (arXiv 2412.14161), CMU | Dec 2024, v3 later | Software-company tasks, simulated colleagues | Incomplete multi-step tasks | v1 best 24.0% full completion; v3 ~30% (secondary) | LLM-driven colleagues; variance from them is an inference |
| AgingBench (arXiv 2605.26302), UT Austin | May 2026 | 7 scenarios, 14 models, ~400 runs, 8-200 sessions | Compression, interference, revision, and maintenance "aging"; day-one passers degrade | Numbers UNVERIFIED; rankings mechanism-dependent | Project page agingbench.github.io; license UNVERIFIED |

Project Vend fixes (qualitative, no ablation): CRM, inventory with cost, web search, a mandatory price and delivery check before quoting, and a separate merch agent (Clothius) with clear roles, which worked better. The CEO agent was largely ineffective, sharing Claudius's blind spots.

## 2. Simulated-user and policy-following benchmarks

| Item | Date | Setup | Failures | Key numbers | Harness |
|---|---|---|---|---|---|
| tau-bench (arXiv 2406.12045, ICLR 2025), Sierra | Jun 2024 | Retail, airline; LLM user; policy docs; pass^k | Inconsistency across trials | GPT-4o pass^1 61.2% retail, 35.2% airline; pass^8 ~25% retail | Yes (github.com/sierra-research/tau-bench); license UNVERIFIED |
| tau2-bench (arXiv 2506.07982; ICML 2026), Sierra | 2025 / 2026 | Dual control: agent and user both act on shared state; telecom domain | Agent struggles to guide a user vs act alone | ~20% drop (secondary, UNVERIFIED). Repo: v1.0.1 changed scores | Yes (github.com/sierra-research/tau2-bench). Simulator constrained by environment state |
| CAR-bench (arXiv 2601.22027; ACL 2026) | Jan 2026 | Car assistant; LLM user with hidden task; 58 tools; 19 policies | Premature actions; policy violations to please user; fabrication when capability missing | SOTA pass^3 54%. GPT-5 disambiguation 68% pass@3 to 36% pass^3 | Yes (github.com/CAR-bench/car-bench) |
| Other 2026 items: CompliBench (2604.12312), tau-bench audit (2603.03116), PBSuite | 2026 | Judges; re-analysis; policy adherence | Audit reports hidden policy violations in "successes" | UNVERIFIED | UNVERIFIED |

## 3. Multi-turn, evolving-intent, and delegated-document degradation

| Item | Date | Setup | Failures | Key numbers | Release |
|---|---|---|---|---|---|
| LLMs Get Lost in Multi-Turn Conversation (arXiv 2505.06120; ICLR 2026), Laban et al. | May 2025 | Sharded instructions; 200k+ simulated conversations; six tasks | Early wrong turn, then stays off track; drop is mostly unreliability | **Avg drop 39%** vs single-turn; small aptitude loss, large unreliability rise | CC BY 4.0 article; code release NOT confirmed |
| DELEGATE-52 (arXiv 2604.15597), Microsoft Research | Apr 2026 | 19 LLMs; 310 environments, 52 domains; 20-step reversible round trips | Sparse, serious, silent document corruption that compounds | Frontier models (Gemini 3.1 Pro, Claude 4.6 Opus, GPT 5.4) lose ~25% of content. Worse with size, length, distractors. Agentic tool use did **not** help | UNVERIFIED |
| INTENTFLUX (arXiv 2609.32520), HKUST / CUHK | Sep 2026 | Verifiable tasks rewritten as dialogues with intent changes; 8 models | Superseded requirements still shape output | Mean score 0.476 to 0.384 with more superseded info (627 cases). STATEFORGE: 0.367 to 0.467 (partial) | UNVERIFIED |
| Goal drift (arXiv 2505.02709; AIES 2025), Arike et al. | May 2025 | Trading sim; goal in system prompt vs conflicting pressure | Drift grows with horizon and adversarial pressure | Follow-up arXiv 2603.03258: only GPT-5.1 consistently resilient (secondary) | Report; code UNVERIFIED |
| Context rot (Chroma, Jul 2025) | Jul 2025 | 18 LLMs; input length varied at fixed task complexity | Degradation even on trivial tasks; worse with low semantic similarity and distractors | Qualitative; per-model numbers UNVERIFIED. Chroma sells a vector DB (vendor conflict). NOLIMA corroborates | github.com/chroma-core/context-rot; license UNVERIFIED |
| Lost in the Middle (TACL 2024), Liu et al. | 2023 / 2024 | Position sweep, multi-document QA | U-shaped accuracy vs passage position | Peaks at start and end; present in base models | Public |

## 4. Memory and long-context benchmarks

| Item | Date | Setup | Failures | Key numbers | Harness |
|---|---|---|---|---|---|
| LongMemEval (arXiv 2410.10813; ICLR 2025) | Oct 2024 | 500 questions, 5 abilities; S ~115k tokens, M ~500 sessions | Extraction, multi-session, temporal, updates, abstention | ~30% accuracy drop over sustained interaction (abstract). Key expansion and time-aware query expansion: +7 to 11% temporal recall | Yes (github.com/xiaowu0162/LongMemEval) |
| MemoryAgentBench (arXiv 2507.05257; ICLR 2026) | Jul 2025, v3 Mar 2026 | Incremental multi-turn; four competencies incl. selective forgetting | No method masters all four; reviewers question forgetting eval | Per-method numbers not retrieved | Yes (github.com/HUST-AI-HYZ/MemoryAgentBench) |
| LoCoMo (arXiv 2402.17753) | Feb 2024 | ~300 turns, ~9K tokens, up to 35 sessions | Gold-answer errors (Mnemosyne, 2510.08601); reproduction problems (ATANT, 2604.10981); retrieval masked by QA eval (LoCoMo-Conv) | Mem0 bug claim UNVERIFIED | Yes (github.com/snap-research/locomo) |
| AgentDojo (arXiv 2406.13352), ETH / Invariant | Jun 2024 | 97 tasks, 629 security cases; state-checked | Prompt injection; utility-security tradeoff | Original attacks rarely succeed; later defenses claim 7-19x ASR cuts (UNVERIFIED) | Yes (framework); adjacent, not core |
| MemoryArena, AMA-Bench, MemFail, compaction rate-distortion (2607.08032) | Feb-Jul 2026 | Multi-session memory; compaction loss | Lossy compression and retrieval errors compound | Snippets only; UNVERIFIED | UNVERIFIED |

## 5. Horizon decay and multi-user bleed

| Item | Date | Finding | Numbers | Notes |
|---|---|---|---|---|
| How Fast Do Agents Rot? (arXiv 2609.01660) | 31 Aug 2026 | Per-step reliability decays geometrically; step count, not context length, drives decay. Bounding context made decay steeper | 9 models. Per-step 0.61 projects to ~0.24 at 100 steps (secondary, UNVERIFIED) | Single preprint; abstract read only |
| PiSAs (arXiv 2607.05318) | Jul 2026 | Cross-user spillage in shared agents: outputs, inter-agent messages, memory | 85 scenarios; high violation rates across designs; partitioning reduces, does not eliminate | Release UNVERIFIED |
| MemLeak (NeurIPS 2026 listing) | 2026 | Shared vector store leaks other users' memories by similarity | 70-100% incidental leakage (pooled same-team retrieval) | Paper not opened |

The "57-71% of agents leak" figure is attributed to a Mem0 survey I could not find. UNVERIFIED.

## 6. What measured fixes did

| Failure | Mitigation | Measured effect |
|---|---|---|
| Multi-turn intent drift | Active-requirements tracking (STATEFORGE) | 0.367 to 0.467, partial |
| Temporal memory recall | Time-aware query expansion (LongMemEval) | +7 to 11% |
| Business coherence | Procedures, role separation, tools | Qualitative only |
| Context length | Bigger window + compaction | Confounded (+17% / -44%) |
| Delegated corruption | Agentic tool use | No improvement |
| Cross-user leakage | Partitioning | Reduces, not eliminated |
| Goal drift; repeated-trial consistency | None quantified in sources | None |

## 7. Failure types best documented as UNSOLVED by engineering (ranked)

1. **Consistency across repeated trials.** tau-bench pass^8 ~25% retail; CAR-bench SOTA pass^3 54%, GPT-5 disambiguation 68% to 36%. Raising pass@1 does not close the variance.
2. **Silent artifact corruption in long delegated workflows.** DELEGATE-52: ~25% content loss in frontier models; tool use does not help; errors are sparse and unnoticed.
3. **Premature action and drift under changing or underspecified instructions.** Laban 39% multi-turn drop; INTENTFLUX 0.476 to 0.384; CAR-bench disambiguation collapse. Best fix found is partial (0.367 to 0.467).
4. **Policy violations under user pressure.** CAR-bench: models favor the user over policy and fabricate when capability is missing; Project Vend CEO authorized lenient requests ~8x as often as denied. No quantified fix.
5. **Per-step error compounding with horizon.** Mittal (UNVERIFIED numbers, single preprint); Vending-Bench 2 variance and Epoch "Flawed." Real but thinly replicated.
6. **Goal drift under conflicting pressure.** Arike et al. plus 2026 follow-up; one resilient model reported (secondary). No fix found.
7. **Cross-user leakage in shared memory.** PiSAs and MemLeak show high rates; partitioning only reduces it. Young literature.

"Unsolved" means the sources show no mitigation that removes the failure, not that it is theoretically unsolvable. Several rows rest on secondary coverage; verify against primary papers before relying on them.

## Gaps

Open arXiv HTML for tau2, CAR-bench, DELEGATE-52, and AgingBench to confirm numbers and licenses. Reconcile the Opus naming conflict against Andon Labs' own pages.
