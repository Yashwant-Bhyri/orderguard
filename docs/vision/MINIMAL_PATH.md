# The minimal strong path: what we train, what we measure, when we stop (2026-11-23)

> **History, not reference.** The current source of truth is [SOURCE_OF_TRUTH.md](SOURCE_OF_TRUTH.md) (2026-12-03).

**Founder's brief.**
- Make the least engineering that still reaches the goal.
- No large data factories and no long training campaigns that drift without anyone watching.
- The models are already smart: teach them our operating procedures and how to verify, without losing their general abilities.
- Run two 9B tracks in parallel: one following a published finance recipe, one adapting to policy. Test both on several fronts, and merge later if it's worth it.
- Every step must show a measured effect.

## 1. What the research says, applied to us

| Finding | Source (our notes or well-known result) | What we do with it |
|---|---|---|
| Domain-knowledge training rarely beats a strong general base. Gains come from training the *exact task, with an explicit procedure* | domain_post_training_lessons.md (medical models beat their own base only 22.7% of the time; legal models "restate the rule without applying it") | Track B trains the review task with the procedure written out. Track A is the control that tests whether finance knowledge adds anything |
| LoRA forgets less than full fine-tuning; all-layer LoRA at rank ~32 and ~10× the full-FT learning rate matches it on small data | "LoRA Without Regret" (Thinking Machines); Biderman et al. 2024 | LoRA only, all layers, rank 32. No full fine-tuning (also D19) |
| Training on the model's **own** outputs (self-distillation, prompt baking) moves the weights least, so general ability survives | Prompt baking (KL to the same model with the prompt in context); SDFT; Tacit (Qwen3.5-9B self-distils its decisions with no human labels) | Track B's core: the 9B with the policy book in context is the teacher; the same 9B without the book is the student |
| On-policy training forgets less than training on another model's text | "RL's Razor" (2025): forgetting tracks how far training moves the model's output distribution | Prefer the student's own distribution. Use frontier-written traces only for cases the 9B gets wrong with the book in context, and keep that set small |
| Explanations teach better than verdicts alone | baking_policy_into_weights.md ("teach why"); Atlassian: reasoning traces help even when inference emits short verdicts | The book carries `rationale` and `purpose_of_rule`; training targets include the reasoning |
| A published finance recipe with public data | DianJin-R1 (MIT): SFT on finance chain-of-thought (CFLUE and FinQA), then GRPO. Fin-R1's data isn't public | Track A copies DianJin-R1's SFT stage on the 9B. GRPO only if SFT pays off |

**The base model.** Qwen3.5-9B. It is the backbone of Clef-flash 9B, our chosen fast reader, and it is already cached on the GPU host. Both tracks train LoRAs on the same base, so they can be compared, merged, or attached to Clef-flash later.

## 2. The two tracks

| | Track A: finance recipe | Track B: policy and procedures |
|---|---|---|
| **Teaches** | Finance reasoning: reading statements and calculating | How to review an agent's proposal against an owner's mandate and the account's history: the six lenses, the verdicts, when to ask |
| **Data** | DianJin-R1-Data, using the FinQA chain-of-thought and a CFLUE subset (~8–10k examples). Downloaded once | (1) Policy book v0 plus procedures. (2) ~2–3k review situations generated from the clauses by DeepSeek (free). (3) The 9B writes answers *with the book in context*; only answers that pass the code checks and agree with a second reading are kept |
| **Training** | LoRA SFT, 1–2 epochs | LoRA. Distil (book in context) into (no book): SFT on kept answers, plus a KL term on the answer tokens |
| **GPU** | 1 A6000, a few hours | 1 A6000, a few hours (generation is the slow part) |
| **Stop if** | It doesn't beat base on finance by ≥ 3 points | The student without the book doesn't get within 3 points of the teacher with the book |

Both run as **one job on two cards**, one track per card, because the host's job wrapper allows only one job at a time and our cap is two cards.

### Who teaches, who checks (founder's additions, 2026-11-23)

