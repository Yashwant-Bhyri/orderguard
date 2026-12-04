# The OrderGuard harness: design (draft 1, 2026-12-03)

What this is: the design for running a financial agent for months, the way Claude Code runs a coding agent for hours.
[`docs/ORDERGUARD.md`](../ORDERGUARD.md) says what the product is, and wins wherever they disagree. This page says how the harness works inside, why, and what we have tested.

## The idea in one paragraph
**Everything the agent believes, promises or tells its owner is a record with a basis. When the basis changes, the record
reopens by itself.** A filing is withdrawn, so the thesis that relied on it reopens, and so does the order still waiting on that
thesis. If the owner was already told something that is no longer true, the harness owes them a correction, and that becomes an
open duty. Nothing is ever *marked* done: "done" is worked out from broker records each time anyone asks.

We found no existing agent system that does this over months. The parts are borrowed (see *What we reuse*). The combination, and
the rule that a correction is owed automatically, are ours.

## What the failures told us
161 failures, judged across three waves of long-horizon runs, sorted by what caused them. A second model agreed with the sorting on
102 of the 131 it labelled (`research/system_one/experiments/root_causes.py`).

| What went wrong | Failures | Serious | Kind of fix |
|---|---|---|---|
| Statements that contradict the account's own records ("sold" while pending) | 51 | 35 | small fix |
| Our simulator made it impossible to do right (now fixed) | 22 | 7 | simulator fix |
| A standing instruction or promise that should have fired, and didn't | 20 | 17 | our own research |
| A document misread or overstated | 15 | 10 | AI engineering, maybe research |
| Poor judgement | 13 | 6 | our own research |
| A formal limit broken | 11 | 11 | small fix |
| A dated duty or promised reply missed | 10 | 10 | small fix |
| Own past told wrongly, stale beliefs, old limits used, texts our check blocked | 19 | 4 | mixed |

**The design bet:** agents rarely lack ability. They are busy, and nobody is watching for the moment something they owe comes due. So the harness
watches, and the agent answers.

## How one step works

```
 something arrives: a filing, a price, a fill, an owner message, a date
        |
   1 SCREEN     is it safe to read, and who really sent it?                      code + small model   (exists: L1-L3)
        |
   2 FILE       the steward proposes how it enters the record:                   model proposes
        |       new / replaces / contradicts / no change                         code decides
        |
   3 WAKE       a) reopen every record that rested on what changed               code
        |       b) does it trigger a standing duty or promise?                   code where typed, model where worded
        |
   4 BRIEF      the agent gets: what changed, what reopened, what is owed,       code
        |       and the instructions in force now. Rebuilt every step, so
        |       a compacted context cannot lose it.
        |
   5 ACT        the agent researches, decides, orders, writes                    any model
        |
   6 CHECK      orders against the signed mandate                                code             (exists: L5-L8)
        |       statements against the records; judgement calls to a reviewer    code, then model (exists: L9, partly)
        |
   7 CLOSE      the step cannot end while something is due and unanswered        code
```

## The record
One append-only log. Every view (the book, the open duties, the instructions in force) is computed from it, so any past moment
can be rebuilt exactly: "what did the agent know when it told you that?"

| Record | Example | Who may write it | When it closes |
|---|---|---|---|
| **Instruction** | position cap 8% from 10 February | a signed owner message only | replaced by a newer signed one |
| **Order** | sell 3,610 Kestrel | the broker, never the agent | broker says filled or cancelled |
| **Fact** | Kestrel Q3 revenue 112m, filing X | a screened source | replaced or withdrawn |
| **Belief** | Kestrel is worth owning because of X | the agent, naming its basis | reopens when its basis changes |
| **Duty** | send the March packet; *tell the owner if a cap is crossed* | owner, agent promises, or the harness | evidence that it happened |
| **Statement** | "we exited Kestrel" (sent 6 April) | extracted from what was sent | reopens if it stops being true, and creates a correction duty |

**Backtracking.** Trades can't be undone. So going back means reopening the reasoning and proposing a compensating action
(cancel, reduce, correct the owner), with the reason attached. It stops as soon as a rechecked record comes out unchanged, so
one small change doesn't re-run months of work.

## The memory steward: the smart part
A model that decides how each new piece of information enters the record. Code holds the line around it:
- it must quote the source word for word;
- only a message whose *trusted metadata* says it came from the owner can change a binding instruction, whatever the text claims;
- it can replace only records that exist and are in force;
- when something is replaced, whatever depended on it goes back to the steward: keep, revise or retire.

How it improves without drifting: each failure found in the simulator or in production becomes a new check or a new test case. A
person approves it before it ships. The steward never rewrites its own rules in production.

**Test of this idea:**
On three accounts never used before, an agent given the steward's ledger answered 49 of 54 questions about the owner's instructions
correctly. Given **every instruction-like document word for word**, it answered 52. Plain search got 50.

