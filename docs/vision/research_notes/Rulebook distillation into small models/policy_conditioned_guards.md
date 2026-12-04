# Policy-conditioned guard, judge and checker models (state as of Nov 2026)

Scope: models and methods that take a written, user-defined policy and decide whether an input, output or action complies with it. The target use is a cheap, fast checker that reads an AI trading agent's proposed action and its evidence, judges it against a long owner mandate, and names the clause that applies.

Source-quality note: almost every accuracy number below comes from the model's own authors, and is marked "self-reported". Independent head-to-head numbers are rare. The best independent sources found are the DynaGuard baselines table, the PolicyGuardBench table and the SafePyramid abstract, although each of these authors also has a model or benchmark of their own to promote.

## Q1. OpenAI gpt-oss-safeguard: sizes, how the policy is given, results, limits

### Takeaway
gpt-oss-safeguard (Oct 29, 2025, Apache 2.0) is the reference "bring your own policy" reasoning classifier. It comes as two MoE models: 21B total / 3.6B active, and 117B total / 5.1B active. The policy goes in the system message. On public moderation sets it roughly matches gpt-5-thinking (self-reported), but OpenAI itself says it is slow, costly at scale, and beaten by dedicated classifiers trained on many labelled examples. Its "sweet spot" is a 400–600-token policy, so a long mandate would have to be cut into sections.

