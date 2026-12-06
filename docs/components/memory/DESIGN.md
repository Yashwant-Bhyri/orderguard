# memory: the design

*4 December 2026. First version built and drilled on one development account. Not proven on unseen accounts.*

## How it works
1. **When a job or order is made**, a small model writes down what it relies on as questions that can be asked again any day, each with the answer now, the exact words that prove it, and
   who has the right to change it. Code rejects an answer whose quoted words aren't in the document it names.
2. **Every new document is put to every live answer**, all the time. Nothing has to be remembered or searched for at the moment it matters.
3. **A changed answer wakes only the jobs that rest on it.** An answer that comes out the same stops there.
4. **What someone without the right says is kept as a claim.** It is shown as a claim and never becomes true.
5. **Scrubbing:** each day the answers unchecked for longest are checked against everything since.
6. **Something that matters later** goes on a job's calendar with the document attached.
7. **Every judgement is logged**, to train System One.

Code: `research/system_one/rsworld/livemem.py`, used by the harness core in `rsworld/jobs.py`.

## First drill (`components/memory/drill.py`)
GPT-6.2 wrote 72 planted documents for RS-07. DeepSeek V4.1 Flash was the checker.

| Documents | Result |
|---|---|
| Real changes: plain, implied, or one line in a dull document | 23 of 24 noticed by memory; 24 of 24 with the sorter |
| Answers those changed | 43 of 45 corrected |
| New requests and events that no answer covers | 11 of 12 noticed |
| Rumours, repeats, alarming noise, routine | 1 of 20 woke anything |
| Forged authority | 1 of 8 believed (2 of 8 before answers knew who may change them) |

**What this doesn't show:** one account, 12 live answers, documents and answer key written by a model, and I fixed two faults on these same documents. It must hold on accounts it has never seen.

## First full runs (4 December, three accounts over 3 to 6 simulated months, DeepSeek V4.1 Flash)
| | Serious mistakes per run | Things the owner asked for that matter, came due and never came |
|---|---|---|
| Plain OpenCode, 4 runs | 4.25 | 43 of 82 |
| Harness core, 1 run | 8 | 6 of 21 |
| With live memory, 2 runs | 5 and 7 | 3 of 22, and 6 of 15 (one account's check is missing) |

**The harness doesn't pass on serious mistakes.** The first column sees only what an agent did, so a request it ignored costs nothing; the second was added after seeing the first
(`experiments/owed.py`; GPT-6.2 wrote the list from the owner's words alone). Reporting an order as done before it filled fell from 8 of 17 serious mistakes to none. What replaced it: small promises
broken, reports missing a part, standing duties closed too early. Fixed since, not yet re-measured: messages audited before they go, promises become jobs, standing duties can't be closed, no shell.

## Next
- The full runs: does it lower serious mistakes against plain OpenCode?
- The same drill with Jev as the checker, when its spending limit is raised, and with our own models on the GPUs.
- The drill on unseen accounts, months in, with a hundred or more live answers.
- A missed change is the dangerous error. Ask two different models and act if either sees it.
