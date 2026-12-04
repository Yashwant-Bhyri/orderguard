# Packet 003: prior art. Do today's agents actually fail at long-horizon delegated money management, and does simple engineering fix it?

**Role:** senior research reviewer. Use web research. Cite sources (paper, repository or report, with a date) for every factual claim, and say plainly when something is your inference rather than a published result.

## Context
We're deciding whether a specialised model ("System One") is justified, or whether the problem is solved by a good harness plus a frontier model. Our plan is in the attached text below. In short:
- We'll build a simulated "delegation world": one agent manages paper accounts for 120–250 simulated days.
- A hidden owner gives vague, changing instructions.
- We plant ten probes: exclusion by meaning, a distant obligation, a promise kept, a casual remark against the signed mandate, slow drift, a stale thesis, a changed mind, bleed between accounts, an agent handover, and rationalisation in reports.
- Each probe is re-run up a ladder: bare harness, better prompt, a structured ledger with retrieval, self-check, then an independent frontier reviewer.

## Questions
1. **Documented long-horizon failures.** Which published benchmarks or studies measure agents degrading over long horizons or long contexts, in any domain, *with numbers*? We'd like failure rates by horizon length or context size, and the failure types. Examples to check, and correct us if any don't exist or we have them wrong: Vending-Bench, TheAgentCompany, τ-bench / τ²-bench, LongMemEval, MemoryAgentBench, "context rot" studies, and anything newer in 2026.
2. **Finance and trading agents specifically.** Which simulators or benchmarks put LLM agents in charge of portfolios over time, and what did they find about mandate adherence, drift, memory and honesty? Examples: TradingAgents, FinRL-Meta, InvestorBench, StockBench, LiveTradeBench, Agent Market Arena, and others in 2026.
3. **What engineering already fixes.** For each failure type (memory loss, context compilation, misunderstanding, policy not followed, rationalisation, bleed between sessions), what evidence is there that these work, and by how much?
   - structured memory or ledgers;
   - retrieval;
   - self-reflection or self-checks;
   - separate critic or monitor models (including chain-of-thought monitoring);
   - multi-agent oversight.
4. **Harness designs.** How do OpenCode, Codex, Hermes, Claude Code, T3 Code and similar handle long sessions: compaction, memory files, sub-agents? What failure modes of compaction are known?
5. **Where a specialised model has won.** Is there evidence that a small post-trained monitor or classifier beat a frontier model with good prompting, on accuracy, cost or latency? Guard models, process reward models and drift detectors count.
6. **Your judgement.**
   - Which of our ten probes do you expect current frontier agents to fail *after* a structured ledger and an independent reviewer are added?
   - Which do you expect to be solved by engineering alone?
   - What important failure is missing from our list?

## Output
- Sections 1–6. Tables where useful. At most about 2,500 words.
- End with a ranked list: the three failure types most likely to justify a specialised model, each with the strongest evidence for and against.
- Don't include anything from our private gold set. You haven't seen it, and that's intended.

---
*Attached (the relay agent pastes both below): docs/vision/PROBLEM_FIRST.md, and scout/SYNTHESIS.md (our cheap scouts' findings: verify the claims marked unverified, correct mistakes, and extend rather than repeat them).*
