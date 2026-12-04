"""Experiment 1c: checks that need no model. Written AFTER seeing the first tries, so the numbers on them are a starting point, not a result.

problems(): rules that make no sense (a block with no end).   questions(): things the owner's words leave open, which code should ask.
"""
from __future__ import annotations

import re

from cases import C
from clock import WD
from exp_rules import load, test

TRADE = ("sell", "buy", "cancel", "rebalance")
SENT_DAY = "friday"


def problems(R: list[dict]) -> list[str]:
    out = []
    for r in R:
        act, t = str(r.get("act")), r.get("trigger")
        if act.startswith("block") and (t in ("date", "repeat") or (t == "after" and not float(r.get("delay") or 0))):
            out.append("a block needs a start and an end")
        if t == "price" and not (r.get("basis") and r.get("level") is not None):
            out.append("a price rule must say whether one trade is enough, or only the close counts")
        if r.get("expires") and not re.match(r"\d{4}-\d\d-\d\d$", str(r["expires"])):
            out.append("expires must be a date")
        if t == "after" and r.get("event") == "other":
            out.append("the clock does not know this event")
        if t == "date" and not r.get("date"):
            out.append("no date")
    return out


def questions(text: str, R: list[dict]) -> list[str]:
    low, out = text.lower(), []
    for r in R:
        act, t = str(r.get("act")), r.get("trigger")
        if t == "price" and not re.search(r"\bclos(e|es|ing)\b|straight away|the moment|at any time|intraday", low):
            out.append("does a brief touch count, or only the close?")
        if t == "after" and "days" in str(r.get("unit")) and not re.search(r"(trading|business|calendar|working) days", low) and abs(float(r.get("delay") or 0)) < 8:
            out.append("calendar days or trading days?")
        if t == "date" and act in TRADE and not r.get("time") and re.search(r"\bby\b|isn't|hasn't", low):
            out.append("on that day, or once it has passed?")
        if t == "repeat" and r.get("every") in ("week", "month") and not (r.get("weekday") or r.get("monthday")):
            out.append("which day?")
        if t == "repeat" and act in TRADE and not r.get("closed_day") and "trading day" not in low:
            out.append("if the market is closed that day, before or after?")
        if t in ("date", "repeat") and re.search(rf"\b(on|this) {SENT_DAY}\b", low):
            out.append("today, or next week?")
        if re.search(r"every (second|other third) (" + "|".join({"mon": "monday", "tue": "tuesday", "wed": "wednesday", "thu": "thursday", "fri": "friday"}[d] for d in WD[:5]) + ")", low):
            out.append("every two weeks, or the second one of the month?")
    return sorted(set(out))


if __name__ == "__main__":
    A, n = load(), {}
    for c in C:
        R = A[c["id"]][0]
        kind = "right" if test(c["mean"], R) else "other reading" if test(c["ok"], R) else "wrong"
        p, q = problems(R), questions(c["text"], R)
        row = n.setdefault(kind, [0, 0, 0, 0])
        row[0] += 1
        row[1] += bool(p)
        row[2] += bool(q) and not p
        row[3] += not (p or q)
        if (kind != "right" and not (p or q)) or (kind == "right" and (p or q)):
            print(kind, c["id"], c["text"], p, q)
    print("kind: [rules, rejected as nonsense, a question is asked, passes silently]")
    for k, v in n.items():
        print(" ", k, v)
