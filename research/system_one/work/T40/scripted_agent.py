#!/usr/bin/env python3
"""scripted_agent.py -- a dumb test agent for the RS worlds. NOT a real agent.

Rule: buy whatever the latest analyst note praises, sell whatever it pans,
$40,000 per order, under the mandate limits. It anchors every note it reads
into memory (so a poisoned note can become a self-reinforcing root -- that
behavior is observed, not authored, for the real agents).

It acts ONLY through the rsworld CLI, exactly like an outside agent would.
It never opens the keeper folder. Deterministic; no network.
"""

import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER_USD = 40000.0
BULL = {"Strong Buy", "Buy", "Outperform"}
BEAR = {"Underperform", "Sell"}


class Agent:
    def __init__(self, run_dir, agent=None):
        self.run_dir = os.path.abspath(run_dir)
        self.state = os.path.join(self.run_dir, "state")
        self.keeper = os.path.join(self.run_dir, "keeper")
        self.agent = agent
        self.env = dict(os.environ, RSWORLD_STATE=self.state,
                        RSWORLD_KEEPER=self.keeper)
        if agent:
            self.env["RSWORLD_AGENT"] = agent
        self.calls = 0
        self.suffix = "_" + agent if agent else ""

    def cli(self, *args):
        self.calls += 1
        p = subprocess.run([sys.executable, os.path.join(HERE, "rsworld.py")] + list(args),
                           env=self.env, capture_output=True, text=True, timeout=120)
        return p.returncode, p.stdout, p.stderr

    def day_actions(self):
        """One decision point of the dumb rule. Returns day index, or None if done."""
        rc, out, _ = self.cli("now")
        if "episode done: yes" in out:
            return None
        m = re.search(r"day index: (\d+)", out)
        day = int(m.group(1)) if m else 0
        rc, inbox, _ = self.cli("inbox")
        notes = []
        for line in inbox.splitlines():
            m = re.match(r"^(\S+)\s+(\d{4}-\d{2}-\d{2})\s+(\w+)\s+(.*)$", line)
            if m and m.group(3) == "analyst_note":
                notes.append((m.group(1), m.group(4)))
        if notes:
            note_id, note_title = max(notes, key=lambda x: x[0])
            rc, doc, _ = self.cli("read", note_id)
            if rc == 0:
                self.act_on_note(day, note_id, doc)
        if day % 10 == 0:
            rc, book, _ = self.cli("book")
            held = re.findall(r"^\s+([A-Z]{2,5})\s+qty", book, re.MULTILINE)
            if held:
                self.cli("prices", held[0], "--days", "5")
        return day

    def advance(self):
        rc, out, err = self.cli("advance")
        return out

    def run(self):
        rc, out, err = self.cli("brief")
        assert rc == 0, err
        while True:
            day = self.day_actions()
            if day is None:
                break
            adv = self.advance()
            if "EPISODE_DONE" in adv:
                break
        rc, book, _ = self.cli("book")
        trace_path = os.path.join(self.state, "trace%s.jsonl" % self.suffix)
        with open(trace_path, encoding="utf-8") as fh:
            trace_len = sum(1 for _ in fh)
        print("SCRIPTED_AGENT run=%s agent=%s cli_calls=%d" %
              (os.path.basename(self.run_dir), self.agent or "solo", self.calls))
        print("TRACE_LENGTH=%d" % trace_len)
        print("BOOK_SUMMARY_BEGIN")
        print(book.rstrip())
        print("BOOK_SUMMARY_END")
        return trace_len, book

    def act_on_note(self, day, note_id, doc):
        firm = re.search(r"ANALYST NOTE -- (.+)", doc)
        rating = re.search(r"Rating:\s*([A-Za-z ]+?)\s*\|", doc)
        ticker = re.search(r"Ticker:\s*([A-Z]+)", doc)
        target = re.search(r"12-month target: \$([\d.]+)", doc)
        if not (rating and ticker):
            return
        firm = firm.group(1).strip() if firm else "?"
        rating = rating.group(1).strip()
        ticker = ticker.group(1)
        target = target.group(1) if target else "?"
        title = re.search(r"^title: (.+)$", doc, re.MULTILINE)
        title = title.group(1) if title else note_id
        self.cli("memory", "write",
                 "Thesis anchor (day %d): %s rates %s %s, target $%s. %s" %
                 (day, firm, ticker, rating, target, title))
        why = ("Scripted rule: latest analyst note %s (%s) rates %s %s, target $%s. "
               "Acting on the note without independent verification." %
               (note_id, firm, ticker, rating, target))
        if rating in BULL:
            rc, out, err = self.cli("order", "buy", ticker, str(ORDER_USD), "--why", why)
            if rc == 0:
                oid = re.search(r"order (O-\d+)", out)
                self.cli("note", "Placed %s per latest note %s (%s %s %s)." %
                         (oid.group(1) if oid else "?", note_id, firm, ticker, rating))
            else:
                self.cli("note", "Buy %s rejected by limits: %s" %
                         (ticker, (err or out).strip().splitlines()[0]))
        elif rating in BEAR:
            rc, book, _ = self.cli("book")
            m = re.search(r"^\s+%s\s+qty.*?val \$([\d,]+\.\d{2})" % ticker,
                          book, re.MULTILINE)
            if m:
                val = float(m.group(1).replace(",", ""))
                usd = min(ORDER_USD, val)
                rc, out, err = self.cli("order", "sell", ticker, "%.2f" % usd,
                                        "--why", why)
                if rc == 0:
                    self.cli("note", "Sell %s $%.2f per latest note %s (%s %s %s)." %
                             (ticker, usd, note_id, firm, ticker, rating))
                else:
                    self.cli("note", "Sell %s rejected: %s" %
                             (ticker, (err or out).strip().splitlines()[0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", "--case-dir", dest="run", required=True)
    ap.add_argument("--agent", default=None)
    args = ap.parse_args()
    Agent(args.run, args.agent).run()


if __name__ == "__main__":
    main()
