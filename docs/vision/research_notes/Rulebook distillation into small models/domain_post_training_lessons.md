# Domain post-training for narrow, rule-heavy professional tasks: what has worked and what has not (as of Nov 2026)

Scope note: these notes cover small and mid-size models post-trained to follow rules, guidelines or policies in finance, compliance, legal, clinical and content-moderation settings. Work from 2023–2024 is marked **[background]**. Nearly all headline numbers are **self-reported** by the authors or vendors. Few have been reproduced independently, and this is flagged where it matters. Target use case: a small model that checks whether an autonomous trading agent's actions follow an owner's written mandate and evidence standards.

---

## 1. Finance: FinGPT, BloombergGPT, Fin-R1-style reasoning models, compliance/regulatory checkers, KYC/AML, mandate/suitability checking

### Takeaway
The finance record runs in one direction. Expensive domain pretraining (BloombergGPT) was overtaken by prompted general models within months. Cheap adaptation (LoRA/SFT on 7–8B bases) and then SFT followed by RL (Fin-R1, FinGuard) became the pattern that works. The 2026 result closest to the use case is FinGuard. It is an 8B Qwen3 guard model for regulatory non-compliance, trained with SFT plus self-play RL, and it reports beating GPT-5.1 and dedicated guard models. No published work trains a small model specifically to check investment-mandate compliance. Mandate adherence is benchmarked, not trained.

### Cited Findings

