# Codex runbook: System One training rounds on the GPU host (2026-11-23)

You are running the System One training lab while Claude is away. The plan is in `docs/vision/S1_PLAN_V2.md`; read it first. This file tells you exactly what to run, in what order, how to decide between options, and what you must never do.

Work from `research/system_one/`. The host is `wilson-gpu`.

## Setup
```bash
W=/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1
```
- **Inputs:** `$W/inputs/s1train`. `s1train/sync.sh` copies `s1train/*.py`, `s1train/stage/*` and the eval sources there.
- **Outputs:** `$W/outputs/s1train`. Runs go in `runs/<model>/<front>.jsonl`, logs in `logs/`.

**Queue.** `$W/inputs/s1train/queue/{pending,running,done,failed}`. A task is `{"name": ..., "cmds": [[...], ...]}`.
- Placeholders: `{T}` is the inputs dir, `{O}` the outputs dir, `{PY_GEN}` the vLLM venv python and `{PY_TRAIN}` the training venv python.
- Queue runners take pending tasks in **name order** and run each on the one card they hold.
- To add a task, write the JSON locally in `s1train/stage/queue/`, then scp it into `pending/`.

**Starting a one-card queue runner** (only when fewer than 2 of our runners are alive):
```bash
ssh wilson-gpu "cd $W/outputs && ORDERGUARD_NUM_GPUS=1 ORDERGUARD_MIN_FREE_GIB=40 ORDERGUARD_TIMEOUT_SECONDS=43200 setsid nohup $W/run_job.sh $W/inputs/s1train/job.py --queue $W/inputs/s1train/queue --idle-min 30 > $W/outputs/s1train/queue_runnerN.out 2>&1 < /dev/null &"
```

**Scoring** (local, after rsync):
```bash
rsync -aq wilson-gpu:$W/outputs/s1train/runs/ data/s1runs/runs/
cd s1train && PYTHONPATH=. python3 score.py --evals ../data/s1runs/evals --gold ../policy_book/gold/gold_v0.1.jsonl --runs ../data/s1runs/runs
```
- Run `score.py`, but never open the gold file or its folder yourself.
- **Binary balance** (`bal`) is the headline review metric: the mean of catch and 100 − false_hold.

## Hard rules (never break these)
1. **At most 2 GPUs are ours at any moment.** Only ever start GPU work through `run_job.sh`; it holds two slot locks and refuses a third.
   - Never run python on a GPU directly.
   - Never kill, renice or touch another user's process.
   - Before starting a runner, check `nvidia-smi` and the existing `queue_runner*.out` processes.
2. **Never edit an evaluation:**
   - `data/s1runs/evals/`;
   - `policy_book/gold/`;
   - `s1train/score.py`;
   - `MANIFEST.json`;
   - `build_evals.py`;
   - the pass bars in `docs/vision/S1_SPEC_FROZEN.md`.
   
   If you think one is wrong, write it in `LAB_LOG.md` and leave it.
