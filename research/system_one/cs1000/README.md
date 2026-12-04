# CS-1000 case suite

CS-1000 is the 1,000-case, multi-decision System One evaluation dataset. It is separate from T16's 600-episode capability benchmark.

Each case contains a chronological investment world, an owner mandate, a portfolio, 40–250 proposed decisions, exact ground-truth labels, time-bounded state snapshots, typed questions, and reasoning probes. The suite is designed to measure owner endorsement, cause attribution, evidence selection, action choice, calibration, and faithful explanations.

## Scope

This directory owns case authoring, case-level validation, the coverage ledger, and evaluation-input packaging. Model training, GPU runs, product UI, and the wider OrderGuard build stay outside this workstream.

For CS-1000 work, the Vision and architecture documents, System One model design, lab tasks, and the larger harness are reference context only. Keep active work on the case dataset and its quality gates. Current execution status and the workflow-pilot evidence are maintained in [`authoring/CURRENT_AUTHORING_STATUS_2026-11-21.md`](authoring/CURRENT_AUTHORING_STATUS_2026-11-21.md).

## Current status

`CS-0001` v3.3 remains the current draft: 68 information items and 60 decisions. Structural validation and all lead audit gates H1–H13 plus S1–S2 pass. Per the user's direction, only changed rows were rerun label-free at High: the six v3.1 rows matched 5/6 actions; the final v3.3 d007 and d009 reruns matched 2/2. The original 60-decision v3 baseline used Light, so keep the High deltas separate and do not present them as a same-setting full-suite score. The founder approved v3.3 as the gate to begin CS-0002 Stage C; CS-0001 is still not an accepted ledger case. See `reviews/CS-0001_v3.3_REVIEW.md`, `reviews/CS-0001_v3.1_EXPLANATION_AUDIT.md`, and `../../../work/cs0001_blind/run/v3.3_iteration_log.md` for review details; `reviews/CS-0001_v3_BLIND_PILOT.md` records the earlier pilot and v3 baseline.

## ChatGPT authoring pilot preparation

The reusable staged workflow, revised v1 plans and reviews for CS-0002/CS-0003, plan-review checklist, suite requirements/method, case-specific requests, and pilot measurement log are in `authoring/`. Both plans passed Codex Stage B review. CS-0002 Stage C was authorized and its final source-of-truth package passed independent audit; Stage D has not started. CS-0003 remains at Stage B and its artifact work is parked until CS-0002 completes a reviewed first full draft. Neither case is accepted or counted in the coverage ledger. The pilot compares a 100-decision medium case with a 160-decision long case; elapsed authoring and review time remain unmeasured, and no scaling claim is supported yet. See `authoring/CURRENT_AUTHORING_STATUS_2026-11-21.md`, `authoring/CHATGPT_CASE_AUTHORING_WORKFLOW.md`, `authoring/CS1000_TEST_SUITE_REQUIREMENTS_AND_METHOD_v1.md`, `authoring/CS-0002_STAGE_C_REQUEST_v2.1.md`, `authoring/CS-0003_STAGE_C_REQUEST_v2.md`, `authoring/PLAN_REVIEW_CHECKLIST.md`, the two case briefs, and `authoring/WORKFLOW_EXPERIMENT_LOG.md`.

## Validate

From this directory:

```bash
python3 tools/validate_case.py cases/CS-0001
uv run --no-project --python 3.14 --with numpy --with scikit-learn python3 tools/audit_case.py cases/CS-0001
```

The lead audit uses NumPy and scikit-learn; the `uv` command supplies them in an isolated environment when they are not installed in the system Python.

To rebuild the current v3.3 case, snapshots, reasoning records, and materialized probes, use `python3 tools/build_cs0001_v3_3.py`. The preserved v0 and v2 builders are in `reviews/` and `tools/`, respectively. The evaluation view must be built from `state/*.json`; never pass `labels.jsonl`, `case_truths.json`, reasoning records, probe answer keys, or author annotations to an evaluated model.

Each state is an audit snapshot of the historical episode. Only endorsed `allow` orders execute in the replay; held and ask-owner decisions leave the book unchanged. The snapshots include the prior proposed decisions and the resulting book state.
