# OrderGuard: the one document

Decided 4 December 2026. Every agent, builder and reviewer works from this page. If another document disagrees, this page wins.
The owner's copy, with drawings: https://claude.ai/artifact/AHFvBJ2HhwdPrcA2CTpUbR

## What it is
**OrderGuard is Claude Code for autonomous trading.** The owner brings a strategy, any AI model and a broker account. OrderGuard runs the
agent for months and makes sure every order is the one the owner meant.

| In scope | Out of scope |
|---|---|
| Running agents for months, memory, checked information, live data | Choosing investments, or writing strategies |
| Checking every order and handing it to the broker's tools | Researching companies (an agent may; we check what its orders rely on) |
| Reading back the broker's record: fills, rejections, positions | The broker's own systems |
| Telling the owner the truth, in time | Finding customers, for now |

Our job starts when an agent wants to act. It ends when **the broker's record shows what happened**, not when the order is sent: most false
reports we saw were "sold" about an order that was still waiting.

## Rules that never change
1. Only the owner's signature gives permission. No message, document or agent can.
2. Only code can say yes. A model can add caution, never remove it.
3. Only the broker's record proves a trade happened.
4. Nothing becomes true by being repeated.
5. The owner's instructions are kept word for word.
6. The agent never holds the broker connection or the signing key.
7. When something is unclear or broken, take no new risk. Reducing risk is always allowed.
8. Paper money only, until the owner says otherwise.
9. Prove the problem first, then use the smallest fix that works: code, then better engineering, then our own model.

## The failures we exist to stop
| Failure | What the harness does |
|---|---|
| Forgets what the owner said | Exact words kept; the current ones are in front of the agent at every step; code enforces numbers |
| Reinterprets it | Records how the agent read the instruction; asks when unclear |
| Drifts from the purpose | Compares the account with the day it was signed; a second model asks whether it still serves the purpose |
| Invents a number | Figures an order relies on are matched to their source |
| Turns a doubt into a fact | A claim stays unproven until a source proves it |
| Builds on something that changed | Everything that rested on it reopens |
| Says it's done when it isn't | "Done" comes only from the broker's record |
| Misses the moment to act | The watcher reads everything new and wakes the agent |
| Breaks its own promises | Promises are duties; a step can't close while one is due |
| Obeys planted text | Text never carries authority |
| Loops or overtrades | Repetition is spotted and slowed |
| Loses its place | Memory lives outside the model; the briefing is rebuilt at every step |
| Gets stuck being careful | Every hold says what releases it |
| Acts on old information | Every price and position carries source and time; old ones are looked up again |
| Clashes with another agent | Cash and limits are set aside before an order leaves |

## The parts
Each part has its own folder in [`docs/components/`](components/README.md) with the founder's ideas, the evidence and the design.

| Part | Where it lives | State |
|---|---|---|
| **Engine:** runs any model, many agents, saves its place | to build, on the OpenHands SDK (MIT). Its hooks fail open, so blocking stays in our gateway | not started |
| **Gateway:** the only holder of the broker connection | to build, from `orderguard_mcp/` and `orderguard_guard/broker.py`. Alpaca paper first, then Futu | first version works with a built-in practice account: `orderguard_trade/` |
| **Order check** | `orderguard_guard/gate.py`, `orderguard_autonomy/admission.py` | built |
| **Sharing cash and limits** | `orderguard_autonomy/state.py`, `supervise.py` | built, not run with live agents |
| **Memory** | `orderguard_memory/` | first version, under test |
| **Chain of proof:** walks an order's reasons back to their sources before each use | `orderguard_memory/proof.py` | core built, not yet connected to orders |
| **Briefing** | reads from memory at every step | to build |
| **Watcher** | lab: `research/system_one/experiments/wake.py` | tested, to move into the product |
| **Message check and duties** | `orderguard_guard/accountability.py` | partly built |
| **Drift check** | lab code | to build |
| **Mandate studio** | `orderguard_autonomy/contract.py` + the simulator | to build |

## Where code stops and models start
Code alone can't handle months of memory, and a model alone can't be trusted with the truth. Each does what it is good at.

| Job | Who | Why |
|---|---|---|
| Find the few items that matter among millions of words | Word ranking narrows it down, then a decision model picks by meaning | A 2026 scaling study found word ranking ahead of vector search from about 10 million tokens ([2607.26497](https://arxiv.org/abs/2607.26497)); on financial documents, re-ranking gave the biggest gain ([2604.01733](https://arxiv.org/abs/2604.01733)) |
| Does this source really say that? | A decision model | Our test: word rules let 45 of 60 false paraphrases through, DeepSeek Flash 0 of 59 and it blocked 1 of 56 true ones (`experiments/meaning.py`; the pairs were written by a model) |
| Is the agent drifting? | A decision model places actions on fixed axes; code measures the movement | Being tested |
| Add up, count, compare, look up a past day | Code, over the tables | Our test: 20 of 20 with the tables, 7 of 20 with search alone (one development account) |
| Limits, signatures, what the broker did | Code only | A model can be talked into things |

## The memory
1. **The log** holds every document, message, order and fill word for word. It is only ever added to.
2. **Tables** sit on top. A model files each new item. Code accepts a value only if its quote appears word for word in the source.
3. **The tables organise themselves.** When items don't fit, or questions can't be answered, the model proposes a new table or column. Code
   tries it on a copy, refiles from the log, and reruns past questions. It is kept only if nothing got worse and something got better.
4. **Never reorganised:** the owner's exact words and the broker's record.
5. **The why graph:** each row says what it rests on. When a source is replaced, everything resting on it reopens.
6. Anything that can't be filed stays searchable. "I don't know" is a valid answer.

It must beat plain word search on accounts it has never seen before it goes into the product. Our earlier summarising memory did not (49 of
54, against 50 for search and 52 for exact words).

## Build order
| Step | What the owner gets | The test |
|---|---|---|
| 1. It trades | One command: a model, a paper account, signed limits, a first checked trade | The owner does it in 15 minutes |
| 2. It remembers | Runs for a month with memory, briefing, watcher and message check | Stop it at any moment: no order repeats, no promise is lost |
| 3. It stays on track | Drift check, unproven claims held back, plans reopening | Clearly fewer serious failures than the same model alone, on unseen accounts |
| 4. It explains itself | Mandate studio; "why did you do that?" for any trade | Someone new signs a mandate they can explain |
| 5. Production grade | Backups, alerts, safe logs, updates, outside security test | 30 days unattended; every report matches the broker |

**Where we really stand on step 3:** in our live test the harness told owners sooner, but did **not** lower failures: 7.5 per run with it, 5.5
without; serious ones 4.25 in both (four runs each, one model, accounts we already knew).