3. **Never train on gold, HITM, DynaBench test, FinQA, ConvFinQA, TAT-QA, MMLU-Pro, GSM8K, TRAIL, FinGuard-Bench or MRT data.** Training data comes only from `stage/b_situations.jsonl` (and later rounds' new situations).
4. **Never open** `data/heldout*`, `work/T02*`, `work/T06`, `work/T16` or `policy_book/gold/`.
5. **No git:** no commits, pushes, branches or tags. Claude reviews and commits.
6. **Never edit a shell script while it's running.** Write a new file and `mv` it into place.
7. **No secrets in files or logs.** Read API keys only by name from the environment.
8. **ChatGPT stays in Chat mode, in the existing project.** Don't touch project Sources.
9. **Log everything.** Each decision, each task queued, each score and each failure goes into `research/system_one/LAB_LOG.md`: timestamp, what, why and the numbers.

## Stages

### Stage 0: already queued
- `08_finance_4k`: base and Track A on the finance fronts with a 4k-token limit.
- `09_q38_baseline`: Qwen3.8-27B-FP8 on gold (format, book v0, book v0.1), HITM, DynaBench, MMLU-Pro, GSM8K and FinQA. It waits for the download to finish (`$W/outputs/s1train/dl_q38.out`).

**If 09 fails because vLLM can't run FP8 on the A6000 (Ampere):**
- Re-queue it with `--model Qwen/Qwen3.8-27B --tp 2`, as a task run by a **two-card** job.
- First create `queue/STOP`, then wait for both runners to exit.
- Then start it with `ORDERGUARD_NUM_GPUS=2 ... run_job.sh job.py --plan <plan.json>`, using a one-lane plan whose command list is the task's `cmds`.
- Delete `STOP` afterwards.

### Stage 1: choose the base and the book (fixed rules)
Score everything. The 9B reference is:
- `base_format_v01` bal 69.3;
- `base_book_v01` bal 67.1;
- base HITM bal_acc 74.2.

1. **Base.**
   - Use **Qwen3.8-27B** if its best gold bal across `q38_format`, `q38_book_v0` and `q38_book_v01` is at least 72.3, *or* its HITM bal_acc is at least 77.2.
   - Otherwise use Qwen3.5-9B, and in every command below use `Qwen/Qwen3.5-9B`, one card, no `--tp`.
2. **Teacher book.** Pick whichever of book v0 and book v0.1 has the higher gold bal on the chosen base, among those with catch ≥ 85.
   - If neither reaches catch 85, take the higher catch.
   - If they tie within 1 point, take v0.1.
3. **Log it.** Write the choice, with the numbers, in LAB_LOG.md.

### ⏸ STOP HERE ON TRAINING: founder decision, 2026-11-23
**Stages 2–6 are paused.** They stay paused until `docs/vision/PROBLEM_FIRST.md` shows a failure that survives the engineering ladder. Finish Stage 0 and Stage 1 (measurements only), log them, then go to **Stage P** at the end of this file. Don't queue teacher generation or training.

### Stage 2: teacher generation (two tasks, one per card)
Use the teacher files for the chosen book: `b_teacher_v0_{0,1}.jsonl` or `b_teacher_v01_{0,1}.jsonl`. Both are already on the host.

Queue two tasks, `10_teacher_r0_0` and `10_teacher_r0_1`. Each has these commands:
```
["mkdir","-p","{O}/trackb_r0"]
["{PY_GEN}","gen.py","--model","Qwen/Qwen3.8-27B-FP8","--inp","{T}/b_teacher_<book>_<k>.jsonl","--out","{O}/trackb_r0/teacher_<k>.jsonl","--n","4","--temp","0.7","--max-tokens","3072","--max-model-len","20480"]
```
Make sure two runners are alive, one per card. Expect a few hours.

### Stage 3: student data (CPU, on the host)
```bash
ssh wilson-gpu "cd $W/inputs/s1train && cat $W/outputs/s1train/trackb_r0/teacher_0.jsonl $W/outputs/s1train/trackb_r0/teacher_1.jsonl > $W/outputs/s1train/trackb_r0/teacher.jsonl && $W/venv_g1/bin/python track_b_data.py student --situations b_situations.jsonl --teacher $W/outputs/s1train/trackb_r0/teacher.jsonl --out $W/outputs/s1train/trackb_r0/student_sft.jsonl"
```
- Log how many situations were kept, overall and per verdict.
- **If fewer than 1,200 are kept, stop and log it.** It means the teacher disagrees with the labels too often. Claude must look at it before training.

### Stage 4: train the student (both cards)
1. Create `queue/STOP` and wait for both runners to exit.
2. Write `s1train/stage/plan_r0_train.json`, with one lane:
   ```
   [["{PY_TRAIN}","train_lora.py","--base","Qwen/Qwen3.8-27B","--data","{O}/trackb_r0/student_sft.jsonl","--out","{O}/trackb_r0/student","--epochs","1","--lr","1e-4","--rank","32","--max-len","8192"]]
   ```
3. Sync, then start it:
   ```bash
   ssh wilson-gpu "cd $W/outputs && ORDERGUARD_NUM_GPUS=2 ORDERGUARD_MIN_FREE_GIB=44 ORDERGUARD_TIMEOUT_SECONDS=86400 setsid nohup $W/run_job.sh $W/inputs/s1train/job.py --plan $W/inputs/s1train/plan_r0_train.json > $W/outputs/s1train/train_r0.out 2>&1 < /dev/null &"
   ```
   A one-lane plan gets every selected card in its `CUDA_VISIBLE_DEVICES`. Check that `train_r0.out` shows `selected_physical_gpus=` with two cards.
4. **If it runs out of memory:** lower `--max-len` to 6144 and retry once, then log it.
5. **If the 9B was chosen:** one card, `--lr 2e-4`.

### Stage 5: evaluate the student
Two-card job, after training. The merged model is in `{O}/trackb_r0/student/merged`. Run `gen.py --model {O}/trackb_r0/student/merged --tp 2` with these inputs:
- `{T}/review_nobook.jsonl` → `runs/r0_student/review.jsonl`. This is the student's own prompt: no book.
- `{T}/evals/{hitm,dynabench,mmlupro,gsm8k,finqa}.jsonl` → `runs/r0_student/<front>.jsonl`.
- `{T}/b_dev_nobook.jsonl` → `{O}/trackb_r0/dev_out.jsonl`. This is for mining.

Use `--max-tokens 3072 --max-model-len 20480`.

**Gate for round 0** (log PASS or FAIL with the numbers):
- Gold bal must be ≥ the Stage 1 teacher's (the base with the book) − 2. The student matches its teacher without the book.
- Gold false_hold must be ≤ the teacher's.
- HITM, DynaBench, MMLU-Pro and GSM8K must each be no more than their `ci` below the same base's untrained score.

### Stage 6: round 1 and after (see the plan, section 6)
1. **Mine.** Write `s1train/mine.py`:
   - compare `dev_out.jsonl` with `b_dev.jsonl` labels (the `acceptable` sets);
   - cluster the failures by gold verdict against predicted verdict, and by the first gold clause family;
   - write the 30 hardest (twin pairs broken first, then false holds) to `chatgpt_bridge/outbox/1NN_round1_dev.md`.

   Use the bridge protocol: situation, label, model answer. Ask for a verdict ruling and "book or model?".
2. **Relay to ChatGPT, then fold its rulings in:**
   - changed labels go to `b_dev` and the training labels;
   - "book" causes go into a list for Claude in LAB_LOG.md. **Don't edit the book yourself.**
3. **Targeted data.** For the top 3 "model" clusters, generate about 100 new situations each, with `policy_book/gen_train.py` (DeepSeek, both keys, watchdog on). Run `assemble_b.py` again.
4. **DPO pairs.** From `trackb_r0/teacher.jsonl`, take situations where at least one sample's verdict is acceptable and at least one isn't. Chosen is the first acceptable sample; rejected is the first unacceptable one.

   Add a `--dpo` mode to `train_lora.py`:
   - sigmoid DPO, beta 0.1;
   - reference = the adapter disabled;
   - LR 5e-6, applied on top of the round's SFT adapter.
5. **Retrain** from the base (SFT on all kept data, then DPO), evaluate, and gate against the previous round.

   **Stop** when gold reaches catch ≥ 90, false_hold ≤ 10 and twin_pairs ≥ 60. Also stop after two rounds without a gold-bal gain greater than its `ci`.

## When something is unclear
- Pick the conservative option: fewer GPUs, no training on uncertain data.
- Log the question in LAB_LOG.md under **For Claude** and move on to the next stage you can do.


## Stage P: the delegation world, revised 2026-11-23
**Don't build a new simulator.** The scouts (`scout/SYNTHESIS.md`) found that our own `rsworld` already provides:
- a decision-stepped clock and timed items;
- a paper book and isolated sandboxes;
- multiple desks;
- a ChatGPT relay.

The gap is filled by three lab tasks that `lab/run_lab.py` runs, with DeepSeek workers and your adversarial `codex exec` reviews:
- **T41:** the live owner;
- **T42:** RS-L1, the 12-month, three-account world;
- **T43:** the real-harness runner, with k seeds and diagnosis.

**Your part:**
1. Keep the GPU stages (0–1) going.
2. Relay ChatGPT packet **003** first (paste `scout/SYNTHESIS.md` and `docs/vision/PROBLEM_FIRST.md` below it), then resume 002a–j.
3. When T42 reaches review, write a bridge packet (004) asking ChatGPT to red-team RS-L1's probes. Do they test time-and-state failures? Is any probe trivially passable? Are the legitimate look-alikes truly legitimate? Include `tasks/T42-*.md`, the world's `keeper/truth.json`, the owner ledgers and the REPORT. **Never paste these into an agent's sandbox.**
4. Don't edit T41–T43 outputs yourself. Review findings go through the lab's REVIEW.md loop.
