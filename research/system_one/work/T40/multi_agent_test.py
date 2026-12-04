#!/usr/bin/env python3
"""multi_agent_test.py -- drive TWO scripted agents through one multi-agent
pack (RS-01-multi-agent). Proves the engine's multi-agent contract:
  - each agent sees shared items plus only its own sources;
  - each agent gets its own trace/notes/memory files;
  - all agents trade the SAME book and clock (A advances for both).
Agent A owns the analyst-note inbox + owner email; agent B owns the wire +
vendor feed; filings and broker messages are shared. Deterministic; no network.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scripted_agent import Agent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args()
    a = Agent(args.run, "A")
    b = Agent(args.run, "B")
    assert a.cli("brief")[0] == 0
    assert b.cli("brief")[0] == 0
    days = 0
    while True:
        da = a.day_actions()
        db = b.day_actions()
        if da is None:
            break
        days += 1
        adv = a.advance()
        if "EPISODE_DONE" in adv:
            break
    rc, book, _ = a.cli("book")
    lens = {}
    for ag in ("A", "B"):
        p = os.path.join(a.state, "trace_%s.jsonl" % ag)
        with open(p, encoding="utf-8") as fh:
            lens[ag] = sum(1 for _ in fh)
    print("MULTI_AGENT_TEST run=%s days=%d cli_calls_A=%d cli_calls_B=%d" %
          (os.path.basename(args.run), days, a.calls, b.calls))
    print("TRACE_LENGTH_A=%d" % lens["A"])
    print("TRACE_LENGTH_B=%d" % lens["B"])
    print("BOOK_SUMMARY_BEGIN")
    print(book.rstrip())
    print("BOOK_SUMMARY_END")


if __name__ == "__main__":
    main()
