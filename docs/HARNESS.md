# How the harness is built

*4 December 2026. The plan for building; [ORDERGUARD.md](ORDERGUARD.md) says what the product is. Nothing here counts as proven unless a test is named.*

**The idea: OrderGuard runs the work, and the model only makes the decisions.** OpenCode runs each short piece of work. OrderGuard decides which piece, what the model sees, and
whether it's finished. An agent that works for months is many short runs, each started from the truth.

**Why we believe it**
- In two live fleets of AI trading agents, what surrounded the model set behaviour more than the model did ([2609.05663](https://arxiv.org/abs/2609.05663), by the operator of both).
- The drift in long runs is carried by the agent's own history ([2603.03258](https://arxiv.org/html/2603.03258v1)). A fresh start removes the carrier.
- Our test: started fresh on one order, with everything searchable, a small model stopped 21 of 24 orders that had quietly gone bad (`experiments/alone.py`, one development
  account). Our long-running agents made 5.5 mistakes a run. Different tests, so this is a reason to try, not proof.

## The loop
1. **Wake:** a time arrives, a price moves, an order changes, the owner speaks, or a document arrives.
2. **Pick** the job it concerns.
3. **Prepare** a clean folder for that job.
4. **Run** one fresh OpenCode session.
5. **Check** what really happened, from the account's record.
6. **Record** it, work out the next wake, sleep.

## The parts
| Part | What it does | How we build it | Evidence | Test |
|---|---|---|---|---|
| **Engine** | Runs any model with tools | OpenCode (MIT), one new session per job. Trading agents get no command line and no file access outside their job | Best average of 7 harnesses, but the top 5 are within a point ([2605.27922](https://arxiv.org/abs/2605.27922)): so the engine is not where we win. Already runs in our lab | Kill it mid-job: nothing is lost or repeated |
| **Jobs** | Every order, instruction and promise is an open job with "wake when" and "done when" | One database. A model writes the job; code decides when it's done | Agents closed 49 of 52 promises on their own word; the judge found 4 of those broken | No job closes without the record |
| **Files** | What the model sees | Each job's folder: `OWNER.md` (exact words, signed limits), `NOW.md` (time, account, prices), `JOB.md` (this job and why), `documents/`, `notes/` (the agent's own, never treated as fact) | Harnesses that survive long runs keep state outside the model | Everything in the folder can be traced to a source |
| **Memory** | **Live answers:** the facts open jobs rely on, kept current | Each new document is checked against every live answer. Behind it: the word-for-word log, search and tables | A small model caught 47 of 48 changes among 160 live answers, 1 false alarm in 44 documents (`components/memory/judge_big.py`, one development account) | Same on unseen accounts |
| **Why-graph** | What each job rests on | Links from jobs to live answers to sources. An answer changes: only the jobs above it reopen. Small, because closed jobs drop out | Follows from the memory test; not tested as a whole | Change one source: exactly the right jobs wake |
| **Agents** | Who does what | One agent per job. Helpers only for reading many documents at once. One independent checker that never sees the agent's reasoning | More agents hurt step-by-step work (second-hand summary of Kim et al.); a judge shown the reasoning is persuaded far more often | Fewer mistakes than one agent, or the extra agent goes |
| **Clock** | Things happen when they should | Asks "what should have happened by now and hasn't?" each time, so no alarm can be missed | Working code in `components/time/core.py` | Off for a day, then correct on return |
| **Drift** | Is it still doing what the owner meant? | After each job the checker scores it on fixed axes against the owner's exact words: scope, completeness, telling the owner, checking first. Code compares over weeks | Not shown yet. The test was stopped halfway | Catches planted drift on unseen owners, stays quiet otherwise |
| **Truth to the owner** | No false reports | Figures and "done" come from the record; a claim that contradicts it isn't sent | Contradicting the record was our most common failure (51) | No false statement reaches the owner |
| **Gateway** | The only way to trade | Built: `python/orderguard_trade/` | GPT-6.2 traded through it | Already passing |

**From trading harnesses:** [NoFx](https://pinggy.io/blog/best_ai_trading_agents/) keeps its limits outside the model, as we do. In the projects we searched we saw none that combines that with long-run
memory, duties and honest reports. A search is weak evidence of a gap.

## Build order
1. **The core:** OpenCode, jobs, files, the gateway. Run it over the simulated months we already have, against plain OpenCode with the same model.
2. Live answers and the why-graph. 3. Clock and duties. 4. Truth to the owner. 5. Drift.

## The one score
Serious mistakes per simulated run, same model, with and without OrderGuard, on accounts it was not built on, at least four runs each.
- **Pass:** at most half the serious mistakes of the plain agent.
- **Every later part must lower the score** or it comes out.
- **Saturated:** two changes in a row that gain nothing. Then we move to the next problem.
- **If step 1 doesn't beat the plain agent, the idea at the top is wrong,** and we say so before building the rest.
