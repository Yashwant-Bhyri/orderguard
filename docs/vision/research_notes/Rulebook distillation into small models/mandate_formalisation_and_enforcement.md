# Mandate formalisation and enforcement: turning owner intent into enforceable policy for AI agents

Scope note: research pass done 2026-11-21 with about 18 search/fetch calls. The ARc (AWS Automated Reasoning checks) paper was read in full text (first 100k chars). Most other items come from abstracts, search snippets and project pages, and are marked as such. Almost every number is self-reported by the authors or vendor. CaMeL / information-flow, NeMo / LlamaGuard and LLM monitors / AI control are left out on purpose (covered elsewhere).

## 1. Natural language to formal policy: how accurate is formalisation, how is it verified, where do humans stay in the loop?

### Takeaway
The most mature production system, AWS Automated Reasoning checks (ARc), splits the job in two. An LLM drafts the policy as SMT-LIB, and humans vet it once, offline. At run time an LLM (ensembled) translates each statement, and a solver decides. Soundness reaches about 99% only by giving up most recall (about 16% to 46%), and only after human vetting of the policy model. Across the literature, frontier or reasoning models are much better than other models at producing the formal artifact. Once a gold formal artifact exists, cheaper models are fine at applying it.

### Cited Findings
**AWS ARc: architecture (primary paper, arXiv 2511.09008, Bayless et al., 28 authors, Nov 2025)**
- Two stages: (1) a Policy Model Creator splits the policy document into spans and autoformalises each span into a "policy unit" holding datatypes, variables (each with an NL description) and SMT-LIB rules; (2) an Answer Verifier uses k LLMs to translate a Q/A pair into premise and conclusion, and Z3 checks entailment. Confidence is the share of the k translations that entail P ⇒ C — [Bayless et al., arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Possible results: NoTranslations, TooComplex, TranslationAmbiguous (default agreement threshold 3/3), Impossible, Invalid, Satisfiable, Valid — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Human vetting has three steps. **Linting**: flags unused variables, and an SMT solver detects contradictory rules. **Inspection**: review of the SMT-LIB or a templated structured-English rendering, where NL feedback triggers LLM repair. **Testing**: manual NL Q/A tests plus symbolic test generation by the SMT solver — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)