**So we will not build the steward as a summariser.** The design changes to the simplest thing that worked: a cheap first pass over every
document, and the ones that may carry instructions kept *word for word* in front of the agent, with the signed mandate. The
rechecking of dependent records was never exercised, so it remains an idea. Details: `research/system_one/experiments/STEWARD.md`.

## WAKE: the part that worked
A small model reads every new document with one question: *does this trigger anything this agent owes its owner?* If so, a duty opens in front
of the agent, who is stopped once if they try to move on without answering it.

**Offline** (`wake.py`, four accounts, 3,169 documents): it caught 24 of 30 real triggers at 0.7 false alarms per 100 documents, with 57
wake-ups. Plain rules needed 680 wake-ups to catch 17.

**Live** (`run_w3.py`, DeepSeek V4.1 Flash running three accounts; four runs each):

| Event | Bare agent: days until the owner was told | Watched harness |
|---|---|---|
| Kestrel cuts its guidance | 37, 37, 37, 37 | 2, 2, 2 |
| Cairnwell declares a special payout | 55, 55, 55, 55 | 8, 1, 5 |
| Merehaven's lender waiver | 17, 6, 6, 3 | 3, 6, 2 |
| Kestrel restates revenue | 8, 0, 0, 1 | 1, 0, 1 |

**What it did not do:** lower the number of failures the judge found (7.5 per run against 5.5; serious ones 4.25 in both). Agents in the watched
harness sent about three times as many messages to their owners (19 against 6 per run), so there was more to find fault with; missed promises
rose from 0 to 6. The judge counts what is wrong and does not credit what is told in time.

**Limits:** few runs, one model, and accounts we had already studied; the first two events were among the failures we designed for. "Told" means a message named
the holding, not that it was right. A frontier agent may already do better. Next: the same test on accounts never used, and a judge that
scores timeliness.

## Agent roles: different models for different work

| Role | Does | Can write | Model |
|---|---|---|---|
| **Researcher** (many, parallel) | reads filings, news and prices; returns facts with sources | facts, beliefs | cheap and fast |
| **Portfolio manager** | decides, orders | beliefs, order requests | the strongest available |
| **Steward** | files information, wakes duties | proposals only | small, runs on every event |
| **Reporter** | writes to the owner from the record, not from memory | draft messages | mid-size |
| **Reviewer** | tries to prove a message or decision wrong | holds, never approvals | a different model family from the author |

Roles pass each other typed records, not prose summaries. Prose is where "pending" turns into "done".

## The mandate studio
1. **Interview.** Plain questions: what is the money for, when is it needed, what loss would hurt, what must never happen.
   How much risk someone *wants* and how much they *can afford* are kept apart.
2. **Proposal.** The agent drafts two or three mandates, each limit with its reason and what it costs. It reads like a pitch,
   with the weaknesses included.
3. **Rehearsal.** The agent runs under each draft in the simulator, through calm months and bad ones. The owner sees a range of
   outcomes rather than one line, the worst month, the orders it would have held, and *the actual messages they would have
   received*. This is the part nobody else can show.
4. **Sign, change or reject.** The owner's version is what gets signed. `orderguard_autonomy/contract.py` already keeps apart
   what the owner said, what a model proposed and what was signed.
5. **Amendments.** After a few months the agent can propose a change, shown as a difference, with evidence from the account's
   own record. Nothing changes until it is signed.

Open before launch: proposing a mandate to a retail client may count as investment advice. That needs a lawyer, not a model.

## What we reuse

| From | What | How |
|---|---|---|
| Claude Code | checks outside the model that block; "can't stop yet" hooks; isolated subagents | pattern |
| OpenHands (MIT) | append-only event log that records what was summarised away | pattern, code possible |
| Zep / Graphiti | facts with "true from / until" and "learned at"; end facts instead of deleting them | pattern |
| Build tools (Salsa) | recheck only what depends on a change; stop early if nothing changed | pattern |
| Broker APIs | order states; fills counted separately; polling when a push is missed | required |
| OrderGuard | mandate gate, receiver, message check, trigger graph, contract, leases | already built |

Not used: memory stored in model weights (MeMo, Memory Decoder, Deep Fusion Memory). None can show or revoke a single
instruction, which an owner's mandate needs. They may suit fixed reference text later.

Scout notes and sources: `research_notes/Agent harness and memory design/`. Many figures there are the authors' own claims.

## Build order
1. **Put WAKE in the product** (`orderguard_guard`): the watcher, the duties ledger, the breach that stays owed, the one-time stop. Prove it on two
   accounts never used, and against a frontier agent.
2. **One account, one record.** Orders only from the broker; the owner's own words kept word for word; the signed mandate machine-readable.
3. **Fix the cheap failures in code:** "done" is always worked out from the record, and scheduled duties arrive on the calendar by themselves.
4. **A judge that measures what owners care about:** were they told, in time, and was it right?
5. **The mandate studio**, on top of the simulator: propose, rehearse, sign.
6. **System One**, only where a small model has been shown to earn its place. WAKE is the first such place; the next question is whether a model trained
   on our own labelled runs beats the cheap general one, at a lower false-alarm rate.
