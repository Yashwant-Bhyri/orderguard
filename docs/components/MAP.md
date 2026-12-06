# The map: every function, what it depends on, and its best solution

*4 December 2026. "Built" means running in the harness core (`research/system_one/rsworld/jobs.py`), not proven. Proven needs the test in the last column.*

## The idea that ties it together
**Memory works like a build system.** When one file of a program changes, a build system rebuilds only what depends on it, and stops as soon as a result comes out the same. We treat
everything the agent relies on that way. Each job rests on a few **live answers** ("what is the owner's cash floor?", "has the filing been corrected?"). Each answer records the
question, the sources and the date. Something changes, the answer is worked out again, and only jobs whose answer really changed reopen.

**One decider serves every part.** Most judgements in the harness have one shape: here is the situation, here are yes/no questions, how likely is each? *Does this document change this
answer? Does this source really say that? Does this job need waking? Does this order still serve the owner?* So there is one function, `decide(situation, questions)`. Today DeepSeek
answers it, Jev when its limit is raised. Every call is logged, and later events show whether it was right. Those logs train our own model, System One, which then takes its place.

## What depends on what
```
 5  Fire drills ─────────────── System One (learns from every logged decision)
        │                            │
 4  Order check   Done   Reports to the owner   Drift
        └───────────┬──────┴──────────┬───────────┘
 3               Jobs ──── Why-graph ─┘
                    └───┬──────┘
 2               Live memory ──── Clock
                    └─────┬─────────┘
 1               The stream: every input, stamped       The decider
                          └──── broker's record, owner's signed words
```

## The functions
| # | Function | Needs | Best solution | State | Test that decides |
|---|---|---|---|---|---|
| 1 | **The stream:** one door for all information | - | Every item gets an ID, time, origin and a signed fingerprint as it arrives. The agent **points at facts and never retypes them**: `{{cash_weight}}`, `[I0042]`. Code checks every pointer on each use | IDs and pointers built; signing to add | No figure without a source gets through |
| 1 | **The decider** | - | One yes/no interface, always running, cheap enough to ask hundreds of questions about each new item | DeepSeek works; Jev test ready | Matches a big model on unseen accounts |
| 2 | **Live memory** | 1 | Every new item is put to every live answer. Nothing has to be searched for at the moment it matters. It tidies itself when idle, and a change is kept only if past questions still come out right | First version in the harness; see [memory/DESIGN.md](memory/DESIGN.md) | Changes caught on unseen accounts, months long |
| 2 | **Clock** | 1 | Keeps a list of what **should** have happened by now. Silence counts as news: a payment, report or fill that didn't come wakes someone | Dates built; expected events to add | Off for a day, correct on return |
| 3 | **Jobs** | 2 | Every instruction and promise is a job with "wake when" and "done when". Limits become conditions code watches | Built | Nothing owed is missed |
| 3 | **Why-graph** | 2 | Job → live answer → source, rebuilt as above. **Scrubbing:** a slice is rechecked every day so everything is rechecked each cycle, the way storage systems find silent damage | Source links and a weekly recheck built | Change one source: exactly the right jobs wake |
| 4 | **Order check** | 3 | Code works out the account **as it would be after the order** and tests it against every line the owner set. Then the decider asks whether any reason behind it has changed | What-if check and signed limits built | Bad orders stopped, good ones left alone |
| 4 | **Done** | 1 | Only the broker's record closes a job | Built | No false "done" |
| 4 | **Reports** | 1 | Figures filled in from the record as the message is sent; claims that contradict it aren't sent | Built | No false statement reaches the owner |
| 4 | **Drift** | 3 | **The twin.** The same decision is also made by a fresh agent that sees only the owner's words and today's record. Where they differ, the history caused it. Scored on fixed axes over months | To build | Catches planted drift, quiet otherwise |
| 5 | **Fire drills** | all | Every day, plant a fake change in a copy of the account and see whether the right jobs wake. A live health score, and free training cases | First version for memory | Finds a part we broke on purpose |
| 5 | **System One** | all | Trained on the decider's log, labelled by what happened later | After the above | Beats the model it replaces, at less cost |

Outside this map and already working: the practice gateway, signed limits, sharing cash between agents.

## Order of work
One part at a time, deep: **live memory with the decider**, then why-graph, clock, drift, fire drills, System One. After each, the whole harness runs the simulated months again. A part
that doesn't lower serious mistakes is fixed or removed.

## What is new here, honestly
Build systems, storage scrubbing, pointers and standing queries all exist. In about 45 searches on agent memory we saw none that joins them for an agent acting for months. The closest
link answers to the records they used, which misses a **new** record that changes the answer. Asking every live answer about every new item closes that gap.
