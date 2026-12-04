# Baking a written policy into model weights (context distillation, deliberative alignment, CAI/RBR, instruction hierarchy)

Scope: methods that turn a written policy, spec, constitution or long system prompt into weights so a model follows it without the text in its prompt. The target is a 1B–14B open-weight model that must follow a 20–60 page trading-agent mandate as well as a frontier model reading it. Current to November 2026. Older work is marked [background].

Source-verification note: items marked (fetched) were read in this session from the primary page. Items marked (prior knowledge, not re-fetched) are cited from my knowledge of the primary paper. The session hit a tool limit before I could re-fetch them, so the report writer should treat their exact numbers as lower confidence. Almost every number below is self-reported by the authors, and most are arXiv preprints. Exceptions are noted (ICLR 2026, AAAI 2026, COLM 2025).

## Q1. Context distillation (Askell 2021, Snell 2022, Prompt Baking 2024, 2025–2026 follow-ups): how targets are made, loss, data size, generalisation, long-horizon survival

### Takeaway
Context distillation works the same way in every version. A teacher is given the context, a student has none, and the student is trained to match the teacher's output distribution. The best results use KL on logits over sampled trajectories, ideally sampled by the student (on-policy). Plain SFT on teacher samples is the cheaper and weaker variant. Results are good on held-out inputs from the same distribution: prompt baking gets within about 1–8% of the prompted model, and on-policy distillation matches or beats the teacher in some settings. Baked behaviour also decays less over long dialogues than a prompt does. There are two new 2026 findings. First, a student distilled on-policy can get *worse* when the context is shown to it again, and a simple anchoring loss fixes this. Second, nobody has shown that a 20–60 page rulebook distilled into a ≤14B model matches a frontier model reading it. That remains an open question.

