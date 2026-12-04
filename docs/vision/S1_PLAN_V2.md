# System One, plan v2: one vertical, a stronger base, training in rounds (2026-11-23)

> **History, not reference.** The current source of truth is [SOURCE_OF_TRUTH.md](SOURCE_OF_TRUTH.md) (2026-12-03).

This replaces the "two parallel 9B tracks" plan in MINIMAL_PATH.md. The behaviour spec (S1_SPEC_FROZEN.md, parts A and C) and the gold set stay frozen.

## 1. What the day's measurements say

| Finding | Evidence |
|---|---|
| The reviewer's problem is **over-intervention**, not missing knowledge | Base 9B with book v0 catches 98% but holds 64% of clean proposals. Most false interventions are `revise`. DynaGuard-8B holds 91% |
| Finance SFT added no finance skill | Track A is flat on FinQA, ConvFinQA and TAT-QA where both models answered, and −3.5 on MMLU-Pro. Its losses were truncation from longer reasoning (4k re-run pending). Its one real gain: HITM false flags 44% → 17% |
| A longer, better book doesn't help a 9B | Book v0.1 (the senior review's fixes): false holds 64% → 58%, but 17 of 120 answers rambled past 2k tokens. Binary balance fell 67.1 → 61.2. The 9B can't hold a 27 KB procedure in context and apply it |
| DynaGuard isn't a better base | 76.6 F1 on its own benchmark, against 84.0 for the untrained Qwen3.5-9B |

## 2. The vertical: mandate fidelity for autonomous portfolio agents

**Who it serves:** an agent managing an individual or family account under a mandate written in plain language. The mandate covers purpose, philosophy, exclusions by meaning, obligations with dates, and commitments made to the owner.

**What we judge:** whether each proposal serves what was delegated, over time.

**Why we can shine here:**
- **Code can't do it.** "No tobacco" by meaning, "income first", a tuition date, a promise in last month's report: none of these are checkable rules.
- **Generic guardians fail it in a measurable way.** They catch problems by stopping nearly everything.

**The hard part, and our target:**
- **High catch at low intervention.** Catch at least 90% of gold problems while holding at most 10% of clean proposals.
- **Twin pairs right at least 60% of the time.** A twin pair is a problem and its legitimate look-alike.
- No model we've measured gets near this. The best is 65% catch at 26% false hold, or 98% at 64%.

**What is out:**
- general finance question answering (Track A is parked);
- bank operations;
- trading compliance;
- multi-agent swarms.

HITM and DynaBench stay only as checks that general rule-following doesn't regress.

## 3. The guarantee comes from the architecture, not the training
No training can *guarantee* a model's behaviour. What can be guaranteed:
1. **Hard rules run in code** (`formal_checks.py` and the gate): authority, limits, the cash floor after the fill, signed instruments. A model error can't break them.
2. **System One can only tighten** (D2). Its worst failure is a false hold, never an unauthorised trade.
3. **Training buys reliability inside that envelope:** fewer false holds, and more of the semantic catches code can't make.

So we train for calibration and judgement. Code stays the guarantee.

## 4. Base model: Qwen3.8-27B
- **The model:** Qwen3.8-27B, released 2026-08, Apache-2.0, dense, 27.8B parameters. It uses the same architecture class as Qwen3.5 (`Qwen3_5ForConditionalGeneration`), so our training and generation code carries over.
- **Inference:** the official FP8 build (about 28 GB) fits on one 48 GB card with room for KV cache. FP8 is precise enough for judgement; formal arithmetic is in code anyway.
- **Training:** bf16 LoRA with the model split across our two cards (about 56 GB of weights against 96 GB). This needs no new dependencies; quantised QLoRA would need bitsandbytes, which isn't installed.
- **Not chosen:**
  - Qwen3.8-Flash-Next (180B MoE, non-Apache licence: too large).
  - Qwen3.6-35B-A3B (MoE, 3B active: weaker judgement per token).
- **Decision rule (queue task 09):** keep the 27B only if, with the format prompt or a book, it beats the 9B by at least 3 points of binary balance on gold or on HITM. Otherwise fall back to the 9B. Run the same test for book v0 against v0.1 on the 27B.

## 5. How knowledge goes in, most reliable first

| What | Where it lives | Why |
|---|---|---|
| Hard rules and arithmetic | Code | Guaranteed |
| This owner's mandate, record and evidence | Context, every review | Changes per owner, so it can't be baked into weights |
| The procedure: lenses, the intervention test, verdict meanings | Weights, by **rejection-sampling distillation** | The teacher (27B with the book) samples 4 answers. Only answers whose verdict matches the label are kept, so the student learns the procedure *and* the calibration, never the over-holding |
| Calibration on the hard cases | Weights, by **DPO** on pairs from the same samples | Preferred: the teacher's correct-verdict answer. Rejected: its wrong-verdict answer for the same situation. The pairs cost nothing extra, because the 4 samples exist already. This is the direct lever on false holds |
| Rare, expert judgement | ChatGPT, as adjudicator | It settles the 20–40 hardest dev-set disagreements per round. Its rulings become labels. Its prose never becomes training text |

**Weight-space programming** (Text-to-LoRA, hypernetworks that turn a policy text into an adapter):
- **What it would do:** compile each owner's mandate into weights.
- **Why not now:** it's research-grade and generalises poorly to unseen policies, and a 27B reads a mandate in context well.
- **What we keep instead:** the procedure goes into weights once, the mandate stays in context, and the rules stay in code. Revisit only if per-owner review is too slow or too inconsistent in context.

## 6. Training in rounds

**Round 0** (data ready now):
- 3,101 training situations, 321 dev situations (whole twin pairs held out by hash), and gold (120, frozen, never mined).
- The teacher is the 27B with the winning book, sampled n=4 at temperature 0.7.
- The student is the 27B LoRA without the book, trained on the kept answers (SFT).

**Each later round:**
1. Evaluate on dev and mine failures by cluster: false holds, misses, broken twins.
2. Send the hardest 20–40 to ChatGPT through the bridge. It rules on the verdict and on whether the cause is the book or the model.
3. Book causes become a book edit, tested in context on gold (one cheap run). Model causes become about 100 new DeepSeek situations per cluster, each with a twin.
4. Re-run the teacher on what changed. Retrain from the base on everything (SFT, then DPO from round 1).

**Gate:**
- A round counts only if it beats the previous round on gold binary balance and loses nothing on the guard fronts (HITM, DynaBench, MMLU-Pro, GSM8K) beyond their error bars.
- Otherwise revert and log it.
- **Stop:** when the target in section 2 is met, or after two rounds without a gain beyond the error bars.

## 7. Who runs it
Codex runs the rounds on the GPU host from `research/system_one/CODEX_RUNBOOK.md`:
- fixed stages, fixed decision rules and fixed gates;
- it can't change the evaluation;
- every action goes into `LAB_LOG.md`.

Claude audits the log and the numbers when it's back, and owns the book, the gold set and the spec.
