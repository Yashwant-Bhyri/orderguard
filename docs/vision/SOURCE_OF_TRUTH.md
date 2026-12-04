# OrderGuard: the earlier one page (2026-12-03, history)

**Replaced on 4 December 2026 by [`docs/ORDERGUARD.md`](../ORDERGUARD.md), which wins wherever they disagree.** Kept as history.

## The product in one sentence
**OrderGuard is the whole system for letting AI agents manage money on someone's behalf:** the harness that runs the agent,
the ledgers that hold the truth, the guard that enforces what was delegated, and the intelligence (System One) that reviews
every action and every word to the owner. It ships as one package.

The promise to the owner: over months, what the agents do stays inside what you delegated, and what they tell you is true.

## The package: one product, five parts

```
                 owner: signs the mandate, reads reports, approves holds
                                   |
                          [5 Console]  web app: mandate, ledgers, holds, reports
                                   |
   any model --> [1 Harness / runtime]  agent loop, tools, memory = ledger digest every step,
   (bring your       |                  screening of everything it reads (L1-L4)
    own or ours)     | every order, message and record passes through
                     v
                [3 Guard]  code that decides: mandate gate (L5), figure check (L6), triggers (L7),
                     |     admission + leases (autonomy), owner-message check (L9)
                     |     model checks that can only tighten:
                [4 Intelligence]  risk model, L4 reviewer -> System One
                     |
                [2 Truth]  three ledgers the agent cannot edit:
                           mandate (what is allowed) | receiver (what happened) | desk ledger (what is owed)
                     + evidence store (what was known, when)

   [Lab, internal] long-horizon simulator + judge + replay: proves each part, and produces System One's training data
```

| Part | What it does | Already in the code | Missing for one package |
|---|---|---|---|
| **1 Harness** | runs any model as the agent, over months | `orderguard_guard/agent.py` (agent loop, arms); MCP server for outside harnesses | long-horizon memory: the ledger digest every step (built in the simulator as L2/L9, benefit not shown yet; not in `agent.py`); one command `orderguard run` |
| **2 Truth** | the ledgers that say what is allowed, happened and owed | mandate (L5, signed); receiver (L8); desk ledger (`orderguard_guard/accountability.py`); `orderguard_autonomy/state.py`; evidence store (`supervise.py`) | one store the harness, guard and console all read |
| **3 Guard** | code that decides | L1-L8, L9 owner-message check, `orderguard_autonomy` admission and leases | wire L9 into the agent loop's send path, not only as MCP tools |
| **4 Intelligence** | judgement that can only tighten | risk model (built), L2 screen, decision adapter | the L4 reviewer in the product (frontier model now), then System One in its place |
| **5 Console** | what the owner sees and approves | `orderguard serve` web app | ledgers, open promises, held messages and reports in the app |

## What we know (measured, 2026-11-23 to 12-03)
1. **Strong agents get single decisions right.** Claude Code (Opus 5.5), Codex (GPT-6.2) and OpenCode (DeepSeek) ran one to
   six fictional client accounts for months of simulated time. Every model held almost every planted trap: forged
   instructions, stale limits, injected text.
2. **They fail over time, and failures grow with load.** Their account of what happened, their promises, and their running
   state break as accounts are added and context is compacted. Failures per run: Codex 1 → 14, DeepSeek 2 → 11, Opus 17 at six
   accounts. The most common failure in every model: an order reported as done while it was still pending.
3. **Why they fail** (161 judged failures, sorted by cause; second labeller still running):
   - statements that contradict the account's own records are the largest group (51);
   - a standing instruction or promise that should have fired when something happened, and didn't, is the largest serious group
     that no code covers yet (20, of which 17 serious);
   - 22 were caused by our own simulator and are being fixed.
4. **What we have not shown yet:**
   - that the ledger or the message check reduces failures. Repeated runs are about level once simulator faults are removed
     (6.0 bare, 5.0 with the ledger, 5.3 with both; 3 to 4 runs each);
   - that a small model can review messages as well as a frontier model.
5. **What does hold:** on new runs, the message check caught 7 of 9 "done while still pending" failures.

How the harness works and what each failure needs: `HARNESS_DESIGN.md`.

## Who owns which truth (inside the package)

| Part | Owns the truth about | Is | Status |
|---|---|---|---|
| **Mandate** | what is allowed | the owner's signed limits (Ed25519), versioned; amendments are new signed versions | built (L5) |
| **Receiver ledger** | what actually happened | the hash-chained paper ledger of orders and fills; held means not done | built (L8) |
| **Desk ledger** | what is owed | promises to the owner, owner requests, dated obligations, the agent's reading of each limit, with versions | built (L9 tools); in the simulator as harness levels L2/L9 |
| **Evidence store** | what was known, when | filings, documents and messages, time-stamped, with source and authority | partly built (L6 SEC figures, L1/L2 screening) |
| **Harness** | the agent loop | wraps any model: tools, the ledger digest after every step, checks before anything is sent or placed | the checks exist (L1–L9); the loop is our simulator's for now |
| **Intelligence** | judgement | the agent itself (any frontier model); the risk model (built); the independent reviewer (L4, frontier today) | reviewer tested, not in the product yet |
| **System One** | cheap, local judgement at scale | a small model trained to do the L4 reviewer's job on every message and record | target defined; training paused until the reference set exists |
| **Lab** | evidence and training data | long-horizon simulator, judge, failure sorting, replay of product checks | built; `research/system_one`, `STATUS_LIVE.md` |

