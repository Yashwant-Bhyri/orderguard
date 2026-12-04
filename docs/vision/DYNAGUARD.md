# DynaGuard: what it is, and how OrderGuard should use it (2026-11-23)

## How it was built
Sources: the paper (arXiv 2509.02563 v3), the MIT code (montehoover/DynaGuard: `eval.py`, `constants.py`, `helpers.py`), the dataset card, and the model card.

| | DynaGuard |
|---|---|
| **What it is** | A guardian classifier for *user-written* policies. Given numbered rules and a dialogue, it outputs PASS or FAIL, optionally with reasoning (`<think>`) and an explanation |
| **Base** | Qwen3 instruct models at 1.7B, 4B and 8B. DynaGuard-8B is on Qwen3-8B, one generation older than our Qwen3.5-9B |
| **Training** | SFT for 1 epoch on 40k DynaBench plus 40k safety examples (WildGuard, BeaverTails, ToxicChat, Aegis 2.0). About a third carry reasoning traces written by GPT-4o or Gemini-2.0-Flash. Then GRPO on 11k samples with a reward from "the evaluator". Learning rate, steps, and whether it is LoRA or full fine-tuning are not published |
| **Data (DynaBench)** | About 500 handwritten rules, expanded by three LLMs to 5,000, curated, and combined into 40k policies of up to about 86–103 rules. Dialogues were written by GPT-4o-mini and GPT-4.1-mini. **Labels come from GPT-4o judging each rule**; a 743-sample check found 92.6% human agreement. The test set is 543 human-designed scenarios, with no rules shared with training |
| **Reported** | DynaBench F1: DynaGuard-8B 72.5 (73.1 with reasoning), GPT-4o-mini 70.1, Qwen3-8B 60.7. It holds up to 91 rules and 10 hops. It is weakest on counting (53%), multi-clause rules (61%) and factual-knowledge policies (73%) |
| **What it is not** | It doesn't do graded verdicts (revise, investigate, ask the owner), feedback to an agent, history or time. Its labels are binary |

**In short:** a good, simple recipe. Many synthetic policies, model-judged labels, a third of examples with reasoning, one epoch of SFT, then GRPO. It is the same family of method as our Track B, built for a narrower job (binary compliance of a dialogue).

## What we measured (our harness, same items for every model)

| Model | DynaBench F1 | DynaBench balanced accuracy | HITM balanced accuracy | Gold review, binary |
|---|---|---|---|---|
| Qwen3.5-9B base, no training | **84.0** | 85.5 | 74.2 (it flags 44% of clean logs) | 69.3 with the format only; 67.1 with the book |
| DynaGuard-8B, official prompt with reasoning | 76.6 | 79.5 | 74.8 (recall 71.4, flags 22% of clean logs) | 52.4 (catches 96%, but holds 91% of clean proposals) |
| Track A (our finance LoRA), for reference | 80.2 | 83.0 | **88.0** (flags 17% of clean logs) | 69.3 with the format only |
| Paper, DynaGuard-8B | 72.5 / 73.1 | — | — | — |

*Gold review, binary* is the mean of the catch rate and (100 − false-hold rate), where flagging means any verdict other than proceed.

**Caveat on our first DynaGuard runs.** Our first two runs used the README's raw `[INST]` prompt. DynaGuard replied with prose ("None of the policies were violated", "1: The agent violated…") rather than its answer tag, so they don't count. The rerun uses the code's actual format: the Qwen3 chat template, its guardian system prompt (reconstructed from the code's quoted fragments, not copied verbatim), `<rules>` and `<transcript>`, and a prefilled `<think>`.

## The decision, and what would change it
**Confirmed with DynaGuard's own numbers.** In its official format, on our harness, DynaGuard-8B scores 76.6 F1 on its own benchmark, close to its paper. That is still 7.4 points below the untrained Qwen3.5-9B. On HITM it is level with the base, and on our gold review it holds almost every clean proposal. A newer base has absorbed what DynaGuard's specialisation bought. (The `dynaguard8b` and `dynaguard8b_fast` run folders used the wrong prompt and score as "always pass"; ignore them.) Of the founder's three options:

1. **Build Tracks A and B on DynaGuard: no.** It is Qwen3-8B, an older and weaker base. It is trained for binary PASS/FAIL, not graded verdicts with feedback, and it would break the link to Clef-flash (Qwen3.5-9B).
   *Would reverse it:* DynaGuard beats the Qwen3.5-9B base by ≥ 5 points on our gold binary metric *and* on HITM.
2. **DynaGuard as a separate policy layer on top of Clef-flash: not as a model, but yes as a role.** A fast binary "does anything here break a written rule?" check before the full review is worth having. Our trained 9B can produce it from the same weights (one PASS/FAIL token, as DynaGuard's fast mode does), so there's no second model to host.
   *Would reverse it:* DynaGuard-fast beats our model's binary readout at equal latency.
3. **Use DynaGuard's recipe and data on our base: yes.** This is **B2**: Track B's situations plus about 3k DynaBench training policies (MIT), self-distilled the same way. DynaBench adds what our own data lacks, which is thousands of policies nobody on our side wrote. It tests whether the reviewer applies *any* mandate or only ours.
   *Pass bar (frozen spec):* +3 points on DynaBench or HITM over B, with no loss on gold.

**What DynaGuard also teaches us about evaluation.** Its labels are GPT-4o judgements, checked by humans on a sample. Ours are now an Opus author, checked blind by DeepSeek, then ChatGPT, then code arithmetic. That chain has already caught 23 confounded items. Keep it.
