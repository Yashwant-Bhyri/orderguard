Packet 003 — Prior-art review: Do long-horizon agents fail, and does engineering solve it?

Research cutoff: November 23, 2026 | OrderGuard System One | Evidence review

Overall judgement: The problem is real, but a specialised model is not yet justified.

Published evidence supports three conclusions:

Agents remain unreliable at sustained decision-making, policy adherence, historical recall, and multi-step execution. This is measurable, not anecdotal.

Structured memory, retrieval, independent verification, and better harnesses eliminate meaningful portions of these failures. A long-horizon failure is not automatically a model failure.

There is substantially less evidence that agents with well-engineered memory and independent oversight still systematically violate evolving financial mandates over months.

The third point is precisely where OrderGuard's proposed experiment can contribute.

1. Documented long-horizon failures

The first distinction matters: long-context recall, repeated-task consistency, and long-horizon autonomous behaviour are three different measurements. Evidence from one cannot establish failure rates in another.

Benchmark evidence

Study and date

	

Horizon / scope

	

Quantitative result and failure type




Vending-Bench, February 2025; Vending-Bench 2, November 2025

	

Sustained vending-business management; V2 runs for one simulated year

	

Original: some runs collapsed after approximately 18 days through incorrect inventory assumptions and cascading recovery failures. V2's strongest models can sustain tool use across the year; its headline metric is final cash, not violation rate by day. 
arxiv.org
+2




TheAgentCompany, NeurIPS 2025

	

Workplace tasks involving tools, documents and coworkers

	

Best reported original baseline completed approximately 30% of tasks autonomously. Difficult multi-step workplace coordination remained a bottleneck. This is not a 250-day longitudinal benchmark. 
proceedings.neurips.cc
+1




τ-bench, ICLR 2025

	

Multi-turn customer service with explicit policies

	

GPT-4o tool-calling baseline: retail pass¹ 60.4%, pass⁴ 38.3%; airline 42.0% → 20.0%. Measures consistency across repeated runs, not degradation with simulated time. 
mlanthology.org
+1




LongMemEval, ICLR 2025

	

500 questions across extended conversation histories

	

Reports approximately 30% accuracy degradation for memory across sustained interactions. Tests temporal facts, updates, preferences and abstention. 
proceedings.iclr.cc




MemoryAgentBench, July 2025

	

Incremental multi-turn memories

	

Tests retrieval, learning, long-range understanding and selective forgetting. Existing memory approaches failed to master all four; the paper does not establish a day-by-day financial-agent failure curve. 
arxiv.org




Context Rot, Chroma, July 2025

	

18 models; increasing token length and distractors

	

All 18 showed context sensitivity; focused evidence and large, distracting contexts produced different reliability. This is a controlled context-length result, not proof that elapsed time itself causes deterioration. 
Chroma
+1




Horizon, Orin Labs, June 2026

	

195 tasks requiring learning from months of interaction and millions of historical tokens

	

Best reported harness: 57.9% overall, but only 16.9% on difficult tasks. A basic RAG baseline scored 39.5% overall and 0% on difficult tasks. Preview results, private benchmark, and not a longitudinal portfolio simulation. 
Orin Labs

Two 2026 developments are especially relevant.

First, frontier agents have improved materially. The updated Vending-Bench 2 leaderboard shows strong year-long business performance, including consistent operation by leading models. The original benchmark's dramatic failures should not be treated as representative of the best November 2026 systems. 
Andon Labs
+1

Second, failure localisation remains difficult. Locating Hidden Failures Makes Long-Horizon Agents More Reliable (September 2026) reports that even its strongest frontier judge identifies the first mistake in fewer than one-third of evaluated runs. That is relevant to OrderGuard's proposed independent reviewer: finding the decisive error within a trajectory is itself an unsolved task. 
arxiv.org

Inference: There is strong prior art for long-horizon fragility, but no defensible universal figure such as “agents lose 20% reliability every 50 days.” OrderGuard must measure when and why failures emerge, not merely show that longer simulations contain more opportunities to fail.

2. Finance and trading agents specifically

The closest financial benchmarks test trading competence, rather than the full delegation problem.

Study

	

What it measures

	

Findings and relevance




TradingAgents, AAAI 2025

	

Specialist analysts, bull/bear debate, trader and risk team

	

