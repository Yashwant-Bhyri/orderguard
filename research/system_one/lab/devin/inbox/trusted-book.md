# One trusted book that every check reads

NOT PASSED: needs the lead

Model swe-2-1-medium, reviewed by swe-2-flash-medium, 109 min. Files: python/orderguard_guard/truth.py, python/tests/guard/test_truth.py

## Open problems
- python/orderguard_guard/truth.py: cumulative fill snapshots that disagree with each other are silently resolved to the maximum with no problem reported. In trusted_book, cum_total = max(c.qty for c in acc.cumulative) and fill_measure_conflict only compares inc_total against that max, so cumulative-vs-cumulative disagreement is never detected. Input that breaks it: [{"orderId":"o1","symbol":"AAPL","side":"buy","quantity":10,"status":"open"}, {"orderId":"o1","filled":10,"seq":2}, {"orderId":"o1","filled":4,"seq":3}] — a later-seq snapshot reporting less filled than an earlier one is impossible for a monotonic cumulative quantity, yet the book returns orders[0].status == "filled", qty == 10, positions {"AAPL": 10} and problems == []. What happens: contradictory ledger records produce a 'done' order with zero problems — inconsistent with the module's own handling of incremental-vs-cumulative conflicts (reported, kept at the smaller proven fill), quantity conflicts and symbol conflicts. An order wrongly marked filled leaves the open set, so check_message's pending_as_done cannot fire and Ledger._breaches understates committed cash for open buys, loosening the min_cash floor. The same silence occurs with no seq at all ({"filled":10} and {"filled":4} snapshots). Cumulative records that disagree should be surfaced in problems and the order kept pending (or at least the smaller proven fill kept), matching the documented 'never guessed' rule.

## Devin's summary
.

### What changed

- Bad numeric timestamps no longer escape `datetime.fromtimestamp` and abort the whole reduction. They are reported in `problems`, and their ordering/date information is treated as unknown. Non-numeric or non-finite cash and position values no longer raise; cash fails closed to zero, invalid position snapshots are reported, and positions proven by fills are still retained.
- Order identifiers are canonicalized before reduction. When one trusted record carries both `orderId` and `clientOrderId`, later records using either identifier are reduced into the same account, deterministically preferring the broker `orderId`. This removes the phantom pending order and double-counted fill.
- Incremental and cumulative fill evidence is no longer silently resolved toward “more filled”:
  - disagreement is reported with both measurements;
  - the smaller common proven quantity is used;
  - a contradictory `filled` snapshot cannot complete the order or invent the missing original quantity.
- Terminal event types `executed`, `complete`, `completed`, and `done` are now acted on instead of falling through silently. `executed` is treated as terminal because it is already classified with the terminal `_FILLED` states; `execution` remains the incremental execution-event form. Completion records without any usable quantity stay pending and are reported.

### Tests added

Added regressions for:

- extreme timestamps;
- non-numeric cash/positions;
- invalid position snapshots with fill-proven exposure;
- `orderId`/`clientOrderId` aliasing, including reversed record order;
- cumulative values 10 and 7 contradicting incremental proof of 6;
- contradictory terminal snapshots;
- missing original quantity under contradictory fill evidence;
- terminal `executed` events;
- `complete`, `completed`, and `done`;
- completion events without quantities.

### Verification

- `python/tests/guard/test_truth.py`: **55 passed**
- Core suites (`python/tests/guard`, `python/tests/mcp`, `python/tests/autonomy`, `python/tests/test_autonomy_pathways.py`): **582 passed, 7 skipped**

The exact core command initially hit an unrelated environment failure: the sandbox injects a SOCKS proxy, but `httpx` lacks the optional `socksio` package. I reran the same suites with only the proxy environment variables unset; all passed. Nothing in the requested work is unfinished.

[stderr] 
 ✓ Logged in as [email]
 ✓ Organization: Yashwant-Bhyri
 ✓ You're all set. Run [1mdevin[0m to get started.

