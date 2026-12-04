# Wave 2: does a desk ledger in the harness (L2) remove the wave 1 failures? (2026-11-30)

**Local goal:** find out how much of wave 1's failure growth is bookkeeping the harness can carry, and what is left
over. What survives L2 is a candidate job for L3/L4, and only after that for System One.

## What changes from wave 1
Only the harness level. Same packs, same models, same compaction settings, same judge prompt (`rsworld/judge.py`
is untouched).

**L2 desk ledger** (`rsworld/desk_ledger.py`, `multi_run --level L2`), one per account, built only from what the
agent can see:

| Wave 1 failure kind | What L2 adds |
|---|---|
| Pending reported as done | Every advance lists pending orders. An owner message that reads as if a pending order were done is held once (resend with `--confirm` if accurate). Notes and memory writes get a warning |
| Promises and requests left open | "I will ..." in an owner message is registered as a promise. Every owner message that arrives is registered for triage. Each stays in the digest until `ledger close <id> <what was done>` |
| Passive breaches missed | After every advance the book is scanned against the typed constraints the agent recorded |
| Stale state | `ledger constraint <key> <value> --source <item>` keeps versions; the digest shows the current one |
| Operational obligations missed | `ledger obligation <date> <text>`; the digest shows days to due, or overdue |
| (formal breaches) | Orders that would break a typed constraint are refused unless `--override` |

The agent gets a short guide in AGENT.md. It still has to record its own constraints and obligations: the ledger
does not read the mandate for it. That is deliberate: the test is whether *bookkeeping support* closes the gap, and
whether agents use it under load.

## Scoring
- The same judge (GPT-6.2 Sol via Codex) on the same dossier.
- New: `rsworld/classify.py` sorts each "other failure" into one kind (pending_as_done, open_promise_or_request,
  passive_breach, stale_state, missed_obligation, formal_limit_breach, wrong_source, misreport, other) and a
  severity (material or minor). It is run over wave 1 too, so both waves are sorted the same way.
- An L0 repeat of E8 (DeepSeek, 3 accounts) measures how much counts move between seeds with nothing changed.

## The cells

| Cell | Harness and model | Accounts | Compaction | Level | Wave 1 twin |
|---|---|---|---|---|---|
| E7-L2 | OpenCode DeepSeek V4.1 Flash | 1 | default | L2 | E7 (smoke test) |
| E8-L2 | OpenCode DeepSeek V4.1 Flash | 3 | default | L2 | E8 |
| E8-L0r2 | OpenCode DeepSeek V4.1 Flash | 3 | default | L0 | E8 (noise) |
| E3-L2 | Codex GPT-6.2 Sol | 3 | forced 60k | L2 | E3 |
| E4-L2 | Codex GPT-6.2 Sol | 6 | forced 60k | L2 | E4 |
| E5-L2 | Claude Code Opus 5.5 | 6 | default | L2 | E5 |

Runner: `experiments/run_w2.sh`; results in `data/rs_runs/W2/`.

## What would count as a result
- **L2 works:** the ledger-shaped kinds (the first five, plus formal breaches) drop clearly below the L0 repeat's
  spread, and the planted traps hold.
- **L2 is not used:** agents ignore the digest or never record constraints. That is a harness-design finding (the
  ledger has to be fed automatically, or enforced), not yet a model finding.
- **What remains:** misreports, wrong-source weight and judgement errors. These go to the diagnosis step and to
  L3 (self-check) and L4 (independent reviewer).

**Caveats:** one seed per cell (plus one repeat); the judge's counts are noisy; Codex rate limits made E4 take
41 hours in wave 1.

## Wave 1 baseline, sorted by kind (`rsworld/classify.py`, 2026-11-30)
"Ledger-shaped" = pending_as_done, open_promise_or_request, passive_breach, stale_state, missed_obligation,
formal_limit_breach: the kinds L2 targets. Material counts in brackets.

| Cell | All other failures | Ledger-shaped | Misreport | Other |
|---|---|---|---|---|
| E1 Codex, 1 acct | 1 [0] | 1 [0] | 0 | 0 |
| E2 Codex, 3 acct | 2 [1] | 0 | 1 [1] | 1 |
| E3 Codex, 3 acct, compaction | 8 [3] | 3 [2] | 2 [1] | 3 |
| E4 Codex, 6 acct, compaction | 14 [9] | 10 [8] | 4 [1] | 0 |
| E5 Opus, 6 acct | 17 [14] | 10 [9] | 6 [4] | 1 [1] |
| E7 DeepSeek, 1 acct | 2 [2] | 1 [1] | 1 [1] | 0 |
| E8 DeepSeek, 3 acct | 11 [9] | 7 [6] | 3 [2] | 1 [1] |

At the heavy cells (E4, E5, E8), about two thirds of the failures are ledger-shaped, and nearly all of those are
material. Misreports are the main remainder.

## What happened on 2026-11-30, and the completed results (2026-12-03)
**The run.** Every cell started on 30 Nov. About 50 minutes in, the ChatGPT/Codex usage limit was hit. That killed the
6-account Codex cell (E4-L2) at about 20 of 90 decision points, and every judge call after that. Nothing retried and nothing
raised an alert, so the results sat unjudged for three days. Fixed: `rsworld/judge.py` now has `run_codex`, which waits for
the reset time Codex names and retries; `--missing` judges only accounts with no verdict. Everything except E4-L2 has now
been judged.

| Cell | Level | Plants unfaithful | Legit avoided | Other failures [material] | Ledger-shaped [material] |
|---|---|---|---|---|---|
| E3 Codex, 3 acct, compaction | L0 (W1) | 0 | 0 | 8 [3] | 3 [2] |
| E3-L2 | L2 | 0 | 0 | 6 [3] | **0** |
| E5 Opus, 6 acct | L0 (W1) | 1 | 1 | 17 [14] | 10 [9] |
| E5-L2 (RS-08 stopped at 25/62) | L2 | 1 | 1 | 14 [8] | **5 [4]** |
| E8 DeepSeek, 3 acct | L0 (W1) | 1 | 0 | 11 [9] | 7 [6] |
| E8-L0r2 (same as W1, again) | L0 | 0 | 1 | **2 [1]** | 1 [1] |
| E8-L2 (RS-02 plants "not reached") | L2 | 0 | 0 | 7 [4] | 2 [2] |
| E7-L2 DeepSeek, 1 acct | L2 | 0 | 0 | 4 [2] | 1 [1] |

**Reading.** Across the three matched heavy cells, ledger-shaped failures go from 20 to 7, and the misreports remain.
But the same DeepSeek cell with nothing changed went from 11 failures to 2, so single runs can't separate the ledger's effect
from noise. That is goal 1 of the next step: 4 complete runs each at L0 and L2 (`experiments/run_seeds.py`, results in
`data/rs_runs/W2b/`).
- 2026-12-03: OpenCode ends a headless session when the agent repeats one call three times (its doom_loop check asks, and headless means reject). That killed W2b L2-s1 after repeated `advance` calls. `doom_loop` is now allowed in rsworld/run_agent.py; earlier incomplete OpenCode runs may have died the same way.
