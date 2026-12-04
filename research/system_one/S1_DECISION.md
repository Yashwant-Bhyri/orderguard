# What System One is for: decision draft (2026-12-03)

> **Corrected 2026-12-04. Read `docs/vision/HARNESS_DESIGN.md` first.** Three claims below were too strong:
> - **The ledger has not been shown to reduce failures.** Repeated runs are about level: see the table in the design.
> - **The message check's "8 of 10" was on runs it was tuned on.** On new runs it caught 7 of 9.
> - **"Frontier reviewers catch most misreports, a cheap model can't" is a hypothesis.** GPT was never shown clean texts, it is also
>   the judge, and the labels are noisy. So System One as a reviewer is a hypothesis too.

**Question.** After the harness is given every engineering fix we can make, what failure is left? Does fixing it need a
model we train?

## Evidence so far
1. **Wave 1, the scale experiments.** Strong agents keep the planted mandate traps at one to six accounts. Their *other*
   failures grow with load and with compaction: Codex 1 → 14, DeepSeek 2 → 11, Opus 17 at six accounts. At the heavy
   cells about two thirds are bookkeeping (pending reported as done, promises left open, passive breaches, stale limits,
   missed obligations). Most of the rest are misreports.
2. **Engineering handles the bookkeeping.**
   - **L2 desk ledger in the harness.** In wave 2 single runs, ledger-shaped failures fell from 20 to 7 across the matched
     heavy cells. Repeated runs are in progress: the first partial table shows 9.5 failures per run at L0 against 4 at L2.
   - **L9 owner-message check, deterministic product code.** It catches 8 of 10 judged "done while pending" failures, plus
     about 15 the judge missed, with about 2 false alarms in 610 texts.
3. **Misreports need judgement.** Chronology, overstated evidence, misattributed sources, figures against documents. An
   independent reviewer (L4) that sees what the agent saw was tested on 312 texts from the runs
   (`experiments/l4_reviewer.py`):

| Reviewer | Texts near a judged misreport, flagged | Judged-clean texts, flagged | Notes |
|---|---|---|---|
| GPT-6.2 Sol | 63 of 72 (catches 47 of 49 judged failures) | still being reviewed (Codex limit) | Same family as the judge, so agreement may be inflated |
| Opus 5.5 (sample) | 14 of 24 | 8 of 24, about 6 of them genuine on hand check | Finds failures the judge missed: pending-as-done, misattributed sources, a mandate limit misstated |
| DeepSeek V4.1 Flash | 37 of 78 (7 of 24 in the sample) | 52 of 234 (10 of 24 in the sample) | About as likely to flag a clean text as a bad one: not usable as a reviewer |

**What the evidence says:**
- The judge itself misses real failures, so "clean" texts are not clean.
- Frontier reviewers catch most misreports and find more.
- A cheap model does not.

## Decision (draft, for the founder)
- **The harness is the product's moat for bookkeeping.** Ship L9 and the ledger, done. Training a model to do this would be
  wasted: deterministic code already does it in microseconds.
- **System One's concrete job is the L4 reviewer:** a small model that runs locally on every message and record, and
  catches what a frontier reviewer catches. The bar is a frontier reviewer's catch rate at a frontier reviewer's false-alarm
  rate, on a hand-adjudicated set. It's justified by cost and latency (a check on every message, at swarm scale, offline)
  and because the cheap general model we have fails at it.
- **Training data comes from the simulator, without limit.** Each run gives texts with the evidence the agent had. GPT-6.2
  and Opus label them. Where they disagree, the case is adjudicated by hand or by a third reviewer. Qwen3.8-27B (and then a
  smaller model) is trained on that. This restarts the paused training with a defined target, a defined evaluation and a
  data source.

## Still needed before this is final
1. GPT's false-alarm rate on the clean texts (resumes when the Codex limit resets).
2. A hand-adjudicated set of about 100 texts: the reference all three reviewers are scored against. The judge's labels
   are not good enough.
3. The repeated-run table at L0, L2 and L9 (4 runs each), to confirm the harness effect beyond noise.
4. The GPU host back up for the Qwen3.8-27B reviewer baseline (it has been unreachable since 2026-11-25).
