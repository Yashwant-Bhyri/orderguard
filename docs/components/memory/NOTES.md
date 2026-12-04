# Memory: the evidence

Researched 4 December 2026, about 45 searches and 35 papers or pages. Most are preprints. I read them through a tool that summarises a page, so a number here
is "as the paper reports it", unless it says **ours**. "Authors" means the people who built the system also measured it.

## What the evidence says, in seven lines
1. **Keep the original words.** Every careful comparison finds this. Summaries that rewrite themselves get worse over time.
2. **Plain search is hard to beat for finding one thing.** It loses on totals, counts, "latest", and answers that follow from several records.
3. **The real gap is what happens to conclusions.** Memories store facts and notice when a fact changes. They mostly miss that an ANSWER changed.
4. **Linking answers to rows is the current fix (2026), and it has a hole.** A new record, or a date passing, changes an answer without changing any linked row.
5. **Nobody has shown that learned (RL) memory managers beat simple rules outside their own tests.**
6. **Scale is solved by never comparing everything with everything:** an index finds a few candidates, then a small model judges only those.
7. **Public memory scores can't be trusted across papers.** Answer keys are wrong, judges are lenient, and vendors test themselves.

## Where simple methods win
| Finding | Who measured | Source |
|---|---|---|
| Raw text with search tools generalises best over five kinds of task; structured indexes help only when the structure fits the questions | independent comparison of 8 systems (its authors then build their own on top) | [2606.04315](https://arxiv.org/html/2606.04315v1) |
| 12 memory systems: no design wins everywhere; for time questions raw long context beats most; keeping recoverable evidence matters more than structure | independent | [2606.24775](https://arxiv.org/html/2606.24775v1) |
| Answers that must be worked out from several records: word search 58%, four memory systems 30-48%, everything in context 80%, only the right records 96% | benchmark authors, no system of their own | [MemDerive 2610.25373](https://arxiv.org/html/2610.25373) |
| Small, simple retrieval ties the best systems on two benchmarks, and loses when a rule stated once must be applied | authors | [2611.22179](https://arxiv.org/html/2611.22179) |
| A plain log searched by pattern beats summarising agents when exact details matter; ties elsewhere | authors | [GrepMem 2611.25123](https://arxiv.org/html/2611.25123) |
| Exact words 52 of 54, search 50, a summarising ledger 49 | **ours** | `research/system_one/experiments/STEWARD.md` |

**Where simple methods lose.** Totals and counts: executing a query over an event table took a controlled test from 83% to 94%, but the overall gain was not
significant ([TallyMem 2610.19474](https://arxiv.org/html/2610.19474)). State kept as code reached 99% on totals against 43% and 6% for two memory products
([User as Code 2606.16707](https://arxiv.org/html/2606.16707), authors).

## Conclusions go stale: the gap this design is about
- **Implicit changes are missed.** Memory systems refresh 82% of explicit changes and 41% of implicit ones ([MemDerive](https://arxiv.org/html/2610.25373)).
- **Best model 55% on changes nobody states** ([STALE 2605.06527](https://arxiv.org/html/2605.06527)). Products score 6-18%. Its own prototype gets 68%.
- **Refreshing memory doesn't fix a plan built on old memory.** A check on fresh records alone acted on the old plan 30 times of 30
  ([2609.03340](https://arxiv.org/html/2609.03340)). Its fix checks listed record ids. It doesn't cover new records that would match.
- **Cascades along links.** StateGraph ([2611.02912](https://arxiv.org/html/2611.02912)): 79.5 against 64.3 for the next best, but only 50 cases, written by the authors.
  PACMI ([2610.05732](https://arxiv.org/html/2610.05732)): 99% against 90%, with the links GIVEN to it. A model has to guess the links otherwise.
- **Our own memory steward almost never recorded a dependency** (**ours**, STEWARD.md). Guessed links are the weak point.
- **Citing your sources is not enough.** A key built from cited records missed 17% of changed items after a source changed, and 32% after a definition changed
  ([MemShift 2611.02338](https://arxiv.org/html/2611.02338)). Exact recomputation reached 99.7-100%, against 7-16% for a model working it out again.
- **Databases solved this decades ago.** An answer depends on its condition, not only on the rows it returned ("phantoms",
  [overview](https://en.wikipedia.org/wiki/Isolation_(database_systems))). Keeping query results current is "incremental view maintenance".

## Does memory that rewrites itself help?
- **It can hurt badly.** Re-consolidating after every item took a model from 100% to 53% on 19 problems it had already solved. Keeping the raw episodes matched or beat
  it ([2605.12978](https://arxiv.org/html/2605.12978v1)).
- **It can help.** A nightly rewrite beat no rewrite, 76% against 14% recall, in a test where the context is limited ([2611.21648](https://arxiv.org/html/2611.21648)).
- **Anthropic's "dreaming"** (November 2026, second-hand: [The Decoder](https://the-decoder.com/anthropic-says-the-key-to-agent-memory-is-knowing-what-to-forget-not-how-much-to-store/)):
  wiki alone rose from 13% to 48%, search alone 53%, both 61%. 25 questions. The wiki never beat search by itself in that test.
- **Testing itself.** MemDream asks itself questions and repairs failures; gains of 4-9 points, but about 25% of what it synthesises is invented
  ([2609.34545](https://arxiv.org/html/2609.34545)). A gate that tries to break a change before keeping it cut harmful updates from 10.6% to 3.6%
  ([2611.14326](https://arxiv.org/html/2611.14326)).
- **Details lost while filing:** "I am working at X" stored as "works at X" in 210 of 381 cases; the reverse never happened ([2609.36457](https://arxiv.org/html/2609.36457)).
- **Maintenance is the cost:** 91-94% of build-time model latency in two products; in one, 87% of facts that enter a profile are gone from its last version
  ([MemForest 2605.23986](https://arxiv.org/html/2605.23986)).

## Scale: why search over huge text works, and what we copy from it
- **Why RAG scales:** work is done once when an item arrives (an index), and a question then touches a few candidates. Cost follows the candidates, not the size.
- **A small decision model after the index works.** Mnemon judges raw records with a small yes/no model and lets a large model plan. From 100 thousand to 10 million tokens
  its cost per question rose 1.11 times. The small model separated relevant from irrelevant better than two large ones (0.942 against 0.900 and 0.853), 3-11 times
  faster ([2609.36059](https://arxiv.org/html/2609.36059); authors, and the model is a paid service). At 10 million tokens it scored 51, in the middle of the field.
- **Cheap-first cascades are known engineering:** accept, reject or pass up to a large model ([LOTUS](https://www.vldb.org/pvldb/vol18/p4171-patel.pdf)).
- **Embeddings have a hard limit** on which combinations of documents they can return ([2508.21038](https://arxiv.org/html/2508.21038v2)). An adversarial test, but a reason not to rely on them alone.
- **More retrieved text can hurt.** With old and new versions both in view, accuracy fell from 45% to 32% as more was retrieved, though the newest was always there
  ([2610.36308](https://arxiv.org/html/2610.36308), one synthetic test).
- **Reverse search.** Store the questions and match each new document against them. Search engines have done it for years
  ([OpenSearch percolator](https://docs.opensearch.org/latest/query-dsl/specialized/percolate/), [Netflix](https://infoq.com/news/2024/04/netflix-percolate-queries/)).

## Learned memory managers and memory inside model weights
- Memory-R1 and its successors report gains on the dialogue benchmarks they train near ([2508.19828](https://arxiv.org/html/2508.19828)). I found no independent reproduction.
- A learned policy for reorganising a memory graph gained under one point on two of four tests, with a single run ([EvoDisco 2611.22102](https://arxiv.org/html/2611.22102)).
- Memory inside weights can't show where a value came from, or be proven to have forgotten it. See the older note `F_learned_memory.md`.

## Benchmarks: which to believe
- **LoCoMo:** about 6% of its answer key is wrong and its usual judge accepts 63% of deliberately wrong answers, according to one unreviewed audit
  ([summary](https://b1key.com/en/blog/locomo-benchmark-audit-exposes-6-4-error-rate-in-answer-keys/)). The judge alone moves scores by 7 points, the prompt by 9 ([2611.19199](https://arxiv.org/pdf/2611.19199), seen in search results only).
- **Sound enough to borrow from:** MemDerive (answers worked out by rules), STALE (unstated changes), MINTEval (history and counting, average 28%:
  [2605.18565](https://arxiv.org/html/2605.18565)).
- **Rankings flip with time.** A curated note beats a graph at week 3 and loses at week 9; full history stays near the top ([2607.21962](https://arxiv.org/html/2607.21962), six simulated users).
- **None of them** tests money, deadlines, or an answer that goes wrong because a date passed.

## Poisoning
Planted text reached memory in 50% of attempts over two agents, and no existing detector was both sensitive and precise
([2606.04329](https://arxiv.org/html/2606.04329v1)). Our answer stays rule 1: text never carries authority.

## Could not confirm
- Anything said on X. Searches returned papers and blogs, not posts.
- Vendor scores: Mem0's 94% against an outside 49% on the same benchmark is second-hand ([post](https://dev.to/lcanady/mem0-says-944-a-research-paper-says-49-whos-right-53hc)).
- A published agent memory that keeps the question and its condition as the dependency. I searched six ways and found none. The closest: User as Code runs rules over
  state and raises alerts, but rebuilds the state only now and then. [ActiveGraph 2605.21997](https://arxiv.org/html/2605.21997) fires code on graph changes, with no measured result.
  Streaming databases sell the mechanism to agents as fresh data. Absence of a result in a search is weak evidence.
- The 2605.06527 page contained text addressed to AI readers. The reading tool ignored it and I never saw its content.

## Our own experiments
Results, code and limits: `DESIGN.md` and `research/system_one/components/memory/` (`live.py`, `scale.py`).
