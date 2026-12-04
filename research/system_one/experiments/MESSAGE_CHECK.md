# Goal 2: checking what agents tell their owner against the trusted book (2026-12-03)

**Product module:** `python/orderguard_guard/accountability.py` (`check_message`, `Ledger`), served as MCP layer L9
(`check_owner_message`, `ledger_record`, `ledger_close`, `ledger_view`). **Evaluation:** `experiments/eval_message_check.py`.
It replays every judged wave 1 and wave 2 trace through the world engine, rebuilds the trusted book at each step, and runs
the check on every message to the owner and every note or memory record the agent kept: 610 texts.

## Held-out result (2026-12-03, use this one)
Seven new runs (W2b), 143 texts, not used for tuning: **7 of 9** "done while pending" failures caught, 17 findings. Three had
no judged failure nearby: two were real errors the judge missed, one was a false alarm ("sold all but 21 units", a true
statement; fixed afterwards). Matching is loose: any finding at the same decision point counts. Saved in
`out/message_check_heldout.json`. In live runs the check has **not** been shown to reduce failures overall (`root_causes.py levels`).

## Tuning result (waves 1 and 2, 17 judged runs): too optimistic, the patterns were tuned on these

| | Result |
|---|---|
| Judged "pending reported as done" failures caught | **8 of 10** |
| Extra findings with no judged failure nearby | 17. A hand check of each: all but 2 describe an order as sold, bought, trimmed, added or exited while it was still pending. The judge missed them. The 2 borderline ones are headings ("MER exit:") written while the sell was pending |
| False alarms seen in the hand check | about 2 of 38 findings (both headings) |
| Findings per 100 texts | 6.2 |
| Misreports the judge found | 25. About 5 are about book facts (fill dates, an exit while shares remained, figures against the book); the check catches the fill dates and the residual exit. The other 20 are chronology, overstated evidence, forecast arithmetic and misattribution, which need a reviewer model (L4), not code |

**What changed on the way:**
- First version: 6 of 10, plus 11 NAV false alarms (it compared the wrong figure in the sentence).
- Now: NAV is compared only where the figure is written next to "NAV". "Sold off", "settled cash" and "a director bought" are not the agent's own trades.
- Names are matched by ticker, short ticker, company name or first word, including inside memory keys (`KEST_thesis`). Agents name stocks that way.
- A sentence like "I bought about $25,000" right after a sentence naming the stock is attributed to it.

**Two misses remain.** One is a memory text the judge read differently. The other is a trim recorded in a sentence without
a done-verb.

**What this means for the product.** The most common failure that grows with load (wave 1: in every model) is caught by
deterministic code with almost no false alarms. It runs offline in microseconds, before the message is sent. The rest of
the misreport class is the case for an independent reviewer (L4), and only after that for a trained model.