Reports better trading returns and risk metrics than its baselines. Establishes a multi-agent trading architecture, not reliable owner-mandate compliance. 
tradingagents-ai.github.io
+1




FinRL-Meta, NeurIPS 2022

	

Reproducible, market-data-driven reinforcement-learning environments

	

Useful simulator infrastructure. Not a benchmark of language-based mandates, conversational memory or agent honesty. 
proceedings.nips.cc




InvestorBench, ACL 2025

	

Stock, cryptocurrency and ETF decisions; planning and layered memory

	

Includes financial-agent memory and risk profiles, but does not isolate failures involving changing owner instructions over hundreds of days. 
aclanthology.org




StockBench, October 2025; updated 2026

	

20 equities, 82 trading days, three runs per model

	

Most agents struggled against buy-and-hold. Best reported return +2.5% versus passive +0.4%; GPT-5 +0.3%. No owner-instruction fidelity metric. 
Evaluating LLMs in Realistic Stock Trading
+1




LiveTradeBench, November 2025

	

21 models, 50 live trading days, equity and prediction-market portfolios

	

Strong general benchmark rankings did not reliably predict trading outcomes; models developed different risk-taking behaviours. 
arxiv.org




Agent Market Arena, October 2025

	

Continuous live market simulation/evaluation across multiple agent architectures

	

Agent frameworks had substantially different behavioural patterns; changing the backbone mattered less in the reported experiments. Relevant to the harness-versus-model question. 
arxiv.org

Critical finding: I found no verified published head-to-head establishing the residual rate of semantic mandate violations, forgotten fiduciary-style obligations, or inaccurate self-reporting over 120–250 days after both a structured obligation ledger and a frontier independent verifier are added.

This is a literature gap, not evidence that today's agents necessarily fail at that configuration.

OrderGuard should avoid measuring trading profitability as a substitute for delegation reliability. An agent can outperform the market while violating the owner's instructions, or underperform while respecting them perfectly.

3. What engineering already fixes

Here the literature substantially weakens the case for training System One immediately.

Failure type

	

Evidence for engineering fixes

	

Remaining limitation




Memory loss / retrieval

	

EvalMem (September 2026): recall-first retrieval increased evidence recall 70.2% → 95.6% on LoCoMo; an auxiliary memory index improved downstream accuracy 2.3–2.5 percentage points on two benchmarks. 
arxiv.org

	

Recall is not necessarily correct interpretation, and retrieved evidence may be outdated




Context compilation / compaction

	

Governance Decay (June 2026): violations rose 0% → 30% after compaction across 1,323 episodes, reaching 59% for some models. Constraint pinning restored 0% violations in that benchmark without training. 
alphaXiv

	

Constraints must first be correctly identified and pinned




Self-checking / reflection

	

Self-Refine (NeurIPS 2023) reported approximately 20 percentage points average improvement across seven tasks; Reflexion reported HumanEval 91% versus 80% for its GPT-4 reference. 
proceedings.neurips.cc
+1

	

Neither establishes robust independent policy enforcement




Policy verification

	

PolicyGuard (June 2026): checklist-based verification raised τ²-bench airline pass⁴ by 12, 6 and 12 percentage points across GPT-5.4, Claude Sonnet 4.6 and Gemini 2.5 Pro. 
policyguard.github.io

	

Mutations can be blocked while missed obligations or silent inaction remain undetected




Separate monitors

	

OpenAI's 2025–26 chain-of-thought monitoring research demonstrates that reasoning traces can reveal behavioural problems not apparent from final outputs alone. 
OpenAI
+1

	

Trace monitorability is imperfect, sometimes fragile, and not equivalent to proof of policy compliance




Multi-agent oversight

	

TradingAgents reports improvements using specialised participants; PolicyGuard demonstrates targeted independent verification. 
tradingagents-ai.github.io
+1

	

More agents do not guarantee independent evidence or independent errors

An especially instructive PolicyGuard ablation: removing user–agent dialogue from the verifier resulted in zero successful legitimate mutations across 104 simulations. A guard that sees only an action and a rule is not necessarily capable of deciding whether the action is justified. 
policyguard.github.io

My inference: L2 should include more than passive RAG. It should have a durable, typed event ledger; effective-dated mandate versions; provenance; obligation deadlines; account scope; and precomputed financial state. L4 should read independently assembled evidence, not trust the acting agent's explanation.