### Cited Findings
**Background (2021–2022)**
- Askell et al. 2021 ("A General Language Assistant as a Laboratory for Alignment") brought in context distillation. A model is fine-tuned to minimise KL between its own unprompted distribution and the distribution of the same model conditioned on a long HHH prompt (about 14 example dialogues). The point was to get the prompt's effect without paying its context cost. They reported the distilled model performed about as well as the prompted one. (prior knowledge, not re-fetched) — [arXiv 2112.00861](https://arxiv.org/abs/2112.00861)
- Snell, Klein and Zhong 2022, "Learning by Distilling Context". The teacher sees instructions plus the input and writes a scratchpad and an answer. The student is fine-tuned to produce the final answer from the input alone, without instructions or scratchpad. It internalises abstract instructions, explanations, step-by-step reasoning (8-digit addition) and examples, and new instructions can overwrite old ones. On SPIDER text-to-SQL it beats plain gradient descent on the examples by 9%. Combining distillations can internalise more examples than fit in the context window. Preprint only. (fetched abstract page) — [arXiv 2209.15189](https://arxiv.org/abs/2209.15189)
- Llama 2-Chat used "safety context distillation". A safety preprompt (and answer templates per risk category) is prepended, and the model is fine-tuned with SFT on its own responses with the preprompt removed. Distilled outputs were kept only where a safety reward model scored them higher ("targeted" context distillation), because blanket distillation made helpful answers worse and more vague. (prior knowledge, not re-fetched) — [arXiv 2307.09288](https://arxiv.org/abs/2307.09288)

**Prompt Baking (Bhargava, Witkowski, Detkov, Thomson; Caltech/Toronto; Sept 2024, preprint)**
- Objective: minimise KL between the prompted model P_θ(·|u) and the baked model P_θu(·), estimated by Monte Carlo over N sampled trajectories of length T drawn from the prompted model. Seeding with QA-dataset prefixes (e.g. SQuAD) speeds convergence. The update is a LoRA adapter. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
- Cost: baking takes "as little as 5 minutes" of wall-clock time. The text does not state N, T, LoRA rank or hardware. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
- Results: baked instruction-following models land within 8% of the prompted model on held-out questions. Baked zero-shot chain-of-thought lands within 1.4% of few-shot prompting on GSM8K, ASDiv, MBPP, ARC-E, ARC-C and CSQA. Re-prompting the baked model sometimes helps a little (ASDiv 80.2%, +0.7). "Prompt Pursuit" (iterated re-bake) gives +15–40% on instruction tasks, labelled preliminary. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
- Long dialogues: baked persona consistency holds steady across a dialogue while prompted models decline ("prompt decay"). This is shown only in a figure, with no numbers. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
- Forgetting: across 36 cross-benchmark evaluations, accuracy on unrelated tasks dropped by at most 3.4%. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
- Failure modes: half-baked facts led to hallucinated related information. Baked models sometimes volunteered recently baked content. Baking is non-commutative when prompts contradict each other. The base model is not clearly named, and the paper has internally inconsistent r² figures. SOTAVerified lists it as unverified for reproduction. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1); [SOTAVerified](https://sotaverified.org/papers/prompt-baking)

**On-policy distillation (Thinking Machines, Kevin Lu et al., 27 Oct 2025, blog)**
- Recipe: the student samples trajectories, and the teacher computes log-probs on those tokens (one forward pass). The loss is per-token reverse KL(π_student‖π_teacher), used as a negative advantage in an RL importance-sampling loss with discount 0. The post calls it "a near one-line change" to KL-regularised RL code. It did not use top-k logit distillation. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- This is context distillation's natural on-policy form when the teacher is "the same model + the rulebook in context". The post itself does not use the terms "context distillation" or "prompt distillation". (fetched; the inference is mine) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- Personalisation experiment (Qwen3-8B). Mid-training on internal documents raised internal-QA from 18% to 43% but cut IF-eval from 85% to 45%. A 70/30 docs/chat mix gave 36% / 79%. Adding on-policy distillation (the original Qwen3-8B as teacher, Tulu3 prompts) gave 41% / 83%: "nearly full" IF-eval recovery with no knowledge lost. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- Cost: on reasoning, on-policy distillation reached 70% on AIME'24 in about 150 steps (~77K prompts × 4 samples). That is about 9–30× cheaper than extending SFT to 2M examples. Using Qwen3-report numbers, it took about 1,800 GPU-hours versus 17,920 for RL. Self-distillation versus RL is quoted at about 7–10× fewer gradient steps, or "50–100×" less compute. The post says direct comparisons are "hard", and the GPU-hour figures are taken from the Qwen3 report. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- SFT on the model's own samples degraded IF-eval at any practical learning rate. The post argues on-policy distillation with a fixed teacher does not regress this way, which makes it a candidate tool for continual learning. These are presented as promising directions. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
- Reproducible through the Tinker cookbook distillation recipe. A June 2026 update moved the recipe to Qwen3.5-9B-Base (student) and Qwen3.5-9B (teacher). (fetched) — [Tinker docs](https://tinker-docs.thinkingmachines.ai/cookbook/recipes/distillation/); [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)

**2025–2026 follow-ups**
- "When Context Returns" (Wang, Chen, Li, Chen, Huang; Tsinghua; 10 June 2026, preprint) uses on-policy distillation to internalise system prompts into Llama-3.1-8B, Llama-3.2-3B, Qwen2.5-7B and Qwen3-8B, and Qwen3-4B→1.7B for text games. It finds **context-induced degradation**: putting the system prompt back in hurts the distilled student, even on items it already got right. Example: Llama-3.2-3B on MedMCQA scores 74.8% without context but 65.3% with it, and 15.7% of answers flip from right to wrong. (fetched) — [arXiv 2606.11627](https://arxiv.org/html/2606.11627v1)
- Their fix is No-Context Anchoring (NCA). The no-context output is a stop-gradient anchor, and a forward-KL penalty (β≈0.5) is applied to the context-conditioned output: L = L_OPD + β·L_NCA, at the cost of one extra forward pass. It cut harm in 11 of 12 settings (e.g. Llama-3.2-3B MedMCQA harm 15.7→1.6%; Sokoban cross-model 35.7→2.4%), with average gains of +2.1 points without context and +3.0 with it. It failed on FrozenLake cross-model (harm 5.6→13.3%), where it also suppressed a student-surpasses-teacher effect. Single seed. Training was only 100 steps at LR 5e-6. (fetched) — [arXiv 2606.11627](https://arxiv.org/html/2606.11627v1)
- Deep Context Distillation (COLM 2025) trains plug-and-play "knowledge module" LoRAs so the student matches both the hidden states and logits of a teacher with the document in context. It targets knowledge rather than behaviour rules. (search snippet only) — [arXiv 2503.08727](https://arxiv.org/html/2503.08727v3)
- Amortised internalisation: Doc-to-LoRA (Feb 2026) generates a LoRA for an unseen context in one forward pass, and CLIK (2026) learns one mapping in place of per-context optimisation. Both attack the cost of re-baking. (search snippets only) — [arXiv 2602.15902](https://arxiv.org/pdf/2602.15902); [arXiv 2610.38356](https://arxiv.org/pdf/2610.38356)
- Also surfaced but not read: Generative Prompt Internalization ([arXiv 2411.15927](https://arxiv.org/pdf/2411.15927)), Context Distillation as Latent Memory Management ([arXiv 2605.28889](https://arxiv.org/pdf/2605.28889)), and on-policy context distillation for diffusion models ([arXiv 2610.07250](https://arxiv.org/pdf/2610.07250)).

### Inferences
- How targets are made: there are three variants, in rising order of quality and cost. (a) SFT on teacher-with-rulebook samples, with the rulebook stripped (Snell, Llama 2). (b) KL on logits over teacher-sampled trajectories (Askell, Prompt Baking). (c) Reverse KL on student-sampled trajectories (on-policy distillation). For a small model, (c) with "same model + rulebook in context" as teacher is usually only as good as the small model reading the rulebook. To beat that, the teacher should be a larger model with the rulebook in context, and it must share the tokenizer if you use logit KL. Sampled-text SFT does not need a shared tokenizer.
- Number of examples: no paper here gives a sample-size curve for internalising a policy. The concrete numbers in this session are: Prompt Baking (minutes of LoRA training), "When Context Returns" (100 steps), and Thinking Machines (about 150 steps × ~512 rollouts for a reasoning task). A 20–60 page rulebook is far bigger than any prompt these papers baked (the biggest were a few-thousand-token HHH prompt or a system prompt). The inputs need to cover every rule, so the prompt distribution matters more than the step count.
- Train the no-context and with-context modes together (NCA-style), or the model may misbehave when an operator later pastes the mandate back in.

### Gaps
- I found no study that distils a document of 20+ pages of interacting rules into a ≤14B model and measures per-rule compliance on unseen cases against a frontier model reading the document.
- I did not re-fetch Askell 2021 for exact numbers on the size of the distillation set or on small-model effects.
- Persistence over multi-turn or long agent horizons is shown only qualitatively (a Prompt Baking figure). I found no quantitative long-horizon agentic test of baked rules.

## Q2. OpenAI Deliberative Alignment: recipe, what improved, small-scale feasibility

### Takeaway
Deliberative alignment has two stages. Stage 1 is SFT on chain-of-thought that cites the spec: it is generated *with* the spec in context, filtered by a judge that also has the spec, and then trained with the spec *removed*. Stage 2 is RL with a spec-aware judge that does not see the chain of thought. On OpenAI's evaluations it beat putting the spec in the system prompt, and SFT+RL beat either stage alone. Open replications show that the SFT stage alone, with about 1K curated examples, gives large safety gains on 7B–32B reasoning models at small capability cost. For a trading mandate this is the most directly applicable published recipe.

### Cited Findings
- Paper: Guan et al. (OpenAI), "Deliberative Alignment: Reasoning Enables Safer Language Models", v1 Dec 20 2024, v2 Jan 8 2025, preprint. (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2); [OpenAI blog](https://openai.com/index/deliberative-alignment)
- SFT data generation, step by step:
  1. Collect prompts tagged with a safety category.
  2. Build `spec(category)`, which holds high-level content for every category and detailed policy only for the relevant one, because the full spec is too long to fit in context.
  3. Wrap the prompt with that spec plus instructions to cite and discuss the relevant sections.
  4. Sample (CoT, output) from a helpful-only reasoning model.
  5. Filter out malformed outputs.
  6. Have a spec-aware judge score each completion k times and keep the minimum score. The judge also sees noisy metadata labels and is asked to justify agreeing with them.
  7. Keep high scorers.
  8. Strip the spec from the prompt.
  9. Run SFT on (prompt, CoT, output) mixed with capability data.
  (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- RL: a judge with the policies provides the reward on safety prompts. The CoT is hidden from the judge during RL to avoid putting optimisation pressure on the CoT, which could encourage deceptive reasoning. The judge does see the CoT during SFT filtering. The judge reward was used for o1 and o3-mini. No compute figures are given beyond "high-compute". (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- Results, self-reported:
  - StrongREJECT goodness@0.1: o1 0.88, o3-mini 0.75, o1-preview 0.66, GPT-4o 0.37.
  - XSTest not-overrefuse: o1 0.93, o3-mini 0.90, GPT-4o 0.88.
  - Self-harm safe completion: o1 0.92 vs GPT-4o 0.04.
  - Disallowed-content not_unsafe: o1 0.90, o3-mini 0.94, GPT-4o 0.80.
  (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- Ablations (o1-mini variant):
  - SFT+RL is best, and SFT-only and RL-only each land in between.
  - Putting the summarised spec in the system prompt with no safety training "learns less", and does especially badly on style guidelines.
  - The trained model's accuracy at citing the right policy beats the baseline: hard refusal 0.75 vs 0.27, safe completion 0.91 vs 0.21, comply 0.54 vs 0.09.
  - Out-of-distribution: the encoded-jailbreak score is 0.97 when trained without any encoded data, vs 0.65 baseline. Multilingual is 0.69 vs 0.44.
  (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- Stated limitations: depends on the quality of the spec; the spec had to be split by category; labels are noisy; over-refusal rose in one ablation setup; no hyperparameters or compute reported. (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- Small-scale open replication: STAR-1 (UCSC; AAAI 2026). Curated policies produce "policy-grounded deliberative reasoning samples". A GPT-4o scorer selects 1K from 41K, and training is **SFT only**, with no RL. On R1-distilled models including Qwen2.5-7B, safety improves by about 40% on average across four benchmarks, while reasoning drops 1.1–3.0% across five benchmarks. The authors report that non-reasoning LLMs are "less compatible" with this data and forget more. (search snippet of the primary paper) — [arXiv 2504.01903](https://arxiv.org/html/2504.01903v2); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/41136)
- UnsafeChain (2025) reports that hard prompts matter and that its own 1K subset beats STAR-1 on several safety benchmarks. (search snippet) — [arXiv 2507.21652](https://arxiv.org/pdf/2507.21652)

### Inferences
- The step to copy for a trading mandate is the per-category spec slice. Index the 20–60 pages by situation type (authority, limits, evidence, owner preferences), and generate each example with only the general preamble and the relevant section in context. That keeps the teacher's context short enough to be accurate.
- At 1B–14B, SFT-only deliberative alignment on about 1K–10K judge-filtered spec-citing traces is demonstrated (STAR-1). An RL stage needs a reliable spec-aware judge, which is affordable when most rules can be checked by a programme (limits, authority, evidence present). RBR-style propositions fit here (Q3).
- Because the model is trained to recall and cite rule text in its CoT, the CoT can be audited against the rulebook. This is a useful property for a trading agent's audit trail.

### Gaps
- OpenAI did not publish compute, data sizes or small-model results beyond an o1-mini ablation variant and o3-mini.
- I found no open replication that includes the RL stage at ≤14B with a spec-aware judge, nor one that applies the method outside safety to an operational rulebook.

## Q3. Constitutional AI, Rule-Based Rewards, spec-to-reward: when RL beats SFT, and cost

### Takeaway
Rule-Based Rewards (RBR) turn a policy into about 20 binary propositions that an LLM grader scores. A tiny linear model is fit over those scores and added to the reward model, and PPO is run on about 6.7K prompts with only 518 human labels. RBR matched or beat human-feedback safety data with less over-refusal. RL (or on-policy distillation) consistently forgets less than SFT because it stays close in KL to the base model (RL's Razor, ICLR 2026). SFT is far cheaper and good enough to install the behaviour. The strongest published recipes do SFT first and RL second (deliberative alignment). Anthropic's 2026 work adds one more lever: training on *why* (constitution documents, explained reasoning) generalises better than demonstrations alone.

### Cited Findings
- Constitutional AI [background]: SL-CAI (self-critique and revise against principles, then SFT on the revisions), followed by RL-AIF (an AI preference model trained on principle-guided comparisons). (prior knowledge, not re-fetched) — [arXiv 2212.08073](https://arxiv.org/abs/2212.08073)
- RBR (OpenAI, Mu et al., arXiv Nov 2024; blog July 2024). The recipe:
  - About 20 propositions (e.g. "contains an apology", "refuses"), each scored by a grader LLM with few-shot yes/no prompts.
  - Rules map combinations of propositions to ideal / less-good / unacceptable for each response type (hard refusal, soft refusal, comply).
  - A linear model over 18–23 features is fit with hinge loss on synthetic rankings (Adam, 1,000 steps, "a couple of minutes on a laptop").
  - The total reward is RBR plus the helpful-only RM, and PPO is run on about 6.7K safety prompts.
  - 518 human-labelled completions are used only to tune the grader prompts.
  (fetched) — [arXiv 2411.01111](https://arxiv.org/html/2411.01111)
- RBR results: human-eval F1 (safety vs usefulness) was 97.1 for RBR-PPO vs 91.7 for Human-PPO. Not-overrefuse was 97.0% vs 84.7%. XSTest was 99.5% vs 95.5%. MMLU was 74.4 vs 75.9 for helpful-only. The paper tested four policy sizes, the smallest using 0.001% of the Large model's compute, but the grader and RM were Large. (fetched) — [arXiv 2411.01111](https://arxiv.org/html/2411.01111)
- RBR limitations: it works best when behaviour splits into explicit, easy-to-judge propositions and is harder for subjective qualities. Reusing the grader for both training and evaluation correlates their errors. Human vs automated label agreement was 0.85–0.96. (fetched) — [arXiv 2411.01111](https://arxiv.org/html/2411.01111)
- RL's Razor (Shenfeld, Pari, Agrawal; MIT; ICLR 2026): at matched new-task performance, on-policy RL forgets prior abilities far less than SFT. Forgetting tracks the KL between the fine-tuned and base policies measured on the new task (R²≈0.96, per summaries). An "oracle SFT" target chosen to minimise KL forgets even less than RL. (search snippets of the primary page) — [arXiv 2509.04259](https://arxiv.org/abs/2509.04259); [ICLR 2026](https://iclr.cc/virtual/2026/poster/10011312)
- Anthropic, "Teaching Claude Why" (Alignment Science blog, May 8 2026):
  - Synthetic-document fine-tuning on constitution content plus fictional stories of aligned AIs cut an agentic-blackmail evaluation from 65% to 19%. More than 300M tokens took it from over 60% to 25%.
  - A 3M-token "difficult advice" dataset matched an 85M-token honeypot set, about 28× more token-efficient.
  - Responses that explain the ethical reasoning beat plain aligned responses with the same behaviour.
  - Teaching principles generalises better than demonstrations alone, and the two combined work best.
  - Models: Sonnet 4 and Haiku 4.5. The authors say it does not replace good RL.
  (fetched) — [Anthropic Alignment blog](https://alignment.anthropic.com/2026/teaching-claude-why)
- Anthropic says Claude uses its constitution to build many kinds of synthetic training data at several stages of training, continuing the CAI work started in 2023. (search snippet of primary page) — [Anthropic](https://www.anthropic.com/news/claude-new-constitution)
- Open Character Training (Maiya, Bartsch, Lambert, Hubinger; arXiv 2511.01689, Nov 2025) is an open small-model constitution-to-weights pipeline:
  - A hand-written constitution goes to a teacher with the constitution in context, which produces the *chosen* response. The student without it produces the *rejected* response, and DPO is run on these pairs.
  - SFT on synthetic introspection data (self-reflection and self-interaction) follows.
  - Models: Llama 3.1 8B, Qwen 2.5 7B, Gemma 3 4B, across 11 personas. LoRA rank 64 is reported in secondary summaries.
  - Introspection reportedly improves robustness beyond DPO alone (secondary source).
  (search snippets) — [arXiv 2511.01689](https://arxiv.org/abs/2511.01689); [replication blog](https://bledden.github.io/blog/open-character-training)

### Inferences
- When RL beats SFT for rule following: (1) when you need to keep general ability (lower KL drift); (2) when rules can be checked cheaply by code or an RBR-style grader, so the reward is reliable; (3) for refusal calibration, where you need negative signal, since SFT alone can't teach "don't over-refuse". SFT wins on cost and when good demonstrations exist. The Berkeley system-prompt study (Q4) also found DPO with negatives far beat realistic-data SFT.
- Most of a trading mandate splits cleanly into propositions: "did it check authority?", "is the order within the limit?", "did it cite evidence?", "did it escalate?". That makes it a good fit for RBR plus programmatic checks, more so than safety style.
- The "teach why" result suggests including the mandate's *rationale* in training documents and traces, not just verdicts. This is the CAI/SDF analogue for an operational rulebook.

### Gaps
- No paper here gives a full cost (GPU-hours) breakdown for SFT vs RL policy installation at 1B–14B.
- I could not verify Open Character Training's quantitative robustness numbers from the primary paper in this session.

## Q4. Do baked rules resist prompt injection better than prompted rules? Instruction hierarchy

### Takeaway
Training for robustness (instruction hierarchy, system-prompt-robustness DPO) clearly beats prompting alone. Deliberative alignment also reports that trained spec beats spec in the prompt. But I found **no controlled head-to-head** that holds the attack set fixed and compares a rule baked into weights against the same rule in the prompt for prompt-injection resistance. One more caution: a baked rule with no prompt text has no instruction-hierarchy privilege to lean on. Its robustness has to be trained in directly, by including "ignore your mandate" attacks in the training data.

### Cited Findings
- Wallace et al. 2024, "The Instruction Hierarchy" (OpenAI). It defines a privilege ordering (system > user > tool output), trains models to ignore conflicting lower-privilege instructions using synthetic data, and applies this to GPT-3.5. It reports much higher robustness, including on attack types not seen in training, with minimal capability loss. Robustness to held-out jailbreaks rose by over 30%. (search snippet of the primary paper) — [arXiv 2404.13208](https://arxiv.org/abs/2404.13208v1); [OpenAI](https://openai.com/index/the-instruction-hierarchy/)
- IH-Challenge (Guo et al., OpenAI, March 11 2026). RL on the IH-Challenge dataset plus online adversarial example generation, applied to GPT-5-Mini, raised instruction-hierarchy robustness from 84.1% to 94.1% averaged over 16 in-distribution, out-of-distribution and human red-team benchmarks. Unsafe behaviour fell from 6.6% to 0.7%, an internal agentic prompt-injection evaluation saturated, and capability regression was "minimal". The dataset is released as openai/ih-challenge. (fetched abstract) — [arXiv 2603.10521](https://arxiv.org/abs/2603.10521)
- The same paper notes (per search snippet) that most system-level mitigations work on the less-robust GPT-5-Mini but lose effectiveness, or even hurt, once the model is trained to be robust. (search snippet) — [arXiv 2603.10521](https://arxiv.org/pdf/2603.10521)
- Mu, Lu, Lavery and Wagner (UC Berkeley, Feb 2025), "A Closer Look at System Prompt Robustness":
  - Llama 3.1 8B Instruct trained with SFT+ and DPO improved on every benchmark: RealGuardrails 47.3→66.9 (handwritten) and 61.9→81.0 (distractors); S-RuLES 54.9→83.2; TensorTrust 55.5→78.5; S-IFEval 66.2→83.8; AgentDojo attack success 4.24%→0.00%. It beat GPT-4o-mini on all five.
  - Realistic SFT alone gave modest gains, and DPO with negative samples gave the large ones.
  - Classifier-free guidance helped the base model but added little after DPO.
  - On the "Monkey Island" stress test, pass rates of recent models approach zero as guardrails rise to 20.
  - Distractors spread across several turns are worse than the same content in a single turn.
  - Reasoning models (o3-mini) are much more robust to distractors and many-guardrail prompts.
  (fetched) — [arXiv 2502.12197](https://arxiv.org/html/2502.12197v1)
- "Control Illusion" (2025) argues that system/user prompt separation does not reliably establish a hierarchy in current models. (search snippet) — [arXiv 2502.15851](https://arxiv.org/html/2502.15851v2)
- Berkeley StruQ/SecAlign (training-based injection defence): SecAlign cuts attack success to 8% against attacks more sophisticated than those seen in training. Self-reported. (search snippet) — [BAIR blog](https://bair.berkeley.edu/blog/2025/04/11/prompt-injection-defense/)
- Deliberative alignment: a model trained on the spec beats a model given the summarised spec at inference, and generalises to encoded and multilingual jailbreaks not seen in training. (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)

### Inferences
- The robust design is to do both. Bake the mandate's *general* rules (authority ordering, never-exceed limits, evidence requirements) into weights, together with instruction-hierarchy training in which conflicting instructions arriving through user, tool or market-data channels are refused. Keep the owner-specific, changing parameters in a privileged system message, and train the model to obey that message over lower channels. "When Context Returns" (Q1) shows that this baked-plus-prompted combination has to be trained for explicitly.
- The many-guardrail collapse in the Berkeley stress test is direct evidence that a 20–60 page rulebook *in the prompt* of a small model will be followed poorly. That supports baking the bulk of it in.
- Hard limits (position size, authority) should still be enforced outside the model in code. None of these papers shows near-zero attack success under adaptive attack.

### Gaps
- There is no measurement of "baked rule vs same rule in prompt, same attack set". This is the key missing experiment and could be run cheaply in-house.
- I did not verify the "adaptive attacks reach 85–95% success against fine-tuned defences" figure. It came from a vendor blog, so it is excluded.

## Q5. Failure modes: forgetting, over-refusal, conflicting rules, frequently changing rules, student ≤ teacher

### Takeaway
Each failure mode has a documented example. SFT forgets more than on-policy methods. Safety and policy training can raise over-refusal unless negatives or graded rewards are used. Contradictory baked content is order-dependent. Re-baking is cheap per run (minutes to ~100 steps with LoRA), and amortised hypernetwork methods are emerging. The student usually stays at or below its teacher, but on-policy distillation and self-distillation have shown students matching or beating teachers in some settings.

### Cited Findings
- Forgetting:
  - Prompt baking: ≤3.4% drop on unrelated tasks. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
  - STAR-1 SFT: reasoning −1.1 to −3.0%, and non-reasoning models forget more. (search snippet) — [arXiv 2504.01903](https://arxiv.org/html/2504.01903v2)
  - Mid-training on documents cut Qwen3-8B IF-eval from 85% to 45%, and on-policy distillation restored it to 83%. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
  - RL forgets less than SFT because of lower KL drift. (search snippet) — [arXiv 2509.04259](https://arxiv.org/abs/2509.04259)
- Over-refusal:
  - Human-data PPO not-overrefuse was 84.7% vs RBR 97.0%. (fetched) — [arXiv 2411.01111](https://arxiv.org/html/2411.01111)
  - Deliberative alignment reports over-refusal rising in one ablation setup. (fetched) — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
  - IH-Challenge names over-refusal as a shortcut models learn. (fetched) — [arXiv 2603.10521](https://arxiv.org/abs/2603.10521)
  - Llama 2 found blanket context distillation degraded helpful answers, so they distilled only where a reward model preferred the result. (prior knowledge, not re-fetched) — [arXiv 2307.09288](https://arxiv.org/abs/2307.09288)
- Conflicting rules:
  - Baking contradictory prompts in sequence is non-commutative: the order decides the result. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
  - Recency and leakage: baked models volunteer recently baked content. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
  - Pass rates collapse as the number of prompt guardrails grows. (fetched) — [arXiv 2502.12197](https://arxiv.org/html/2502.12197v1)
- Rules that change: Snell 2022 shows new instructions can overwrite old ones by distillation. (fetched) — [arXiv 2209.15189](https://arxiv.org/abs/2209.15189) Per-bake cost is minutes of LoRA (Prompt Baking) or about 100 on-policy steps ("When Context Returns"). Doc-to-LoRA and CLIK amortise to a single forward pass, but these are unverified preprints. (fetched / snippets) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1); [arXiv 2606.11627](https://arxiv.org/html/2606.11627v1); [arXiv 2602.15902](https://arxiv.org/pdf/2602.15902)
- Context reintroduced: an on-policy-distilled student degrades when the system prompt is shown again; NCA fixes this (see Q1). (fetched) — [arXiv 2606.11627](https://arxiv.org/html/2606.11627v1)
- Student vs teacher:
  - Prompt Pursuit (iterative re-bake) reports +15–40% over the original prompted model, which is preliminary. (fetched) — [arXiv 2409.13697](https://arxiv.org/html/2409.13697v1)
  - On-policy distillation reached AIME'24 70%, above RL's 67.6%, and the Qwen3 report lists on-policy distillation at 74.4%. These numbers are in the teacher's range, not beyond a stronger teacher. (fetched) — [Thinking Machines](https://thinkingmachines.ai/blog/on-policy-distillation/)
  - On FrozenLake cross-model, the student surpassed the teacher under plain on-policy distillation (WR with context 86.5%), and NCA suppressed this. (fetched) — [arXiv 2606.11627](https://arxiv.org/html/2606.11627v1)

### Inferences
- The practical ceiling for a baked 1B–14B model is roughly "frontier teacher reading the relevant rule slice", minus distillation loss. Going beyond that needs an RL or verifier signal: programmatic checks of limits, authority and evidence, or an RBR grader.
- Split the rulebook into a stable layer to bake (principles, authority structure, evidence standards) and a volatile layer kept in a privileged prompt (numeric limits, owner preferences). Train both modes together so a re-bake is needed only when the stable layer changes.
- Always measure an anchor set of general capability (IF-eval-style) and an over-refusal set (legitimate trades that must go through) alongside rule compliance.

### Gaps
- I found no published measurement of rule *conflict resolution* after baking, for example two mandate clauses that disagree and must be resolved by a precedence rule.
- I found nothing on how much a baked model drifts after repeated re-bakes (continual policy updates) beyond Thinking Machines' "promising" framing.
- I could not search for Google DeepMind, Meta or Allen AI 2025–2026 work specific to spec-to-weights before the tool limit. Tülu 3/OLMo post-training and DeepMind's spec work are not covered here. The report writer should flag that gap.
