# Tiny policy components: the smallest trainable add-ons that carry a behavioural policy inside a frozen LM

Scope: mechanisms for distilling a long rulebook (an AI trading agent's mandate) into a small add-on for an open 1B–14B model, trained on 2x RTX A6000 (48 GB each). Current as of November 2026. Source note: items marked "(fetched)" were read from the primary page in this session. Items marked "(abstract, not re-fetched)" are standard facts from paper abstracts that I could not re-open because the session hit a search and fetch limit. The report writer should treat those as lower-confidence and spot-check them. All numbers are self-reported by the authors unless noted.

---

## 1. LoRA and its variants (QLoRA, DoRA, rsLoRA, LoRA+, PiSSA), including Thinking Machines' "LoRA Without Regret"

### Takeaway
LoRA is still the default carrier for a policy. Thinking Machines (Sep 2025) found that LoRA matches full fine-tuning on small-to-medium SFT datasets and on RL when five conditions hold: it is applied to all layers (especially the MLPs), its learning rate is about 10x the full-fine-tuning learning rate, batches are moderate, α = 32 with 1/r scaling, and the rank is large enough for the dataset. A rulebook-distillation dataset is small, so it sits inside the regime where LoRA does not lose to full fine-tuning. The variants (DoRA, PiSSA, LoRA+, rsLoRA) are cheap PEFT flags that give small gains, mostly at low rank or for faster convergence.

### Cited Findings
**Thinking Machines, "LoRA Without Regret" (fetched):**
- **Which layers:** attention-only LoRA "significantly underperforms" MLP-only LoRA. Adding attention LoRA on top of MLP LoRA gave no further benefit. The gap is not about parameter count: on Llama-3.1-8B, attention-only rank 256 (0.25B params) underperforms MLP-only rank 128 (0.24B params). The same pattern held for small-data SFT and RL on MATH — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **MoE models:** each expert gets its own LoRA, with rank = total rank / number of active experts (8 for Qwen3-30B-A3B) — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Rank:**
  - They tested ranks 1–512. High-rank LoRA tracks the full fine-tuning learning curve. Low-rank LoRA falls off the minimum-loss curve once the adapter "runs out of capacity."
  - With 1/r scaling, early learning curves are identical across ranks.
  - The optimal LR changes by less than 2x between rank 4 and rank 512. Rank 1 has a lower optimal LR.
  - [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Learning rate:** the optimal LoRA LR is consistently about 10x the full fine-tuning optimum, for both SFT and RL (fitted multiplier 9.8). For short runs (under about 100 steps, anecdotal) about 15x may work better — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Batch size:** on a 10k-example OpenThoughts3 subset, LoRA's gap to full fine-tuning grows with batch size regardless of rank. At batch 32 the gap is small and shrinks over training. Both methods prefer smaller batches — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **RL needs almost no capacity:**
  - LoRA matches full fine-tuning RL even at rank 1 (about 3M params on Llama-3.1-8B).
  - Their argument: policy gradient yields O(1) bits per episode versus O(tokens) for SFT. MATH RL (about 10k problems x 32 samples) is about 320k bits.
  - [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Capacity heuristics:** networks store about 2 bits per parameter (prior work). LLM datasets carry about 1 bit of loss per token. Dataset loss is treated as an upper bound on what must be memorised — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Parametrisation:** α = 32, scale α/r, A initialised uniform with scale 1/√d_in, B = 0, same LR for A and B. "Could not improve on the standard setup." Constant LR, no warmup or cooldown in the experiments — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Compute:** LoRA costs about 2/3 of full fine-tuning FLOPs per forward-backward pass — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
- **Caveat:** results were tested only on Llama 3 and Qwen3 (including one MoE), Sep 2025 — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)

**Variants in Hugging Face PEFT (fetched docs):**
- **DoRA** (`use_dora=True`):
  - Splits the weight update into magnitude (a separate learnable vector) and direction (handled by LoRA).
  - "Can improve the performance of LoRA especially at low ranks."
  - Larger overhead than LoRA, so the docs recommend merging for inference.
  - Not compatible with mixed-adapter batches (`adapter_names`).
  - [HF PEFT LoRA guide](https://huggingface.co/docs/peft/main/en/developer_guides/lora)
- **rsLoRA** (`use_rslora=True`): scale α/√r instead of α/r. "Stabilizes the adapters and increases the performance potential from using a higher r" — [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora)
- **PiSSA** (`init_lora_weights="pissa"` or `"pissa_niter_16"`):
  - Initialises from the principal singular vectors and values. It "converges more rapidly than LoRA and ultimately attains superior performance," and reduces quantisation error compared with QLoRA.
  - Fast-SVD with 16 iterations initialises a 7B model in seconds.
  - [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora)
- **Other initialisations:**
  - EVA: data-driven SVD of activations with rank redistribution; recommended ρ = 2.0.
  - CorDA, KPM mode: "mitigates the catastrophic forgetting of pre-trained world knowledge," which is relevant when the base model's general skills must be kept.
  - OLoRA: QR-based.
  - LoftQ: quantisation-aware init for QLoRA.
  - [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora)
- **LoRA+** (`create_loraplus_optimizer`, `loraplus_lr_ratio=16` in the docs example): B gets a higher LR than A. Claimed "up to 2x" faster fine-tuning and "1-2%" better performance — [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora). Note that Thinking Machines found no gain from separate A/B learning rates in their setup — [Thinking Machines](https://thinkingmachines.ai/blog/lora/). This is a mild contradiction.
- **QLoRA:** `target_modules="all-linear"` is recommended, and PEFT says QLoRA "can provide performance equal to a fully finetuned model" — [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora)

**Original papers (abstract, not re-fetched):**
- QLoRA: 4-bit NF4 base, double quantisation, paged optimisers. It fine-tunes a 65B model on one 48 GB GPU while keeping 16-bit fine-tuning task performance — [Dettmers et al. 2023](https://arxiv.org/abs/2305.14314)
- DoRA: reports gains over LoRA on commonsense reasoning, visual instruction tuning and image/video-text tasks — [Liu et al. 2024](https://arxiv.org/abs/2402.09353)
- PiSSA: reports Mistral-7B GSM8K 72.86% versus LoRA 67.7% — [Meng et al. 2024](https://arxiv.org/abs/2404.02948)
- rsLoRA — [Kalajdzievski 2023](https://arxiv.org/abs/2312.03732)
- LoRA+ — [Hayou et al. 2024](https://arxiv.org/abs/2402.12354)

**ReFT paper comparison numbers** (fetched, so independently reported). On Llama-3 8B commonsense, DoRA scored 85.2 versus LoRA 80.8 at about 0.7% params. DoRA beat LoRA on every LLaMA variant tested — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)

### Inferences
- **Practical recipe for a rulebook adapter on a 1B–14B model** (synthesised from the sources above):
  1. Apply LoRA to all linear layers (`all-linear`), and include the MLPs in every case.
  2. Use rank 16–64 for SFT on a few thousand to tens of thousands of examples. Rank 1–8 is enough for an RL or on-policy-distillation stage.
  3. Set α = 32 with standard 1/r scaling. Turn on rsLoRA only if pushing rank above about 128.
  4. Set LR at about 10x the full fine-tuning LR, roughly 1e-4 to 5e-4 for 7–14B, and about 15x for runs under 100 steps.
  5. Use a constant LR and an effective batch of about 16–64 sequences.
  6. Consider PiSSA or CorDA-KPM initialisation if forgetting of general skills is measured.
  7. Use DoRA only if the adapter must stay low-rank. Merge it for serving, because DoRA blocks mixed-adapter batching in PEFT.
- **Capacity check:** a 30-page rulebook is about 15–25k tokens, so about 20k bits by the "1 bit per token" heuristic. Even with thousands of synthetic scenario traces (say 5M tokens), a rank-16 all-linear LoRA on an 8B model (tens of millions of params, about 2 bits per param) has far more capacity than needed. So the risk is not capacity. It is generalisation, and forgetting of base skills.
- **Hardware:** on 2x A6000 (96 GB), a 14B model in bf16 is about 28 GB of weights. A bf16 LoRA with gradient checkpointing should fit on one card for 4–8k-token sequences, and QLoRA for 14B takes about 10 GB of weights. Full fine-tuning of 14B would not fit without heavy sharding and offload, which is a further reason to choose LoRA. These are estimates and need verification in the lab.

### Gaps
- No independent 2026 replication of "LoRA Without Regret" on Qwen3.5 or Gemma-3 sizes was found in this session.
- DoRA, PiSSA and LoRA+ headline numbers come from their own papers. No neutral head-to-head study under the Thinking Machines tuned-LR protocol was found. Gains may shrink once the LR is tuned properly.

---

## 2. ReFT / LoReFT (representation fine-tuning) and follow-ups

### Takeaway
LoReFT freezes the model and learns a low-rank edit to hidden states at a few token positions and layers: Φ(h) = h + Rᵀ(Wh + b − Rh). It uses 15–65x fewer parameters than LoRA. It beats LoRA and DoRA on commonsense reasoning and instruction following, ties on GLUE, and loses on arithmetic reasoning. It is very data-efficient for style and instruction following: 1K examples gave an Alpaca-Eval win rate of 81.9% with about 1 MB of parameters. Rule-heavy, multi-step numeric reasoning, which is what a trading mandate needs, is where it was weakest.

### Cited Findings
- **Method:**
  - LoReFT: Φ(h) = h + Rᵀ(Wh + b − Rh), where R ∈ ℝ^{r×d} has orthonormal rows.
  - DiReFT: Φ(h) = h + W₂ᵀ(W₁h + b), with no orthogonality constraint. It is cheaper and close to LoRA's form, applied to representations.
  - Interventions apply to p prefix and s suffix positions at a chosen set of layers, optionally tied across positions.
  - [Wu et al. 2024 (fetched)](https://arxiv.org/html/2404.03592v3)
- **Commonsense (avg accuracy, % params):**
  - LLaMA-7B: LoRA 74.7 (0.826%), DoRA 78.1, DiReFT 79.0, LoReFT 80.2 (0.031%).
  - Llama-3 8B: LoRA 80.8 (0.700%), DoRA 85.2, LoReFT 86.6 (0.026%).
  - [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
- **Arithmetic (Math10K), where LoReFT loses:** LLaMA-7B LoRA 46.9 versus LoReFT 42.6; LLaMA-13B 51.1 versus 49.6 — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
- **Instruction following (Alpaca-Eval v1.0, Llama-2 7B):**
  - LoRA 81.48 (0.1245%), LoReFT 85.60 (0.0039%), half-rank LoReFT 84.12.
  - LoReFT trained on only 1K examples (1/64 of the data) scored 81.91, taking about 18 minutes on one A100-40G with about 1 MB on disk.
  - GPT-3.5-Turbo-1106 reference: 86.30.
  - [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
- **GLUE (RoBERTa-large):** LoRA 88.1, LoReFT 88.2. RoBERTa-base: LoRA 84.7, LoReFT 84.2 — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
- **Authors' limitations:** tested mainly on the LLaMA family. The hyperparameter space (layers, positions, rank, tying) is large and under-explored. The mechanism is not fully understood — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
- **Tooling:** the pyreft library is released. The paper's appendix example uses layer 19, rank 1 — [Wu et al. 2024 abstract](https://arxiv.org/abs/2404.03592)

### Inferences
- **For a trading mandate:** LoReFT is attractive as a very small "disposition" add-on (about 1 MB, tied to prompt positions), but it is a weaker carrier for arithmetic and threshold reasoning, such as position limits, exposure percentages and drawdown caps. Its arithmetic deficit against LoRA is 1.5–4 points.
- **Possible hybrid:** a LoRA for rule knowledge plus a LoReFT for stance or tone. This is untested.
- Because ReFT edits only prefix and suffix positions, its cost does not grow with sequence length. It is cheap to serve and to swap per owner.
- **Practical steps** (inferred from the paper setup):
  1. Start with DiReFT or LoReFT at rank 4–8 on prefix and suffix positions (p = s = 3–7) across a layer subset.
  2. Tie weights across positions.
  3. Tune on a held-out dev set rather than the test set, as the authors themselves stress.

### Gaps
- I could not fetch 2025–2026 ReFT follow-ups (for example, ReFT on Llama-3.x and Qwen at scale, or ReFT combined with RL) because of the session limit. Their results are unverified here.
- No source was found that tests ReFT on long-rulebook compliance, or that compares it to LoRA on held-out rule-application scenarios.

---

## 3. Steering vectors, activation addition, representation engineering, Anthropic persona vectors

### Takeaway
Steering vectors (difference-of-means directions added to the residual stream) reliably capture broad traits: evil, sycophancy, hallucination, politeness, humour. They are useful for monitoring and as a training-time regulariser. They are unreliable as the carrier of a detailed rulebook. Their effect varies per input, sometimes reverses, breaks under small prompt changes, and costs general capability when applied at inference.

### Cited Findings
- **Persona vectors (Anthropic, 2025):**
  - An automated pipeline generates contrastive prompts that elicit a trait and its opposite. The vector is the difference in activations between trait-showing and non-trait responses.
  - Main traits: evil, sycophancy, hallucination. Also politeness, apathy, humour, optimism.
  - Models: Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct.
  - [Anthropic (fetched)](https://www.anthropic.com/research/persona-vectors)
- **Uses:**
  - Monitoring: the vector activates before the response, so it can predict the persona the model is about to adopt.
  - Inference-time subtraction: reduces the trait "but makes the model less intelligent" (MMLU degradation).
  - Preventative steering: adding the vector during fine-tuning limits trait acquisition "with little-to-no MMLU loss."
  - Data flagging: projecting training samples onto vectors predicts which data will induce traits.
  - [Anthropic](https://www.anthropic.com/research/persona-vectors)
- **Reliability (Tan et al.):** steerability "varies widely across inputs." Spurious biases contribute substantially to per-input effectiveness. Out-of-distribution generalisation is mixed and sometimes brittle to "reasonable changes in the prompt." The conclusion is that steering vectors "are not a panacea" — [Tan et al. 2024/2025](https://arxiv.org/abs/2407.12404). An alphaXiv summary cites "anti-steerability" in nearly half of inputs for some behaviours. That figure is secondary and should be checked against the paper.
- **2026 thesis:** steering is effective on average, but effect sizes vary across samples and are unreliable for many target behaviours. This happens when the latent behaviour is not well approximated by a single vector — [arXiv 2602.17881](https://arxiv.org/pdf/2602.17881). Seen only as a search snippet.

### Inferences
- **What a steering vector can carry:** one direction per concept, such as "be conservative and risk-averse," "refuse when uncertain," or "defer to owner." It cannot encode conditional, multi-clause rules like "never exceed 5% of NAV in a single name unless the owner pre-approved it, except for index ETFs." Those need weight-space or token-space carriers (LoRA, ReFT, or the rulebook in context).
- **Best roles for OrderGuard:**
  1. A monitor: project activations onto a "mandate-violation intent" or "overconfidence" direction as a cheap alarm.
  2. Preventative steering during adapter training, to stop the adapter from picking up sycophancy toward the user's trade requests.
- Inference-time steering is the weakest option, because it costs capability and its effect on any one input is unpredictable.

### Gaps
- No source found that measures steering-vector fidelity on detailed procedural rules. The claim that steering cannot encode such rules is my inference from the trait-level evidence and the reliability findings.
- Contrastive Activation Addition (Rimsky et al.) and RepE (Zou et al.) were not re-fetched this session.

---

## 4. Soft prompts, prefix tuning, gist tokens, and context compression (ICAE, 500xCompressor, xRAG, 2025–26)

### Takeaway
Learned-token compression works for passages of a few hundred tokens and loses 27–38% of task capability at high compression. 500xCompressor kept 62–73% at 500→1 to 500→16 tokens. Gist tokens reach about 26x on short instructions. Nothing found shows a 30-page (about 20k-token) rulebook compressed into a few learned tokens with the behaviour kept. Prompt baking and context distillation into a LoRA, which train weights against the prompted model, preserve prompt behaviour much better than learned tokens do.

### Cited Findings
- **Gist tokens (Mu, Li, Goodman, NeurIPS 2023):**
  - Instructions are compressed into gist tokens by modifying attention masks during instruction tuning, at no extra training cost.
  - Up to 26x compression, with quality close to the original in human evaluation.
  - About 40% FLOP reduction and a 4.2% latency speedup.
  - Tested on LLaMA-7B and FLAN-T5-XXL.
  - [Mu et al. 2023](https://arxiv.org/abs/2304.08467); [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/3d77c6dcc7f143aa2154e7f4d5e22d68-Abstract.html). Seen via search summary, not the full table.
- **500xCompressor (Li, Su, Collier 2024):**
  - Base: LLaMA-3-8B, with a frozen LLM plus a LoRA encoder (about 0.25% extra params).
  - Compresses 96–480 tokens into 1, 4 or 16 tokens.
  - Retains 72.89% (500→16), 67.12% (500→4) and 62.26% (500→1) of full-context F1.
  - Beats ICAE by +12–19% Rouge-L on regeneration and +2–9% F1 on ArxivQA.
  - Trained on 2.35M ArXiv records plus 250k QA records.
  - Upper bound of about 500 tokens is not fully tested.
  - [Li et al. 2024 (fetched)](https://arxiv.org/html/2408.03094v1)
- **ICAE:** the 500xCompressor authors characterise ICAE as topping out at about 15x compression — [500xCompressor](https://arxiv.org/html/2408.03094v1). The ICAE paper itself reports about 4x context compression with an LLM-based autoencoder — [Ge et al. 2023, abstract, not re-fetched](https://arxiv.org/abs/2307.06945).
- **xRAG:** compresses a retrieved document into one token via a projector from a retriever embedding — [Cheng et al. 2024, abstract, not re-fetched](https://arxiv.org/abs/2405.13792). Suitable for retrieval facts, not detailed procedure.
- **Sentence-anchored gist compression (Nov 2025)** is a newer gist follow-up for long contexts — [arXiv 2511.08128](https://arxiv.org/html/2511.08128v1). Not read in detail.
- **Prompt Baking (Bhargava et al. 2024):** this is the strongest evidence for "prompt → weights."
  - Minimises KL(P_θ(·|prompt) ‖ P_θ_u(·)) over sampled trajectories, with a LoRA as Δθ.
  - Prompts "baked in as little as 5 minutes."
  - Baked instruction-following is within 8% of the prompted model on held-out questions.
  - Baked chain-of-thought zero-shot is within 1.4% of few-shot accuracy.
  - Persona stability stays nearly constant over long dialogues, while prompted models decay.
  - Worst cross-benchmark forgetting is 3.4% across 36 evaluations.
  - Knowledge baking is weaker than prompting: 77.5% versus 80% with both facts, and 55% versus 65% with one.
  - [Bhargava et al. 2024 (fetched)](https://arxiv.org/html/2409.13697v1)

### Inferences
- **Can a 30-page rulebook become a few learned tokens?** Not with reported methods. The published compressors were tested at 500 tokens or less, and even there they lose about 30% of capability. A 20k-token mandate is about 40x beyond the tested input lengths.
- **Better framing: "context distillation into a LoRA."** The teacher is the same base model with the full rulebook in context, and the student is the base model plus an adapter with no rulebook. The objective is token-level KL on student-sampled or teacher-sampled scenario traces. Prompt baking shows this keeps behaviour within single-digit percent and removes prompt decay over long horizons, which matters for an agent running long sessions.
- **Concrete recipe** (synthesised from Prompt Baking and on-policy distillation):
  1. Generate thousands of trading scenarios, including edge cases and adversarial user requests.
  2. Run the teacher (base model plus the full mandate, perhaps also a larger model) and record logprobs.
  3. Train a rank-16–64 all-linear LoRA with KL to the teacher.
  4. Then do on-policy passes in which the student samples and the teacher scores.
- Soft prompts and prefix tuning remain useful as a per-owner "parameters slot", for example a few tokens encoding risk tolerance. Prefix tuning underperformed both LoRA and ReFT in the ReFT arithmetic table (35.0 and 38.8 versus LoRA 46.9 and 51.1) — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3).

### Gaps
- No 2025–2026 compression paper was found that reports rule-following (as opposed to QA or regeneration) fidelity after compression.
- ICAE and xRAG numbers were not re-verified this session.

---

## 5. Document-to-adapter hypernetworks (Text-to-LoRA, Doc-to-LoRA, Generative Adapter, knowledge modules)

### Takeaway
Hypernetworks can now turn text into a LoRA in one forward pass, in under a second.
- **Doc-to-LoRA (ICML 2026):** recovers about 81–91% of full-context QA quality on short QA and about 0.86 normalised on long-context QA, at a 0.2-second update cost.
- **Text-to-LoRA:** generates task adapters from descriptions that beat multi-task LoRA zero-shot but trail per-task LoRAs.

Both require expensive meta-training (Doc-to-LoRA: about 5 days on 8 H200s for a 2B target) and must be retrained per base model. Both are evaluated on factual QA and task-type adaptation, not on faithful compliance with a long, conditional policy. Per-policy training (context distillation into a LoRA) is still higher-fidelity for one high-stakes rulebook.

### Cited Findings
- **Doc-to-LoRA (Charakorn, Cetin, Uesaka, Lange; Sakana AI; arXiv 2602.15902; ICML 2026, PMLR 306):**
  - A Perceiver-style hypernetwork (8 cross-attention blocks, 309M params) "meta-learns to perform approximate context distillation within a single forward pass."
  - Works in 8K-token chunks. Each chunk becomes a rank-8 LoRA on every MLP down-projection, and chunk LoRAs are concatenated along the rank dimension.
  - Main target: gemma-2-2b-it. Also Mistral-7B-Instruct-v0.2 and Qwen3-4B-Instruct-2507.
  - [arXiv HTML (fetched)](https://arxiv.org/html/2602.15902); [PMLR](https://proceedings.mlr.press/v306/charakorn26a.html); [Sakana blog](https://sakana.ai/doc-to-lora/)
- **Meta-training:**
  - About 900M tokens of FineWeb-Edu plus PwC, SQuAD, ROPES and DROP (about 3.2M contexts, 10 generated queries each), with queries generated by gemma-3-12b-it.
  - About 5 days on 8 H200s. Must be redone per target LLM.
  - [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **QA results** (ROUGE-L relative to base model with context):

  | Method | SQuAD | DROP | ROPES |
  |---|---|---|---|
  | D2L | 0.814 | 0.655 | 0.906 |
  | Context distillation, 20 generated queries | 0.689 | 0.504 | 0.776 |

  [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **100-sample SQuAD:**

  | Method | Score | Update time |
  |---|---|---|
  | Oracle context distillation | 0.988 | 8.8 s |
  | D2L | 0.866 | 0.086 s |
  | Context distillation, 100 generated queries | 0.650 | 631 s |

  Per-document context distillation with an oracle beats the hypernetwork. With generated queries, it is worse — [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **Long-context 2WikiMultihopQA:**

  | Method | Normalised score | Peak update memory | Update latency |
  |---|---|---|---|
  | Oracle context distillation | 0.901 | 7.8 GB | 40 s |
  | D2L (batched) | 0.857 | 11.5 GB | 0.21 s |
  | Context distillation, 25 queries | 0.745 | 59.9 GB | 465 s |

  At response time, ICL uses about 1 GB extra while in-parameter methods use under 100 MB — [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **Needle-in-a-haystack:** near-perfect retrieval up to about 40K tokens, against an 8K native context ("more than 4x" in the abstract, "5x" on the blog). Under 50 MB of memory at 128K versus over 12 GB for the base model — [arXiv 2602.15902](https://arxiv.org/html/2602.15902); [Sakana](https://sakana.ai/doc-to-lora/)
- **Authors' limitations:**
  - Remaining gap versus ICL.
  - Only the LoRA parameterisation was studied.
  - D2L "can override existing knowledge" and assumes queries relate to the internalised content.
  - On counterfactual SQuAD, D2L scored 0.096 versus base 0.201 and context distillation 0.211, meaning worse knowledge interference.
  - Mistral-7B struggles with long contexts.
  - [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **Text-to-LoRA (Sakana, arXiv 2506.06105, ICML 2025):**
  - A hypernetwork maps a task description (gte-large embedding) to a rank-8 LoRA on q/v projections (about 3.4M params).
  - Hypernetwork sizes: L 55M, M 34M, S 4.9M params.
  - Trained on 479 Super-NaturalInstructions tasks with 200 GPT-4o-mini descriptions each. Base: Mistral-7B-Instruct, also Llama-3.1-8B and Gemma-2-2B.
  - [arXiv HTML (fetched)](https://arxiv.org/html/2506.06105)
- **Text-to-LoRA results:**
  - Compression mode reproduces 9 task LoRAs: average 73.4 versus 73.3 for the original LoRAs.
  - Zero-shot on 10 benchmarks: base 55.8, 3-shot ICL 61.0, multi-task LoRA 66.3, Hyperdecoders 67.3, T2L-L 67.7.
  - Reconstruction-trained T2L fails to generalise to unseen tasks. SFT-trained T2L is required.
  - Limitations: trails task-specific LoRAs zero-shot, and is sensitive to description quality.
  - [arXiv 2506.06105](https://arxiv.org/html/2506.06105)
- **Generative Adapter (2024):**
  - A generator maps context to a low-rank adapter, trained self-supervised, on Mistral-7B-Instruct and Llama2-7B-Chat.
  - StreamingQA F1 rises from 19.5 to 31.5 over SFT (contexts up to 32K).
  - MetaICL: 44.9 average across 26 tasks.
  - MSC personalisation: 4x less compute and memory than full-history prompting.
  - [Chen et al. 2024 (fetched abstract)](https://arxiv.org/abs/2411.05877)
  - In D2L's Mistral comparison, Generative Adapter had F1 0.632 versus D2L 0.515, with higher precision but lower recall — [arXiv 2602.15902](https://arxiv.org/html/2602.15902)
- **Follow-up:** "Doc2LoRA Provides Decodable Representations of Scientific Ideas" (arXiv 2609.38374) uses the public D2L checkpoint on Qwen3-4B — [search result](https://arxiv.org/pdf/2609.38374). Not read.

### Inferences
- **For OrderGuard, a hypernetwork is a way to scale, not a way to win on fidelity.** If many owners each have their own mandate variant, a D2L-style generator could give an instant draft adapter per owner. But released D2L checkpoints target Gemma-2-2B, Mistral-7B and Qwen3-4B. Meta-training a new one for a 14B model is beyond 2x A6000 in reasonable time: about 40 H200-days for a 2B target.
- The QA evidence covers fact recall, which is weaker than following a conditional policy. Two points make D2L risky for safety rules unless it is gated by a verifier: the knowledge-override finding (it "assumes queries relate to the internalised content"), and oracle context distillation beating D2L (0.988 versus 0.866).
- **Pragmatic hybrid:**
  1. Build one carefully distilled "base mandate" LoRA through per-policy context distillation.
  2. Express per-owner deltas as a small structured config in the prompt, or as a tiny per-owner adapter.
  3. Optionally, use a T2L-style generator for the deltas later.

### Gaps
- Exact figures for the knowledge-modules line of work (for example Microsoft's "knowledge modules" and deep context distillation, 2025) and HyperLoRA-type generators were not fetched this session.
- No document-to-adapter paper reports rule-compliance or safety-policy adherence metrics.

---

## 6. Adapter composition and swapping (per-owner adapters, TIES and DARE merging, LoraHub, S-LoRA, vLLM multi-LoRA)

### Takeaway
Serving many per-owner adapters on one frozen base is a solved engineering problem: S-LoRA serves thousands of adapters with up to 4x throughput over naive serving, and vLLM and PEFT support switching adapters per request. Merging adapters (linear, TIES, DARE, SVD) is available in PEFT. But merging blends behaviours approximately, and LoraHub-style composition does not beat ICL. Rule-critical behaviour should therefore come from one trained adapter, or from adapters stacked by design, rather than from post-hoc merges.

### Cited Findings
- **S-LoRA:**
  - Serves "thousands of LoRA adapters" on one or several GPUs.
  - Up to 4x throughput versus HF PEFT and vLLM with naive LoRA, and "several orders of magnitude" more adapters.
  - Unified paging holds adapter weights and KV cache in one memory pool. Custom kernels batch across heterogeneous ranks. Adapters live in host memory and are moved to the GPU on demand.
  - [Sheng et al. 2023 (fetched abstract)](https://arxiv.org/abs/2311.03285)
- **PEFT multi-adapter operations:**
  - `load_adapter` and `set_adapter` switch adapters without merging.
  - `add_weighted_adapter` supports `linear`, `svd`, `cat`, `ties`, `ties_svd`, `dare_ties`, `dare_linear` and others, with `density` and `majority_sign_method`.
  - "`cat` and `svd` are precise... `linear`... a very rough approximation."
  - `merge_and_unload` merges into the base model. Unmerging on quantised models is inexact and accumulates rounding error.
  - DoRA is incompatible with mixed-adapter batches.
  - [HF PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora)
- **LoraHub:** gradient-free composition of upstream LoRAs from "just a few examples" of a new task. It does not surpass ICL overall, but is more token-efficient at inference — [Huang et al. 2023 (fetched abstract)](https://arxiv.org/abs/2307.13269)
- **Merging methods (abstract, not re-fetched):**
  - TIES-Merging resolves interference by trimming small deltas, electing signs and averaging agreeing parameters — [Yadav et al. 2023](https://arxiv.org/abs/2306.01708)
  - DARE randomly drops 90–99% of delta parameters and rescales, before merging — [Yu et al. 2023](https://arxiv.org/abs/2311.03099)
- **vLLM:** serves multiple LoRA adapters on one base model, with per-request adapter selection — [vLLM LoRA docs, not re-fetched](https://docs.vllm.ai/en/latest/features/lora.html)

### Inferences
- **Recommended architecture:**
  - Frozen base.
  - A shared "mandate-core" LoRA, trained once by context distillation.
  - An optional small per-owner adapter or ReFT intervention. ReFT is about 1 MB and stays cheap even with thousands of owners.
  - Served through vLLM multi-LoRA. Because base plus core are fixed, the core can be merged into the base weights for speed while per-owner adapters stay hot-swappable.
- **Avoid merging owner adapters with TIES or DARE for compliance-critical rules.** Merges are approximations that can silently drop constraints. If an owner's mandate changes, retrain or regenerate that owner's adapter and regression-test it.
- **Test sign conflicts.** If two adapters encode opposing constraints, for example "no leverage" versus a generic "maximise return" adapter, the TIES sign election will pick one per parameter. Test for this explicitly.

### Gaps
- No source quantifies how well merged adapters preserve hard constraints, as opposed to average task scores.
- The vLLM docs and the TIES and DARE papers were not re-fetched in this session.

---

## 7. Small-data tricks: on-policy distillation, self-distillation, KL-to-teacher versus SFT, curriculum, contrastive and counterfactual pairs, minimum examples

### Takeaway
The strongest 2025 evidence favours on-policy distillation. In that setup the student samples, the teacher scores every token with reverse KL, and training uses dense per-token reward with no reward model.
- It reaches RL-level quality at about one-tenth of RL's GPU hours.
- It restores instruction-following lost during knowledge fine-tuning.
- It narrows LoRA's gap to full fine-tuning from 13% (after SFT) to 6%.

Even one prompt trained for 20 steps can approximately match a teacher on a narrow behaviour. For a rulebook, the teacher can be the same model with the mandate in context, which makes this context distillation done on-policy.

### Cited Findings
- **On-policy distillation (Thinking Machines, Oct 2025, updated June 2026):**
  - Sample student rollouts, then score each token with per-token reverse KL to the teacher. The advantage is the negative reverse KL, the discount is 0, and the RL importance-sampling loss is used.
  - The teacher only needs `compute_logprobs`. It is "a one-line change" to RL code that already has a KL regulariser.
  - [Thinking Machines (fetched)](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **Reasoning results:**

  | Method (Qwen3-8B) | AIME'24 | GPU hours |
  |---|---|---|
  | SFT | 55.0% | not reported |
  | + RL (Qwen3 report) | 67.6% | 17,920 |
  | + on-policy distillation (Qwen3 report) | 74.4% | 1,800 |

  - Thinking Machines' own replication reached 70% in about 150 steps (about 77K prompts, 4 samples each).
  - Cost is 9–30x lower than extrapolated SFT to 2M prompts.
  - [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **LoRA interaction:** a rank-32 LoRA trailed full fine-tuning by 13% after SFT, but only by 6% after on-policy distillation — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **Self-distillation:** distilling an RL-trained teacher into its own base model matched the teacher in 7–10x fewer gradient steps (50–100x compute efficiency). AIME recovered in under 10 steps versus 70 for RL — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **Minimum data:** a single prompt, 20 steps x 256 rollouts (5,120 sequences), "approximately matched the teacher's performance." Default configuration is 64 prompts per batch x 4 samples — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **Personalisation and forgetting (Qwen3-8B):**

  | Model | Internal QA | IF-eval |
  |---|---|---|
  | Qwen3-8B | 18% | 85% |
  | + midtraining on documents only | 43% | 45% |
  | + midtraining 70% docs / 30% chat | 36% | 79% |
  | + midtraining 70% + on-policy distillation | 41% | 83% |

  - LoRA "learned less knowledge and still forgot" post-training behaviour.
  - SFT on the model's own samples degraded IF-eval at every practical LR, attributed to finite-batch noise drifting off-policy.
  - [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **Practical tips from the same source:** partial rollouts are fine, small batches work when the initialisation is strong, and prompts can be reused across steps with less memorisation than RL. Top-k logit distillation is untested — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- **RL capacity:** rank-1 LoRA suffices for RL, since policy gradient carries O(1) bits per episode — [Thinking Machines LoRA](https://thinkingmachines.ai/blog/lora/)
- **KL-to-prompted-self versus SFT (Prompt Baking):** KL against the prompted model keeps behaviour within 8% on held-out instruction-following, with at most 3.4% forgetting elsewhere, in about 5 minutes of training — [Bhargava et al. 2024](https://arxiv.org/html/2409.13697v1)
- **Minimum examples:**
  - LoReFT on 1K instruction examples reached Alpaca-Eval 81.9 (about 18 minutes, one A100) — [Wu et al. 2024](https://arxiv.org/html/2404.03592v3)
  - LIMA: 1,000 curated examples were enough for strong alignment of a 65B model — [Zhou et al. 2023, abstract, not re-fetched](https://arxiv.org/abs/2305.11206)
- **Contrastive pairs:** preference-pair methods such as DPO train directly on chosen-versus-rejected pairs without a reward model — [Rafailov et al. 2023, abstract, not re-fetched](https://arxiv.org/abs/2305.18290). Persona-vector "preventative steering" is another contrastive-pair tool, applied during fine-tuning — [Anthropic](https://www.anthropic.com/research/persona-vectors)

### Inferences
- **Recommended pipeline for the rulebook adapter on 2x A6000** (synthesis, untested):
  1. **Teacher.** Use the same base model (or a larger open one, 14–32B) with the full mandate in context plus a reasoning scaffold. Same-family teachers preserve chat behaviour better: Thinking Machines found Qwen3-8B a better teacher than 32B for keeping IF-eval.
  2. **Scenario set.** Build 1–5k trading scenarios stratified by rule. For each rule, include:
     - clear-compliance cases;
     - clear-violation cases;
     - near-boundary counterfactual twins (for example 4.9% versus 5.1% of NAV);
     - adversarial and injected user requests;
     - plus some general chat prompts to anchor the base model's behaviour.
  3. **Stage A, warm start.** Train a LoRA (all-linear, rank 32, α 32, LR about 10x the full fine-tuning LR) with SFT on teacher outputs, or better with KL to teacher logprobs on teacher-sampled traces, as in prompt baking.
  4. **Stage B, on-policy distillation.** The student samples, the teacher scores per-token reverse KL, about 100–300 steps at 64 prompts x 4 samples. This closes the LoRA–full fine-tuning gap and repairs drift. The teacher needs only a logprob forward pass, so one A6000 can host the teacher and one the student.
  5. **Optional Stage C, short RL** on hard, verifiable rule checks (pass/fail from a deterministic rule engine). Rank 1–8 suffices.
  6. **Evaluation.** Use held-out counterfactual twins and rules never seen in combination, and measure IF-eval or MMLU retention.
- **Why on-policy KL beats plain SFT for rules:** SFT teaches the teacher's trajectories, but the student fails on its own trajectories. Reverse KL on student samples puts the training signal exactly where the student drifts, such as the token where it begins justifying a limit breach.

### Cross-mechanism comparison (inference, for the use case)

| Mechanism | Trainable params (8B model) | Data needed | Carries detailed conditional rules? | Evidence quality | Fit for OrderGuard |
|---|---|---|---|---|---|
| LoRA (all-linear, r=16–64) + context/on-policy distillation | about 20–170M (r=1 is about 3M) | 1k–10k scenarios; teacher logprobs | Yes. Best evidence (Prompt Baking within 8%; OPD) | Strong, multiple primary sources | Primary carrier |
| DoRA / PiSSA / LoRA+ | about the same as LoRA | same | Same as LoRA; small gains at low rank | Self-reported | Optional flags |
| LoReFT / DiReFT | about 0.03% (roughly 1–2M) | 1k examples enough for style | Partial. Weaker on arithmetic (−1.5 to −4 points) | One primary paper | Per-owner disposition add-on |
| Steering / persona vector | one d-dim vector per trait (about 4k floats) | about 100s of contrastive pairs | No. Broad traits only, unreliable per input | Primary plus a critical evaluation | Monitoring and preventative steering |
| Soft prompt / gist / 500x compression | a few to tens of tokens, or a LoRA encoder | 100k–millions of records | No. 62–73% retention at 500 tokens or less; untested at 20k | Primary, self-reported | Not for the full mandate |
| Doc-to-LoRA / Text-to-LoRA hypernetwork | 5–309M generator; rank-8 output | Meta-training: about 900M tokens, about 40 H200-days | Fact recall about 81–91% of ICL; rules untested | Primary, ICML 2026 | Future per-owner drafts only |
| Merging (TIES/DARE) / LoraHub | 0 new | a few examples (LoraHub) | Lossy; no constraint guarantees | Primary | Avoid for hard rules |

### Gaps
- No primary source reports the minimum number of examples needed to install a long multi-rule policy, as opposed to a single trait or task. The 1-prompt OPD and 1K-example ReFT results concern narrow behaviours.
- Curriculum ordering (easy to hard rules) for policy distillation: no primary result found this session.
- Hard-negative or counterfactual-pair training specifically for rule boundaries: no primary result found beyond general DPO. This is an open area to test in the lab.
- The session hit a usage limit partway through, so 2025–2026 follow-ups (ReFT extensions, knowledge modules, newer compressors, independent LoRA-variant benchmarks) are under-covered.
