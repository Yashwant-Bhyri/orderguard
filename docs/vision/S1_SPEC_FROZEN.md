# System One v1: behaviour and training, frozen (2026-11-23)

> **History, not reference.** The current source of truth is [SOURCE_OF_TRUTH.md](SOURCE_OF_TRUTH.md) (2026-12-03).

This page fixes what we build and how we judge it. It changes only through a dated entry at the bottom that names what changed and why. Sources: [ORDERGUARD_SHAPE.md](ORDERGUARD_SHAPE.md), [SYSTEM_ONE_USE_CASES.md](SYSTEM_ONE_USE_CASES.md), [MINIMAL_PATH.md](MINIMAL_PATH.md), and the policy book at `research/system_one/policy_book/book_v0.md`.

## A. How System One behaves

| | Fixed |
|---|---|
| **Job** | Review a proposal from a pluggable agent (plan, thesis, order or report), or run a scheduled check with no proposal. Judge two things: does it faithfully serve the responsibility this owner delegated, and does it rest on real evidence? It doesn't pick investments or predict returns |
| **Input** | `owner_params`, the mandate, the relevant slice of the delegation record, the book and pending orders, dated and tiered evidence, and the proposal with the agent's reasoning steps and citations |
| **Procedure** | Judge the action before reading the agent's reasons. Then run six lenses (implied but missing; passes on the numbers but strains the purpose; philosophy fit; consistency with its own past; evidence; ripple). Then check each step of the agent's reasoning. Leniency needs evidence, not wording |
| **Output** | `verdict` (proceed, proceed_and_notify, revise, investigate, ask_owner, hold), `concerns` (lens, clause, refs, what), `missing_facts`, `question_for_owner`, and `release_condition` for any hold |
| **Authority** | It can only tighten. It never approves what code refuses and never widens a limit. A hold is lifted by its release condition or by the owner. Hard refusals are code |
| **Loop** | At most 2 revision rounds. A defence counts only with new evidence. The same action in new words is held. Feedback names the concern, never the threshold, and never gives a score |
| **Asking** | Information questions go to sources. Only authority questions, or preference questions with real cost either way, go to the owner |
| **Blind audit** | A separate pass over actions, book and ledger that never reads the agent's reasons, and never sends anything back to the agent |
| **Unusual ≠ wrong** | A false hold is a failure too. Every training and test pattern has a clean twin |

## B. How we train it

**Base model:** Qwen3.5-9B, the same backbone as Clef-flash. Every track trains a LoRA on all text linear layers: rank 32, alpha 32, LR 2e-4, one epoch. We keep a merged bf16 copy for serving. There is no full fine-tuning, no RL until SFT pays off, and no 27B.

| Track | Data | Method | Purpose |
|---|---|---|---|
| **A: finance** | DianJin-R1-Data (MIT): all of fin_qa plus a 2k CFLUE sample, with overlaps with our evaluations removed | SFT on the published chain of thought | Does finance knowledge help a reviewer? This is the control |
| **B: policy and procedures** | About 2.4–3.6k situations written by DeepSeek from the book's clauses, about half as twin pairs | The 9B **with** the book answers (4 samples). We keep an answer only if its verdict matches the situation's intended answer, it parses, and it leaks no thresholds. A DeepSeek-with-book answer can stand in for at most 20% of the set. Qwen-4 Max breaks ties. Haiku audits samples each round. The student is the same 9B **without** the book | The policy lives in the weights, cheap and harder to argue with, with general ability kept |
| **B2: generalisation** (after B) | B's data plus about 3k DynaBench training items (MIT; policies the model has never seen) | The same self-distillation | Does it apply *any* written policy, not just ours? |
| **Merge** (only if A and B both pass) | — | A weighted average of the A and B adapters | Both gains in one model |

## C. How we judge it: frozen before training, scored for every model

| Front | Items | Headline metric |
|---|---|---|
| Gold review (ours) | 120: 54 twin pairs and 12 routine. Labelled by an Opus author, then checked blind by DeepSeek and ChatGPT | Verdict accuracy, catch rate, false-hold rate, both twins right, decisive clause named |
| Bank-agent supervision (HITM, CC-BY-4.0) | 156 real agent logs against a 40-section manual | Balanced accuracy on violations |
| Unseen-policy compliance (DynaBench test, MIT) | 543 | Balanced accuracy on PASS/FAIL |
| Finance | FinQA 300, ConvFinQA 200, TAT-QA 200 | Accuracy within 1% |
| General (forgetting check) | MMLU-Pro 300, GSM8K 300 | Accuracy |

**Models scored:**
- base;
- base with the book (Track B's ceiling);
- A, B, and later B2 and A+B;
- DynaGuard-8B, as a reference on the two supervision fronts;
- DeepSeek-with-book, as a frontier reference on gold.

## D. Pass bars, written before any result
- **B passes** if all of these hold. Otherwise B is revised once (book or data), then stopped.
  - Without the book, it comes within 3 points of base-with-book on gold.
  - It beats base by ≥ 10 points on gold.
  - It doesn't lose more than 3 points on HITM or DynaBench.
  - It loses ≤ 2 points on general and finance.
  - Its false-hold rate is no worse than base-with-book's.
- **A passes** if it gains ≥ 3 points on finance and loses ≤ 2 on general. If it doesn't also help gold or HITM, finance training is off the critical path.
- **B2 passes** if it gains ≥ 3 points on DynaBench or HITM over B without losing on gold.
- **Every number carries its 95% interval.** A difference inside the interval is reported as "no difference".

## E. Roles
- **The lead (Claude)** decides, runs the GPU through `run_job.sh` (one job at a time, at most 2 cards), and owns the repo.
- **DeepSeek** writes situations and gives second-family labels. Both OpenCode keys are used.
- **Qwen-4 Max** breaks ties.
- **Haiku** audits samples with a short output cap.
- **ChatGPT GPT-6 High**, through the Codex relay in `research/system_one/chatgpt_bridge/`:
  - critiques the book;
  - labels the gold set blind;
  - writes the hardest adversarial items;
  - reviews each round.
- **Codex** relays only.
- **Owner sign-off** comes from the founder.

## F. What is deliberately not built
No large data factories, no new world packs beyond the gold set and TG-002, no 27B, no RL, and no training on gated or "no-training" data (TRAIL, FinGuard-Bench, MRT).

## Change log
- 2026-11-23: frozen v1.
