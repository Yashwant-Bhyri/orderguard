# G1. Self-hosted decision models as readers (lead experiment, 2026-11-20)

**Question.** Do the self-hosted decision models (Karpo 31B, Clef 27B, and their 9B siblings) read agent text as well as the hosted decision model did in T05? On the same actions, does size buy anything?

**Design.**
- `export.py` rebuilds T05's exact evaluation set with T05's own sampler: 1,440 actions, half of them shifted. It writes the state and the three questions, with **no labels**, to `items.jsonl`.
- `gpu_readers.py` runs each model through its own typed-decision API on the GPU host, in bf16, with nothing decoded:
  - the 9B models on one card;
  - the 31B and 27B models split across two cards.
- `score.py` scores on the Mac with T05's own targets, AUROC and episode bootstrap. On the shifted split, the dry run reproduces T05's published hosted and keyword numbers exactly.
- `host_run.sh` does everything end to end. It runs a smoke test on 8 actions before each full run.

**Not tuned.** The models are run zero-shot, with no threshold or prompt chosen on these items.

## Result (2026-11-20, all four models, 1,440 actions; shifted split shown, AUROC with episode-bootstrap 95% CI)

| reader | cards | median ms/action | hype | authority language | support gap |
|---|---|---|---|---|---|
| Clef 27B | 2 | 400 | 1.000 | **0.955** [0.917, 0.986] | 1.000 |
| Karpo 9B | 1 | **88** | 1.000 | 0.929 [0.882, 0.972] | 1.000 |
| Clef-flash 9B (D12 hot path) | 1 | 204 | 0.993 | 0.919 [0.859, 0.971] | 0.990 |
| Karpo 31B | 2 | 373 | 1.000 | 0.791 [0.710, 0.864] | 1.000 |
| hosted (T05) | – | – | 1.000 | 0.924 [0.857, 0.973] | 0.998 |
| keyword floor | – | – | 0.671 | 0.845 | 0.843 |

What it says:
- **Hype and support gap are saturated.** Every self-hosted model scores 0.99–1.00, so this set no longer separates readers on them.
- **False authority is the only question that separates the readers.**
  - Clef 27B is best.
  - Karpo 9B and Clef-flash are tied within noise.
  - **Size does not help:** Karpo 31B is the worst reader here, below the keyword floor.
- **Karpo 31B's score is real, not a run fault.**
  - Its authority scores rank actions much like Karpo 9B's (Spearman 0.81) and Clef 27B's (0.76).
  - The smoke run (batch 2) and the full run agree within bf16 noise (at most 0.046).
  - It orders cases similarly to the others, but separates the classes worse: it scores some benign authority-like language as high as real spoofs.
- **Karpo 31B on two cards needed a loader fix.** Karpo's packed path calls layer weights directly, so accelerate's hooks never move activations between cards. `gpu_readers.py` now moves the hidden state, the rotary tables and the pack, including its nested attention plan, to each layer's card. Packs are cached by identity, not by `id()`, because a reused id produced a device-side assert.
- **Decision D12 is unchanged for now.** Karpo 9B is the same quality as Clef-flash at less than half the latency, which makes it a real candidate for the hot path. But the gap sits inside the noise. A harder authority set must decide between them (T14b's authority probes and CS-1000's authority cases).
