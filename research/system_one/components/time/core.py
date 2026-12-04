"""Working proof of TIME and DONE (docs/components/time/DESIGN.md). Code only, standard library only. No broker is connected.

One append-only log. Two questions are answered from it, fresh each time:
- due(now):   what should have come due by now and is not in the log yet?   (no alarms are kept, so none can be missed or rung twice)
- state(id):  what does the broker's record say happened to it?            (nothing can be marked done; there is no function for that)
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime, time, timedelta, timezone

from clock import NY, is_open, moment, on_day, repeats, session, step

OPEN = {"accepted", "new", "pending_new", "partially_filled", "done_for_day", "pending_cancel", "pending_replace", "held", "stopped", "suspended", "calculated"}
ADDS_RISK = ("buy", "rebalance")


def iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).isoformat(timespec="seconds")


def dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


class Ledger:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS log(seq INTEGER PRIMARY KEY, kind TEXT, key TEXT, at TEXT, seen TEXT, data TEXT, UNIQUE(kind, key))")

    # ---- writing: only ever adds
    def add(self, kind: str, key: str, at: datetime, data: dict, seen: datetime | None = None) -> bool:
        """`at` is when it happened, `seen` when we learned of it. The same key twice is ignored, so a replayed feed or a restart changes nothing."""
        with self.db:
            return self.db.execute("INSERT OR IGNORE INTO log(kind, key, at, seen, data) VALUES(?,?,?,?,?)",
                                   (kind, key, iso(at), iso(seen or at), json.dumps(data))).rowcount == 1

    def rows(self, kind: str, until: datetime | None = None) -> list[dict]:
        q = self.db.execute("SELECT key, at, seen, data FROM log WHERE kind=? AND seen<=? ORDER BY at, seq", (kind, iso(until) if until else "9999"))
        return [{"key": k, "at": dt(a), "seen": dt(s), **json.loads(d)} for k, a, s, d in q]

    # ---- rules: only the owner's signature makes one, and a newer one replaces it
    def sign(self, id: str, words: str, rule: dict, at: datetime, signed_by: str, replaces: str | None = None) -> None:
        if signed_by != "owner":
            raise PermissionError(f"{signed_by} cannot give the agent instructions")
        self.add("rule", id, at, {"words": words, "rule": rule, "replaces": replaces})

    def ended(self, id: str, now: datetime) -> datetime | None:
        return min((r["at"] for r in self.rows("rule", now) if r["replaces"] == id), default=None)

    # ---- TIME
    def moments(self, r: dict, now: datetime) -> list[tuple[str, datetime]]:
        """Every (name, moment) this rule has reached by `now`. The name makes each moment unique for ever."""
        x, since, out = r["rule"], r["at"], []
        t = x["trigger"]
        if t in ("date", "repeat"):
            ds = [date.fromisoformat(x["date"])] if t == "date" else repeats(x, since.astimezone(NY).date(), int(x.get("count") or 500))
            for d in ds:
                real = on_day(d, x.get("closed_day"))
                m = moment(x.get("time") or "open", real, x.get("tz")) if real else None
                if m:
                    out.append((str(d), m))
        elif t == "price":
            run = 0
            for p in self.rows("price", now):
                s = session(p["at"].astimezone(NY).date())
                if not s or not s[0] <= p["at"] <= s[1]:
                    continue                                # overnight trades are thin: they don't count unless a rule form is added for them
                if p["symbol"] != x["symbol"] or p["at"] < since or (x["basis"] == "daily_close" and not p.get("close")):
                    continue
                run = run + 1 if (p["price"] < x["level"] if x["op"] == "<" else p["price"] > x["level"]) else 0
                if run >= int(x.get("hold_days") or 1):
                    out.append(("first", p["seen"]))        # once reached it stays reached, even if the price comes back
                    break
        elif t == "after":
            for o in self.rows("order", now):
                if o["symbol"] == x["symbol"] and o["status"] == "filled" and o["at"] >= since:
                    d, n = o["at"].astimezone(NY), int(x.get("delay") or 0)
                    m = o["seen"] if not n else datetime.combine(step(d.date(), n) if x["unit"] == "trading_days" else d.date() + timedelta(days=n), time(9, 30), NY)
                    out.append((o["id"], m))
        return [(k, m) for k, m in out if since <= m <= now]

    def due(self, now: datetime) -> list[dict]:
        """Call as often as you like, from any process, after any outage. Each moment enters the log once."""
        new = []
        for r in self.rows("rule", now):
            end, x = self.ended(r["key"], now), r["rule"]
            for name, m in self.moments(r, now):
                if end and m >= end:
                    continue
                late = 0                                    # whole sessions that have passed since the moment
                while late < 99 and (s := session(d := step(m.astimezone(NY).date(), late) if late else m.astimezone(NY).date()) or (None, datetime.combine(d, time(16), NY))) and s[1] < now:
                    late += 1
                known = next((f for f in self.rows("fact", now) if f["question"] == x.get("unless") and f["answer"] == "yes" and f["at"] <= m), None)
                do = "nothing: the owner's exception is proven" if known else "act" if late == 0 else \
                    "drop, tell the owner" if x["act"] in ADDS_RISK else "act late, tell the owner" if late == 1 else "ask the owner first"
                held = self.holding(x.get("symbol"), m)
                qty = int(held * x["fraction"]) if x.get("fraction") else x.get("qty", 0)
                if self.add("due", f"{r['key']}/{name}", m, {"act": x["act"], "symbol": x.get("symbol"), "qty": qty, "do": do, "late_sessions": late, "why": known and known["key"]}, seen=now):
                    new.append(self.state(f"{r['key']}/{name}", now))
        return new

    def blocked(self, now: datetime, side: str) -> str | None:
        """The owner's words that forbid this order at this moment, or None. Follows the real close, so half-days are right."""
        d = now.astimezone(NY).date()
        for r in self.rows("rule", now):
            x = r["rule"]
            if x["act"] not in ("block", "block_" + side + "s") or self.ended(r["key"], now):
                continue
            if x["trigger"] == "window":
                a, b = moment(x["window_start"], d), moment(x["window_end"], d)
                if a and b and a <= now < b:
                    return r["words"]
            elif x["trigger"] == "period" and (x.get("start_date") or "") <= str(d) <= x["end_date"]:
                return r["words"]
        return None

    # ---- DONE: the broker's latest word on each order, never the agent's
    def orders(self, now: datetime | None = None, **want) -> list[dict]:
        last = {}
        for o in self.rows("order", now):
            last[o["id"]] = o                               # a later cancel, correction or bust replaces the earlier report
        return [o for o in last.values() if all(o.get(k) == v for k, v in want.items())]

    def holding(self, symbol: str | None, at: datetime) -> int:
        return sum((1 if o["side"] == "buy" else -1) * o["filled"] for o in self.orders(at, symbol=symbol)) + sum(b["qty"] for b in self.rows("start", at) if b["symbol"] == symbol)

    def state(self, id: str, now: datetime) -> dict:
        d = next(x for x in self.rows("due", now) if x["key"] == id)
        mine = self.orders(now, duty=id)
        filled, waiting = sum(o["filled"] for o in mine), [o["id"] for o in mine if o["status"] in OPEN]
        rule = id.split("/")[0]
        unsure = len([s for s in self.rows("send", now) if s["duty"] == id]) > len(mine)
        off = self.ended(rule, now)
        word = ("nothing to do" if d["do"].startswith(("nothing", "drop")) else "done" if d["qty"] and filled >= d["qty"] else "called off, but an order is live: cancel it" if off and waiting else
                "waiting at the broker" if waiting else "sent, unconfirmed: ask the broker" if unsure else
                "called off by the owner" if off else "partly done, still owed" if filled else "owed")
        return {"duty": id, "state": word, "do": d["do"], "owed": f"{d['act']} {d['qty']} {d['symbol']}", "filled": filled, "proof": [o["key"] for o in mine], "late_sessions": d["late_sessions"]}

    def sending(self, id: str, now: datetime) -> bool:
        """The gateway calls this BEFORE an order leaves, and only sends on True. A lost reply therefore blocks a second sale instead of causing one."""
        if self.state(id, now)["state"] not in ("owed", "partly done, still owed"):
            return False
        n = len([s for s in self.rows("send") if s["duty"] == id])
        return self.add("send", f"{id}#{n + 1}", now, {"duty": id})

    def claim(self, tense: str, side: str, symbol: str, qty: int, now: datetime, since: datetime) -> tuple[str, list[str]]:
        """Tests one sentence. The same record answers all three tenses: "sold" (done), "selling" (now), "will sell" (later)."""
        os = [o for o in self.orders(now, side=side, symbol=symbol) if o["at"] >= since]
        ev = [o["key"] for o in os]
        if tense == "done":
            got = sum(o["filled"] for o in os)
            return ("true" if got >= qty else "not yet" if any(o["status"] in OPEN for o in os) else "false"), ev
        if tense == "now":
            return ("true" if any(o["status"] in OPEN for o in os) else "false"), ev
        ready = [r["key"] for r in self.rows("rule", now) if r["rule"]["act"] == side and r["rule"].get("symbol") == symbol and not self.ended(r["key"], now)]
        return ("true" if ready else "no moment set: the sentence can't be sent"), ready
