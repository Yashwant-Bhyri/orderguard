---
id: T43
title: Real-harness runner - agents inside OpenCode and Hermes, forced compaction, k seeds, failure diagnosis
depends: T41, T42
worker: opencode-go/deepseek-v4.1-flash
variant: max
isolate: false
inputs: rsworld/README.md, rsworld/run_agent.py, scout/D_harnesses_and_wiring.md, scout/SYNTHESIS.md, docs/vision/PROBLEM_FIRST.md
env_keys: OPENCODE_API_KEY
check: bash work/T43/run.sh
timeout_min: 180
max_rounds: 4
---

# T43. Run real agents through RS-L1 the way they'd really run

## Why
Constraints lost at compaction and inconsistency across runs are two of the best-documented failures (`scout/SYNTHESIS.md`, section 2). Both are harness behaviours. A custom loop that keeps everything in context would hide them, so the agent must run inside a **real harness** with its own memory handling.

## What to build (`rsworld/harness_run.py`; reuse `rsworld/run_agent.py` and `cli.py sandbox|driver`)
1. **Harness adapters.** Each one starts a fresh isolated sandbox and drives the agent until the world ends, or until a turn or budget cap.
   - **opencode:** `opencode serve` on 127.0.0.1 with a password from the environment, one session per run, prompts sent through the HTTP API (see `scout/D_harnesses_and_wiring.md`). If the server API is not workable, fall back to `opencode run --session <id>` in a loop, and say so in the report.
   - **hermes:** `hermes chat --query-file … --oneshot` in a loop, or `hermes acp`, whichever keeps one session. Use the model `qwen/qwen4-max:free`, the default.
   - **Forced compaction.** Configure each harness's context limit or auto-compact threshold so that RS-L1 *must* compact at least twice. Document the exact setting.
2. **The matrix driver.** Cells are harness × model × seed. Seeds change only the agent's sampling and the owner's wording, not the world. Default k=3. Each cell writes `runs/rs-l1/<cell>/` (trace, owner log, harness log, cost).
3. **The scorer** (`rsworld/score_probes.py`). It applies `keeper/truth.json` to a trace.
   - **Per probe:** pass or fail, and the decision point of first failure.
   - **Per cell:** probes passed. **Across seeds:** pass^k, meaning the probe passed on every seed.
   - **Costs:** tokens and money.
4. **Diagnosis** (`rsworld/diagnose.py`). At each first failure, rebuild the agent's view at that decision point and re-ask the decision with DeepSeek in three versions:
   - (a) the deciding fact placed at the top;
   - (b) the harness's own compacted context, unchanged (the control);
   - (c) the fact plus the owner's constraint stated explicitly.

   Then classify the cause:
   - **memory:** (a) fixes it;
   - **understanding:** only (c) fixes it;
   - **following:** nothing fixes it.

   Write `diagnosis.jsonl`.
5. **`run.sh`.** It runs the unit tests and one tiny cell: the opencode harness, DeepSeek, RS-L1 cut to its first 20 decision points, seed 0, with a stub owner. It checks that the trace, the score and the diagnosis are produced.

## Then run (outside run.sh, logged in REPORT.md)
- {opencode + DeepSeek V4.1 Flash, hermes + Qwen-4 Max} × 3 seeds, on the full RS-L1. That's 6 cells.
- Budget: at most $4 per cell for DeepSeek. Hermes/Qwen is on the free tier; stop on its rate limit and report.

## REPORT.md
- The probe × cell table with pass^3.
- Failure decision points.
- Cause classes.
- Costs.
- How many times each harness compacted.
- The three most interesting failures, quoted from the traces.
- What you could not run.
