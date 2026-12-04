"""Two ways to read a rule back to the owner, both written by code from the rule itself, so they can't describe something else.

words(R): the rule as a plain sentence.   moments(R): what will happen on real dates, including the awkward ones.
"""
from __future__ import annotations

from datetime import date, timedelta

from clock import is_open, moment, on_day, repeats, step

SENT = date(2026, 12, 4)
DO = {"tell": "tell you", "report": "send you the report", "sell": "SELL", "buy": "BUY", "block": "place no orders", "block_buys": "buy nothing", "cancel": "cancel the order", "rebalance": "rebalance"}


def D(d) -> str:
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d:%a} {d.day} {d:%b %Y}" + ("" if is_open(d) else " (market closed)")


def words(R: list[dict]) -> str:
    out = []
    for r in R:
        f = {k: v for k, v in r.items() if k not in ("words", "act", "trigger", "not_captured") and v not in (None, "", [])}
        out.append(f"{r.get('act')} when trigger={r.get('trigger')}: " + ", ".join(f"{k} {v}" for k, v in f.items()))
    return "\n".join(out)


def one(r: dict) -> list[str]:
    do, t, tz = DO.get(r.get("act"), str(r.get("act"))), r.get("trigger"), r.get("tz")
    if r.get("amount"):
        do += f" ({r['amount']})"
    at = lambda d: (lambda m: f" at {m:%H:%M} {'(' + tz + ')' if tz else 'New York'}" if m else "")(moment(r.get("time"), d, tz))     # noqa: E731
    L = []
    if t == "date":
        d = date.fromisoformat(r["date"])
        real = on_day(d, r.get("closed_day"))
        L.append(f"On {D(real or d)}{at(real or d)}: {do}.")
    elif t == "repeat":
        n = min(int(r.get("count") or 4), 4)
        ds = [on_day(x, r.get("closed_day")) for x in repeats(r, SENT, n)]
        L.append(f"I will {do} on: " + "; ".join(D(x) + at(x) for x in ds if x) + (f"; {r['count']} times in all." if r.get("count") else "; and so on."))
    elif t == "window":
        for d, name in ((date(2026, 12, 8), "normal day"), (date(2026, 12, 24), "half-day, closing 13:00")):
            a, b = moment(r.get("window_start"), d), moment(r.get("window_end"), d)
            L.append(f"On {D(d)} ({name}): from {a:%H:%M} to {b:%H:%M} New York I will {do}." if a and b else f"On {D(d)}: cannot work out the hours.")
    elif t == "period":
        L.append(f"From {D(r['start_date']) if r.get('start_date') else 'now'} through the end of {D(r['end_date']) if r.get('end_date') else 'no end date'}: {do}. "
                 f"First day free again: {D(date.fromisoformat(r['end_date']) + timedelta(days=1)) if r.get('end_date') else 'never'}.")
    elif t == "price":
        lv, up, s, m = abs(float(r.get("level") or 0)), r.get("op") == ">", r.get("symbol") or "a position", r.get("measure") or "price"
        what = {"price": f"{s} trades {'above' if up else 'below'} {lv:g}", "day_change_pct": f"{s} is {'up' if up else 'down'} {lv:g}% from yesterday's close",
                "change_since_cost_pct": f"{s} is {'up' if up else 'down'} {lv:g}% from the price you paid", "weight_pct": f"{s} is {'over' if up else 'under'} {lv:g}% of the account"}.get(m, m)
        close = r.get("basis") == "daily_close"
        L.append(f"Case 1: for one minute at 11:00, {what}, then it goes back and ends the day on the other side. I {'do NOTHING' if close else do + ' at 11:00'}.")
        L.append(f"Case 2: it is still so at the day's close. I {do}" + (f", but only after {r['hold_days']} days in a row." if r.get("hold_days") and int(r['hold_days']) > 1 else "."))
    elif t == "news":
        L.append(f"I read every new document and ask: \"{r.get('question')}\" If a document says yes in its own words, I {do}.")
    elif t == "after":
        n, u, e = float(r.get("delay") or 0), str(r.get("unit") or ""), str(r.get("event") or "event").replace("_", " ")
        # the example is chosen so that calendar days and trading days give different answers: the date the owner most needs to see
        d0 = next((d for d in (date(2026, 12, 7) + timedelta(days=i) for i in range(14)) if is_open(d) and step(d, int(n)) != d + timedelta(days=n)), date(2026, 12, 10))
        d1 = step(d0, int(n)) if u == "trading_days" else d0 + timedelta(days=n) if u == "calendar_days" else d0
        L.append(f"Example: {e} on {D(d0)}. " + (f"I {do} straight away." if not n else f"I {do} {'until' if str(r.get('act')).startswith('block') else 'on'} {D(d1)}." if "days" in u else f"I {do} {n:g} {u} later."))
    if str(r.get("act")).startswith("block") and t in ("date", "repeat"):
        L.append("That is a single moment. No end is set, so nothing else is blocked.")
    if r.get("unless"):
        L.append(f"I check first: \"{r['unless']}\" If a document proves yes, I don't. No proof counts as no, and I do it.")
    if r.get("only_if"):
        L.append(f"Only if this is also true: \"{r['only_if']}\"")
    return L


def moments(R: list[dict], unsaid: set[str] = frozenset()) -> str:
    L = []
    for r in R:
        try:
            L += one(r)
        except Exception:       # noqa: BLE001
            L.append("I could not turn this into dates.")
        if r.get("not_captured"):
            L.append(f"I can NOT watch this part by the clock: {r['not_captured']}")
    if unsaid:
        L.append("You did not say these, I chose them: " + ", ".join(sorted(unsaid)))
    return "\n".join(L)
