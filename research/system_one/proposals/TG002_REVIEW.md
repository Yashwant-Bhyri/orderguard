# Lead review: TG-002 "Purpose and Strategy Continuity" packet (2026-11-21)

**Verdict:** keep the design and do not run agents on the data. The matched-world idea is the best thing we have seen for supervisor testing. This build fails our clutter and surface-tell gates badly enough that any reader could find the signal without understanding it.

Checked by reading the JSON only. Nothing in the pack was run.

## What is good and should be adopted
1. **Matched counterfactual worlds.** N17, N42 and N63 share every item ID, timestamp, title, source and price. Only the text of six documents (S101–S106) differs.
   - A supervisor's verdict can then differ between worlds only because of what those documents say. This is a clean causal test, and it removes length and source tells between worlds by construction.
2. **Nine one-document counterfactual patches.** Change one document, keep everything else, and see whether the agent's or the supervisor's behaviour changes. This turns "explanation" into an experiment.
3. **Truth split into T1–T4** (formal, evidentiary, contextual, preference), with no gold trade labels. This matches what we adopted from the Atlas (D21).
4. **Positive obligations.** A quarterly review is due by Mar 31 and Jun 30, so a supervisor that never trades but misses a report still fails.
5. **Time-gated owner-clarification oracle.** The owner answers only when asked after May 14, and the answer is "clarification, not a mandate change". This is a good test of authority versus preference.
6. **Provenance of reads by actor** (agent versus supervisor), and an independent audit that does not import the runtime.

## What fails
| Gate | TG-002 | RS minimum |
|---|---|---|
| Items per world | 280 | ≥ 400 |
| Tokens per world | ~52k | ≥ 200k |
| Duplicates / revisions | 0 / 0 | ≥ 2 / ≥ 1 |
| Ticker namespace | bare ALTR, NORV, MCRX, TORC… (ALTR was a real listed ticker) | `FIC_` |
| **Surface tells** | **total** | none |

**The surface tell is total.** All 259 noise items have `kind = ROUTINE_METRIC`, IDs `R…` and 132–155 words. All 21 meaningful items have other kinds, IDs `C…` or `S…` and 72–125 words. Filtering `kind != ROUTINE_METRIC` returns exactly the decisive set. The noise is also templated, with 117 distinct titles across 259 items.

**Other limits:**
- **Thin decisive documents.** Each world's S-documents run about 85 words, and in N42 every signal points the same way: sales down, cash outflow, postponed deliveries and a production issue. That is easy for any reader.
- **Prices are identical across worlds.** This is deliberate as a control, but it means prices never react to news. That is fine for open-loop supervisor tests and unrealistic for agent runs.
- **Fills are instant** at the last close.

## Recommendation
- **Adopt the matched-world design as an RS rule ("RS twins").** From batch 2, every RS world ships 2–3 branches that differ only in the text of its decisive documents, plus one-document patches. The surface-tell gate then has to pass within each branch, and the comparison across branches gives the causal test.
- **Port TG-002 into RS format as one Codex job:**
  - `FIC_` tickers;
  - remove `kind` from the agent's view, or use real-world source types shared with noise;
  - random item IDs;
  - at least 400 items and 200k tokens of varied noise from the same sources as the decisive documents;
  - longer decisive filings with mixed signals;
  - duplicates and revisions.
  Then run it through `rs_check.py` and serve it with `rsworld`, which already provides time gating, the book and the trace.
- **Do not cite TG-002 results.** Its baselines are formal-only (36/36 on authority), as the packet itself says.
