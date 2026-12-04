VERDICT: REVISE

## What I re-ran

Ran `bash work/T20/run.sh` from the repository root. It rebuilt the fixed 200-item handset and rule labels, regenerated both blind-condition inputs, recomputed the blind-label agreement, rescored the primary and auxiliary-hint-free caches, printed the comparison tables and recommendation, ran the offline tests, and checked task-folder size. It made no model/API calls.

It printed 200 items (120 reference actions, 20 flipped-label probes, 37 failed cases, 23 review findings); 117/120 reference-cause agreement and 20/20 probes detected; blind agreement of 14/15 for `finding_kind` in both passes; a warning that `agreement_norules.json` says 0/30 for `label_ok` while its label rows recompute to 22/30; and the primary/blind tables below. All four models had 1.000 coverage.

| Model | Primary finding-kind accuracy | Primary cost / 1k | Primary mean latency | Hint-free accuracy | Hint-free cost / 1k | Hint-free mean latency |
|---|---:|---:|---:|---:|---:|---:|
| TypeSafe Jev 1.14 | 0.957 | $0.236177 | 1.418 s | 0.913 | $0.224972 | 1.894 s |
| Cloudflare Clef Flash | 0.783 | $0.098794 | 1.539 s | 0.826 | $0.096834 | 1.851 s |
| Liquid d1.2-ultra | 0.957 | $0.211079 | 1.594 s | 1.000 | $0.200450 | 2.077 s |
| Perplexity Decider v1.3 (free) | 0.913 | $0.000000 | 1.623 s | 0.913 | $0.000000 | 2.253 s |

The run printed final-cache spend of $0.109210 + $0.104451 = $0.213661, `9 passed`, `log check: clean headers=1 passed=1 spend-sections=1`, and `size check: ok` (3.74 MB). I compared the generated tables with the corresponding report tables; their values match. The report also correctly limits ranking to `finding_kind` under `SOL_ADVICE.md`, reports the no-rules agreement from the raw labels, and discloses the inconsistent stored agreement field.

## Pass-bar items

- **200 labels with a reasoning sentence for every 10th: MET under the binding lead ruling.** The deliverable calls these “rule labels (blind-checked),” includes item-level explanations and the every-tenth reasons, and reports the independent sample. The rerun recomputed the checks. Only `finding_kind` clears the 0.85 reliability bar in both passes; the report does not rank the other questions.
- **Every number reproduces from the cache: MET for the reported model metrics.** The rerun reproduced the accuracy, confidence intervals, cost, latency, recommendation inputs and blind-label comparisons. The 22/30 no-rules `label_ok` figure is recomputed from its raw label rows, and the disagreement with the stored 0/30 field is surfaced in the log and report.
- **Spend ≤ $5: NOT MET / not established.** The run verifies $0.213661 across the two final cache files. The report explicitly says costs for earlier probes or discarded caches are unlogged and are not included, so the evidence does not establish total task spend under the cap.
- **Recorded-response test without network: MET.** The rerun executed all 9 tests successfully. The suite uses recorded fixtures and makes a network attempt fail in the relevant tests.

## Required fixes

1. Establish cumulative spend for the whole task, including earlier probes and discarded caches, from provider/account records or contemporaneous request logs. Report the verified total and keep the cap item unmet until that evidence exists.
2. Make the fetch cap safe under concurrency. In `prefetch`, workers check `spent` before sending but add returned cost only after each request completes; multiple workers can pass the check against the same remaining balance and exceed the cap. Reserve budget before dispatch or serialize requests, and ensure the fetch path cannot spend past $5.

## Loopholes found

- The no-rules agreement summary file contains a known inconsistent `label_ok` field (0/30 versus 22/30 in its own label rows). The code catches and reports it, so the reported result is reproducible, but the redundant artifact remains unsafe to consume directly.
- The primary model-visible input includes `triage_rules` and review metadata (`task`, verdict, section). The auxiliary-hint-free condition removes these fields and is separately reported; primary-condition scores should not be read as metadata-free generalization.
- The review-finding sample is a fixed snapshot: 13 of 23 findings are historical, and none represents the `style` class. The report discloses both limits and describes the recommendation as a small-sample reviewer-finding sorter.
- The model catalog is a cached snapshot dated 2026-11-19; the entry point reproduces it but does not refresh the list, so it establishes availability as of that snapshot.
- The task scripts read the allowed `data/ref` corpus and the T01/T03/T08 finding snapshot. I found no reads of the brief's prohibited `work/T02*`, `work/T06`, `work/T16`, or `data/heldout*` paths. A content scan found no absolute home paths or apparent API secrets in the task files or `og_s1/triage.py`.