**AWS ARc: numbers (self-reported)**
- On ConditionalQA-logic (349 Valid, 173 not Valid), ARc with a 3-ensemble at threshold 3/3 scores soundness 99.2%, false-positive rate 2.5%, precision 92.6% and **recall 15.6%** (TP 163, FP 13, TN 506, FN 884). At threshold 2/3: S 98.7, FPR 4.0, Re 20.3. Without redundant translation: S 98.6, FPR 4.2, Re 31.7. Baselines: LLM-as-judge 3-ensemble S 98.3 / FPR 5.0 / Re 29.0; Logic-LM S 97.4 / FPR 7.7; RefChecker S 84.4 / FPR 47.2 / Re 87.6 — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Real-world airline refund policy: with human vetting S 100.0, FPR 0.0, Pr 100.0, Re 45.5. **Without vetting: S 96.8, FPR 8.7, Pr 84.6, Re 25.0** — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Scale: a 274-page document produced 600 datatypes, 1,968 variables and 1,467 rules. Redundant translation adds "average 5-15 second latency" per Q/A — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Stated limitations: "Soundness of ARc heavily depends on the quality of the policy model". Numerical tables, cross-references and implicit assumptions are hard to formalise. Ambiguous pronouns, implicit scoping and nested negations cause misformalisation. Vetting thousands of rules is hard — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Marketing claim: "up to 99% verification accuracy". AWS's own description is narrower: on CMU ConditionalQA, over 99% of answers flagged VALID were correct (a precision-on-VALID figure, not overall accuracy). AWS also says variable descriptions are the most important factor in accuracy — [AWS News Blog](https://aws.amazon.com/blogs/aws/minimize-ai-hallucinations-and-deliver-up-to-99-verification-accuracy-with-automated-reasoning-checks-now-available); [AWS Startups "Prove it part 2"](https://aws.amazon.com/aws-startups/learn/prove-it-part-2-formal-logic-cedar-policies-and-the-economics-of-verification/)
- GA in Bedrock Guardrails, Aug 2025 — [AWS What's New](https://aws.amazon.com/about-aws/whats-new/2025/08/automated-reasoning-checks-amazon-bedrock-guardrails)

**Statutes to logic programs (LLM to Prolog)**
- Jurayj, Holzenberger and Van Durme: an LLM translates US tax statutes and taxpayer facts into Prolog run by SWI-Prolog. A program that fails to execute counts as "unanswered" (an abstain path). Evaluated on SARA (376 hand-built cases, focus on the 100 numeric liability cases) — [arXiv 2508.21051](https://arxiv.org/html/2508.21051v3) (snippet level)
- Key result: "frontier reasoning models outperform non-reasoning models at both directly solving and at parsing ... into the symbolic solver, whereas **non-reasoning models consistently outperform their reasoning counterparts when given gold symbolic representations** of statutes" — [arXiv 2508.21051](https://arxiv.org/html/2508.21051v3)
- Running gold Prolog on SARA gives 100% accuracy, so the solver is never the bottleneck — [Can GPT-3 Perform Statutory Reasoning?, arXiv 2302.06100](https://arxiv.org/pdf/2302.06100)
- A 2026 follow-up warns that LLM legal-reasoning scores may reflect data contamination, and argues for hybrid neuro-symbolic systems — [arXiv 2605.16052](https://arxiv.org/pdf/2605.16052) (snippet level)

**Policy-as-code generation (Cedar / access control)**
- AutoCedar (arXiv 2607.03656, 2026) has the LLM first produce a reviewed schema and "boundary plan", then synthesise Cedar under verifier guidance. It reports validation passes on all 221 CedarBench scenarios and 3 real-world ones, where direct-LLM baselines failed on the real-world ones. It cites prior work with round-trip semantic equivalence of **45.8% for non-reasoning vs 93.7% for reasoning models** — [AutoCedar, alphaXiv](https://www.alphaxiv.org/abs/2607.03656) (snippet level, numbers not checked in full text)
- AWS Zelkova translates access policies into SMT formulas for analysis (a proprietary AWS tool) — [arXiv 2503.11573](https://arxiv.org/pdf/2503.11573) (snippet)
- AgentSpec: rules generated by OpenAI o1 for embodied agents reached **precision 95.56%, recall 70.96%** — [AgentSpec arXiv 2503.18666](https://arxiv.org/abs/2503.18666v1)
- Progent-LLM (LLM-generated privilege policies) cut attack success from 39.9% to 1.0% on AgentDojo and from 70.3% to 7.3% on ASB, though a reviewer notes the automated policy generation "is still largely prompt-based" — [Progent arXiv 2504.11703](https://arxiv.org/html/2504.11703v2); [Liner review](https://liner.com/review/progent-programmable-privilege-control-for-llm-agents)

### Inferences
- **The variable vocabulary is the load-bearing artifact.** ARc names variable descriptions as the biggest accuracy driver, and its failures are missing or ambiguous variables. For OrderGuard, the mandate schema (typed fields such as `max_position_pct`, `allowed_venues`, `evidence_standard`) should be fixed by code. The LLM should fill and translate into that schema, not invent the vocabulary per owner.
- **Formalisation suits a frontier model at authoring time. Applying the formalised rule suits a small model or plain code.** The tax-Prolog result (non-reasoning models beat reasoning models given gold representations) supports a "System One" small model as the applier and translator of facts. It also argues against making it the author of formal rules.
- **Human vetting is worth a large accuracy jump** (ARc FPR 8.7% to 0% and recall 25% to 45.5% on the real policy). Mandate creation should end in an owner-facing review step: a structured-English rendering of every rule plus auto-generated test scenarios ("would this trade be allowed?"). The SMT solver can generate those scenarios.
- ARc's precision-for-recall trade (recall about 16%) is fine for a hallucination checker. It is unacceptable as the *only* gate for a trading supervisor, where "can't decide" must route somewhere (escalate, block or ask). Design an explicit abstain route.

### Gaps
- Catala, LegalRuleML and LLM-to-ASP/Lean regulatory work were not researched in this pass, so there are no verified figures.
- No independent (non-AWS) replication of ARc numbers was found.
- AutoCedar numbers and the 45.8%/93.7% figures come from snippets and were not checked in full text.
- No direct NL-to-OPA/Rego accuracy benchmark was found.

## 2. Runtime enforcement frameworks: which rule types are deterministic, and which need a model?

### Takeaway
The field has converged on **deterministic enforcement over structured tool calls**: rules of the form trigger, predicate and action (AgentSpec), JSON privilege policies (Progent), OAuth-scope hierarchies (MiniScope) and trace-pattern rules (Invariant). LLMs are used to *generate* rules, or to *evaluate predicates* that need semantic judgment. GuardAgent and ShieldAgent use an LLM to reason, then make the final decision with code or logical inference, which keeps the decision auditable. Google's published position is explicitly hybrid: a deterministic policy engine plus reasoning-based defences.

### Cited Findings
- **AgentSpec** (Wang, Poskitt, Sun; ICSE 2026): a DSL where a rule = triggering event + predicates + enforcement action. Actions are terminate, user inspection, corrective invocation and self-reflection. The running example is a financial transaction checked against a threshold. Integrates with LangChain. Reports >90% unsafe code-agent executions prevented, all hazardous embodied actions eliminated, 100% AV compliance, and **millisecond overhead** — [arXiv 2503.18666](https://arxiv.org/html/2503.18666v3); [SMU record](https://ink.library.smu.edu.sg/sis_research/10278)
- **Progent** (UC Berkeley / UCSB): JSON-based DSL for tool-level privilege control. Allow and forbid tools, constrain arguments, set fallback actions when a call is blocked, and **dynamic policy updates** during a task — [arXiv 2504.11703](https://arxiv.org/html/2504.11703v2)
- **MiniScope** (Berkeley / IBM, Dec 2025): a hierarchical permission model built from OAuth scopes, with enforcement "mechanical" rather than by prompting the LLM. It criticises prior work that "place[s] LLMs in the confinement loop, which lacks rigorous security guarantees". Latency overhead 1–6% — [arXiv 2512.11147](https://arxiv.org/abs/2512.11147v1); [project page](https://sky.cs.berkeley.edu/project/miniscope/)
- **ShieldAgent** (Chen, Kang, Li; ICML 2025): extracts verifiable rules from policy documents into action-based **probabilistic rule circuits**. It outputs a safety label, the violated rules and an explanation. On ShieldAgent-Bench it reports FPR 4.8% and violated-rule recall 90.1%, +11.3% over the prior best guardrail, and −64.7% API queries / −58.2% inference time. The benchmark size is reported inconsistently (2K vs 3K pairs across versions) — [arXiv 2503.22738](https://arxiv.org/html/2503.22738v2); [PMLR](https://proceedings.mlr.press/v267/chen25ae.html); [ICML poster](https://icml.cc/virtual/2025/poster/45989)
- **GuardAgent** (Xiang et al., ICML 2025): an LLM turns guard requests into a task plan, then into **guardrail code** executed deterministically, with in-context examples retrieved from memory. v3 reports >98% accuracy on EICU-AC (healthcare access control) and about 83% on Mind2Web-SC (web safety control), averaged over four LLMs. An earlier v1 reported 98.7% / 90.0% and is not comparable — [arXiv 2406.09187v3](https://arxiv.org/html/2406.09187v3); [ICML poster](https://icml.cc/virtual/2025/poster/46569)
- **Invariant Guardrails** (Invariant Labs, reportedly acquired by Snyk): a Python-like rule language matching patterns over agent traces (e.g. read inbox → email unknown address), with ordering constraints between tool calls. Built-in detectors (e.g. `prompt_injection`) can be called inside rules, which is a hybrid of deterministic patterns and model-backed predicates. Ships as a local analyzer (`policy.analyze`) or as an LLM/MCP proxy gateway. A 2026 comparison says it lacks recursive queries and causal dependency tracking but is deterministic — [GitHub](https://github.com/invariantlabs-ai/invariant); [guardrails docs](https://explorer.invariantlabs.ai/docs/guardrails); [ICML 2024 blog](https://invariantlabs.ai/blog/icml2024-agents-formal-security); [arXiv 2602.16708](https://arxiv.org/pdf/2602.16708) (snippet)
- **Design Patterns for Securing LLM Agents** (Beurer-Kellner et al., June 2025): six patterns. *Action-selector*: the agent only maps a request to predefined tool calls, with no feedback loop. *Plan-then-execute*: the tool-call list is fixed before untrusted data is read, so injection cannot add tools but can still change arguments — [arXiv 2506.08837](https://arxiv.org/html/2506.08837v3); [Willison summary](https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/). A follow-up checks the generated plan against static policies before execution — [arXiv 2509.08646](https://arxiv.org/pdf/2509.08646)
- **Google** (Díaz and Olive, 2025): a "hybrid, defense-in-depth strategy" combining "traditional, deterministic security controls with dynamic, reasoning-based defenses". The deterministic layer uses runtime policy engines that check an agent's intended action manifest before execution. Principles: well-defined human controllers, limited powers, observable actions and planning — [Google Research](https://research.google/pubs/an-introduction-to-googles-approach-for-secure-ai-agents/); [Google Cloud CISO blog](https://cloud.google.com/blog/products/identity-security/cloud-ciso-perspectives-how-google-secures-ai-agents?e=0)

### Inferences
Rule-type split for an OrderGuard mandate (my synthesis from the systems above):
- **Deterministic code / policy engine:** numeric limits (position size, notional, leverage, drawdown, loss limits), allow and deny lists (instruments, venues, counterparties), time windows, rate limits, tool and privilege scopes, ordering and sequence rules ("no order without a prior risk check in this session"), approval-required thresholds. These are all predicates over structured tool-call arguments plus portfolio state. AgentSpec and MiniScope show millisecond to low-percent overhead.
- **Solver (SMT):** consistency of the mandate itself (contradictions, unreachable or always-firing rules), amendment diffing ("what is now permitted that wasn't?"), and generation of test scenarios. This is offline or at amendment time, not per action (ARc's solver step is cheap, its LLM translation is not).
- **Small model (System One):** evaluating semantic predicates that code cannot compute but that are bounded and frequent. Examples: "is this instrument in the 'ESG-excluded' category?", "does the cited evidence meet the evidence standard?", "is this rationale consistent with the stated thesis?". It also maps messy facts into the fixed mandate variables (the ARc "translation" role), ideally as an ensemble with abstain on disagreement.
- **Frontier model:** drafting the mandate from owner words; mandate amendments; the abstain and escalation path; explanations to the owner.
- Plan-then-execute maps onto "agent declares intended order set, then the supervisor checks the plan before any execution", which allows pre-trade checks of the whole plan rather than the single action.

### Gaps
- Microsoft's agent-policy work (e.g. Entra Agent ID / agent governance, Azure AI Foundry policies) was not researched in this pass.
- No head-to-head benchmark comparing these frameworks on financial rules was found.
- MiniScope's ">90% reduction in redundant permissions" appears only in a third-party AI summary, so it is unverified.

## 3. Eliciting intent and preferences (general and finance-specific)

### Takeaway
Finance already has a mature, regulator-backed elicitation schema (the IPS, FINRA 2111 and MiFID II suitability), which gives a ready-made field list for the mandate. Agent research shows LLMs are poor at *detecting* that an instruction is underspecified and at choosing the right question, even when they could solve the fully specified task. So ambiguity detection should be scaffolded (schema-driven: "which required field is unset or contradictory?") rather than left to model judgment.

### Cited Findings
**Finance schemas**
- CFA IPS: return objectives and risk tolerance over the relevant time horizon, plus constraints. **Liquidity** (cash draws), **time horizon**, **tax** status, **legal and regulatory** restrictions, and **unique circumstances** (anything else material to portfolio composition) — [CFA Institute refresher reading 2026, Basics of Portfolio Planning and Construction](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/basics-of-portfolio-planning-and-construction); [CFA 2018 L2 IPS reading](https://www.cfainstitute.org/membership/professional-development/refresher-readings/2018/the-portfolio-management-process-and-the-investment-policy-statement). CFA Standards guidance says best practice is to put suitability information in a written IPS — [CFA Standard III(C)](https://www.cfainstitute.org/en/ethics-standards/ethics/code-of-ethics-standards-of-conduct-guidance/standards-of-practice-III-C)
- FINRA 2111 investment profile: age, other investments, financial situation and needs, tax status, investment objectives, investment experience, time horizon, liquidity needs, risk tolerance. Three obligations: reasonable-basis, customer-specific, quantitative (the last is about excessive trading). A factor may be skipped only with a documented reasonable basis that it is irrelevant. 2111 does not apply where Reg BI applies (retail) — [FINRA 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq); [FINRA Rule 2111](https://www.finra.org/rules-guidance/rulebooks/finra-rules/2111)
- MiFID II: ESMA suitability guidelines ESMA35-43-3172 (final 23 Sept 2022) expressly cover robo-advice. Sustainability preferences are asked only **after** knowledge and experience, financial situation and objectives have been assessed (a sequenced elicitation) — [ESMA final report (via MFSA)](https://www.mfsa.mt/wp-content/uploads/2022/09/esma35-43-3172_final_report_on_mifid_ii_guidelines_on_suitability-2.pdf); [CMS legal update](https://cms.law/en/int/legal-updates/esma-guidelines-on-suitability-updated-to-take-into-account-sustainability-factors-risks-and-preferences-of-the-clients); [ESMA 2018 guidelines](https://www.esma.europa.eu/sites/default/files/library/esma35-43-869-_fr_on_guidelines_on_suitability.pdf)

**Clarifying questions / ambiguity detection**
- Ambig-SWE (CMU): models struggle to tell well-specified from underspecified tasks. Only Claude 3.5 Sonnet reached notable accuracy (84%) at the distinction. Interaction helps on underspecified tasks, and actionable clarifying questions drive the gains — [arXiv 2502.13069](https://arxiv.org/html/2502.13069v3) (snippet level)
- QuestBench frames clarification as constraint satisfaction ("which variable to ask about"). Models struggle to pick the right question even when they can solve the fully specified problem — [arXiv 2503.22674](https://arxiv.org/html/2503.22674v2) (snippet)
- ClarEval (2026) injects missing goals, missing premises and ambiguous terminology into coding tasks, and scores communication efficiency — [arXiv 2603.00187](https://arxiv.org/html/2603.00187) (snippet)
- ASPI (2026): clarification-seeking can make agents *more* vulnerable to prompt injection (728 task–attack scenarios) — [arXiv 2605.17324](https://arxiv.org/pdf/2605.17324) (snippet). Relevant if the trading agent asks the owner questions through channels that carry untrusted text.
- ARc includes a TranslationAmbiguous result and "ambiguity detection" as a product feature, so solver-based disagreement among translations doubles as an ambiguity detector — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1); [AWS News Blog](https://aws.amazon.com/blogs/aws/minimize-ai-hallucinations-and-deliver-up-to-99-verification-accuracy-with-automated-reasoning-checks-now-available)

### Inferences
- Use the IPS / FINRA / MiFID field list as OrderGuard's mandate skeleton (objectives, risk tolerance, horizon, liquidity, tax, legal/regulatory, unique circumstances), plus agent-specific sections: authority (who may amend or approve), evidence standards, and escalation preferences. QuestBench-style "which variable is unset" then becomes a deterministic check over the schema. The frontier model only phrases the question and parses the answer.
- MiFID's sequencing (core suitability before preferences) suggests an ordered interview: hard limits and authority first, then preferences.
- A second, model-based ambiguity signal: have several independent translations of the owner's words into the schema, and treat disagreement as an ambiguity to clarify (ARc's mechanism).

### Gaps
- Robo-adviser onboarding documentation (Betterment, Wealthfront, Vanguard Digital) was not retrieved, so question counts and risk-score mapping are unverified.
- No study was found that evaluates an LLM drafting an IPS against human advisers.
- Inverse planning / value-inference literature for preference elicitation was not covered in this pass.

## 4. Amendments, versioning, conflict detection, authority chains

### Takeaway
Evidence here is thin and mostly indirect. SMT-based contradiction linting (ARc) and SMT policy analysis (Zelkova / Cedar) are the established tools for consistency and change analysis. Progent supports dynamic policy updates mid-task. No agent-policy framework found treats effective dates, signatures or approval chains as first-class objects. Those must be designed in, borrowing from conventional access-control and change-management practice.

### Cited Findings
- ARc linting uses an SMT solver to detect contradictory rules and flags unused variables. Its symbolic test generation produces scenarios automatically — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Zelkova encodes access policies as SMT formulas for constraint-based analysis, the basis for questions like "does this policy allow X?" — [arXiv 2503.11573](https://arxiv.org/pdf/2503.11573) (snippet); AWS frames Cedar plus formal logic as "economics of verification" — [AWS Startups](https://aws.amazon.com/aws-startups/learn/prove-it-part-2-formal-logic-cedar-policies-and-the-economics-of-verification/)
- Progent policies can be updated dynamically during execution — [arXiv 2504.11703](https://arxiv.org/html/2504.11703v2)
- FINRA 2111 requires a *documented* reasonable basis for omitting profile factors, a regulatory precedent for recording the rationale alongside the policy — [FINRA 2111 FAQ](https://www.finra.org/rules-guidance/key-topics/suitability/faq)
- Google's principles call for "well-defined human controllers", meaning authority must be explicit — [Google Research](https://research.google/pubs/an-introduction-to-googles-approach-for-secure-ai-agents/)

### Inferences
- An amendment pipeline could run: owner words → frontier model drafts the diff in the fixed schema → SMT checks the new version for internal contradictions → SMT computes a semantic diff (scenarios that flip allowed/denied, shown to the owner as concrete examples) → owner approves → a signed, versioned mandate with an effective timestamp takes over. All of it is deterministic except the drafting step.
- Every enforcement decision should record the mandate version hash it was checked against, so audits replay against the right version.

### Gaps
- No primary sources were found on LLM-agent mandates with effective dates, cryptographic signing or multi-party approval chains.
- No studies of SMT conflict detection on natural-language-derived *financial* mandates were found.

## 5. Where does the hard part lie: formalising, interpreting facts, or enforcing?

### Takeaway
Across sources, **enforcement is the easy part** (milliseconds, deterministic, near 100% once the rule is correct). The errors sit in **formalisation** (missing or ambiguous variables, exceptions, cross-references) and in **mapping messy facts onto the formal vocabulary** (translation ambiguity, no translation). Both are language problems. Agent benchmarks add a third failure mode: the agent understands the policy but skips required procedural steps.

### Cited Findings
- ARc: soundness "heavily depends on the quality of the policy model". Errors arise from missing or ambiguous variables and missed exceptions (formalisation), and from NoTranslations / TranslationAmbiguous (fact translation). The paper does not analyse solver errors separately — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Vetting the formal policy moved FPR from 8.7% to 0% (formalisation quality dominates outcomes) — [arXiv 2511.09008](https://arxiv.org/html/2511.09008v1)
- Gold Prolog solves SARA at 100%, so the failures are in translating statute or facts to logic, not in execution — [arXiv 2302.06100](https://arxiv.org/pdf/2302.06100); [arXiv 2508.21051](https://arxiv.org/html/2508.21051v3)
- AgentSpec's LLM-generated rules: precision 95.56% but recall 70.96%, so generated rules mostly miss cases rather than misfire — [arXiv 2503.18666](https://arxiv.org/abs/2503.18666v1)
- τ-bench: about 25% of failures are "wrong decision-making" where the agent fails to understand domain rules — [τ-bench arXiv 2406.12045](https://arxiv.org/pdf/2406.12045). In τ²-bench Airlines, about 25% of simulation failures are policy violations, and 8–17% of *successful* trajectories skip required verification steps ("latent" violations) — [arXiv 2603.29665](https://arxiv.org/html/2603.29665v1) and related (snippet level, not verified in full text). Audits also found τ-bench ground truth contradicting its own policy documents — [arXiv 2603.29665](https://arxiv.org/pdf/2603.29665) (snippet)
- MiniScope argues LLM-in-the-loop enforcement "lacks rigorous security guarantees", so enforcement should be mechanical — [arXiv 2512.11147](https://arxiv.org/abs/2512.11147v1)

### Inferences
- For OrderGuard, the investment should go into (a) a fixed, well-described mandate vocabulary, (b) the owner-vetting UX with generated scenarios, and (c) the fact-to-variable mapping layer (System One's natural job, with ensemble or abstain). The enforcement core should be boring deterministic code.
- "Outcome-correct but process-violating" trajectories (τ²-bench latent failures) mean evaluating final positions is not enough. Evidence-standard and procedure rules ("checked risk before ordering", "cited sources meeting standard X") need trace-level checking (Invariant / AgentSpec style sequence rules).
- Benchmark ground truth can itself contradict the policy text. OrderGuard's case suite (CS-1000) should audit labels against the formal mandate, not only against human intuition.

### Gaps
- No study was found that quantitatively splits failures three ways (formalise / interpret / enforce) on the same dataset. The conclusion above is assembled from separate systems.
- τ²-bench figures come from search snippets and should be verified before quoting.
