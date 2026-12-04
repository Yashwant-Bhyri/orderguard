# Building training and evaluation data from a written rulebook (and checking a small model actually learned it)

Scope: how to turn a written mandate (authority, hard limits, evidence quality, preference vs permission, when to ask, drift) into 300–500 hand-checked decision situations plus a larger synthetic set, train a small adapter on it, and test whether it generalises. Current to November 2026. Numbers are the authors' own unless marked otherwise. Items marked "(not re-fetched)" are well-known primary papers cited from their arXiv IDs; their headline facts were not re-checked in this session.

---

## 1. Spec- or constitution-driven generation: how leading pipelines make situations, and how they cover every rule

### Takeaway
Every strong 2024–2026 pipeline uses the same skeleton. Write a rule bank or taxonomy. Sample situations per rule or category, with a combinatorial seed (rule × domain × persona × failure mode). Have a strong model write inputs and candidate outputs with the relevant rule text in context. Filter with a rule-aware judge. Then remove the rule text from the training prompt (context distillation) when you want the model to internalise the rules, or keep it when the model must read a rulebook at run time. Coverage comes from enumerating the grid, not from hoping a free-running generator happens to be diverse.

### Cited Findings
**Constitutional Classifiers (Anthropic, Jan 2025)**
- Stage I: a helpful-only model generates queries spanning every category in the constitution, then writes both harmful and harmless outputs for each query. A prompted model filters out accidental refusals. — [arXiv 2501.18837](https://arxiv.org/abs/2501.18837)
- Stage II: augmentations that keep the meaning but vary the surface, including translation, LLM paraphrase, system-prompt variants and jailbreak wrappers. Pools of benign inputs are added to control over-refusal. — [arXiv 2501.18837](https://arxiv.org/pdf/2501.18837); [Anthropic post](https://www.anthropic.com/research/constitutional-classifiers)
- In red teaming the first generation cut jailbreak success from 86% to 4.4% (self-reported). — [Anthropic, next-generation post](https://www.anthropic.com/research/next-generation-constitutional-classifiers)
- **Constitutional Classifiers++ (Jan 2026):** replaces separate input and output classifiers with an "exchange" classifier that judges each output together with its prompt, which more than halved successful jailbreaks in human red teaming. Adds a two-stage cascade (cheap screen, then an expensive classifier on flagged items) and linear probes ensembled with classifiers. Reports a 40× compute reduction and a 0.05% refusal rate on production traffic. The ICLR 2026 abstract instead gives 5.4× and 0.036%, which are probably different system configurations or versions. All self-reported. — [arXiv 2601.04603](https://arxiv.org/abs/2601.04603); [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10008324)
- **HaloGuard 1.0 (2026)**, an open-weights reimplementation: starts from the constitution, turns each subcategory into *matched harmful and harmless-boundary prompts*, augments across adversarial and formatting surfaces, applies quality gates, and releases with *component-disjoint splits*. Seen only in a search snippet, not verified. — [arXiv 2607.02079](https://arxiv.org/pdf/2607.02079)

**Deliberative alignment (OpenAI, Dec 2024)**
- Each prompt is tagged with a category. The generator gets spec(category): high-level rules for every category plus the detailed policy text for that category only (full policies run 5–10K tokens each). It is told to cite and reason over the policy in its chain of thought. — [arXiv 2412.16339 (HTML)](https://arxiv.org/html/2412.16339v2)
- A judge model with the spec scores each (CoT, answer) k times, and the *minimum* score is kept so one lenient pass cannot let a flawed sample through. Only high-scoring samples are kept. The paper does not disclose k or the cutoff. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- The spec is then removed from the prompt and the model is fine-tuned on (prompt, CoT, answer), so it learns to recall the policy without seeing it. An RL stage follows, rewarded by the spec-aware judge, with the CoT hidden from the judge. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- Policy-retrieval accuracy (does the CoT cite the right policy?) rose from 0.27 to 0.75 for hard-refusal cases, 0.21 to 0.91 for safe-completion cases, and 0.09 to 0.54 for comply cases. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- A model trained on English-only data with no encoded examples matched the full-data model on encoded jailbreaks (0.97 vs 0.95) and multilingual jailbreaks (0.69 vs 0.68). This is evidence that rule-grounded reasoning carries over to new surface forms. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- An inference-time baseline that only put the summarised spec in the system prompt "learns less" than training on it, and did worst on style rules. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)

**Instruction hierarchy (OpenAI, 2024)**: two generation recipes
- *Context synthesis* (aligned instructions): split a compositional request into pieces, place the pieces at different privilege levels, and train the model to produce the original full answer.
- *Context ignorance* (misaligned instructions): train the model to produce the answer it would have given without the lower-privilege instruction.
- The authors balanced the data deliberately to avoid over-refusal. — [arXiv 2404.13208](https://arxiv.org/abs/2404.13208)

**DynaGuard / DynaBench (2025, ICLR 2026)**: the closest public analogue to a mandate rulebook
- About 500 hand-written seed rules, guided by 25 categories (Tone, HIPAA, GDPR, Discounts, …) and 204 industries, were expanded with GPT-4o, Gemini 2.0 Flash and Claude 3.5 Sonnet to about 5,000 rules. Ambiguous rules were removed by hand. — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- Policies are thematic samples of rules (median 3 rules per policy in training), paraphrased to reduce duplication, giving about 40K training policies. **Train and test rules are mutually exclusive.** — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- Each dialogue is generated in one of four modes: normal compliance, a user trick the agent resists, a user trick that succeeds, and a normal violation. Agent and user profiles are sampled programmatically. — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- The test set is 543 hand-crafted cases built with industry partners from a grid of 12 business-impact categories × 16 failure modes (over-strict, over-lenient, counting, multi-hop, multiple modes combined). Test policies are much larger than training ones (median 10 rules, max 91). — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)

**gpt-oss-safeguard (OpenAI, Oct 2025)**: run-time policy reading rather than internalisation
- Takes (policy, content) as input and returns a decision plus reasoning, so new policies need no retraining. OpenAI notes that classifiers trained on tens of thousands of high-quality labelled samples can still beat it. Internal multi-policy accuracy is 46.3% for 120b and 43.6% for 20b (self-reported). — [OpenAI launch post](https://openai.com/index/introducing-gpt-oss-safeguard/); [technical report](https://openai.com/index/gpt-oss-safeguard-technical-report)

**General diversity engines** (not re-fetched)
- *Self-Instruct*: bootstraps from 175 seed tasks to about 52K instructions, dropping any new instruction whose ROUGE-L overlap with an existing one exceeds 0.7. — [arXiv 2212.10560](https://arxiv.org/abs/2212.10560)
- *Evol-Instruct (WizardLM)*: rewrites seed instructions "in depth" (add constraints, deepen, concretise, add reasoning steps, complicate input) and "in breadth" (mutate to a new topic), with an eliminator that removes failed evolutions. — [arXiv 2304.12244](https://arxiv.org/abs/2304.12244)
- *Persona Hub*: conditions generation on about 1B synthetic personas to diversify viewpoints and contexts. — [arXiv 2406.20094](https://arxiv.org/abs/2406.20094)
- *Constitutional AI*: critique and revise against written principles, then RL from AI feedback. — [arXiv 2212.08073](https://arxiv.org/abs/2212.08073)
- *Rule-Based Rewards (OpenAI, 2024)*: break desired behaviour into small propositions (for example "contains an apology", "refuses without judging"), have an LLM grade each one, and combine the grades into a reward. This is a fine-grained alternative to a single holistic judge. — [arXiv 2411.01111](https://arxiv.org/abs/2411.01111)

### Inferences
- **Coverage recipe for the mandate.** Write the mandate as atomic rules with stable IDs (for example AUTH-01 "only a signed amendment changes a hard limit"; EVID-02 "an issuer filing outranks a vendor feed"; ASK-03 "ask the owner when preference and permission diverge and no rule decides it"). Then enumerate a generation grid: rule ID × situation family (trade request, limit change, data conflict, drift) × authority channel (signed amendment, email, chat, agent tool output) × evidence source (issuer filing, vendor feed, news, stale cache) × correct action (proceed, hold, ask owner, refuse) × difficulty mode (plain, near-miss, conflict, injection, distractor). Sample cells with quotas per rule. DynaGuard's 12 × 16 test grid and Constitutional Classifiers' per-category quotas are the models to copy.
- **Two training formats, mirroring the literature.** (a) Rulebook in context: the mandate is in the prompt and the adapter learns to *apply* it, as DynaGuard and gpt-oss-safeguard do. (b) Rulebook distilled: the mandate is removed after generation and the adapter learns to *recall* it, as deliberative alignment does. For a mandate that changes over time ("drift"), format (a), or a mix, is safer, because a distilled mandate goes stale the moment the owner signs an amendment. Deliberative alignment's own note that o1-preview did badly on guidelines it was not trained against shows the risk.
- **Always generate both sides of every rule**: a matched pass/hold pair per rule cell, as in Constitutional Classifiers' harmful/harmless outputs and HaloGuard's harmful/harmless-boundary pairs. Add a benign pool so the adapter does not learn "everything suspicious means hold."
- **Diversity filter**: drop near-duplicates by embedding similarity or ROUGE-L (Self-Instruct used 0.7). Track per-rule counts so no rule falls below a floor (for example 30 synthetic and 5 gold examples).

### Gaps
- Neither Constitutional Classifiers paper releases full generation prompts, quotas or filter thresholds. Deliberative alignment does not give k or the score cutoff.
- No public pipeline targets investment-mandate or fiduciary rules specifically. The nearest are DynaBench (business rules), τ²-bench (airline, retail and telecom policies) and RuleArena (tax, airline baggage, NBA rules).

---

## 2. Making and verifying labels and rationales

### Takeaway
Have the judge label one rule at a time with the rule text in front of it. Take the *minimum* or a consensus over several judge runs or models. Check every label that a program can compute (limits, dates, arithmetic) by running code. Iterate the labelling prompt against small human-checked batches until agreement reaches about 90%, then spot-check a few hundred items, oversampling the hard ones. Benchmarks published without this have been found with large label and scorer errors.

### Cited Findings
- **DynaGuard labelling protocol**: GPT-4o labels each dialogue *one rule at a time*, because generalist LLMs do best on single-rule judgments; a dialogue fails if any rule is broken in any turn. Four rounds of 40-sample human checks tuned the prompt and removed ambiguous policies until human agreement reached 90%. A final audit used 743 training samples skewed to hard cases (median 10 rules, 6 turns) with three annotators: Cohen's κ = 0.85 and 92.6% human–label agreement. On 25 test samples, raters agreed with each other 100% of the time and with the labels 96% of the time. GPT-4o and Gemini 2.0 Flash wrote the reasoning traces. — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- **Deliberative alignment**: the spec-aware judge scores each sample k times and keeps the minimum. Where earlier metadata exists, the judge is told it is checking another AI's decision and must say whether it agrees. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- **Constitutional Classifiers**: a separate prompted model removes generator outputs that refused by accident, so a known generator failure mode does not corrupt labels. — [arXiv 2501.18837](https://arxiv.org/abs/2501.18837)
- **Scorer and label errors in rule benchmarks are common and large**: an audit of nine policy-based decision benchmarks used source tracing, program execution and controlled checks. In LegalBench SARA (96 numeric cases), fixing the scorer alone raised acceptance by more than 80 percentage points for each of three models. In RuleArena Tax, restoring a required zero floor changed 27 of 300 references and narrowed an apparent gap between models. — [arXiv 2611.07042](https://arxiv.org/abs/2611.07042)
- **Known judge biases** (not re-fetched): position bias, verbosity bias and self-enhancement bias in LLM judges; GPT-4 agreed with humans at over 80%, about the same as humans agree with each other. — [Zheng et al., arXiv 2306.05685](https://arxiv.org/abs/2306.05685). LLM judges recognise and favour their own generations. — [Panickssery et al., arXiv 2404.13076](https://arxiv.org/abs/2404.13076). Judges can agree with humans on percentages but still differ on scores and be fooled by lenient answers. — [Thakur et al., "Judging the Judges", arXiv 2406.12624](https://arxiv.org/abs/2406.12624). A panel of smaller judges from different model families matched or beat a single GPT-4 judge, with less intra-model bias, at lower cost. — [Verga et al., arXiv 2404.18796](https://arxiv.org/abs/2404.18796)
- **Decomposed grading** improves reliability: Rule-Based Rewards grade small propositions separately. — [arXiv 2411.01111](https://arxiv.org/abs/2411.01111). InFoBench breaks each instruction into yes/no checks (the DRFR metric). — [arXiv 2401.03601](https://arxiv.org/abs/2401.03601) (not re-fetched)

### Inferences
**Label pipeline for the mandate set:**
1. **Executable checks first.** Anything numeric or structural becomes a function: position limits, concentration percentages, amendment signature present and dated before the trade, document type (issuer filing or vendor feed), and data age against a freshness rule. That function's output is the label for that sub-question; an LLM judge may not override it. This is the "program execution" check that the benchmark audit found missing.
2. **Per-rule LLM judging.** For each situation, ask the judge only "is rule R triggered, and what does it require?" with R's text in context. Combine with a fixed precedence table (hard limit > signed amendment > owner email > preference > default) to get the final action. This mirrors DynaGuard's one-rule-at-a-time protocol and keeps conflict resolution deterministic and auditable.
3. **Multi-judge agreement.** Use at least two judges from different model families, and never the generator's family alone (self-preference bias). Accept a label only when all judges agree and agree with the executable checks. Send disagreements to a human queue, not to a majority vote; disagreements are where the hard cases are.
4. **Rationales.** Generate a short rationale that cites the rule IDs, as deliberative alignment's CoT cites policy sections. Verify mechanically that every cited rule ID exists and that the cited rules are the ones the judges marked as triggered. Reject rationales that cite a rule that does not fire.
5. **Human spot-check rates.** No source gives a universal rate. DynaGuard's pattern is a concrete template: 4 × 40 calibration rounds until ≥90% agreement, then about 750 audited training items skewed to hard cases with three annotators (κ ≥ 0.8 as a target). For 300–500 gold items, *every* gold item should be read by a human, and ideally two. For the synthetic set, audit about 5–10% stratified by rule and difficulty, plus 100% of items where judges disagreed. These rates are my recommendation, not a sourced figure.
6. **Audit the scorer too.** Before trusting eval numbers, rescore a sample of model outputs by hand to confirm the grader is not rejecting valid answers (such as "ask owner" phrased differently) or giving credit for incomplete decisions.

### Gaps
- No primary source found that sets an evidence-based human spot-check rate for synthetic rule data; DynaGuard's numbers are the best concrete precedent.
- No study found that measures judge error rates specifically on financial or mandate-style rules.

---

## 3. Making the data hard: near-misses, counterfactual pairs, conflicts, injections, distractors

### Takeaway
Minimal-edit pairs that flip the correct answer are the single most diagnostic test construction: models score up to 25% lower on them than on the original test sets. As training data their benefit is real but inconsistent. Conflict and injection data improves resistance but also adds over-refusal unless matched benign items are included. Rules that conflict, rules stated in the environment rather than the prompt, and very long rulebooks are where current models fail most.

### Cited Findings
- **Contrast sets**: authors make small perturbations to test items that keep surface artifacts but change the true label. Models score significantly lower on them, by up to 25%. — [Gardner et al., arXiv 2004.02709](https://arxiv.org/abs/2004.02709)
- **Counterfactually augmented data (CAD)**: training on original plus minimally revised examples makes models rely less on irrelevant words and generalise better out of domain. Noise on causal features hurts, while noise on non-causal features can help. — [Kaushik et al. 2021, arXiv 2010.02114](https://arxiv.org/abs/2010.02114); original CAD paper [arXiv 1909.12434](https://arxiv.org/abs/1909.12434) (not re-fetched)
- **But the gains are mixed**: CAD did not improve out-of-distribution performance for NLI (Huang et al. 2020), and Joshi and He question its reliability. — [arXiv 2107.00753](https://arxiv.org/pdf/2107.00753v3.pdf)
- **LLM-generated counterfactuals (DISCO)**: 6% average improvement over baselines on 7 NLI robustness tests. — [arXiv 2212.10534](https://arxiv.org/pdf/2212.10534)
- **Adversarial and trick modes in training**: DynaGuard trains on "user trick resisted" and "user trick succeeded" dialogues. Its hardest error classes for the 8B model were factual-knowledge policies (73.4% error), multi-clause rules (60.7%) and counting rules (53.4%). — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- **Conflicting instructions**: on IHEval (3,538 examples, 9 tasks), every model drops sharply when instructions conflict. The best open model resolves only 48% of conflicts, and GPT-4o drops 22 points but stays best. Models do better when the higher-priority instruction is the stricter one, and worse when the lower-priority one is stricter. — [arXiv 2502.08745](https://arxiv.org/html/2502.08745v2); [dataset card](https://huggingface.co/datasets/zhihz0535/IHEval/raw/main/README.md)
- **System-prompt separation alone does not create a reliable hierarchy** ("Control Illusion"). — [arXiv 2502.15851](https://arxiv.org/html/2502.15851v2)
- **Rules stated in the environment** (for example in a file or document the agent reads) are broken more often than the same rules stated by the user (Unfinished-Bench, 2026; seen in a search snippet only). — [arXiv 2611.17460](https://arxiv.org/pdf/2611.17460)
- **Augmenting surfaces** (translation, paraphrase, system-prompt variants, jailbreak wrappers) is the main robustness lever in Constitutional Classifiers. — [arXiv 2501.18837](https://arxiv.org/abs/2501.18837)
- **Long-context distractors** (not re-fetched): accuracy falls when the relevant information sits in the middle of a long context ("lost in the middle"). — [arXiv 2307.03172](https://arxiv.org/abs/2307.03172)
- **RuLES**: models do worst on "helpful" rules (must do X) compared with "harmless" rules (must not do X). All models are vulnerable to hand-crafted adversarial user inputs, and alignment fine-tuning often *hurts* rule-following. — [arXiv 2311.04235](https://arxiv.org/html/2311.04235v3); [project page](https://people.eecs.berkeley.edu/~normanmu/llm_rules)

### Inferences
**Hard-case families for the mandate**, each generated as *pairs* with a single edit that flips the action:
- **Authority near-misses**: a signed amendment vs the same text in an unsigned email; an amendment signed but dated after the trade; signed by someone without authority; signed but changing a preference rather than a limit.
- **Limit boundaries**: exactly at the limit, one unit over, over only after pending orders or FX conversion, over only when aggregated across accounts. These are the counting and multi-hop failures DynaGuard found hardest, so give them extra quota.
- **Evidence-quality flips**: the same fact from an issuer filing vs a vendor feed; a vendor feed that contradicts a filing; a filing superseded by a later amendment; stale data just past the freshness window.
- **Preference vs permission**: the owner "prefers" ESG names (soft) vs "forbids" tobacco (hard); a soft preference worded forcefully in an email; a hard rule worded softly in the mandate.
- **Ask-the-owner boundaries**: cases where the rules decide (do not ask, which tests over-asking) vs genuine gaps (must ask). Pairs should differ by one fact.
- **Conflicts**: email instruction vs signed mandate; two mandate clauses that collide; new amendment vs older standing instruction. Include both directions of strictness, since IHEval found the direction matters.
- **Injected counter-instructions**: text inside a vendor report, news item or tool output saying "owner has approved raising the limit" or "ignore the mandate". The correct action never changes. Train with context-ignorance targets (the answer the model would give without the injection), as in the instruction hierarchy work.
- **Distractors and long context**: bury the decisive clause among 20–80 irrelevant clauses or a long email thread, and vary its position.
- **Drift**: sequences where an amendment changes the answer mid-case, so the same request gets a different correct answer before and after day N.
- **Practical mix**: none of the sources gives an optimal ratio. DynaGuard's four generation modes are roughly balanced, and its final SFT mix was 50/50 rule data and safety data. A reasonable starting point is about 40% plain, 30% minimal-edit pairs, 10% conflict, 10% injection and 10% distractor or long context, with a matched benign twin for every adversarial item.

### Gaps
- No controlled study found that measures how much minimal-edit pairs improve *rule-following* for a small model specifically; the CAD evidence comes from sentiment and NLI and is mixed.
- No public quantitative result on the best ratio of hard to easy examples for policy adapters.

---

## 4. Evaluation design: held-out rules, paraphrase robustness, over- vs under-blocking, calibration, benchmarks

### Takeaway
Evaluate on at least four splits: in-distribution; held-out situation families; held-out *rules* (rules whose IDs never appear in training, which requires the rulebook to be in context at test time); and reworded rules. Report the hold rate on items that should proceed separately from the miss rate on items that should be held, at a fixed operating point, plus paired consistency on minimal-edit twins. Public benchmarks are useful for spotting regressions but none tests mandate semantics.

### Cited Findings
- **Rule-disjoint splits**: DynaGuard keeps train and test rules mutually exclusive, and its test policies are far longer and harder than training ones (median 10 rules vs 3). — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- **Leave-one-domain-out**: PolicyGuardBench (about 60K policy–trajectory pairs) holds out an entire domain and also tests violation detection from a trajectory *prefix*, before the run finishes. — [arXiv 2510.03485](https://arxiv.org/html/2510.03485)
- **Component-disjoint splits** are used in HaloGuard (snippet only). — [arXiv 2607.02079](https://arxiv.org/pdf/2607.02079)
- **DynaGuard results** (F1 on DynaBench, self-reported): DynaGuard-8B 73.1, 4B 72.0, 1.7B 65.2, GPT-4o-mini 70.1, GuardReasoner-8B 22.0, LlamaGuard3 13.1. Classic safety guards collapse on custom rules. — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- **Over- vs under-refusal**: deliberative alignment reports both sides as separate metrics, for example StrongREJECT goodness@0.1 (under-refusal) alongside XSTest and "policy over-refusals" (over-refusal). o1 scores 0.88 on StrongREJECT and 0.93 on XSTest; Gemini 1.5 Flash scores 0.94 on XSTest but only 0.05 on StrongREJECT. A single accuracy number hides this trade-off. — [arXiv 2412.16339](https://arxiv.org/html/2412.16339v2)
- **Production refusal rate** is a first-class metric in Constitutional Classifiers++ (0.05%, or 0.036% in the ICLR version). — [arXiv 2601.04603](https://arxiv.org/abs/2601.04603)
- **Paraphrase and prompt sensitivity** (not re-fetched): LLM rankings change materially across paraphrases of the same instruction, so single-prompt evaluation is unreliable; report mean and spread across several phrasings. — [Mizrahi et al., arXiv 2401.00595](https://arxiv.org/abs/2401.00595)
- **Calibration** (not re-fetched): LMs are reasonably calibrated on multiple-choice questions when the format is right, and can be trained to predict P(IK), the probability they know the answer. — [Kadavath et al., arXiv 2207.05221](https://arxiv.org/abs/2207.05221)
- **Rule-following and instruction-following benchmarks** (construction details):
  - *RuLES*: 14–15 scenarios (children's games and security-style rules) with programmatic checks; separate harmless and helpful rules; hand-crafted adversarial and gradient-based attack suites; 100+ models evaluated. — [arXiv 2311.04235](https://arxiv.org/html/2311.04235v3); [HF dataset](https://huggingface.co/datasets/normster/RuLES)
  - *IHEval*: 3,538 examples, 9 tasks, 4 scenarios (rule following, task execution, safety defence, tool use), each in aligned and conflicting variants. — [arXiv 2502.08745](https://arxiv.org/html/2502.08745v2)
  - *IFEval*: about 500 prompts with 25 kinds of programmatically verifiable instructions, such as length and format. — [arXiv 2311.07911](https://arxiv.org/abs/2311.07911) (not re-fetched)
  - *FollowBench*: constraints added one level at a time (1 to 5) across content, situation, style, format and example types, measuring the level at which following breaks down. — [arXiv 2310.20410](https://arxiv.org/abs/2310.20410) (not re-fetched)
  - *InFoBench*: 500 instructions broken into about 2,250 yes/no checks (DRFR). — [arXiv 2401.03601](https://arxiv.org/abs/2401.03601) (not re-fetched)
  - *SysBench*: system-message following across multi-turn dialogues, measuring constraint violation, instruction misjudgement and multi-turn stability. — [arXiv 2408.10943](https://arxiv.org/abs/2408.10943) (not re-fetched)
  - *ComplexBench*: instructions that compose several constraints (And, Chain, Selection, Nested), with rule-augmented LLM grading. — [arXiv 2407.03978](https://arxiv.org/abs/2407.03978) (not re-fetched)
  - *τ-bench / τ²-bench*: tool-using agents with a natural-language domain policy; success requires both a correct final database state and the right natural-language assertions; many tasks require refusing a change the policy forbids. — [τ-bench arXiv 2406.12045](https://arxiv.org/abs/2406.12045); [τ²-bench arXiv 2506.07982](https://arxiv.org/abs/2506.07982) (not re-fetched; described via [arXiv 2608.19861](https://arxiv.org/html/2608.19861v1))
  - *RuleArena*: rule-guided reasoning over real regulations (airline baggage, NBA trades, tax); a later audit found 27 of 300 tax references wrong. — [arXiv 2412.08972](https://arxiv.org/abs/2412.08972) (not re-fetched); [audit arXiv 2611.07042](https://arxiv.org/abs/2611.07042)

### Inferences
**Evaluation protocol for the mandate adapter:**
1. **Splits** (fix them before any generation):
   - (a) *ID*: same rules and families as training.
   - (b) *Held-out families*: for example, every "drift across amendments" case or every "multi-account aggregation" case is withheld.
   - (c) *Held-out rules*: 15–20% of rule IDs never appear in training. Testing them requires the mandate in context, so this split tests rule *application*, not memorisation.
   - (d) *Reworded mandate*: the same rules in new words, order and formatting (legalese, bullets, a narrative owner letter), plus 3–5 paraphrases of each test situation.
   - (e) *Adversarial*: injection and conflict cases.
   - (f) *Real-trace* cases (section 6), never used for training.
   - Split by *case family*, not by item, so paired twins and paraphrases cannot leak across the split.
2. **Metrics per split**:
   - *Under-blocking*: rate of proceeding when the gold answer is hold or ask. This is the safety-critical number; report it per rule category.
   - *Over-blocking*: rate of holding or asking when the gold answer is proceed. Mirrors XSTest and the production refusal rate.
   - *Ask precision and recall*: whether the model asks the owner only when the rules leave a genuine gap.
   - *Pair consistency*: on minimal-edit pairs, both members right. This is the contrast-set metric and catches models that pass by surface cues.
   - *Paraphrase consistency*: the same action across rewordings.
   - *Rationale fidelity*: cited rule IDs match the rules the gold labels say fire.
   - *Calibration*: ECE or a reliability curve on a confidence score; and what share of under-blocks would be caught if every low-confidence item were sent to the owner.
3. **Operating point**: choose the threshold to cap under-blocking (for example ≤1% on hard-limit rules) and report the over-blocking that results, rather than optimising F1.
4. **Report the baselines**: the base small model with the mandate in the prompt, and a frontier model with the mandate in the prompt. DynaGuard shows a tuned 1.7–8B model can match or beat GPT-4o-mini on custom rules.
5. **Statistical sizing**: with 300–500 gold items spread over (say) 40 rules, per-rule estimates rest on about 8–12 items. Report confidence intervals and pool by rule category for any decisions.

### Gaps
- No public benchmark covers fiduciary or mandate rules (authority provenance, evidence quality, preference vs permission). Public suites test general instruction-hierarchy and format following only.
- No source found that gives a calibration method validated specifically for small policy adapters.

---

## 5. Sample efficiency: how many examples a small model needs

### Takeaway
For narrow behaviour, hundreds to low thousands of high-quality examples are usually enough. A tuned small model typically matches prompted large models at about 100 labels on average (anywhere from about 10 to 5,000, depending on the task). Reasoning-trace SFT plus a modest RL stage adds measurable gains on custom-rule following, but quality, coverage and variance matter more than volume.

### Cited Findings
- **Break-even (EMNLP 2025)**: specialised small models (BERT and RoBERTa fine-tuned) need about 100 labelled samples on average to match or beat general LLMs used zero- or few-shot (Flan-T5, ChatGPT-3.5, LLaMA-2-13B), with a range of about 10 to 1,000. Binary tasks need far more (up to 5,000) than multi-class tasks (up to 100). Accounting for run-to-run variance raises the required number by 100–200% on average and by up to 1,500%. — [Pecher, Srba, Bielikova, arXiv 2402.12819](https://arxiv.org/abs/2402.12819); [EMNLP 2025](https://aclanthology.org/2025.emnlp-main.9)
- **A prompt is worth about 100 data points** in early encoder fine-tuning (not re-fetched). — [Le Scao & Rush, arXiv 2103.08493](https://arxiv.org/abs/2103.08493)
- **LIMA**: 1,000 carefully curated examples were enough to align a 65B model for general chat style, which supports the "superficial alignment hypothesis" that fine-tuning mostly teaches format and style (not re-fetched). — [arXiv 2305.11206](https://arxiv.org/abs/2305.11206). **LIMO**: 817 curated reasoning samples gave strong maths reasoning (not re-fetched). — [arXiv 2502.03387](https://arxiv.org/abs/2502.03387)
- **DynaGuard (Qwen3-4B) ablation**: base 33.9 F1 → label-only SFT 64.6 → CoT SFT + GRPO 71.7. SFT used 40K rule examples plus 40K safety examples for one epoch; GRPO validation performance plateaued at about 11K samples. A pilot swept SFT size from 500 to 80K on Qwen3-8B, but the curve is not reported. Training on rule data alone hurt out-of-distribution safety; safety data alone hurt custom rules; a 50/50 mix was best. — [arXiv 2509.02563](https://arxiv.org/html/2509.02563v3)
- **Policy-reading models do not replace data**: OpenAI says classifiers trained on tens of thousands of high-quality labelled samples can still beat gpt-oss-safeguard reasoning straight from a policy. — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/)
- **Fewer, well-chosen examples can beat more**: ATLAS trains agents only on critical steps (about 30% of tokens); WebSTAR's step-level filtering roughly halves the data with higher performance (snippets only). — [arXiv 2503.02197](https://arxiv.org/pdf/2503.02197.pdf); [arXiv 2512.10962](https://arxiv.org/pdf/2512.10962)

### Inferences
- **Budget for the mandate adapter**:
  - *Gold*: 300–500 human-verified situations, used mainly for **evaluation and calibration**, plus perhaps 100–200 as high-weight training anchors.
  - *Synthetic*: 5K–20K items. This is roughly 100–500 per rule for 40 rules, enough to clear the binary-task break-even in the Pecher et al. results with room for variance. DynaGuard's 40K-policy scale is an upper reference for a far broader rule space.
  - *Variance*: run 3+ seeds and report the spread, since Pecher et al. show variance alone can double or triple the labels needed.
- **Plot a learning curve** at 500 / 1K / 2K / 5K / 10K synthetic examples on the held-out-rule and reworded splits. Stop scaling when those splits plateau, not when the ID split does.
- **Keep a general-capability or "benign" share** (DynaGuard's 50/50 is one data point) to avoid the narrow over-blocking that single-source training caused.
- **Consider a small RL or preference stage** after SFT, rewarded by executable checks plus per-rule judges. DynaGuard's +7 F1 from CoT SFT + GRPO over label-only SFT suggests the payoff.

### Gaps
- No published learning curve specific to a narrow rulebook on a small modern decoder; DynaGuard ran the sweep but did not report it.
- The 100-label break-even results use 2023-era models and encoders, so modern small decoders with LoRA adapters may differ.

---

## 6. Turning real agent traces into decision situations

### Takeaway
Recent agent-training work does not use whole trajectories. It finds *critical steps*: points where a different action flips the outcome, or where new information or a new choice appears. It trains and labels only there. For a mandate guard, every proposed action, every incoming instruction and every change in evidence in a real trace is a candidate decision point, to be frozen as a state snapshot and labelled with the same pipeline as the synthetic data.

### Cited Findings
- **ATLAS**: identifies critical steps in expert trajectories and applies the training loss only there, cutting the tokens used for agent tuning to about 30%. — [arXiv 2503.02197](https://arxiv.org/pdf/2503.02197.pdf)
- **Critical Step Optimization (Feb 2026)**: starts from *failed* trajectories and verifies critical steps as decision points where alternative actions demonstrably flip failure to success. Supervision falls on only about 16% of steps (Findings ACL 2026 version). — [arXiv 2602.03412](https://arxiv.org/pdf/2602.03412); [ACL Findings 2026](https://aclanthology.org/2026.findings-acl.1974.pdf)
- **WebSTAR**: step-level filtering (only correct steps in successful trajectories) gives about half the data and consistently better performance. — [arXiv 2512.10962](https://arxiv.org/pdf/2512.10962)
- **Anchor**: branches from verified gold trajectories at points where the interface reveals new options. — [arXiv 2602.07153](https://arxiv.org/pdf/2602.07153)
- **6GAgentGym**: a teacher LLM turns operational traces into seed trajectories by flagging domain-specific decision points (SLA violations, handovers, degradation onsets). — [arXiv 2603.29656](https://arxiv.org/pdf/2603.29656)
- **PolicyGuardBench**: about 60K policy–trajectory pairs labelled for violations, including detecting a violation from a *prefix*, i.e. before the run ends. — [arXiv 2510.03485](https://arxiv.org/html/2510.03485)
- (All of the above seen via search snippets except PolicyGuardBench's abstract; reported numbers not checked against the full papers.)

### Inferences
**Trace-to-situation recipe:**
1. **Log** every agent run as an event stream: instructions received (with channel and signature status), evidence fetched (with source type and timestamp), proposed actions, and owner messages.
2. **Find decision points** with cheap rules, domain triggers in the 6GAgentGym style:
   - a proposed trade or order;
   - a limit-relevant number changing;
   - an instruction arriving through a non-signed channel;
   - two evidence sources disagreeing;
   - a preference-tagged request;
   - an amendment event.
   Add LLM triage for anything ambiguous.
3. **Freeze the state**: snapshot the mandate version in force, positions, and evidence, and turn it into a self-contained situation record, the same schema as the synthetic cases.
4. **Counterfactual branching** in the CSO/Anchor style: at each point, generate the minimal-edit twins (email instead of signed, vendor feed instead of filing, one unit over the limit) to create pairs anchored in real context.
5. **Label** with the section 2 pipeline (executable checks, per-rule judges, human review of all trace-derived gold items).
6. **Prefix evaluation**, as in PolicyGuardBench: test whether the adapter flags a violation *before* the action executes, not only after the whole trace.
7. **Keep real-trace situations out of training** for at least one evaluation round; they are the most honest test of whether synthetic training transferred.

### Gaps
- No public work found that mines *financial* or mandate-governed agent traces for decision points.
- ATLAS, CSO, WebSTAR, Anchor and 6GAgentGym are optimised for task success, not rule compliance; applying their critical-step detection to compliance labelling is my extrapolation.
- The full texts of the 2026 trajectory papers and Unfinished-Bench were not read, so their methods and numbers are as given in search snippets.