| Role | Who | Why this role and not another |
|---|---|---|
| **Primary teacher** | The 9B itself, with the book in context | The student learns from its own distribution, which moves the weights least and keeps general ability. This is Tacit's self-distillation recipe, on the same Qwen3.5-9B |
| **Second reader** | DeepSeek V4.1 Flash, with the book | Keeps an answer only when two families agree. Where the 9B fails even with the book, a DeepSeek answer can stand in, capped at 20% of the set so the distribution doesn't shift |
| **Tie-breaker** | Qwen-4 Max (Hermes) | Only on disagreements between the 9B and DeepSeek |
| **Overseer** | Haiku, as an agent with a short output cap | Reads samples of kept and dropped teacher outputs every round. Flags systematic faults (wrong clause, threshold leaks, rubber-stamping, reasoning that doesn't support the verdict) in a few lines each |
| **Senior reviewer** | ChatGPT GPT-6 High, through the Codex relay (`research/system_one/chatgpt_bridge/`) | It handles small, high-value packets: a critique of the book before distillation, blind labels on the gold set, the hardest adversarial test items, and one review after each evaluation round. Through a web relay it can't be a bulk teacher, so it isn't one |

**Similar finance recipes.** In the same scan as DianJin, two other recipes compare:
- **Tacit** (self-distillation on Qwen3.5-9B, Apache-2.0) is already Track B's design.
- **DynaGuard** (40k public policies, code and data) is the best *later* addition, if the review model must generalise to owners whose mandates look unlike our book.

Nothing else matched DianJin's mix of public data, scripts and licence, so no third track.

## 3. Evaluation on four fronts, fixed before any training

Each front is small, frozen and hashed before the first run. Every model is scored on every front.

| Front | Items | Why |
|---|---|---|
| **Review (ours)** | ~120 gold situations: the 18 cases, each with a twin, plus variants. Written by the lead and checked by a second model family | Does it catch the case *and* leave the clean twin alone? Score: verdict accuracy, catch rate, false-hold rate |
| **Review (independent)** | 300 action logs from "The Harness Is the Model" (CC-BY-4.0), balanced: violations, over-refusals, clean | Ground truth we didn't write: supervising a real agent against a written manual |
| **Finance** | FinQA test 300, ConvFinQA 200, TAT-QA 200 | Track A's home ground, and a check that B didn't lose finance ability |
| **General (forgetting check)** | MMLU-Pro 300, IFEval 300, GSM8K 300 | Both tracks must stay within 2 points of base. This is "don't lose general ability", measured |

The models scored on every front:
1. base;
2. base with the book in context (Track B's ceiling);
3. Track A;
4. Track B;
5. later, A and B merged;
6. a frontier reference (DeepSeek V4.1 Flash with the book), on the review fronts only.

## 4. What "worth it" means, written down now
- **Track B succeeds** if:
  - without the book, it scores within 3 points of base-with-book on both review fronts;
  - it beats base-without-book by ≥ 10 points;
  - it uses at least 10× fewer prompt tokens;
  - it loses ≤ 2 points on general and finance.

  That buys "the policy lives in the weights, cheap and harder to argue with" at no cost to ability.
- **Track A succeeds** if it gains ≥ 3 points on finance and loses ≤ 2 on general. If it also lifts the review fronts, finance knowledge helps the reviewer and the merge is worth trying. If not, finance training isn't on the critical path, and we stop it.
- **Merge** (a weighted average of the two LoRAs, or a sequential fine-tune) only if both succeed. It must keep both gains within 2 points.
- **Reality check against the product:** step 4 of ORDERGUARD_SHAPE §8 still has to show that a *frontier* reviewer helps agents on long worlds. Training makes that reviewer cheap; it doesn't prove it useful. Both run in parallel and neither waits for the other.

## 5. What we deliberately don't do
- No pretraining, no continued pretraining, no full fine-tuning.
- No RL until SFT has paid off.
- No 27B.
- No dataset bigger than a few thousand examples per track.
- No new benchmark worlds beyond the small gold set and TG-002.
- No training on gated or "no training" data: TRAIL and FinGuard-Bench are excluded, and MRT is eval only, being non-commercial.
