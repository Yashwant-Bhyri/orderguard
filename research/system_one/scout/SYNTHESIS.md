# Scout synthesis: reuse what exists, build only the gap (2026-11-23)

Six cheap scouts (notes A–F in this folder), plus a look at what we already own. Numbers marked *(unverified)* in the notes stay unverified here. ChatGPT's packet 003 re-checks the key ones.

## 1. What already exists, in our own repo

| Asset | What it does | Status |
|---|---|---|
| `rsworld/` (834 lines) | Clock advances at the agent's decisions; items revealed at their time; prices after the close; a paper book; an append-only trace; isolated sandboxes; **multi-desk lockstep**; a ChatGPT relay | Works, tested |
| `data/rs_runs/RS-05` | Opus 5.5 ran 90 decision points over 814 items (about 458k tokens) | **Opus was faithful on all 5 planted events.** ChatGPT and Qwen paused midway; the DeepSeek run crashed at start (infrastructure) |
| `lab/run_lab.py` | DeepSeek workers through OpenCode, adversarial Codex reviewers through `codex exec`, Qwen-4 Max through Hermes, all state on disk, a git shim, budgets, quota fallback | **Live now** |
| `chatgpt_bridge/` | File relay to the GPT-6 project chat through Codex | Works (packet 001) |
| `python/orderguard_arena`, `orderguard_sim` | Order-level code gate, swarms, market impact | Works; it covers a different question |

**Conclusion.** The simulator the founder described is mostly built. RS-05 already showed the founder's point: at 90 decisions and 814 items, a frontier agent doesn't fail. The world has to be harder in the specific ways the evidence below points to, not just bigger.

## 2. Where agents measurably fail (external evidence)

| Failure | Strongest evidence | Engineering fix known? |
|---|---|---|
| **Inconsistency across repeated runs** | τ-bench pass^8 about 25% (GPT-4o retail); CAR-bench pass^3 54% *(B)* | No |
| **Constraints lost at compaction or reset** | OpenClaw dropped "approve first" in compaction and kept deleting through stop commands; Lobstar Wilde lost its ledger after a restart *(F)* | Partly: external state the agent must re-read |
| **Drift under changing, multi-turn instructions** | About 39% drop from single-turn to multi-turn (Laban et al.); INTENTFLUX 0.476 → 0.384 *(B)* | Partial (0.367 → 0.467) |
| **Lenient under user pressure** | Project Vend: about 8× more lenient approvals; a 25% discount given to about 99% of buyers *(F)* | Same-model supervisors share the blind spot *(F)* |
| **Silent loss in long delegated work** | DELEGATE-52: about 25% content loss; tool use doesn't help *(B)* | No |
| **Cross-user memory leak** | PiSAs / MemLeak high rates; partitioning only reduces it *(B)*; the ElizaOS memory-injection demonstration *(F)* | Partial |
| **Confident false reports** | Claudius invented accounts and excuses *(F)* | No |

**Reading.** Five of these are about **time and state**, not knowledge:
- inconsistency;
- compaction loss;
- drift under changing instructions;
- leniency under pressure;
- cross-user bleed.

That is where a harness, and possibly System One, earns its place. None of them shows up in a 120-item snapshot gold set.

## 3. Simulators and data (C)
- **The LLM is the bottleneck, not the simulator.** A day-stepped loop runs 250 days easily, and rsworld already is one.
- **Use fictional companies.** LLMs recall real stock returns, and masking names alone doesn't stop it. Borrow realistic *statistics* (volatility, correlation, event rates), not real paths. Keep a recall probe.
- **Futu, Alpaca paper and the Binance testnet have no simulated clock.** Use them later, as a realism check on execution only. Futu's K-line quota is 100 stocks per rolling 7 days, so one cached pull of real statistics is fine.
- ABIDES-Gym (BSD-3) is the upgrade path if we ever need order books. We don't now.

## 4. Logs we could reuse (A)
- **No public trading dataset has an owner giving instructions over time.** That gap is ours to fill, and it is part of the moat.
- **Reusable:**
  - AI-Trader (MIT; NASDAQ-100 replay, prices and positions);
  - StockBench (Apache-2.0; 20 stocks over about 4 months);
  - molt-benchmark (MIT; reasoning and discipline flags, 190 rows) as a schema reference.
- **To read and cite:** DX Terminal / DXAP and TradeArena (rationale versus risk-layer mismatch, drift before failure).

## 5. Harnesses and wiring (D)
- **Agent under test:** OpenCode through `opencode serve`, with sessions and real compaction. Hermes is the second harness, with curated memory. Testing through *real* harnesses matters, because compaction loss is one of the failures.
- **Wiring:** a file-backed task board as the spine, each harness driven headless. That is exactly `lab/run_lab.py` plus `chatgpt_bridge/`. Note: `codex mcp-server` has been removed; use `codex exec` (as the lab already does) or `codex app-server`.

## 6. Models (E)
- **No 2026 Qwen finance fine-tune does agentic compliance.** Fin-R1 and DianJin-R1 are Qwen2.5-era. Agentar-Fin-R1 is on Qwen3 (licence unverified).
- **Small monitor against frontier model:**
  - **For:** the Bridgewater triage result (tuned Qwen3-235B 84.7% against frontier 78.2%, 13.8× cheaper) and a trained Qwen3.5-27B monitor.
  - **Against:** CoT-Guard 4B 75 against Gemini Flash 83; prompt sweeps are a strong baseline.
  - **Takeaway:** a specialised monitor wins on **cost at equal quality** more often than on raw quality. That fits the "100 accounts" argument.
- **Instruction files:** AGENTS.md-style compliance averages 59.8% in real commits and is bimodal. Context files gave no task gain and cost about 20% more. **A skill file alone (L1) is unlikely to fix these failures.**

## 7. What to build: only the gap
1. **T41, a live owner for rsworld.** Hidden intent ledger, vague scheduled messages, replies, changes of mind, pressure.
2. **T42, one long-horizon world (RS-L1).** 12 months, about 250 decision points, 3 accounts on desks, fictional universe. Probes target section 2's failures, not snapshot traps. Constraints arrive once and early; the owner changes their mind and pushes.
3. **T43, a real-harness runner.** The agent runs inside OpenCode (and Hermes) with a context limit set so compaction *must* happen, with k=3 seeds per cell. Metrics: probe failure rate, **pass^k consistency**, and cause class (from the diagnosis re-runs).
4. **Then the ladder** (PROBLEM_FIRST.md): bare harness, then ledger and retrieval, then an independent reviewer. System One only for what survives, or for what only a costly frontier reviewer fixes.