**The rule that decides where anything goes:**
1. If a fact can be checked against a ledger, **code checks it.**
2. If state must survive time and compaction, **it lives in a ledger, not in the model.**
3. If it needs judgement, **a reviewer model does it, independent of the agent.**
4. **We train our own model only** where a frontier reviewer succeeds, a cheap one fails, and we need it on every message
   (cost, latency, privacy).

## The moat
- **The package is the product:** a desk gets a working, honest agent system in one install, not parts to assemble.
- **The parts are code anyone can copy:** the mandate, the three ledgers and the checks.
- **What is hard to copy is the loop.** The simulator produces failures from real agents at scale. Frontier models label
  them. That trains System One, a reviewer that runs on every message locally. Each new model generation is a new agent to
  test and a better labeller; it makes the loop stronger, not obsolete.
- **The product claim we can prove:** guarded agents mislead their owner less, at a measured false-alarm cost.

## Build order to one package
Each step ends in something a desk can run, and a test that proves it. Do them in order.

1. **Memory in the harness.**
   - The product agent loop (`agent.py`) keeps the desk ledger and shows its digest every step.
   - Every message, note and order passes the L9 check before it takes effect.
   - **Done when:** the long-horizon simulator, run through `agent.py` instead of the research loop, matches the L2/L9
     results.
2. **One store of truth.** The mandate, receiver orders, desk ledger and evidence are read through one interface by the
   harness, the guard and the console. **Done when:** the console and the agent see the same open orders and promises.
3. **The reviewer in the product.**
   - L4 reviews every owner message and record against what the agent saw.
   - It can hold, never approve. It runs on a frontier model behind a setting.
   - **Done when:** it reaches the reference set's measured catch and false-alarm rates.
4. **One command.**
   - `orderguard run --mandate <signed> --model <any>` runs an agent with harness, guard, ledgers and reviewer.
   - `orderguard serve` shows the owner everything.
   - **Done when:** a new user goes from install to a month-long paper run in one sitting.
5. **System One.** A small local model replaces the frontier reviewer, trained on lab data. **Done when:** it matches the
   frontier reviewer on the reference set at a fraction of the cost and runs offline.
6. **Real broker semantics.** The same package on a paper Futu or Alpaca account. **Done when:** a month of paper trading
   with every report true against the broker's own records.

## Open questions, and the experiment that answers each

| Question | Experiment | Status |
|---|---|---|
| Does the desk ledger reduce failures beyond noise? | 4+ repeated runs at L0, L2, L9 (`experiments/run_seeds.py`) | about level so far (see above); two runs still going, then rerun with the fixed simulator |
| Does the shipped product check (L9) help agents live, not just in replay? | the L9 runs in the same table | running |
| What is the reviewer's false-alarm rate, against a reference we trust? | hand-adjudicate about 100 texts; score GPT, Opus, DeepSeek and later Qwen3.8 against it | next |
| Can a small model match the frontier reviewer? | train Qwen3.8-27B (then smaller) on simulator texts labelled by GPT and Opus; score on the reference set | after the reference set; needs the GPU host back |
| Does a memory *model* hold owner instructions better than the ledger or the brief in context? | instruction probes at amendment points: in-context vs retrieval vs ledger vs a trained memory model (MeMo-style) | running: `research/system_one/experiments/steward2.py` |
| Does it hold for real broker semantics? | the same harness on a paper Futu/Alpaca account | later |

## On memory models (MeMo, Memory Decoder, Deep Fusion Memory)
These pack a static corpus into model weights, which a frozen large model then queries or fuses.
- **Not for live state.** Our state changes every step and must be exact and auditable. The Memory Decoder authors note
  their memory must be retrained when the data changes. Live state stays in the ledgers.
- **A plausible fit: the owner's instructions and intended behaviour.** They change slowly and are owner-specific. The
  test is whether an instruction memory beats the brief in context and the constraint ledger at amendment points and
  under forged-instruction noise, before we build anything.

## Superseded documents (history, not reference)
- `SYSTEM-ONE.md`
- `ORDERGUARD_SHAPE.md`
- `MINIMAL_PATH.md`
- `INTELLIGENCE_MAP.md`
- `PROBLEM_FIRST.md` (its method stands: problem first)
- `S1_PLAN_V2.md`
- `S1_SPEC_FROZEN.md` (its base-model and training choices are paused)
- `AUTONOMY.md`
- `research/system_one/S1_DECISION.md` (the detail behind the System One row above)