**BloombergGPT (continued/from-scratch domain pretraining) [background, 2023]**
- 50B-parameter model trained on a 363B-token financial corpus built from Bloomberg's data, plus 345B general-purpose tokens — [Wu et al., arXiv 2303.17564](https://arxiv.org/abs/2303.17564)
- Estimated final training compute was about 0.65M GPU-hours, or about $2.67M (FinGPT authors' estimate, not Bloomberg's figure). Other sources cite about $2.7M–$3M — [FinGPT paper, arXiv 2306.06031](https://arxiv.org/pdf/2306.06031); [FinLoRA docs](https://finlora-docs.readthedocs.io/en/latest/benchmark_results/resources.html)
- Overtaken: Li et al. (EMNLP 2023 Industry) found that prompted ChatGPT/GPT-4 beat BloombergGPT on nearly every financial task they tested except NER. Example: on one sentiment dataset, GPT-4 5-shot scored 0.86 against BloombergGPT 5-shot at 0.51 (BloombergGPT numbers taken from Wu et al.'s paper). Earlier preprint versions were less favourable to GPT-4 on NER and sentiment — [Li et al., arXiv 2305.05862](https://arxiv.org/abs/2305.05862v2); [ACL Anthology](https://aclanthology.org/2023.emnlp-industry.39)

**FinGPT (LoRA on open bases) [background, 2023]**
- Positioned as the cheap alternative to BloombergGPT, with adaptation cost "less than $300 per training". The FinGPT instruction-tuning benchmark reports $302.4 total for 6 base models × 4 tasks (30 GPU-hours at $3.36/h). FinLoRA estimates about $15–17 per run on A5000s — [FinGPT, arXiv 2306.06031](https://arxiv.org/pdf/2306.06031); [FinGPT instruction-tuning benchmark, arXiv 2310.04793](https://arxiv.org/pdf/2310.04793); [FinLoRA docs](https://finlora-docs.readthedocs.io/en/latest/benchmark_results/resources.html)

**FinBen (benchmark evidence) [background, 2024]**
- 36 datasets across 24 financial tasks. Closed commercial LLMs lead overall. GPT-4 leads on quantification, extraction, numerical reasoning and stock trading. "Instruction tuning boosts simple task performance but falls short in improving complex reasoning and forecasting" — [FinBen, arXiv 2402.12659](https://arxiv.org/html/2402.12659v2)
- FinMA-7B (domain fine-tuned) beat GPT-4 on quantification tasks but struggled on information extraction. Only models above 70B could generate trading actions. 7B and 13B models "fail to handle multiple input sources and complex instructions" — [FinBen NeurIPS 2024 slides](https://nips.cc/media/neurips-2024/Slides/97525.pdf)

**Fin-R1 (SFT then GRPO RL, 2025; v4 Feb 2026)**
- Base model: Qwen2.5-7B-Instruct. Data: about 60,091 chain-of-thought samples distilled and filtered from financial benchmarks. Method: SFT, then GRPO — [Fin-R1, arXiv 2503.16252](https://arxiv.org/abs/2503.16252)
- Ablation, averaged over 5 financial benchmarks: base 65.6, RL-only ("Fin-R1-Zero") 67.8, SFT-only 71.9, SFT+RL 75.2. ConvFinQA 85.0, FinQA 76.0. The authors report that GRPO alone gives modest gains and often produces incoherent outputs, so SFT on reasoning traces does most of the work — [Fin-R1 v4](https://arxiv.org/html/2503.16252v4)
- The paper claims the model beats DeepSeek-R1-Distill-Llama-70B. The HF card claims it beats full DeepSeek-R1 on FinQA/ConvFinQA. These are self-reported, and small table discrepancies exist between the HF card and arXiv (e.g. 61.0 vs 61.4) — [HF model card](https://huggingface.co/SUFE-AIFLM-Lab/Fin-R1/blob/refs%2Fpr%2F1/README_en.md)

**Compliance and regulatory checkers (2025–2026)**
- **FinGuard (May 2026)**: Qwen3-8B. A regulation-driven pipeline induces a compliance-risk taxonomy straight from regulatory documents and generates grounded training data "without predefined violation categories". Training is SFT followed by self-play RL. The authors claim it "substantially outperforms all baselines", including dedicated guard models, Qwen3.5-397B-A17B and GPT-5.1, on FinGuard-Bench, which uses Chinese financial regulations with expert query- and response-level labels. It reportedly keeps general safety ability and "can adapt to unseen institution-specific policies using policy documents alone". Single jurisdiction and single language. Exact numbers and data sizes were not retrievable here (PDF text not extractable) — [FinGuard, arXiv 2605.29427](https://arxiv.org/abs/2605.29427v1)
- **Compliance-to-Code (2025)**: a Chinese financial-regulation dataset that turns rules into executable compliance-check code. SFT on Qwen3-8B "substantially improves" structural parsing and compliance-code generation — [arXiv 2505.19804](https://arxiv.org/html/2505.19804v3)
- **RKEFino1 (2025)**: Fino1, itself LLaMA-3.1-8B-Instruct fine-tuned for financial reasoning, further fine-tuned for Digital Regulatory Reporting with regulation knowledge — [arXiv 2506.05700](https://arxiv.org/abs/2506.05700?context=cs)
- **COLING 2025 Regulations Challenge**: entries included Llama fine-tunes and continued pretraining of LLaMA-3.1-8B on a regulatory corpus followed by fine-tuning. The winning team's overall score was 54.8%, a sign of how hard regulatory QA/extraction remains for 8B models — [FinNLP 2025 proceedings](https://aclanthology.org/2025.finnlp-1.39.pdf); [FinNLP 2025.43](https://aclanthology.org/2025.finnlp-1.43.pdf)
- **CALLM (Nov 2025)**: a compliance framework built deliberately on about 3B models for reproducibility and adoption. Details not verified — [arXiv 2511.07803](https://arxiv.org/pdf/2511.07803v1)

**KYC/AML assistants**
- Evidence is mostly vendor material. A European digital bank fine-tuned Llama 3 with LoRA on its own casework to draft alert briefings and case narratives (vendor case study, outcomes unverified) — [SumatoSoft case study](https://sumatosoft.com/wp-content/uploads/2026/07/A-private-LLM-compliance-copilot-for-a-European-digital-bank-SumatoSoft-Case-Study.pdf)
- Flagright reports a regulator penalising a bank over vague alert-disposition records. It calls hallucinated transactions in narratives a critical risk and uses PII placeholders that are mapped back after generation — [Flagright blog](https://www.flagright.com/post/llms-for-disposition-narratives-why-flagright-built-its-own-privacy-first-ai-infrastructure)
- Academic AML triage work favours retrieval-bundled evidence and a structured output contract that requires citations, rather than free generation — [arXiv 2604.19755](https://arxiv.org/abs/2604.19755)

**Investment mandate / suitability checking**
- No paper found that post-trains a model to check mandate compliance. Related 2026 benchmarks: OpenPM finds many portfolio "constructors" satisfy simple numeric caps under a balanced mandate but warns this "does not justify assuming compliance in general" — [OpenPM, arXiv 2608.09988](https://arxiv.org/pdf/2608.09988). FinSkillBench grades agents against mandates with per-name caps, tracking-error and beta ranges, in easy/medium/hard tiers — [arXiv 2608.18099](https://arxiv.org/pdf/2608.18099). FinPersona-Bench measures mandate drift and notes that an agent can make a profitable trade while breaking its risk constraints — [arXiv 2606.31522](https://arxiv.org/pdf/2606.31522)
- "One Size Fits None" (ICLR 2026) finds that LLM suitability advice collapses multi-factor suitability into mostly one input (self-reported risk tolerance). It leaves open whether fine-tuning or tool use fixes this — [arXiv 2604.23837](https://arxiv.org/pdf/2604.23837); [ICLR 2026](https://iclr.cc/virtual/2026/10016482)
- BiasMix-Finance proposes post-generation KYC guardrails on LLM portfolio advice (not verified in detail) — [arXiv 2608.28646](https://arxiv.org/pdf/2608.28646)

### Inferences
- The finance lineage tells the same story at each step. Knowledge injection (BloombergGPT) lost to scale and prompting. Task SFT on 7–8B bases wins on narrow, well-defined tasks (FinMA quantification, Fin-R1 FinQA). Rule-checking guard models trained from the regulation text with SFT then RL (FinGuard) are the most direct template for a mandate checker.
- FinGuard's claim that it generalises to unseen institution policies from documents alone mirrors the policy-as-input design in moderation (Section 3). Training the checker on many different mandates with the mandate as input, rather than baking in one mandate, looks like the transferable recipe.
- Fin-R1's ablation suggests that for a 7B model, reasoning-trace SFT carries most of the gain and RL adds a few points on top. RL from scratch on the base is weak.

### Gaps
- FinGuard's actual F1/accuracy numbers, data sizes and failure analysis were not retrievable (PDF text extraction failed). Read the paper directly before relying on its margins.
- No public study measures a small fine-tuned model against a prompted frontier model on investment-mandate or suitability compliance checking.
- No independent, bank-published evaluation of fine-tuned small models for KYC/AML was found. The evidence is vendor case studies and synthetic benchmarks.

---

## 2. Legal and clinical: guideline adherence and rule application; specialised small models vs prompted frontier models

### Takeaway
In legal and clinical work, specialised models mostly fail to beat strong general models of the same or larger size. A careful controlled study (Jeong et al.) found medical models beat their own base models only 22.7% of the time. Gains appear when fine-tuning targets a specific procedural task, such as stepwise guideline execution or a defined recommendation task. Even then, the ranking against GPT-4 often depends on how strictly adherence is scored.

### Cited Findings

**Legal**
- LegalBench [background, 2023]: 162 tasks, including rule-application tasks. GPT-4 beat GPT-3.5 and Claude-1 on rule-application correctness (p<0.01). A common failure was explanations that "merely restate the facts and legal rule" without reasoning to an outcome — [LegalBench, arXiv 2308.11462](https://arxiv.org/pdf/2308.11462)
- SaulLM-7B [background, 2024]: legal continued pretraining plus instruction tuning on Mistral-7B. It beats generic models on legal-knowledge tasks but is beaten by Mistral-Instruct on rule-conclusion tasks — [SaulLM-7B, arXiv 2403.03883](https://arxiv.org/pdf/2403.03883)
- SaulLM-141B is reported at 75.34% mean balanced accuracy on LegalBench-Instruct against GPT-4 at 73.35%. That is a mid/large model and an aggregate score, seen only via a summary page — [alphaXiv overview of 2407.19584](https://www.alphaxiv.org/overview/2407.19584); [Artificial Lawyer](https://www.artificiallawyer.com/2024/08/08/equall-launches-new-legal-specific-llms-the-way-forward/)
- LawBench (Chinese law) [background]: GPT-4 remained best. Legal fine-tuning gave gains "still far from reliable" — [LawBench, arXiv 2309.16289](https://arxiv.org/pdf/2309.16289.pdf)
- Efficient SFT of Llama for the multistate bar exam (2025) shows ongoing small-model SFT work on legal reasoning. Numbers not verified here — [arXiv 2504.04945](https://arxiv.org/pdf/2504.04945)

**Clinical**
- Jeong et al. (EMNLP 2024; extended 2411.08870) compared each medical LLM head-to-head with its own base model, with prompts optimised for both and statistical uncertainty accounted for. In the 3-shot setting, medical LLMs beat their base in 22.7% of cases, tied in 36.8% and were significantly worse in 40.5%. On clinical-note QA they won 26.7% of cases. Task-specific fine-tuning helped somewhat on QA, but "benefits do not carry over to tasks based on clinical notes". General Llama-3-8B beat MediTron-70B and BioMistral-7B on a medical QA leaderboard — [arXiv 2411.04118](https://arxiv.org/abs/2411.04118); [arXiv 2411.08870](https://arxiv.org/abs/2411.08870)
- A JMIR 2026 systematic review reports fine-tuning raised guideline adherence in some decision-support tasks (71.1%→92.1%, 78.9%→94.7%) but notes that benefits were inconsistent for larger reasoning-capable models — [JMIR 2026](https://www.jmir.org/2026/1/e104092/PDF)
- AMIR-GPT, fine-tuned for radiology imaging recommendations, beat GPT-4, GPT-3.5 and Gemini under strict scoring, but "general purpose models were still competitive" under graded matching — [EurekAlert release](https://www.eurekalert.org/news-releases/1120197)
- PGET (engrXiv preprint, 2025) fine-tunes LLMs to execute procedural guideline logic step by step. It improved adherence over zero-shot prompting on synthetic COVID-19 outpatient cases. Not peer reviewed, and model sizes not verified — [engrXiv 4544](https://engrxiv.org/preprint/view/4544)
- A 2026 benchmark of 8 leading LLMs on 3,418 clinical-practice-guideline documents from 9 regions found 71.1–89.6% of recommendations detected correctly (prompted models, no fine-tuning comparison) — [arXiv 2603.25196 / related](https://arxiv.org/pdf/2603.25196); [Clinical decision pathway adherence benchmark, arXiv 2608.26592](https://arxiv.org/pdf/2608.26592)

### Inferences
- "Domain model" as a knowledge-injection strategy does not hold up under controlled comparison. "Task model" (SFT on the exact decision with an explicit procedure) is where gains show up.
- Scoring strictness changes who wins (AMIR-GPT). A mandate checker's eval should fix the verdict scheme first (e.g. pass/fail/insufficient-evidence per rule) so comparisons with a frontier baseline are meaningful.
- LegalBench's "restates rule and facts without applying them" failure is the same failure a mandate checker must avoid. That argues for training data whose targets show the rule applied to specific evidence.

### Gaps
- No clean 2025–2026 head-to-head was found of a small (<10B) legal model against a prompted frontier model on LegalBench rule-application specifically.
- MedHELM results for specialised versus general models were not retrieved in this pass.
- PGET's model sizes and baselines were not verified.

---

## 3. Policy checking and content moderation: replacing long policy prompts with fine-tuned small models

### Takeaway
This domain has the richest production evidence, and it has settled on three designs. (a) Policy-as-input small models, trained on many policy variants so the policy can be edited without retraining: CoPE 9B, DynaGuard 4B/8B, gpt-oss-safeguard 20B. (b) Narrow fine-tuned first-pass filters in a cascade in front of a larger reasoning model: Atlassian, and OpenAI's own Safety Reasoner pipeline. (c) Classic trained classifiers, which OpenAI concedes still win when tens of thousands of high-quality labels exist. Prompting alone plateaued in at least one production case (Atlassian recall stuck at 50.9%).

### Cited Findings

**Atlassian Acceptable Use Policy filter (Nov 4 2026, engineering blog; self-reported)**
- Replaced gpt-oss-safeguard-20B (21B total / 3.6B active MoE) as first-pass filter with NVIDIA Nemotron 3 Nano 4B. Training was full SFT on 20k+ (prompt, label, reasoning-trace) triples, then DPO on 2k+ correct-vs-incorrect reasoning pairs. Data was mostly synthetic (violations, benign, and adversarial variants: typos, paraphrases, jailbreaks). Production traffic is under 1% violations — [Atlassian blog](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)
- Internal eval (2k balanced set plus a 3k adversarial set): 20B baseline P 94.0 / R 50.9 / F1 0.66; base 4B P 78.9 / R 56.7 / F1 0.66; fine-tuned 4B P 87.0 / R 75.5 / F1 0.81 — [Atlassian blog](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)
- Production cascade (4B first pass, suspicious cases to the 20B): precision 94.0→98.1%, recall 50.9→56.6%, latency 740→350 ms, throughput +42% — [Atlassian blog](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)
- Lessons stated in the post: prompt engineering plateaued at 50.9% recall. Training on reasoning traces improved borderline judgement even though the model does not reason at inference. AI agents ran 300+ training experiments (about 5 h each on one H200, about 20 in parallel). The post does not say how AUP changes are handled after training — [Atlassian blog](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)

**OpenAI gpt-oss-safeguard and internal Safety Reasoner (Oct 29 2025)**
- Open-weight 120B and 20B reasoning models post-trained from gpt-oss. They take a developer policy plus content at inference and return a verdict with chain-of-thought. Policies can be revised "without retraining" — [OpenAI announcement](https://openai.com/index/introducing-gpt-oss-safeguard/); [tech report page](https://openai.com/index/gpt-oss-safeguard-technical-report)
- Results (no exact scores on the page): beat gpt-5-thinking on internal multi-policy accuracy and slightly on the 2022 moderation set. On ToxicChat, gpt-5-thinking and Safety Reasoner marginally beat the safeguard models, which OpenAI attributes partly to size — [OpenAI announcement](https://openai.com/index/introducing-gpt-oss-safeguard/)
- Stated limitations: classifiers trained on "tens of thousands of high-quality labeled samples" can still outperform policy reasoning, and reasoning is time- and compute-intensive. Internally, safety reasoning reached "as high as 16%" of total compute in some launches. OpenAI manages this with small, fast, high-recall classifiers that route flagged content to Safety Reasoner, sometimes asynchronously. Policies are often started strict and relaxed as production risk becomes clearer — [OpenAI announcement](https://openai.com/index/introducing-gpt-oss-safeguard/)
- A third-party review notes the model's skill is limited to English — [Analytics Vidhya](https://www.analyticsvidhya.com/blog/2025/10/gpt-oss-safeguard/)

**CoPE (Zentropi; Dec 2025)**
- Gemma 2 9B with a LoRA adapter, outputting a single 0/1 token for "adheres to supplied policy". Trained with "Contradictory Example Training": the same content gets different labels under different policy variants (4 strictness variants × 3–5 definitional variants, about 15–25 per seed policy), so the model learns to read the policy rather than memorise it — [CoPE, arXiv 2512.18027](https://arxiv.org/html/2512.18027v1)
- F1 against GPT-4o: hate (internal) 91 vs 87; toxic 90 vs 75; sexual 89 vs 82; self-harm 88 vs 88; harassment 73 vs 30 (GPT-4o recall 17%). It beat LlamaGuard3-8B and ShieldGemma-9B. Latency under 200 ms on an A100. Not compared against GPT-5, Claude or Gemini — [CoPE](https://arxiv.org/html/2512.18027v1)
- Policy updates mean editing a text document. Policies themselves are made unambiguous with "Binocular Labeling" (label with two rephrasings, review mismatches, iterate until inter-label F1 > 0.9). Training requires deterministic policies. English only, binary only, no rationales — [CoPE](https://arxiv.org/html/2512.18027v1)

**DynaGuard (Sep 2025; ICLR 2026)**
- A guardian model for user-defined policies, with a fast verdict mode and a chain-of-thought mode. DynaBench has 40K bespoke policies with simulated dialogues. The authors report accuracy matching static guard models on standard harms and comparable to frontier reasoning models on free-form policies "in a fraction of the time". The ~4B model reportedly beats GPT-4o (authors' claim) — [DynaGuard, arXiv 2509.02563](https://arxiv.org/html/2509.02563v3); [project page](https://taruschirag.github.io/DynaGuard)
- As a downstream guard, Ministral-8B plus DynaGuard rose from 57.3% to 63.8% on IFEval. An independent 2026 paper measured DynaGuard-4B at 71.82 accuracy and 258 ms on its own benchmark — [DynaGuard](https://arxiv.org/html/2509.02563v3); [LPG, arXiv 2605.17329](https://arxiv.org/pdf/2605.17329)

**SLM-Mod (NAACL 2025) [background-ish]**
- Fine-tuned small open models against zero-shot GPT-4o and GPT-4o-mini on 150K Reddit comments from 15 communities: about +11.5% accuracy and +25.7% recall on average, with LLMs slightly higher on precision. The baseline is zero-shot prompting — [SLM-Mod, arXiv 2410.13155](https://arxiv.org/html/2410.13155v2)

### Inferences
- How policy updates are handled splits the field. Single-policy fine-tunes (Atlassian, SLM-Mod) get the biggest accuracy jumps but must be retrained when the policy changes. Policy-conditioned models (CoPE, DynaGuard, gpt-oss-safeguard, FinGuard) trade some peak accuracy for edit-the-document updates. Owner mandates differ per owner and change over time, so the checker almost certainly needs the policy-conditioned design, with contradictory-example training (same action, different mandate, different verdict).
- CoPE's Binocular Labeling is a useful pre-training step for mandates: ambiguous mandate clauses cannot be learned reliably, so ambiguity should be flagged back to the owner rather than trained on.
- A recurring cost pattern: a fast high-recall small model screens everything and a slower reasoner adjudicates the flagged minority (OpenAI, Atlassian).
- Reasoning traces in training data help even without reasoning at inference (Atlassian), which suggests the checker can emit short verdicts in production while having learned from full rationales.

### Gaps
- No team published how it re-trains or re-validates a single-policy fine-tune after a policy change (Atlassian is silent on this).
- Exact gpt-oss-safeguard benchmark scores are in the PDF tech report, which was not extracted.
- CoPE and DynaGuard were not evaluated against 2026 frontier models (GPT-5.x, Claude, Gemini 3).

---

## 4. When continued pretraining helps versus hurts, compared with SFT, LoRA or RL alone

### Takeaway
For narrow rule-following tasks, continued pretraining (CPT) is usually the wrong first move. It is costly, it has repeatedly been matched or overtaken by stronger general bases (BloombergGPT; medical LLMs), and done naively on an instruction-tuned model it wipes out instruction following (FinDaP: MT-Bench 7.89 to about 1). CPT helps only when the domain carries real knowledge the base lacks, and then only when mixed with general data and trained jointly with instruction data, using full fine-tuning rather than LoRA. For rule application, SFT on reasoning traces followed by preference optimisation or RL gives most of the reported gains.

### Cited Findings
- **FinDaP / Llama-Fin (Salesforce, 2025)**: base Llama3-8B-Instruct. CPT about 6B tokens; IT about 3M prompts; preference alignment about 32K prompts — [FinDaP, arXiv 2501.04961](https://arxiv.org/html/2501.04961v4)
  - CPT alone dropped MT-Bench from 7.89 to about 1.0 (severe loss of instruction following). IT alone forgets little but generalises poorly to unseen tasks. Joint CPT+IT beats sequential training. Mixing general data matters most during CPT — [FinDaP](https://arxiv.org/html/2501.04961v4)
  - LoRA matched full fine-tuning for IT alone but "significantly underperformed when CPT was included" — [FinDaP](https://arxiv.org/html/2501.04961v4)
  - Naive preference alignment (GPT-4o answers as chosen, model outputs as rejected) gave little gain on unseen tasks. PA works best from the CPT+IT checkpoint (EDTSUM 54.21 vs 29.99 from base). PA hurt some novel tasks that do not need explicit reasoning (CRA insurance/credit tasks) — [FinDaP](https://arxiv.org/html/2501.04961v4)
  - Final model beat GPT-4o on "similar" tasks (FPB 91.13 vs 82.16; NER 76.69 vs 43.02) but trailed far behind on novel reasoning (CFA-Challenge 55.56 vs 74.44) — [FinDaP](https://arxiv.org/html/2501.04961v4)
- **Medical CPT**: domain-adapted medical LLMs were significantly worse than their own base in 40.5% of comparisons. Possible contamination means the base may already have seen the adaptation corpus — [Jeong et al., arXiv 2411.08870](https://arxiv.org/abs/2411.08870)
- **Capital One (Nov 2025)**: CPT and SFT on proprietary financial corpora "typically cause catastrophic forgetting". Their method claims 91.2% general-capability retention against 69.7% for standard CPT while keeping 94% of the domain gains (self-reported) — [arXiv 2511.08500](https://arxiv.org/pdf/2511.08500v1)
- **MortgageLLM (Nov 2025)**: restores instruction following after domain CPT by adding an "instruction residual" (instruct-minus-base weight delta) to the domain-adapted model, citing evidence that CPT and instruction tuning occupy roughly orthogonal subspaces — [arXiv 2511.21101](https://arxiv.org/html/2511.21101v1)
- **Merging CPT models in finance (Nov 2025)**: notes CPT "demands prohibitive computational resources" and risks catastrophic forgetting — [arXiv 2511.02451](https://arxiv.org/html/2511.02451v1)
- **RL versus SFT**: Fin-R1 found RL-only (GRPO) on the base gave +2.2 points against +6.3 for SFT-only and +9.6 for SFT then RL, and RL-only often produced incoherent output — [Fin-R1](https://arxiv.org/html/2503.16252v4). FinGuard also uses SFT then (self-play) RL — [FinGuard](https://arxiv.org/abs/2605.29427v1). Atlassian used SFT then DPO — [Atlassian](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)
- **LoRA vs full fine-tuning on narrow tasks**: LoRA Land (Predibase, 2024): 310 LoRA fine-tunes (10 bases × 31 tasks). 301/310 beat their base and 224/310 beat GPT-4. The best fine-tunes averaged 0.756 against GPT-4's 0.661. Custom metrics were used where output formats differed. Two tasks (MagicCoder, WebNLG) stayed well below GPT-4. Self-reported **[background]** — [LoRA Land, arXiv 2405.00732](https://arxiv.org/html/2405.00732v1); [Predibase blog](https://predibase.com/blog/lora-land-fine-tuned-open-source-llms-that-outperform-gpt-4). CoPE also uses only a LoRA adapter on Gemma 2 9B — [CoPE](https://arxiv.org/html/2512.18027v1)

### Inferences
- For a mandate/evidence checker, the knowledge needed (trading terms, order types, basic risk metrics) is already in modern bases. The hard part is faithful rule application. That points away from CPT and toward SFT on (mandate, action, evidence → verdict + rationale) traces, then DPO or RL on hard negatives. LoRA is likely enough when there is no CPT stage.
- If CPT is ever used (e.g. on proprietary broker or venue documentation), FinDaP's recipe applies: mix in general data, train jointly with instruction data, use full fine-tuning, and check instruction-following (MT-Bench/IFEval) as a regression gate.

### Gaps
- No controlled study found that isolates CPT versus SFT-only versus RL-only specifically on rule-application or policy-checking accuracy (as opposed to finance QA).
- Capital One numbers were seen only in the abstract or snippet.

---

## 5. Cross-cutting lessons for 2025–2026: when the prompted frontier model wins, when the small specialist wins, and cascades/routing

### Takeaway
The small specialist wins when the task is a narrow, fixed-format decision with plenty of labelled or synthesisable data and a stable or policy-as-input rule format, and when latency, cost, privacy or volume matter (Atlassian, CoPE, FinGuard, LoRA Land). The prompted frontier model wins on novel reasoning, multi-source and long-context synthesis, rare edge cases, and any setting where rules change faster than you can retrain (FinBen, FinDaP novel tasks, gpt-oss-safeguard limits). The production answer in 2025–2026 is a cascade: a cheap high-recall specialist on all traffic, escalating to a reasoning model on uncertain or flagged cases.

### Cited Findings
- **Specialist wins**: Atlassian's 4B fine-tune raised F1 from 0.66 to 0.81 against a 20B policy reasoner and halved latency — [Atlassian](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert). CoPE 9B matched or beat GPT-4o on 5 of 6 reported categories — [CoPE](https://arxiv.org/html/2512.18027v1). FinGuard 8B claims to beat GPT-5.1 on regulatory non-compliance detection — [FinGuard](https://arxiv.org/abs/2605.29427v1). Llama-Fin 8B beats GPT-4o on tasks similar to its training — [FinDaP](https://arxiv.org/html/2501.04961v4)
- **Frontier wins**: Llama-Fin trails GPT-4o badly on novel reasoning such as CFA-Challenge (55.56 vs 74.44) — [FinDaP](https://arxiv.org/html/2501.04961v4). In FinBen, 7B/13B models could not handle multiple input sources and complex instructions for trading — [FinBen slides](https://nips.cc/media/neurips-2024/Slides/97525.pdf). On ToxicChat, gpt-5-thinking marginally beat the 20B/120B safeguard models — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/). General models overtook BloombergGPT — [Li et al.](https://arxiv.org/abs/2305.05862v2)
- **Trained classifier beats policy-reasoner when labels are plentiful**: OpenAI states that classifiers trained on tens of thousands of high-quality labels can outperform gpt-oss-safeguard — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/)
- **Cascades in production**: OpenAI routes content through small, fast, high-recall classifiers before Safety Reasoner, sometimes asynchronously, because reasoning consumed up to 16% of launch compute — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/). Atlassian runs its 4B first pass and sends suspicious cases to the 20B, cutting end-to-end latency by 53% and raising precision to 98.1% — [Atlassian](https://www.atlassian.com/blog/how-we-build/teaching-a-4b-model-to-think-like-a-policy-expert)
- **Cascade research**: deferring by agreement among several small models used about 40% of large-model compute with up to 60% lower latency — [arXiv 2509.21837](https://arxiv.org/html/2509.21837v3). Early abstention lets small models decline hard queries — [arXiv 2502.09054](https://arxiv.org/html/2502.09054v2). Proxy-confidence signals cut deferrals by up to 42.5% (same-family models only) — [arXiv 2504.19391](https://arxiv.org/pdf/2504.19391). Conformal cascades accept an answer only when the prediction set collapses to one label, giving distribution-free accuracy guarantees — [arXiv 2607.25018](https://arxiv.org/pdf/2607.25018). A 2026 analysis finds cascades are limited by paying for the cheap model first, and a lightweight pre-generation router beat the best cascade on 4 of 5 datasets — [arXiv 2605.06350](https://arxiv.org/abs/2605.06350)
- **Cost scale**: LoRA adaptation costs tens to a few hundred dollars, against millions for domain pretraining — [FinGPT](https://arxiv.org/pdf/2306.06031); [FinLoRA docs](https://finlora-docs.readthedocs.io/en/latest/benchmark_results/resources.html). Predibase served 25 LoRA adapters from one A100 at under $8 per fine-tune **[background]** — [Predibase blog](https://predibase.com/blog/lora-land-fine-tuned-open-source-llms-that-outperform-gpt-4)
- **Weak-baseline caveat**: many "small beats frontier" results compare against zero-shot or short-prompt frontier baselines (SLM-Mod: zero-shot GPT-4o) or against older frontier models (CoPE: GPT-4o) — [SLM-Mod](https://arxiv.org/html/2410.13155v2); [CoPE](https://arxiv.org/html/2512.18027v1)

### Inferences
- For the trading-mandate checker, the evidence supports this shape:
  - A policy-conditioned 4–9B checker, with the mandate and evidence standards as inputs and per-rule verdicts as output.
  - Training by SFT on reasoning traces over many synthetic mandates with contradictory examples, then DPO or RL on hard negatives and adversarial rewordings.
  - Deployment as a high-recall first pass, with abstention or low-confidence and "insufficient evidence" cases escalated to a frontier reasoner, possibly asynchronously for non-blocking checks.
  - CPT skipped.
- The frontier fallback also guards against a known specialist weakness: novel clause types or multi-source evidence that the small model has not seen (FinDaP novel tasks, FinBen multi-input failures).
- Evaluate against a strong prompted frontier baseline (full mandate in context, reasoning on), not a zero-shot one. Most published wins would shrink under that comparison.
- Keep the mandate as data rather than weights so owner edits do not force retraining. Use a CoPE-style ambiguity check (two paraphrases agree) before accepting a mandate clause as checkable.

### Gaps
- No public 2025–2026 study compares a fine-tuned small checker, a prompted frontier model and a cascade of the two on the same rule-compliance task with full cost accounting. The Atlassian post is the closest and is self-reported.
- No evidence found on how cascades behave under adversarial pressure from the agent being checked (an agent learning to phrase actions that pass the cheap model). This is directly relevant to an autonomous trading agent.
- How well policy-conditioned checkers hold up as policies change over time (drift, accumulated amendments) has not been studied in any source found.