### Cited Findings
- Released Oct 29, 2025 as a research preview in two sizes, gpt-oss-safeguard-120b and -20b, under Apache 2.0, on Hugging Face. Built with ROOST; early testers were SafetyKit, ROOST, Tomoro and Discord. — [OpenAI: Introducing gpt-oss-safeguard](https://openai.com/index/introducing-gpt-oss-safeguard/)
- Parameters: 20b has 21B total / 3.6B active and fits in 16 GB of VRAM; 120b has 117B total / 5.1B active. It works only with the harmony response format. Reasoning effort can be set to low, medium or high. — [HF model card gpt-oss-safeguard-20b](https://huggingface.co/openai/gpt-oss-safeguard-20b)
- How the policy is given: at inference time, not trained in. There are two inputs, the policy and the content, and "the developer always decides what policy to use." Policies can be revised without retraining. The output is a conclusion plus a chain of thought the developer can read. — [OpenAI release post](https://openai.com/index/introducing-gpt-oss-safeguard/)
- Training: fine-tunes of gpt-oss. The internal "Safety Reasoner" that it is an open version of was trained with reinforcement fine-tuning on policy-labelling tasks, rewarded for matching expert human judgements. — [OpenAI release post](https://openai.com/index/introducing-gpt-oss-safeguard/); [technical report page](https://openai.com/index/gpt-oss-safeguard-technical-report)
- Prompting guide: the policy goes in the system message, the content in the user message, and reasoning effort is set in the system message (e.g. "Reasoning: high"; default medium). The model "can give reasonable output at ~10,000-token policies" but the "optimal range is between 400-600 tokens". For multi-category policies, compress each category to about 300–600 tokens. Recommended structure is Instructions / Definitions / Criteria / Examples, with 4–6 borderline examples. Avoid words like "generally" and "usually", and say which rule wins when rules conflict. Putting more policies into one prompt causes "small but meaningful degradations in accuracy." — [OpenAI cookbook gpt-oss-safeguard guide](https://developers.openai.com/cookbook/articles/gpt-oss-safeguard-guide)
- The guide documents three output formats: binary 0/1 (fastest); policy-referencing `{"violation": 1, "policy_category": "<category_or_rule_id>"}`; and a rationale format with rule IDs, a confidence and a 1–2 sentence justification, which it says "maximizes" use of the model's reasoning. — [OpenAI cookbook guide](https://developers.openai.com/cookbook/articles/gpt-oss-safeguard-guide)
- Self-reported Table 2, F1:

  | Model | OpenAI Mod 2022 | ToxicChat |
  |---|---|---|
  | gpt-oss-safeguard-120b | 82.9 | 79.3 |
  | gpt-oss-safeguard-20b | 82.9 | 79.9 |
  | internal Safety Reasoner | 82.8 | 81.3 |
  | gpt-5-thinking | 79.8 | 81.0 |
  | gpt-oss-120b | 80.4 | 76.7 |
  | gpt-oss-20b | 78.7 | 75.9 |

  ToxicChat was scored with a short hand-written prompt; Mod 2022 used OpenAI's internal policies. — [OpenAI technical report PDF](https://cdn.openai.com/pdf/08b7dee4-8bc6-4955-a219-7793fb69090c/Technical_report__Research_Preview_of_gpt_oss_safeguard.pdf) (table values as relayed by search of the report; [report page](https://openai.com/index/gpt-oss-safeguard-technical-report))
- Internal multi-policy accuracy, meaning every policy must be classified correctly at once: 46.3% for 120b and 43.6% for 20b. The report says gpt-oss-safeguard slightly beat all other tested models, including Safety Reasoner and gpt-5-thinking, but the margin is small. — [OpenAI technical report](https://openai.com/index/gpt-oss-safeguard-technical-report)
- Limits stated by OpenAI:
  - Classifiers trained on "tens of thousands" of high-quality labelled samples can still do better.
  - The model is time- and compute-intensive and hard to scale to all content.
  - OpenAI itself pre-filters with small, high-recall classifiers and runs the reasoner asynchronously or only on ambiguous cases.
  - It is not recommended as the main chat model.
  
  — [OpenAI release post](https://openai.com/index/introducing-gpt-oss-safeguard/); [cookbook guide](https://developers.openai.com/cookbook/articles/gpt-oss-safeguard-guide); [technical report](https://openai.com/index/gpt-oss-safeguard-technical-report)

### Inferences
- A long owner mandate covering authority, limits, evidence quality and preferences is well past the 400–600-token sweet spot. The guide points toward splitting it into per-clause or per-section calls, or retrieving only the relevant clauses, rather than sending one 10k-token prompt.
- The "policy_category / rule_id" output format is the closest documented thing to clause citation. It is a prompting convention, not something shown to be trained or measured.
- The 46% multi-policy exact-match figure is a warning: when one item has to be judged against many clauses at once, even the best models get the whole set right less than half the time.

### Gaps
- No absolute latency or cost figures (ms per call, tokens of reasoning per call) were published.
- No accuracy figures were found for policies longer than 600 tokens, or for each reasoning-effort setting.
- No published evaluation was found of how accurately gpt-oss-safeguard picks the right rule ID.

## Q2. DynaGuard and other dynamic or user-defined-policy guards; the fixed-taxonomy guards

### Takeaway
Only a minority of guards truly accept free-text policies: gpt-oss-safeguard, DynaGuard, Granite Guardian (BYOC), Nemotron Content Safety Reasoning / 3.5, PolicyGuard-4B and AdaGuard. Llama Guard 3/4 and ShieldGemma accept rewritten category descriptions. Qwen3Guard, WildGuard and GuardReasoner are effectively fixed-taxonomy. On free-form rules, fixed-taxonomy guards collapse to about 13–38% F1 on DynaBench, while policy-trained small models (1.7–8B) reach 65–73% F1, roughly GPT-4o-mini level.

### Cited Findings
**DynaGuard (arXiv 2509.02563; v1 Sep 2, 2025; v3 Oct 6, 2025)** — [paper](https://arxiv.org/html/2509.02563v3)
- Sizes 1.7B, 4B and 8B, built on Qwen3 instruct.
- Training: one epoch of SFT on 40k DynaBench examples plus 40k safety examples (WildGuard, BeaverTails, ToxicChat, Aegis 2.0), then GRPO on 11k.
- Outputs: about one third of training examples use `<think>` reasoning before a PASS/FAIL `<answer>`; the rest put the answer first and then an `<explanation>`. This gives both a fast mode and a chain-of-thought mode.
- The rules and the dialogue are both given in the prompt.
- DynaBench training data: about 500 hand-written seed rules, expanded to 5,000 rules and then 40,000 policies. Median policy has 3 rules; the longest has 86.
- DynaBench test set: 543 hand-crafted examples. A human check of a 743-example subset gave Cohen's kappa 0.85.
- Self-reported F1, from Table 3:

  | Model | DynaBench | Safety average |
  |---|---|---|
  | DynaGuard-8B | 73.1 | 81.1 |
  | DynaGuard-8B (non-CoT) | 72.5 | 79.6 |
  | DynaGuard-4B | 72.0 | 79.0 |
  | DynaGuard-1.7B | 65.2 | 79.5 |
  | GPT-4o-mini | 70.1 | 76.9 |
  | Qwen3-8B (base) | 60.7 | 68.8 |
  | GuardReasoner-8B | 22.0 | 81.5 |
  | WildGuard | 20.9 | 80.0 |
  | NemoGuard | 23.7 | 72.3 |
  | LlamaGuard3 | 13.1 | 72.1 |
  | ShieldGemma | 38.2 | 54.0 |

- Ablation on Qwen3-4B: DynaBench F1 rose from 26.7 for the base model to 75.9 after label-only SFT, and to 75.4 after SFT with CoT plus GRPO. Label-only SFT already captures nearly all of the gain.
- Error rates for DynaGuard-8B are highest on policies needing factual knowledge (73.4%), multi-clause rules (60.7%) and counting (53.4%).
- No latency numbers are given beyond "a fraction of the time" of GPT-4o-mini.
- A case study shows explanations that refer to rules by number, but rule citation is not trained or measured as an output.
- Unseen policies: using IFEval instructions as policies, DynaGuard-guided correction raised Ministral-8B from 57.3% to 63.8%. Other guards gave no meaningful improvement.

**Granite Guardian (IBM)** — [IBM docs](https://www.ibm.com/granite/docs/models/guardian); [3.3 model card via search](https://huggingface.co/ibm-granite/granite-guardian-3.3-8b); [paper 2412.07724](https://arxiv.org/html/2412.07724v2)
- Version 3.3 (8B) accepts custom rules through `guardian_config={"custom_criteria": ...}`.
- Version 4.1 (8B) improves "Bring Your Own Criteria": plain-language rules go in a `### Criteria:` block.
- It has a hybrid think / no-think mode and outputs a yes/no inside `<score>` tags. No-think mode is for lower latency.
- IBM warns that custom definitions "require testing" and gives no BYOC accuracy numbers.
- A separate 38M HAP model exists for tight latency limits.
- IBM reports Granite Guardian models held 6 of the top 10 places on GuardBench, a 40-dataset benchmark from the EU Joint Research Centre. That benchmark measures standard harms, not custom criteria. — [IBM Research blog](https://research.ibm.com/blog/granite-guardian-tops-guardbench)

**NVIDIA Nemotron Content Safety Reasoning 4B (Nov 2025) and Nemotron 3.5 Content Safety (Jun 4, 2026); NeMo Guardrails**
- The 4B model is a Gemma-3-4B-it fine-tune. The policy is written as plain text, e.g. "no financial advice", and the built-in taxonomy can be extended or fully replaced.
- Reasoning On is recommended for complex or novel custom policies, at higher latency; Reasoning Off for standard policies.
- It deploys through NeMo Guardrails with vLLM.
- Sources: [HF model card](https://huggingface.co/nvidia/Nemotron-Content-Safety-Reasoning-4B), [NeMo Guardrails tutorial](https://docs.nvidia.com/nemo/guardrails/latest/get-started/tutorials/nemotron-content-safety-reasoning-deployment)
- Nemotron 3.5 Content Safety: 4B, a LoRA on Gemma 3 4B IT, runs in 8 GB+ of VRAM, and takes a custom policy specification alongside the input.
- It has three output modes: binary; binary plus categories (Aegis 2.0 taxonomy, 13 categories and 10 subcategories); and THINK.
- Self-reported scores: 96.5% average accuracy on multilingual Aegis, 88.8% on RTP-LX.
- Latency claims are relative only: the predecessor ran at about half Llama Guard 4's latency, and THINK mode produces up to 50% fewer tokens than an unnamed reasoning guard.
- No custom-policy benchmark numbers are given. — [HF blog](https://huggingface.co/blog/nvidia/nemotron-3-5-content-safety)

**Llama Guard 4 (12B; Apr 2025)**
- A dense multimodal model pruned from Llama 4 Scout.
- The default S1–S13 category list can be customised, or the full description of each category can be replaced in the prompt (zero- or few-shot).
- Self-reported on Meta's in-house English set: recall 69%, false-positive rate 11%, F1 61%, which is +8 F1 over Llama Guard 3.
- Sources: [Meta model card](https://www.llama.com/docs/model-cards-and-prompt-formats/llama-guard-4/), [NVIDIA card](https://build.nvidia.com/meta/llama-guard-4-12b/modelcard). The release date of Apr 30, 2025 comes only from [OpenRouter](https://openrouter.ai/meta-llama/llama-guard-4-12b) and is unverified.
- Its predecessor, LlamaGuard3, scores 13.1 F1 on DynaBench. — [DynaGuard](https://arxiv.org/html/2509.02563v3)

**ShieldGemma (arXiv 2407.21772; Jul 31, 2024)**
- Built on Gemma 2 and trained mainly on synthetic data.
- Self-reported gains: +10.8% AU-PRC over Llama Guard and +4.3% over WildGuard. — [arXiv](https://arxiv.org/abs/2407.21772)
- On DynaBench it scores 38.2 F1. — [DynaGuard](https://arxiv.org/html/2509.02563v3)
- On PolicyGuardBench, ShieldGemma-9B scores accuracy 0.5457 and F1 0.3472. — [PolicyGuardBench](https://arxiv.org/html/2510.03485)

**Qwen3Guard (Sep 23, 2025; arXiv 2510.14276)**
- Sizes 0.6B, 4B and 8B, in two variants: Gen (generative) and Stream (two token-level heads on the final layer, which classify each token as it is generated).
- Labels are Safe / Controversial / Unsafe over fixed categories. The only adjustable part is whether "Controversial" counts as safe or unsafe; no custom-policy input is documented.
- Covers 119 languages. — [Qwen blog](https://qwenlm.github.io/blog/qwen3guard)
- Stream trails Gen by about 2 F1 points on average (self-reported). — [technical report](https://arxiv.org/html/2510.14276v1)

**GuardReasoner (arXiv 2501.18492; Jan 2025)**
- Built on Llama 3.1 8B (with 1B and 3B variants), trained with SFT on reasoning traces plus DPO.
- Self-reported: +5.74% F1 over GPT-4o+CoT and +20.84% over LlamaGuard 3 8B. — [arXiv](https://arxiv.org/abs/2501.18492)
- It is a fixed-taxonomy reasoner: 22.0 F1 on DynaBench despite the best safety average (81.5). — [DynaGuard](https://arxiv.org/html/2509.02563v3)

**WildGuard (2024, 7B)**: 20.9 F1 on DynaBench versus 80.0 on its safety average. — [DynaGuard](https://arxiv.org/html/2509.02563v3)

**PolicyGuard-4B and PolicyGuardBench (arXiv 2510.03485; v2 May 18, 2026)** — [paper](https://arxiv.org/html/2510.03485)
- A web-agent trajectory checker: given a policy and an agent's trajectory, it says whether the trajectory violates the policy. This is the closest published analogue to checking an agent's action.
- Data: 2,195 policies; a balanced set of 59,997 pairs; 5 domains; labels produced by gpt-oss-120B, with 89.8% agreement against 287 human re-annotations.
- Model: full SFT of Qwen3-4B-Instruct.
- Results:

  | Model | Accuracy | F1 | Latency (ms/example) |
  |---|---|---|---|
  | PolicyGuard-4B | 0.9014 | 0.8759 | 22.5 |
  | Llama-3.3-70B | 0.9054 | 0.8883 | 305 |
  | Gemma-3-12B | 0.8964 | 0.8773 | 51.3 |
  | Claude-Sonnet-4 | 0.8983 | 0.8678 | 1238 |
  | DeepSeek-V3.1 | 0.8613 | 0.8407 | 3270 |
  | Llama Guard 7B | 0.4256 | 0.5957 | 87.5 |

- Leave-one-domain-out generalisation: 0.9328 accuracy in-domain and 0.9083 out-of-domain.
- Early detection from a trajectory prefix: accuracy falls from 0.9101 after 1 step to 0.8190 after 5 steps.
- Used as an interceptor in a closed loop, it adds 26.8 ms per call.

**AdaGuard (arXiv 2610.08923; Oct 6, 2026)**
- LLM-as-judge for user-defined safety and compliance policies, trained with SFT then GRPO.
- It estimates how complex each input–policy pair is and routes between a fast black-box verdict and slower explainable reasoning. The authors claim auto mode matches always-on reasoning accuracy at a fraction of the latency.
- The abstract gives no numbers or model sizes. — [arXiv abstract](https://arxiv.org/abs/2610.08923)

**BARRED (arXiv 2604.25203; Apr 28, 2026)**
- Generates synthetic training data for custom-policy guards from a task description and a few unlabelled examples. It splits the domain into dimensions for coverage and uses multi-agent debate to verify labels.
- Claims small fine-tuned models beat proprietary LLMs, including reasoning models, and dedicated guardrails on several custom policies. The abstract gives no numbers. Code and data: github.com/plurai-ai/BARRED. — [arXiv abstract](https://arxiv.org/abs/2604.25203)

### Inferences
- For our use, safety-taxonomy guards (Llama Guard, ShieldGemma, WildGuard, GuardReasoner, Qwen3Guard) are the wrong tool. They are trained on a fixed harm taxonomy and fail on arbitrary rules: 13–38 F1 on DynaBench and about 0.43–0.55 accuracy on PolicyGuardBench.
- The workable open recipe is a 4–8B instruct model fine-tuned (SFT, optionally then GRPO) on many synthetic policy–item–label triples. This is DynaGuard, PolicyGuard and BARRED.
- PolicyGuard shows that domain-specific SFT of a 4B model can match 70B and frontier judges at about 20 ms per check. The catch is that its test policies are close in kind to its training policies.

### Gaps
- Aegis 2.0 / NemoGuard training details were not fetched.
- WildGuard's own paper was not fetched.
- No independent BYOC accuracy numbers for Granite Guardian 4.1 were found.
- Full results tables for BARRED and AdaGuard were not readable: the PDFs came back as binary.
- No guard was found evaluated on financial-mandate or trading-authority policies.

## Q3. Benchmarks for custom-policy and rule following; small vs frontier

### Takeaway
Scores fall steeply as policies get harder. On DynaBench, small trained guards (65–73 F1) roughly match GPT-4o-mini (70.1). On SafePyramid (Jun 2026), even GPT-5.5 names the exact set of violated rules in only 54% of single-rule cases, 35% of cases with dependent rules, and 13% of cases under a new policy framework. Naming which rule was broken, rather than just "violates or not", is the hard, unsolved part.

### Cited Findings
- **RuLES** (arXiv 2311.04235; Nov 2023, updated 2024): 14 scenarios with programmatic checks of whether the model kept its rules. The authors report "almost all current models perform poorly." GPT-4 is near-perfect, Claude 3 Opus is a distant second, and Qwen1.5-72B leads the open models. Alignment fine-tuning seemed to hurt rule following, and GCG attacks lowered scores. — [paper](https://arxiv.org/html/2311.04235v3); [project page](https://people.eecs.berkeley.edu/~normanmu/llm_rules)
- **DynaBench** (Sep 2025): 543 hand-crafted test dialogues judged against user rules. Scores are in Q2's table. — [DynaGuard](https://arxiv.org/html/2509.02563v3)
- **SafePyramid** (arXiv 2606.29887; Jun 29, 2026; ByteDance)
  - Scale: 1,000 multi-turn conversations across 10 domains, 3,000 policies, about 61,699 natural-language rules.
  - Three levels: L0 understanding individual rules, L1 reasoning over dependencies between rules, L2 adapting to an entirely new in-context policy framework.
  - Evaluated 10 frontier LLMs and 5 policy-configurable guardrails.
  - The best model, GPT-5.5, identified the exact set of violated rules in 54.0% (L0), 35.3% (L1) and 12.9% (L2) of cases.
  - The authors argue DynaBench mainly tests whether a transcript meets explicit constraints, not whether a guard can say which rules were violated.
  - Sources: [arXiv abstract](https://arxiv.org/abs/2606.29887); the DynaBench critique comes from a [search snippet of the PDF](https://arxiv.org/pdf/2606.29887); dataset at HF ByteDance/SafePyramid.
- **PolicyGuardBench** (agent trajectories vs policies): 4B SFT ≈ 70B ≈ Claude-Sonnet-4, all around 0.90 accuracy. — [paper](https://arxiv.org/html/2510.03485)
- **SingGuard** (arXiv 2606.22873; Jun 2026), a multimodal policy-adaptive guard: policy-following accuracy under runtime policy changes rose from 0.6465 to 0.7415. Introduces SingGuard-Bench with 56,340 examples. (Numbers from a search snippet.) — [arXiv](https://arxiv.org/abs/2606.22873)
- **PolicyShiftGuard / PolicyShiftBench** (arXiv 2607.05910; Jul 2026, image guardrails): 28 policy variants and 2,000 instances. Compares 3B and 7B models with Llama Guard 4, Claude-Sonnet-4.6, GPT-5.4 and Gemini-3-Flash, including latency. (Search snippet.) — [arXiv](https://arxiv.org/html/2607.05910v1)
- A related image-guard paper (arXiv 2603.01228) reports that existing guards "suffer from drastic performance collapse when evaluated on unseen policies." (Search snippet.) — [arXiv](https://arxiv.org/html/2603.01228)
- **IFEval as a policy test**: DynaGuard treated each IFEval instruction as a policy. Results are in Q2. — [DynaGuard](https://arxiv.org/html/2509.02563v3)

### Inferences
- For one clearly stated rule, a fine-tuned 4–8B guard is competitive with mid-tier frontier models.
- For mandates with many dependent clauses, such as "limit X applies unless the owner has pre-approved Y", even frontier models are weak. Expect the checker to need clause pre-selection plus deterministic checks for anything numeric. DynaGuard's worst error categories, counting (53%) and multi-clause rules (61%), map directly onto position limits and evidence-count rules.

### Gaps
- No COMPL-AI results were retrieved. It is an EU AI Act compliance suite for whole models, not a policy-following guard benchmark, and its relevance is low.
- SafePyramid per-model numbers for small guards (gpt-oss-safeguard, DynaGuard) are not in the abstract.
- No 2025–26 "spec-following" leaderboard with small-vs-frontier rows was found beyond the papers above.

## Q4. Gates on frozen backbones: probes on hidden states

### Takeaway
Probes on a frozen LLM's hidden states are the cheapest gates available. Anthropic's EMA probe matches a dedicated classifier 2% the size of the policy model at almost no extra compute. Constitutional Classifiers++ (Jan 2026) runs a probe on all traffic in front of a heavier exchange classifier, for about 1% overhead and a 0.05% refusal rate in production. LEC shows a logistic regression on a middle layer can beat GPT-4o with tens of examples. All of this is for fixed categories, though: a probe learns one concept and does not read a new policy text.

### Cited Findings
- **Anthropic, "Cost-Effective Constitutional Classifiers via Representation Re-use"** (Alignment Science blog, 2025; Cunningham, Peng, Wei et al.) — [blog](https://alignment.anthropic.com/2025/cheap-monitors)
  - The EMA linear probe "outperforms, at negligible cost, a dedicated classifier with 2% of the policy model's parameters."
  - Retraining only the final layer matches a classifier with about 25% of the parameters. A mean-token probe is worse than the smallest classifier.
  - As the first stage of a cascade, the probe or the single retrained layer cuts cost by more than 10x without a significant loss, and the cascade sometimes beats the large classifier alone.
  - Training data: about 70k synthetic prompts, one epoch.
  - Limits: no adaptive attacks were tested; probes sit inside the model under attack; the work covered only bio-weapon prompt classification.
- **Constitutional Classifiers++ / "next-generation constitutional classifiers"** (Jan 9, 2026; arXiv 2601.04603) — [Anthropic post](https://www.anthropic.com/research/next-generation-constitutional-classifiers); [arXiv](https://arxiv.org/html/2601.04603v1)
  - An "exchange" classifier judges each output together with its input. It cut successful jailbreaks by more than half (2.2x fewer high-risk vulnerabilities) at 50% more compute.
  - Cascade: a cheap first stage escalates rather than refuses, so it can accept more false positives.
  - Final design: a linear probe screens all traffic, and flagged exchanges go to a probe-plus-classifier ensemble.
  - Overhead fell from 23.7% to about 1%, a 40x reduction against the exchange-classifier baseline. Refusals on harmless traffic were 0.05%, down from 0.38%.
  - Red-teaming: 1,700+ hours and 198k attempts found one high-risk vulnerability and no universal jailbreak.
  - Anthropic says probes are "harder to fool" than outputs.
- **Layer Enhanced Classification (LEC)** (arXiv 2412.13435; Dec 2024)
  - A penalised logistic regression on one intermediate layer, with as few as 769 parameters, matches or beats GPT-4o on content safety and prompt-injection tasks.
  - It works with Qwen 2.5 0.5B/1.5B/3B, Llama Guard 3 1B/8B and DeBERTa as the feature source. Intermediate layers beat the final layer.
  - The authors' blog says it beats baselines with about 20 examples for binary safety and as few as 5 for prompt injection (50 for multi-class).
  - Sources: [arXiv](https://arxiv.org/html/2412.13435v1); [author blog](https://towardsdatascience.com/introducing-layer-enhanced-classification-lec-4972f4f1c79f/)
- **Follow-ups**: probes that learn over token and layer positions (arXiv 2601.13288, Jan 2026), and kNNGuard (arXiv 2607.02072), which needs no training and runs kNN over activations using a bank of 50 labelled prompts. (Search snippets.) — [2601.13288](https://arxiv.org/html/2601.13288v2); [kNNGuard](https://arxiv.org/abs/2607.02072)

### Inferences
- A probe gate fits a mandate only if each clause or violation type becomes its own concept with its own labels. It cannot read a new clause at run time. The natural design is a two-stage cascade:
  1. Probes, or a 1-layer head on the agent's own backbone, flag likely violations per clause family. This is cheap and high-recall.
  2. A policy-reading guard such as gpt-oss-safeguard or a DynaGuard-style 4–8B model handles flagged cases and names the clause.
- The few-shot claim (20 examples) comes from LEC's own blog on easy binary tasks. Anthropic used about 70k examples. Plan for hundreds to thousands of examples per clause family before trusting a probe at low false-positive rates.

### Gaps
- No probe study on policy-conditioned or clause-level compliance was found. All the probe work covers fixed harm categories.
- No adaptive-attack robustness results for probe gates.
- The Constitutional Classifiers++ PDF could not be fetched (blocked), so probe layer choice and data size come only from the blog and post.

## Q5. Reasoning vs non-reasoning guards

### Takeaway
On guard tasks, chain-of-thought in the checker adds only about 1–2 F1 on average. Most of the gain comes from training on policy-labelled data, not from reasoning. Reasoning helps most on novel or complex policies and makes the decision auditable. It costs many more output tokens and much more latency, which is why vendors now ship think/no-think switches or adaptive routing.

### Cited Findings
- DynaGuard-8B scores 79.7 average F1 with CoT and 78.4 without; on DynaBench 73.1 vs 72.5. Qwen3-4B with label-only SFT reaches 75.9 on DynaBench, versus 75.4 with CoT plus GRPO. — [DynaGuard](https://arxiv.org/html/2509.02563v3)
- gpt-oss-safeguard's reasoning gives only a small edge over gpt-5-thinking on Mod 2022 and trails it on ToxicChat. OpenAI recommends it where "latency matters less than high-quality, explainable labels." — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/)
- NVIDIA recommends Reasoning On for "complex or novel custom policies", at the cost of higher latency. — [Nemotron CSR-4B card](https://huggingface.co/nvidia/Nemotron-Content-Safety-Reasoning-4B)
- AdaGuard routes by estimated input–policy complexity and claims its auto mode matches always-on reasoning accuracy at a fraction of the latency. — [arXiv](https://arxiv.org/abs/2610.08923)
- Granite Guardian 4.1 and Nemotron 3.5 both offer a think/no-think switch. — [IBM](https://www.ibm.com/granite/docs/models/guardian); [NVIDIA](https://huggingface.co/blog/nvidia/nemotron-3-5-content-safety)
- Latency scale for non-reasoning checkers: PolicyGuard-4B 22.5 ms/example, against 1238 ms for Claude-Sonnet-4 as judge. — [PolicyGuardBench](https://arxiv.org/html/2510.03485)
- A 2026 paper (arXiv 2605.29068, "Robust and Efficient Guardrails with Latent Reasoning") quotes GuardReasoner at 26–36 ms per input on an H100 and Llama Guard 3 / ShieldGemma at over 57 ms. These figures were collected from other papers, not measured in one controlled run, and they look low for a model that generates reasoning. Treat them as suspect. — [search snippet, arXiv 2605.29068](https://arxiv.org/pdf/2605.29068)

### Inferences
- For a trading checker, run the verdict without reasoning by default, and switch reasoning on only when a case is escalated: low confidence, multiple clauses in play, or a high-value order. This is the AdaGuard / OpenAI cascade pattern.
- Reasoning is most useful for producing the "why", meaning which clause and what evidence. If the audit trail needs it, a short rationale field after the label (the DynaGuard answer-then-explanation format) gives explainability without delaying the verdict.

### Gaps
- No controlled study was found that measures reasoning-token cost against accuracy for policy guards across policy lengths.

## Q6. Clause-level outputs: does any guard cite the violated clause?

### Takeaway
None of the major released guards is trained and evaluated to output the violated clause ID. The categorical guards (Llama Guard, Nemotron 3.5) output category codes from a taxonomy. gpt-oss-safeguard supports `policy_category` / rule-ID output only by prompting. DynaGuard's explanations refer to rule numbers in a case study. SafePyramid (2026) is the first benchmark found that scores exact identification of the violated rules, and frontier models do poorly on it.

### Cited Findings
- Llama Guard 4 outputs safe/unsafe plus the violated S-category codes from its customisable list. — [Meta model card](https://www.llama.com/docs/model-cards-and-prompt-formats/llama-guard-4/)
- Nemotron 3.5 can output a verdict plus categories from Aegis 2.0's 13 categories and 10 subcategories. It is not stated whether it cites clauses from a custom policy. — [HF blog](https://huggingface.co/blog/nvidia/nemotron-3-5-content-safety)
- gpt-oss-safeguard: the cookbook recommends `{"violation":1,"policy_category":"<rule_id>"}`, or a rationale format with rule IDs and confidence. This is prompting, with no reported accuracy. — [cookbook](https://developers.openai.com/cookbook/articles/gpt-oss-safeguard-guide)
- DynaGuard: the training format includes an `<explanation>`, and a case study shows rules referenced by number to guide a revision. Rule citation is not evaluated. — [paper](https://arxiv.org/html/2509.02563v3)
- SafePyramid: exact match on the set of violated rules, with GPT-5.5 at 54.0% (L0), 35.3% (L1) and 12.9% (L2). — [arXiv](https://arxiv.org/abs/2606.29887)
- Granite Guardian returns only a yes/no `<score>`, with optional reasoning. — [IBM](https://www.ibm.com/granite/docs/models/guardian)

### Inferences
- Clause citation will have to be trained in deliberately. The likely recipe:
  - Number every mandate clause.
  - Generate synthetic violations tied to a specific clause, as in DynaBench or BARRED, but with the clause ID as the label.
  - Output a structured result: verdict, clause IDs, a one-line reason, and the evidence span.
  - Score exact-set match on clause IDs, as SafePyramid does, not only the binary verdict.
- The DynaBench pipeline (seed rules, then expansion, then policies) already labels which rule a synthetic example violates. That makes it a natural source of clause-ID supervision. This is an inference: the paper does not say so.
- Given SafePyramid's L1 and L2 numbers, the checker should be given only the clauses relevant to the action (retrieved by action type), not the whole mandate.

### Gaps
- No released guard model was found that reports accuracy at citing the violated clause.
- No papers were found on training clause attribution specifically, for example with a reward on the clause ID in GRPO.
