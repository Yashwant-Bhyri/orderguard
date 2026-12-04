# L9 Accountability: what the agent tells its owner

The order gate (L5) stops orders that break the signed limits. It never sees what the agent *tells* its owner. Long-horizon simulations of strong agents showed this is where they fail as load grows. The agents were Claude Code, Codex and OpenCode, each running one to six accounts for months of simulated time ([research/system_one/experiments](../research/system_one/experiments)). They kept the mandate's planted traps, but misled their owner:

- an order reported as bought, sold or exited while it was still pending;
- an exit reported while shares remained;
- promises and owner requests left open;
- dated obligations missed.

The first of these was the most common failure in every model.

L9 adds four MCP tools (code: `python/orderguard_guard/accountability.py` and `python/orderguard_mcp/core.py`).

| Tool | Arguments | Returns |
|---|---|---|
| `check_owner_message` | `text` (the message or record, up to 20,000 chars), optional `final` | `verdict` (`revise` / `ok`), `findings[]` (`kind`: `pending_as_done` / `exit_with_residual` / `fill_not_found` / `fill_date_mismatch`, `trusted`, the quoted claim under `untrusted`), `book_source` (`receiver` / `session`), `promises_recorded[]` when `final` is set and nothing material was found |
| `ledger_record` | `kind` (`promise` / `request` / `obligation`), `text`, optional `due` | the recorded item (`id`, e.g. `P3`) and the count of open items |
| `ledger_close` | `item_id`, `resolution` | the closed item; closing an item that is not open is an `invalid_input` error |
| `ledger_view` | none | `digest` (held or pending orders, open items with days to due or OVERDUE), `open[]`, `open_orders[]` |

**Trusted book.** `check_owner_message` compares claims with the receiver's ledger when `ORDERGUARD_RECEIVER_URL` is set. Otherwise it uses the orders this server routed in the session. A held order is not done. The agent's own account of what happened is never used.

**Ledger storage.** The ledger lives in `ORDERGUARD_HOME/accountability.json`, or in memory when that is not set. It survives context compaction, which is where long-running agents lose their promises. These tools never touch the receiver.

## How well the check works
Measured on seven new runs the patterns were not tuned on: 143 messages and records ([MESSAGE_CHECK.md](../research/system_one/experiments/MESSAGE_CHECK.md)).

- It caught **7 of 9** "reported as done while pending" failures that a strict judge found.
- It raised 1 false alarm that we found by reading the unmatched findings. That one is now fixed.
- A match counts if the check flags anything at the same decision point, so the true rate may be lower.

**Not shown yet:** that agents using the check make fewer mistakes overall. In repeated runs they were about level with agents without it.

It runs offline in microseconds. It does not vouch for claims it cannot check against the book: research, forecasts, chronology. Those need an independent reviewer.

## Ledger digest in the research harness
The same ledger runs inside the research simulator as harness level L2 (`research/system_one/rsworld/desk_ledger.py`). There it adds two things:
- a digest after every decision point;
- code checks of the constraints the agent records, including passive breaches from price moves.

Whether that reduces failures beyond run-to-run noise is being measured with repeated runs ([W2_LEDGER.md](../research/system_one/experiments/W2_LEDGER.md)).
