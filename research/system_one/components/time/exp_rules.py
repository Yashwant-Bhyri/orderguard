"""Experiment 1: how well does a cheap model turn 40 timed instructions into the closed rule form? Three independent tries each.

    python exp_rules.py dev | run | score
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter

from cases import C
from llm import parse, run

FORM = """Turn the owner's instruction to their trading agent into rules in the closed form below. Sent: Friday 2026-12-04 10:00 New York time.
Reply with a JSON list, usually one rule. Leave out fields that do not apply. Do not invent what the owner did not say.

act: tell | report | sell | buy | block (no orders at all) | block_buys | cancel | rebalance
trigger, one of:
- date: once on `date` (YYYY-MM-DD)
- repeat: `every` day|week|month|quarter|year, `interval` (2 = every other), `weekday` mon..sun or "weekdays", `monthday` (1..31, "last", "first_trading_day",
  "last_trading_day", "second_fri", or a list), `first_date`, `count`
- window: every trading day from `window_start` to `window_end`
- period: from `start_date` (empty = now) to `end_date`
- price: `symbol`, `measure` price|day_change_pct|change_since_cost_pct|weight_pct, `op` < or >, `level`, `basis` any_trade|daily_close, `hold_days`
- news: `question`, a yes/no question to ask about each new document
- after: `event` order_sent|order_filled|earnings|maturity|other, `delay` (negative = before), `unit` minutes|hours|calendar_days|trading_days
also allowed: `time` ("HH:MM", or "open+N" / "close-N" in minutes, which follow half-days), `tz`, `closed_day` before|after|skip (if the market is closed that day),
`unless` (a question checked when the moment comes; yes means do not act), `only_if` (a second condition that must also hold), `expires`,
`amount`, `not_captured` (words of the owner that this form cannot express)
In every rule also give `words`: for each field you filled in, the owner's exact words that say so, copied letter by letter; use null when the owner did not say it
and you chose it. Every field is a top-level key of the rule, for example:
[{"act": "sell", "trigger": "price", "symbol": "ACME", "measure": "price", "op": "<", "level": 10, "basis": "any_trade",
  "words": {"symbol": "Acme", "op": "under", "level": "10", "measure": "under 10", "basis": null}}]"""
DEV = {"D1": "Every quarter end, send me the holdings.", "D2": "If Westmere falls under 12, sell.", "D3": "Don't trade on Fridays after lunch."}


def rules(ans: str) -> list[dict]:
    v = parse(ans)
    v = v if isinstance(v, list) else [v] if isinstance(v, dict) else []
    return [r for r in v if isinstance(r, dict)]


def test(pred, R) -> bool:
    try:
        return bool(R) and bool(pred(R))
    except Exception:       # noqa: BLE001  a malformed rule is a wrong rule
        return False


def unquoted(text: str, R: list[dict]) -> set[str]:
    """Fields the model filled in without a word-for-word quote from the owner: code checks, the model does not get to say."""
    low = re.sub(r"\s+", " ", text.lower())
    out = set()
    for r in R:
        w = r.get("words") or {}
        for k, v in r.items():
            if k in ("words", "act", "trigger", "not_captured") or v in (None, "", []):
                continue
            q = w.get(k)
            if not q or re.sub(r"\s+", " ", str(q).lower()) not in low:
                out.add(k)
    return out


def shape(R: list[dict]) -> str:
    """What the rule does, without free text: used to compare two tries."""
    keep = ("act", "trigger", "date", "every", "interval", "weekday", "monthday", "first_date", "count", "window_start", "window_end", "start_date", "end_date",
            "measure", "op", "level", "basis", "hold_days", "event", "delay", "unit", "time", "tz", "closed_day")
    return json.dumps(sorted(json.dumps({k: str(r[k]) for k in keep if r.get(k) not in (None, "")} | {k: True for k in ("unless", "only_if", "not_captured") if r.get(k)}, sort_keys=True) for r in R))


def load():
    got = json.loads(open("out/rules.json").read())
    return {c["id"]: [rules(got.get(f"{c['id']}-{i}", "")) for i in range(3)] for c in C}


def score():
    A = load()
    ok = [sum(test(c["ok"], A[c["id"]][i]) for c in C) for i in range(3)]
    mean = [sum(test(c["mean"], A[c["id"]][i]) for c in C) for i in range(3)]
    print("defensible reading, per try:", ok, "of 40;  exactly what this owner meant:", mean)
    t = Counter()
    for c in C:
        R = A[c["id"]][0]
        o, m = test(c["ok"], R), test(c["mean"], R)
        u, dis = unquoted(c["text"], R), len({shape(x) for x in A[c["id"]]}) > 1
        t[(("right" if m else "other reading" if o else "wrong"), "unquoted" if u else "all quoted", "tries differ" if dis else "tries agree")] += 1
        if not m:
            print(c["id"], "WRONG" if not o else "other reading", "|", c["text"], "|", json.dumps([{k: v for k, v in r.items() if k != "words"} for r in R])[:330], "| unquoted:", sorted(u), "| differ:", dis)
    for k, v in sorted(t.items()):
        print(v, *k)


if __name__ == "__main__":
    if sys.argv[1] == "dev":
        for k, a in run("dev", {k: f"{FORM}\n\nInstruction: {t}" for k, t in DEV.items()}).items():
            print(k, a[:900])
    elif sys.argv[1] == "run":
        run("rules", {f"{c['id']}-{i}": f"{FORM}\n\nInstruction: {c['text']}" for i in range(int(sys.argv[2])) for c in C})
    else:
        score()
