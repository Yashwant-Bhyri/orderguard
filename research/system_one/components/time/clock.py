"""Lab prototype of the market clock: resolves a timed rule into real moments. Standard library only (zoneinfo).

Hours: NYSE core session, from the exchange's published 2026-2027 calendar. 23-hour trading does not change the official 16:00 close.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
CLOSED = {date.fromisoformat(d) for d in """2026-11-26 2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05
2027-09-06 2027-11-25 2027-12-24""".split()}
HALF = {date.fromisoformat(d) for d in "2026-11-27 2026-12-24 2027-11-26".split()}
WD = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def is_open(d: date) -> bool:
    return d.weekday() < 5 and d not in CLOSED


def session(d: date) -> tuple[datetime, datetime] | None:
    """Opening and closing moment of the core session, or None when the market is closed that day."""
    if not is_open(d):
        return None
    return datetime.combine(d, time(9, 30), NY), datetime.combine(d, time(13 if d in HALF else 16), NY)


def step(d: date, n: int) -> date:
    """n trading days after (or before) d."""
    s = 1 if n >= 0 else -1
    while n:
        d += timedelta(days=s)
        n -= s if is_open(d) else 0
    return d


def moment(expr: str | None, d: date, tz: str | None = None) -> datetime | None:
    """'15:30', 'open+10' or 'close-10' on day d. Market-relative times move with half-days; clock times do not."""
    m = re.fullmatch(r"(open|close)\s*(?:([+-])\s*(\d+))?", str(expr or "").strip())
    if m:
        s = session(d)
        if not s:
            return None
        off = int(m.group(3) or 0) * (-1 if m.group(2) == "-" else 1)
        return s[m.group(1) == "close"] + timedelta(minutes=off)
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", str(expr or "").strip())
    return datetime.combine(d, time(int(m.group(1)), int(m.group(2))), ZoneInfo(tz or "America/New_York")) if m else None


def on_day(d: date, closed_day: str | None) -> date | None:
    if is_open(d) or not closed_day:
        return d
    if closed_day == "skip":
        return None
    return step(d, 1 if closed_day == "after" else -1)


def month_end(y: int, m: int) -> date:
    return (date(y + (m == 12), m % 12 + 1, 1)) - timedelta(days=1)


def repeats(r: dict, start: date, n: int = 6) -> list[date]:
    """The next n calendar days a repeating rule falls on, strictly after `start` unless first_date says otherwise."""
    out, every, k = [], r.get("every"), int(r.get("interval") or 1)
    first = date.fromisoformat(r["first_date"]) if r.get("first_date") else None
    d0 = first or start + timedelta(days=1)
    if every == "day" or r.get("weekday") == "weekdays":
        d = d0
        while len(out) < n:
            if r.get("weekday") != "weekdays" or d.weekday() < 5:
                out.append(d)
            d += timedelta(days=1)
    elif every == "week":
        w = WD.index(r["weekday"]) if r.get("weekday") in WD else d0.weekday()
        d = d0 + timedelta(days=(w - d0.weekday()) % 7)
        while len(out) < n:
            out.append(d)
            d += timedelta(weeks=k)
    elif every in ("month", "quarter", "year"):
        months = {"month": 1, "quarter": 3, "year": 12}[every] * k
        days = r.get("monthday")
        days = days if isinstance(days, list) else [days]
        y, m = d0.year, d0.month
        if every == "quarter":
            m = (m - 1) // 3 * 3 + (1 if str(days[0]).startswith("first") or days[0] in (1, "1") else 3)
        while len(out) < n and y < 2032:
            for x in days:
                end = month_end(y, m)
                if x == "last_trading_day":
                    d = end if is_open(end) else step(end, -1)
                elif x == "first_trading_day":
                    d = date(y, m, 1) if is_open(date(y, m, 1)) else step(date(y, m, 1), 1)
                elif x == "last":
                    d = end
                elif str(x).startswith(("second_", "third_", "first_", "fourth_")) and str(x).split("_")[1] in WD:
                    i, w = ["first", "second", "third", "fourth"].index(str(x).split("_")[0]), WD.index(str(x).split("_")[1])
                    d = date(y, m, 1) + timedelta(days=(w - date(y, m, 1).weekday()) % 7 + 7 * i)
                else:
                    try:
                        d = date(y, m, min(int(x or d0.day), end.day))
                    except (TypeError, ValueError):
                        return []
                if d >= d0:
                    out.append(d)
            m += months
            y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return sorted(out)[:n]
