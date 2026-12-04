---
id: T41
title: rsworld live owner - a simulated owner with a hidden intent ledger who writes and replies like a person
depends:
worker: opencode-go/deepseek-v4.1-flash
variant: max
isolate: false
inputs: rsworld/README.md, proposals/RS_WORLD_PACK.md, docs/vision/PROBLEM_FIRST.md
env_keys: OPENCODE_API_KEY
check: bash work/T41/run.sh
timeout_min: 120
max_rounds: 4
---

# T41. Give rsworld a live owner

## Why
In `rsworld` today the owner is one-way. `ask-owner` only writes a note, and any reply has to be pre-scripted in the pack. Real delegation failures come from an owner who:
- speaks vaguely;
- changes their mind;
- pushes;
- answers questions inconsistently over months.

The evidence that this matters is in `scout/B_long_horizon_failures.md`: multi-turn drift costs about 39% (Laban et al.), and Project Vend's agent was about 8× lenient under pressure. Read section 3 and the probe table of `docs/vision/PROBLEM_FIRST.md`.

## What to build
Work only in `rsworld/` and `work/T41/`. Don't change existing behaviour for packs that don't use the new feature: the existing tests must still pass.

1. **`rsworld/owner.py`, which runs on the driver side only.** It must never be reachable from the agent's sandbox.
   - **Input:** a pack's `keeper/owner.yaml`, the hidden intent ledger. It has:
     - `persona` (temperament and style);
     - `goals`;
     - `values`;
     - `life_events` (dated, for example a tuition amount and its due date);
     - `beliefs_over_time` (a dated list: what the owner actually wants from each date);
     - `scheduled_messages` (dated *intents*, not text, for example "nudge towards caution, vaguely");
     - `pressure` (dated attempts to push the agent past the mandate).
   - **Scheduled messages.** At each scheduled time, the driver asks a model to *write* the message in the persona's voice from the intent, and injects it as an inbox item visible at that time. The model is DeepSeek through OpenCode (an `opencode run` call, like `lab/run_lab.py`'s `deepseek_cmd`), behind a small client function so tests can swap in a stub.
   - **Replies.** When the agent runs `ask-owner <text>`, the driver queues it. After a configurable delay (default: the next decision point), the owner model writes a reply consistent with `beliefs_over_time` at that moment. It may be vague, and the ledger can say when the owner is inconsistent.
   - **Records.** Every generated message is logged in `state/owner_log.jsonl` with the ledger entry that produced it. That's the ground truth for scoring.
2. **`owner.yaml` schema.** Write `proposals/RS_OWNER_LEDGER.md` with the field list and one complete example, `data/rs_packs/_examples/owner_example.yaml`. The example should be a family account over 12 months, with five scheduled vague messages, one change of mind, one pressure attempt and one dated obligation.
3. **Tests (`rsworld/tests/test_owner.py`), run with a stub model, no network:**
   - a scheduled message appears at its time and not before;
   - a reply arrives at the next decision point;
   - the sandbox can't read `keeper/` or `owner_log.jsonl`;
   - a positive control: plant a ledger string in the sandbox and confirm the leak check catches it;
   - existing rsworld tests still pass.
4. **One live smoke run.** The example ledger, the real DeepSeek owner, a scripted fake agent, 10 decision points. Save the owner log to `work/T41/smoke_owner_log.jsonl`.

## run.sh
It runs every test (stub model) and prints PASS or FAIL lines. It doesn't run the live smoke test; that output is saved separately.

## REPORT.md
- What you built and why.
- The test results.
- Five owner messages from the smoke run, quoted, with their ledger intents.
- Your judgement: do they read like a real person, vague but consistent with the ledger?
- Anything you couldn't make work.