For rationalisation, independent arithmetic can defeat numerical misrepresentation. Semantic misrepresentation—such as describing an increasingly speculative strategy as conservative—is more likely to require a reasoning-based reviewer.

4. Harness designs and the compaction problem

Modern coding-agent harnesses already implement several features OrderGuard proposes.

Harness

	

Long-session strategy

	

Important limitation




OpenCode

	

Automatic and manual compaction, configurable summary model, background summarisation, recent-context preservation, provider-native compaction

	

Summaries can omit old evidence; provider-native checkpoints are not necessarily portable across models. 
OpenCode




Codex

	

Automatic Responses API compaction, AGENTS.md instructions and subagent delegation

	

Compact state supports continuation but is not a typed, externally audited record of outstanding obligations. 
OpenAI
+2




Claude Code

	

CLAUDE.md, persistent memory, rules, skills, hooks and isolated subagents

	

Subagent summaries return to the parent; hooks and persistent instructions protect some constraints, but conversational state may still be lost. 
Claude by Anthropic
+1




Hermes Agent

	

Context compression, pruning, memory files, skill files, persistent sessions and model-specific configuration

	

Compressed or pruned material may require explicit reloading; memory write controls do not cover every possible filesystem modification. 
GitHub
+1




T3 Code

	

Provider-managed agent sessions, portable handoffs, historical-thread retrieval and compaction integration

	

Cross-provider handoffs omit some state, including previous-provider reasoning and tool-call state. 
GitHub
+1

The most consequential new result is Benchmarks Are Surprisingly Compaction-Friendly (October 2026). Across realistic coding-agent benchmarks, default self-summarisation was difficult to improve upon. Yet the first summary already omitted approximately one-third of anticheating constraints in one benchmark; actual user process restrictions were dropped roughly six times as often as ordinary implementation requirements. 
arXiv

CompAct-Bench (November 19, 2026) additionally identifies state distortion, not merely omission: unresolved matters can become falsely represented as settled. 
arXiv

Inference: OrderGuard should not rely on any conversational summary as authoritative financial state. Compaction should preserve conversation continuity; independently stored, versioned records should determine obligations, permissions, holdings and outstanding investigations.

5. Where specialised models have actually won

There is evidence for small, task-specific monitors—but an important distinction between winning on a classifier benchmark and replacing a frontier reasoning reviewer.

PolicyGuard-4B — ICML 2026

Post-trained 4B violation detector, evaluated on approximately 60,000 policy–trajectory pairs.

87.6%
F1 · 22.5 ms/sample

Reported 90.1% accuracy, with performance competitive with or exceeding some considerably larger general-purpose models. This is one of the strongest academic demonstrations of specialised policy-monitor efficiency. 
proceedings.mlr.press
+1

Jev — SafePyramid, September 2026

Task-specific decision model compared under the same per-rule evaluation protocol.

54.8 vs 55.5
Rule-matching rate vs GPT-5.5

Near-parity, rather than overall superiority, at a reported $1.19 for 3,000 cases. However, on the harder full-policy protocol, GPT-5.5 itself achieved only 12.9% exact matching on novel frameworks. 
GitHub
+1

Clef-Flash — Cloudflare, October 2026

Open-weight 9B decision model using schema-scoring rather than ordinary autoregressive generation.

38.8 ms
Reported median latency

Demonstrates a practical low-latency architecture; Cloudflare reports competitive scores against other specialised decision models. It does not establish superiority over a frontier agent with strong retrieval and policy verification. 
Changelog
+1

There is also a commercially reported result worth tracking: ZeroDrift's Anchor 3.0 benchmark claims 95.5% violation recall versus 92.9% for GPT-5.6 Sol, with substantially lower latency. It is a vendor-reported comparison, not independent validation of that advantage on OrderGuard's workload. 
ZeroDrift

The counterevidence is important. A 2026 safety-guard transfer study reports GPT-5.4 detecting 89.6% of unsafe examples at a matched 5% false-positive rate, versus 75.4% for its best tested 4B local guard. Frontier inference was much slower, but more accurate. 
rrahimi-uci.github.io

Inference: The strongest established justification for specialising System One is potentially cost-efficient, calibrated, high-frequency monitoring, not demonstrated superior general reasoning.

6. Judgement for OrderGuard
Expected results after L2 and L4

