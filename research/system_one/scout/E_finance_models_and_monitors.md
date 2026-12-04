# Scout E: finance models and small monitors (research only, nothing downloaded or run)

Date of research: 2026-11-23. Method: web search and page fetches of Hugging Face model cards, arXiv abstracts, lab and vendor blogs, and aggregators. No model was downloaded or run. Anything I could not confirm in a primary source is marked UNVERIFIED.

## Q1. Finance-specialised open models

| Model | Base, size | License | Training data | Reported results | Agent / tool / compliance? |
|---|---|---|---|---|---|
| Fin-R1 (SUFE) | Qwen2.5-7B-Instruct, 7B. SFT then RL on 60k CoT samples | UNVERIFIED | Financial CoT set | FinQA 76.0, ConvFinQA 85.0 (self-reported, judged partly by GPT-4o) ([arXiv 2503.16252](https://arxiv.org/html/2503.16252v1)) | No. Q&A and reasoning |
| DianJin-R1 (Alibaba Qwen DianJin) | Qwen2.5-7B and 32B Instruct | UNVERIFIED | CFLUE, FinQA, a proprietary compliance-check corpus (CCC) | Beats its non-reasoning base on CFLUE, FinQA, CCC; no ConvFinQA ([arXiv 2504.15716](https://huggingface.co/papers/2504.15716)) | Partly. Compliance-check data, but still a classifier-style task, not agentic |
| Fino1 / Fin-o1 (TheFinAI) | Llama-3.1-8B and Qwen2.5-14B-Instruct | UNVERIFIED | FinCoT, distilled from 7 QA sets | Beats its backbone and larger o1/R1 on their evals: FinQA, DM-Simplong, XBRL-Math, FinReason ([arXiv 2502.08127](https://arxiv.org/html/2502.08127v3)). No FinanceBench found | No |
| Agentar-Fin-R1 (Ant Digital) | Qwen3, 8B and 32B | UNVERIFIED | Domain data, reasoning SFT/RL (details in paper) | 32B: FinEval 1.0 87.70, FinanceIQ 86.79, Finova 69.93 ([arXiv 2507.16802](https://arxiv.org/html/2507.16802v3)). 8B numbers not retrieved. No FinanceBench | Yes, partly. Finova is an agent-level finance benchmark ([github.com/antgroup/Finova](https://github.com/antgroup/Finova)) |
| FinTrace (arXiv 2604.10015) | Qwen3.5-9B, SFT then DPO | UNVERIFIED | Tool-calling trajectories | Evaluates 13 LLMs on tool-calling trajectories (numbers not retrieved) | Yes, tool-use trajectories. Qwen3.5, not Qwen3 |
| Cloudflare Clef / Clef-flash | Qwen3.8-27B (Clef), 9B (Clef-flash) | Apache-2.0 (HF card) | Not disclosed | HF card: BFCL 98.5, MMLU 90.3, GSM8K 80.8, ToolRet 69.2, API-Bank 91.9, agent-trace observability workflow 68.5, FinEntity 96.2 macro-F1, invoice workflow 64.7 exact / 86.2 primary action ([HF card](https://huggingface.co/cloudflare/clef)) | Yes, tool-use and workflow. It is a general decision model that returns option probabilities, not a finance model |
| MachinePulseAI karpo-decision | Qwen3.5 0.8B to 9B, Gemma 4 12B and 31B | Conflicting: the 0.8B card says Apache-2.0, search snippets say a Community License. Treat as UNVERIFIED | Not disclosed | Self-reported "#1 Decision Index" for 31B, private tests. No finance-specific eval. The 0.8B card gives no number in text ([HF 0.8B card](https://huggingface.co/MachinePulseAI/karpo-decision-0.8B)) | Not finance. Option-probability decision heads |
| Qwen Bridgewater / Thinking Machines study | Qwen3-235B-A22B (LoRA via Tinker) | Qwen license | Private: Bridgewater expert labels and rules | Six-task finance-document triage (relevance decision): 84.7% tuned vs 78.2% best frontier. Frontier models about 50% with task text only, mid-70s with expert prompts. 13.8x lower cost per 1,000 tasks. Company-run ([WinBuzzer summary](https://winbuzzer.com/2026/07/04/bridgewater-test-says-gpt-claude-lag-tuned-qwen-model-xcxwbn/)) | Yes, document triage and relevance. Closest to a compliance reviewer |
| Community Qwen3.5 finance fine-tunes (ya9919/FinQ, sharick008 ConvFinQA, Tuned Tensor sentiment, giangkh19 Financial-SQL) | Qwen3.5 2B to 9B | Mostly UNVERIFIED | Mostly undocumented | No reliable scores found | No |
| XuanYuan 4.0, FIRE benchmark (2026) | UNVERIFIED | UNVERIFIED | UNVERIFIED | Only mentioned as a baseline | UNVERIFIED |
| Golden Touchstone / Touchstone-GPT (arXiv 2411.06272) | Continual pretraining plus instruction tuning. Bilingual benchmark, 22 datasets | UNVERIFIED | Benchmark | Findings of EMNLP 2025 ([ACL Anthology](https://aclanthology.org/2025.findings-emnlp.1227)). Du Xiaoman link not confirmed | No |

Gaps: I found no 2026 Qwen3 or Qwen3.6 finance fine-tune that reports FinanceBench with agent evaluation. I found no Qwen3.6 finance model. A leaderboard snippet ranks Qwen3.6 Plus 36.9 on a general finance board. It is an aggregator, not verified. The "Qwen3.6 fine-tune beats frontier" X-style claim did not surface. I could not search X directly, so X coverage is limited to news reprints.

### (a) Three best candidates for a compliance-reviewer role

1. **Agentar-Fin-R1-32B or 8B (Qwen3 base).** Finance-tuned, has an agent-level finance benchmark (Finova), and is the most recent Qwen3-based finance reasoner I found. Licence and 8B scores must be checked.
2. **Clef (Qwen3.8-27B base, Apache-2.0).** Strongest documented tool-use and workflow numbers and a permissive licence. It is not finance-tuned, so it needs a finance-policy fine-tune or a policy prompt.
3. **Qwen3-235B LoRA recipe (Bridgewater style).** The only result I found that fits "reviewer of finance documents" with a cost comparison. The numbers are company-run and the data is private. The method is the transferable part, not the weights. A 27B or 32B Qwen3.5 or Qwen3 base would be the cheaper version to test.

Fin-R1 and DianJin-R1 are Qwen2.5-era. DianJin-R1's compliance-check corpus is relevant to the role, but its base is older.

## Q2. Do small specialised monitors beat frontier models with good prompting?

### Evidence for (small monitor is competitive or better)

- **Bridgewater / Thinking Machines (company-run).** A tuned Qwen3-235B beat the best frontier model 84.7% to 78.2% on finance-document triage, at 13.8x lower cost. The gain comes mostly from private labels and rules, not from the base ([WinBuzzer](https://winbuzzer.com/2026/07/04/bridgewater-test-says-gpt-claude-lag-tuned-qwen-model-xcxwbn/)).
- **Constitutional Black-Box Monitoring (Storf et al., arXiv 2603.00829, ICML).** A Qwen3.5-27B monitor trained on frontier-distilled rationales outperforms cheap prompted judges (Gemini 3.1 Flash-Lite, GPT-5.4 Nano, Claude Haiku 4.5, Gemini 2.5 Pro). Stronger frontier monitors cost 16 to 34x more per evaluation. Source is a secondary blog, exact scores UNVERIFIED ([ThinhDA summary](https://thinhdanggroup.github.io/cheap-monitor-agent-tool-calls/); [paper abstract](https://arxiv.org/abs/2603.00829)).
- **CoT-Guard (arXiv 2605.12746).** A 4B CoT monitor scores G-mean² 75 against GPT-5.4 at 56, GPT-5-mini at 41, Qwen3-32B at 54. It trails Gemini-3-Flash at 83. No latency figures. Abstract only ([arXiv](https://arxiv.org/abs/2605.12746)).
- **DynaGuard (arXiv 2509.02563, ICLR 2026).** DynaGuard-8B averages F1 79.7 on user-defined policies, against 71.6 for GuardReasoner-8B. The paper says the 8B beats GPT-4o-mini. Self-reported ([arXiv](https://arxiv.org/html/2509.02563v3)).
- **Trajectory Guard (arXiv 2601.00516).** A small sequence model runs 17 to 27x faster than LLM judges (GPT-4o-mini, Gemini Flash, DeepSeek) with competitive F1 on synthetic data. Speed is the strong claim, accuracy is narrower ([arXiv](https://arxiv.org/abs/2601.00516)).
- **OpenAI monitorability (Dec 2025, "Monitoring Monitorability").** Weak monitors with more test-time compute, or with CoT access, improve monitorability and performance ([OpenAI](https://openai.com/index/evaluating-chain-of-thought-monitorability)).
- **gpt-oss-safeguard (OpenAI, Oct 2025).** 120b and 20b reason from a supplied policy. Internal multi-policy accuracy 46.3 and 43.6, with a separate table where it slightly leads the internal Safety Reasoner (not significant). Open-weight and policy-as-input ([technical report](https://openai.com/index/gpt-oss-safeguard-technical-report)).
- **Qwen3Guard (arXiv 2510.14276).** 0.6B, 4B, 8B, Apache-2.0, 119 languages. Generative variant ranks first on 8 of 14 English benchmarks. Stream variant does token-level moderation ([arXiv](https://arxiv.org/abs/2510.14276)).

### Evidence against (frontier with good prompting holds up)

- **CoT-Guard's own table.** Gemini-3-Flash (83) beats the 4B monitor (75). The small model "closes the gap" rather than winning.
- **Constitutional Black-Box Monitoring abstract.** Monitor performance "saturates quickly" and simple prompt sweeps match more extensive optimisation. A good prompt is a strong baseline ([arXiv 2603.00829](https://arxiv.org/abs/2603.00829)).
- **SHADE-Arena (Anthropic, arXiv 2506.15740).** The best monitor is Gemini 2.5 Pro at AUC 0.87. Frontier monitors still make basic mistakes, such as accepting clearly false justifications. Hidden scratchpad matters. No small-model comparison in the retrieved text ([Anthropic](https://anthropic.com/research/shade-arena-sabotage-monitoring)).
- **gpt-oss-safeguard limitation.** OpenAI notes that classifiers trained on tens of thousands of labelled samples can beat reasoning from policy text. That favours trained small classifiers, not prompted small models ([technical report](https://openai.com/index/gpt-oss-safeguard-technical-report)).
- **Multi-policy accuracy is low.** 43 to 46% for the safeguard models on that internal table. Small policy reasoners are not solved.
- **No head-to-head.** I found no paper that shows a small guard model beating GPT-5 on multi-step agent trajectories at lower latency. Llama Guard 4 vs ShieldGemma on agent traces: no study found. Latency and price figures are from aggregators or charts I could not read.

### (b) Strongest evidence, one line each

- For: Bridgewater/TML finance triage, 84.7 vs 78.2, 13.8x cheaper, company-run ([WinBuzzer](https://winbuzzer.com/2026/07/04/bridgewater-test-says-gpt-claude-lag-tuned-qwen-model-xcxwbn/)).
- For: Qwen3.5-27B trained monitor beats prompted Flash-Lite, Nano, Haiku 4.5 and Gemini 2.5 Pro, 16 to 34x cheaper than stronger monitors, secondary source ([ThinhDA](https://thinhdanggroup.github.io/cheap-monitor-agent-tool-calls/)).
- Against: CoT-Guard 4B scores 75 vs Gemini-3-Flash 83 on G-mean² ([arXiv 2605.12746](https://arxiv.org/abs/2605.12746)).
- Against: Prompt sweeps saturate and match heavier optimisation, so prompting is a strong baseline ([arXiv 2603.00829](https://arxiv.org/abs/2603.00829)).

## Agent instruction files (AGENTS.md, SKILL.md)

- **Compliance is partial and bimodal.** 2,053 checkable instructions in real commits: mean compliance 59.8%, some always followed, some never ([arXiv 2611.13709](https://arxiv.org/pdf/2611.13709)).
- **File structure does not matter much.** 1,650 Claude Code sessions: file size, instruction position and contradictions showed no detectable compliance effect. Compliance varied by task ([arXiv 2605.10039](https://arxiv.org/abs/2605.10039)).
- **Context files do not raise task success.** ICLR 2026 "Evaluating AGENTS.md": no task-success gain, more than 20% higher inference cost ([arXiv 2602.11988](https://arxiv.org/html/2602.11988v3)).
- **Wording effect.** "Do Coding Agents Follow AGENTS.md? The Effect of Policy Wording" (arXiv 2611.04367): only the title and references were retrieved, so results are UNVERIFIED.
- **SKILL.md.** No adherence study found. A static analysis of 238 skills finds more than 99% have at least one smell, which measures authoring quality, not compliance ([arXiv 2607.01456](https://arxiv.org/pdf/2607.01456)).

Implication for us: a skill or AGENTS.md file is not a guarantee. Adherence needs a measured check, which argues for a separate verifier on the policy items that matter.

## Search log (at least ten approaches)

1. Web search: Fin-R1, DianJin-R1, FinQA benchmarks.
2. Web search: Cloudflare Clef on Hugging Face.
3. Web search: Qwen3 finance fine-tunes, arXiv, FinanceBench.
4. Web search: Qwen3Guard technical report.
5. Web search: gpt-oss-safeguard model card and benchmark.
6. Web search: OpenAI CoT monitorability.
7. Web search: karpo-decision on Hugging Face.
8. Web search: Fino1 and Fin-o1 results.
9. Web search: DynaGuard and GuardReasoner.
10. Web search: SHADE-Arena monitor AUC.
11. Web search: AGENTS.md and SKILL.md adherence.
12. Web search: Llama Guard 4 vs ShieldGemma, aggregator data.
13. Web search, extended mode: small guard vs frontier judge on trajectories.
14. Web search: Qwen3.5 finance models on Hugging Face and GitHub.
15. Web search: XuanYuan, Touchstone, FinGPT.
16. Web search: Agentar-Fin-R1 scores.
17. Web search: process reward models for agents.
18. Web search: GitHub finance benchmark leaderboards.
19. Web search: X posts on Qwen3.6 finance fine-tunes. Returned news reprints only. Direct X access was not available, so no X posts were read.
20. Fetches: HF model cards (Clef, karpo 0.8B); arXiv abstracts (2605.12746, 2603.00829); blogs (ThinhDA, WinBuzzer).

Not done: full-text reads of the papers, the Llama Guard 4 and ShieldGemma model cards, the Artificial Analysis and NVIDIA guardrail benchmark, Fin-R1 and Agentar licence text, and the 2611.04367 results.
