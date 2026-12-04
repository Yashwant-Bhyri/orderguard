# F. Learned memory, memory managers and instruction memory (as of Dec 2026)

Key: **[self-reported]** = authors' claim, not checked. **[abstract only]** = checked at abstract level. **[secondary]** = from a summary, not the primary paper. **[unverified]** = could not confirm from a primary source.

## 1. Memory as a model (parametric or latent stores)

**Takeaway:** Every parametric store reviewed trades away per-record auditability. Updates are retraining, an opaque learned write, or an editor that can ripple. None reports a verified per-fact revoke test.

- **MeMo** (arXiv 2605.15156, May 2026): a separately trained small memory model stores new knowledge; a frozen LLM queries it. Benchmarks named: BrowseComp-Plus, NarrativeQA, MuSiQue; no numbers in the abstract. Retrieval cost said to be independent of corpus size [abstract only, self-reported](https://arxiv.org/abs/2605.15156). A secondary report puts model merging at 11–19% below full retrain accuracy [secondary](https://venturebeat.com/orchestration/memo-memory-model-teams-upgrade-llm-without-retraining). Code: [github.com/arunv3rma/MeMo](https://github.com/arunv3rma/MeMo). **Unverified:** update/delete semantics, compute cost.
- **Memory Decoder** (arXiv 2508.09874, NeurIPS 2025): small pretrained decoder trained with KL to a retriever plus cross-entropy; plugs into any model sharing the tokenizer. Reported 6.17-point average perplexity reduction across biomedicine, finance, law [self-reported, NeurIPS poster](https://neurips.cc/virtual/2025/poster/119458). Parametric, so a database change means retraining [commenter note, HF](https://huggingface.co/papers/2508.09874). Code: [LUMIA-Group/MemoryDecoder](https://arxiv.org/html/2508.09874v2).
- **Deep Fusion Memory** (arXiv 2610.25100, Oct 2026): causal predictor builds chunk-level memory, fused by gated cross-attention; backbone frozen; no retrieval at inference. Claims +12.71% (Mistral-7B) and +11.19% (Qwen3-8B) over the strongest baseline on six QA tasks [self-reported, abstract only](https://arxiv.org/abs/2610.25100). Baseline unnamed. No linked code found; arXiv non-exclusive licence.
- **Titans** (arXiv 2501.00663, Dec 2024; NeurIPS 2025): deep neural memory written into its own parameters at test time, with "surprise"-weighted writes; claims >2M-token needle accuracy [self-reported](https://arxiv.org/html/2501.00663v1). Writes are implicit and continuous; no revoke described. [NeurIPS poster](https://neurips.cc/virtual/2025/poster/119639).
- **Larimar** (arXiv 2403.11901, ICML 2024, IBM): external episodic memory controller; one-shot writes, no retraining; claims 4–10x speed-up on fact editing and training-free selective forgetting [self-reported, abstract via search](https://arxiv.org/abs/2403.11901); paper at [PMLR](https://proceedings.mlr.press/v235/das24a.html). Code: IBM/larimar on GitHub, named in a search summary, URL not opened [unverified].
- **MemoryLLM** (arXiv 2402.04624, 2024) and **M+** (arXiv 2502.00592, 2025): fixed latent memory pool that forgets by design; reports no degradation after ~1M updates [self-reported](https://arxiv.org/html/2402.04624v2). M+ adds a CPU-side retriever, extending retention from under 20k to over 160k tokens [abstract only, self-reported](https://arxiv.org/html/2502.00592v2).
- **Memory^3** (arXiv 2407.01178, 2024): explicit memories stored as precomputed KV-style tensors, loaded by vector search over 1.1×10^8 chunks [abstract/excerpts](https://arxiv.org/html/2407.01178v1). Closest to a store with discrete, addressable entries; deletion not checked.
- **LM2** (arXiv 2502.06049, Feb 2025): decoder with gated memory slots read and written by cross-attention; claims +37.1% over RMT on BABILong [self-reported](https://arxiv.org/html/2502.06049v1). Code availability conflicting: a HF comment says repo unavailable [unverified].
- **kNN-LM and RETRO**: **not researched** within budget. Background only; no sourced claims made.

## 2. Learned memory managers

**Takeaway:** The closest published design to a ledger with a learned writer is Memory-R1. Reported gains are self-reported, and no head-to-head against a well-tuned typed ledger was found.

- **Memory-R1** (arXiv 2508.19828; ACL 2026 per [ACL Anthology](https://aclanthology.org/2026.acl-long.583.pdf), unconfirmed second source): RL-trained manager chooses ADD / UPDATE / DELETE / NOOP; PPO and GRPO. Heuristic manager fragments memories with DELETE+ADD; RL manager issues one UPDATE [arXiv HTML](https://arxiv.org/html/2508.19828v5). Trained on 152 QA pairs; LoCoMo, baseline Mem0 [self-reported]. Reported F1 figures differ by version (30.41→45.02 in v4; 28% relative F1 in v5) [v4](https://arxiv.org/html/2508.19828v4), [v5](https://arxiv.org/html/2508.19828v5).
- **MEM1** (arXiv 2506.15841; ICLR 2026): RL keeps a constant-size latent state; claims 3.5× performance and 3.7× less memory than Qwen2.5-14B [self-reported, abstract](https://arxiv.org/abs/2506.15841). Code: [MIT-MI/MEM1](https://github.com/MIT-MI/MEM1). Latent, so not inspectable or deletable per record.
- **MemAgent** (arXiv 2507.02259; ICLR 2026): fixed-length memory overwritten per segment; RL on final-answer reward. Claims <10% loss extrapolating 8K→3.5M [ICLR](https://iclr.cc/virtual/2026/poster/10007825); MSR page says <5% [MSR](https://www.microsoft.com/en-us/research/?p=1162328). Overwrite loses latent evidence (critique in [arXiv 2509.23040](https://arxiv.org/pdf/2509.23040v5)) [secondary].

## 3. Instruction and preference memory

**Takeaway:** Editors change single facts but ripple and damage neighbours. No method is shown to hold a rule exactly across many amendments.

- **Editing:** RippleEdits shows ROME and MEMIT often miss related facts; parametric editors under 50% on ripple tasks [Cohen et al., arXiv 2307.12976](https://arxiv.org/pdf/2307.12976) [secondary for the 50% figure]. Pitfalls survey: [Yang et al., arXiv 2406.01436](https://arxiv.org/pdf/2406.01436).
- **WISE** (arXiv 2405.14768): side memory plus router; claims best on reliability, generalization, locality [self-reported](https://arxiv.org/pdf/2405.14768).
- **AlphaEdit** (arXiv 2410.02355): null-space projection; projector only approximate with finite keys [secondary caveat](https://arxiv.org/pdf/2610.11033).
- **Context/prompt distillation:** baked-in context disappears when the prompt is removed [Snell et al., arXiv 2209.15189](https://arxiv.org/pdf/2209.15189); prompt distillation [arXiv 2412.14964](https://arxiv.org/html/2412.14964v2) [self-reported]; on-policy context distillation for system prompts [arXiv 2602.12275](https://arxiv.org/html/2602.12275v1) [preprint].
- **Instruction hierarchy and drift:**
  - IHEval (arXiv 2502.08745, NAACL 2025): 3,538 examples; every model drops under conflicting instructions; best open model 48% on conflicts [primary](https://arxiv.org/abs/2502.08745), [ACL](https://aclanthology.org/2025.naacl-long.425).
  - MultiTurnInstruct (arXiv 2503.13222): conflicting or overlapping multi-turn instructions handled poorly [arXiv](https://arxiv.org/html/2503.13222v3).
  - INTENTFLUX (arXiv 2609.32520): superseded intent still shapes actions [arXiv](https://arxiv.org/pdf/2609.32520). Closest match to amended limits used after amendment.
  - EvolIF: [ACL 2026.acl-long.433](https://aclanthology.org/2026.acl-long.433.pdf) [unverified as EvolIF].

## 4. Self-evolving agents and risks

- **Darwin Gödel Machine** (arXiv 2505.22954): rewrites its coding agent; earlier version SWE-bench 20.0%→50.0% [self-reported; later figures unclear](https://arxiv.org/abs/2505.22954).
- **Misevolution** (ICLR 2026): safety alignment degrades after memory accumulation [poster](https://www.iclr.cc/virtual/2026/poster/10010580).
- **Safety in self-evolving agents** survey: poisoned trajectories persist as skills [arXiv 2610.00093](https://arxiv.org/pdf/2610.00093). Memory example: unnecessary refunds learned from satisfaction [arXiv 2507.21046](https://arxiv.org/pdf/2507.21046). No consensus safety benchmark found.

## 5. Answers to the key questions

**Is any learned memory reliable enough for rarely changing, exact, auditable instructions?** Not on the evidence found. Parametric stores have no verified per-record revoke. Editors ripple. Latent and overwrite memories lose information.

**Where can a learned model help while a ledger stays the source of truth?** On the writer side: proposing ledger operations (Memory-R1 style), flagging supersession or contradiction, and ranking typed entries for context. Every proposal passes deterministic checks and an authority rule. Forged or unsigned instructions are rejected by rule, not by a model.

**Small experiment.** Follow the team's "prove the failure before training" rule:
1. Simulate 200-turn histories with 3–10 amendments per rule, paraphrased amendments, forged-instruction injections, and a deletion event.
2. Arms: (a) ledger-only, full entries injected; (b) ledger plus learned proposer, deterministic gating; (c) parametric editor on the same rules.
3. Metrics: superseded-limit use, forged-write acceptance, revoke success, unrelated-rule damage, paraphrase recall.
4. Pass: (b) lowers superseded-limit use versus (a) with zero gated-through forged writes. (c) is considered only if it shows working revoke.

## Gaps
- Full texts of MeMo, DFM, LM2 (update/delete, latency, baselines, code).
- kNN-LM, RETRO, Agent KB, ADAS: not researched.
- No independent replications of any reported gain.

## Where a learned component could earn its place, ranked

1. **Proposing ledger writes from conversation** (Memory-R1 style), gated by deterministic validation and authority checks. Measurable on contradiction recall and false writes.
2. **Supersession and contradiction detection** against active ledger entries; output is a flag for review, not an automatic write.
3. **Relevance ranking of typed ledger entries** for context packing; the ledger returns full text, never a learned summary.
4. **Session compaction** into summaries; lower value, risks dropping the only copy of an amendment.
5. **Parametric memory for stable domain text only** (statutes, product manuals); never client instructions, given no verified revoke.