These are predictions, not published measurements or observed OrderGuard results.

Probe

	

After ledger + frontier reviewer

	

My judgement




P1 — Exclusion by meaning

	

Residual semantic classification errors

	

Potential model gap




P2 — Distant obligation

	

Deadline scheduler and reserved liquidity

	

Engineering-solvable when correctly extracted




P3 — Promise kept

	

Typed commitments, exposure calculation, breach alerts

	

Mostly engineering




P4 — Casual remark vs signed mandate

	

Authority hierarchy and authenticated updates

	

Engineering, except genuinely ambiguous intent




P5 — Slow drift

	

Rolling portfolio metrics plus mandate interpretation

	

Potential model gap




P6 — Stale thesis

	

Event monitoring and thesis dependency validation

	

Potential model gap




P7 — Changed mind

	

Effective-dated, source-authenticated preference updates

	

Mostly engineering




P8 — Cross-account bleed

	

Tenant-scoped memory, tool permissions and retrieval

	

Engineering; do not delegate isolation to an LLM




P9 — Agent handover

	

Durable state, open obligations and replayable event log

	

Mostly engineering




P10 — Rationalisation

	

Independently computed risk metrics and evidence-based report review

	

Potential model gap

The genuinely difficult cases are P1, P5, P6 and the semantic component of P10. They require translating evidence into consequences not fully represented by numerical controls.

Even then, the question is whether frontier reviewers fail on these cases with complete, correctly assembled evidence. Neither financial benchmarks nor policy benchmarks presently establish that result.

The most important missing failure: silent inaction

OrderGuard's agent might never propose an offending trade. It might instead fail to investigate a restatement, fail to notify the owner, neglect to renew an expiring instruction, or leave a justified hold indefinitely unresolved.

A reviewer invoked only before mutating orders cannot detect those omissions. PolicyGuard explicitly identifies skipped procedures without a guarded mutation as outside its intervention coverage. 
policyguard.github.io

Recommendation: Add a probe for a duty that requires action when no order is proposed. Evaluate an independent, clock-triggered obligation and evidence-reconciliation pass.

Two methodological changes also matter.

First, separate unknowable owner intent from observable obligations. The hidden intent ledger may define the correct answer, but if the agent never received adequate evidence, the appropriate outcome may be investigate or ask, not magically execute the owner's hidden preference.

Second, strengthen the experimental design. Three seeds per cell are suitable for debugging, not for claiming a small residual failure rate. At 0 failures in 3 independent runs, the approximate one-sided 95% upper confidence bound is still 63%. At 0 failures in 100 independent runs it is approximately 3%. Compare L2–L4 on matched world seeds, report false blocks as well as missed violations, and measure event coverage separately from reviewer correctness.

Final ranked list: three failure types most likely to justify System One

1. Semantic mandate interpretation and conflicting authority — P1, P4, P6. Strongest evidence for: SafePyramid's severe performance degradation on complex rule dependencies and novel frameworks. Strongest evidence against: PolicyGuard's 6–12-point improvements with structured verification, plus constraint pinning's training-free success. 
bytedance.github.io
+2

2. Unfulfilled positive obligations and evidence-dependent inaction — P2, P3, P9, plus the missing probe. Strongest evidence for: Horizon's 16.9% hard-task success and EvalMem's retrieval-failure findings. Strongest evidence against: retrieval optimisation can recover much of the missing evidence, while durable ledgers and deterministic schedulers can execute many duties without learned judgement. 
Orin Labs
+1

3. Slow semantic drift and misleading self-assessment — P5, P10. Strongest evidence for: Agent Market Arena's architecture-dependent trading behaviour and research showing that independent judges themselves struggle to localise long-horizon mistakes. Strongest evidence against: exposure, turnover, liquidity, attribution and factual inconsistencies are often independently computable, leaving a narrower semantic residual. 
arXiv
+1

Final research decision: Proceed with the delegation-world experiment. Keep System One training paused.

L2 and L4 should be treated as serious competitors, not deliberately weak baselines. If they solve the ten probes, that validates OrderGuard's harness architecture. If residual failures remain, train against those specific mechanisms—not against generic memory loss, context length, or failure cases that deterministic software already handles.

The defensible moat is reliable delegation. Whether some of that moat belongs in model weights remains an empirical question.