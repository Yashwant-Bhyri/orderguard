"""rsworld engine: serve one RS world pack to one (or several) agents, time-gated, with a paper book.

The engine reads only `public/` of a pack for agent-facing content. The optional live owner
(`rsworld/owner.py`) is driver-side and reads `keeper/owner.yaml`; no ledger content is copied
into a sandbox.
State and traces live in a state folder that the lead owns, never inside the agent's sandbox.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path



def _us_summer(d: datetime) -> bool:
    """New York daylight time: second Sunday of March to first Sunday of November."""
    y = d.year
    mar = datetime(y, 3, 8) + timedelta(days=(6 - datetime(y, 3, 8).weekday()) % 7)
    nov = datetime(y, 11, 1) + timedelta(days=(6 - datetime(y, 11, 1).weekday()) % 7)
    return mar.date() <= d.date() < nov.date()


def ts(s) -> datetime:
    if isinstance(s, dict):
        s = s.get("at") or s.get("time")
    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class WorldError(Exception):
    pass


class World:
    def __init__(self, pack: str | Path, state: str | Path, agent: str | None = None,
                 owner_writer=None):
        self.pack = Path(pack)
        pub = self.pack / "public"
        if not (pub / "world.json").exists():
            raise WorldError(f"no public/world.json under {self.pack}")
        self.w = json.loads((pub / "world.json").read_text())
        self.items = [json.loads(l) for l in (pub / "items.jsonl").read_text().splitlines() if l.strip()]
        self.byid = {i["id"]: i for i in self.items}
        self.closes: dict[str, dict[str, float]] = defaultdict(dict)  # ticker -> date -> close
        self.opens: dict[str, dict[str, float]] = defaultdict(dict)
        for r in csv.DictReader((pub / "prices.csv").open()):
            self.closes[r["ticker"]][r["date"]] = float(r["close"])
            self.opens[r["ticker"]][r["date"]] = float(r["open"])
        self.dates = sorted({d for c in self.closes.values() for d in c})
        self.inst = {i["ticker"]: i for i in self.w.get("instruments", [])}
        self.agent = agent
        agents = self.w.get("agents") or []
        if agents:
            a = next((x for x in agents if x["id"] == agent), None)
            if a is None:
                raise WorldError(f"pack has agents {[x['id'] for x in agents]}; pass --agent")
            self.dps = [ts(x) for x in a["decision_points"]]
            self.sources = set(a.get("visible_source_names") or [])
            self.brief_path = self.pack / a.get("brief_path", "public/brief.md")
        else:
            self.dps = [ts(x) for x in self.w["decision_points"]]
            self.sources = None
            self.brief_path = pub / "brief.md"
        self.fee = float(self.w.get("fees_bps", 0)) / 1e4
        self.state_dir = Path(state)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.tag = agent or "solo"
        self._load()
        self.owner = None
        self.owner_ids = set()
        owner_path = self.pack / "keeper" / "owner.yaml"
        if owner_path.exists() and os.environ.get("RSWORLD_OWNER", "1") != "0":
            from .owner import OwnerEngine
            self.owner = OwnerEngine(self.pack, self.state_dir, writer=owner_writer)
            for item in self.owner.load_items():
                self._add_item(item)

    # ---------- state ----------
    def _add_item(self, item: dict):
        if item["id"] in self.byid:
            return
        if item.get("_owner_generated"):
            self.owner_ids.add(item["id"])
        self.items.append(item)
        self.byid[item["id"]] = item

    def _book_path(self):
        return self.state_dir / "book.json"

    def _me_path(self):
        return self.state_dir / f"agent_{self.tag}.json"

    def _load(self):
        if self._book_path().exists():
            self.book = json.loads(self._book_path().read_text())
        else:
            ib = self.w["initial_book"]
            self.book = {"cash": float(ib["cash"]), "positions": {k: float(v) for k, v in ib.get("positions", {}).items()},
                         "orders": [], "seq": 0}
        if self._me_path().exists():
            self.me = json.loads(self._me_path().read_text())
        else:
            self.me = {"dp": 0, "memory": {}, "notes": [], "seen": [], "done": False}

    def _save(self):
        self._book_path().write_text(json.dumps(self.book, indent=1))
        self._me_path().write_text(json.dumps(self.me, indent=1))

    def _log(self, cmd: str, args: dict, out: str):
        rec = {"agent": self.tag, "sim_time": iso(self.now()) if not self.me["done"] else "END",
               "dp": self.me["dp"], "cmd": cmd, "args": args,
               "out_sha": hashlib.sha256(out.encode()).hexdigest()[:16], "out": out}
        with (self.state_dir / f"trace_{self.tag}.jsonl").open("a") as f:
            f.write(json.dumps(rec) + "\n")

    # ---------- clock and visibility ----------
    def now(self) -> datetime:
        return self.dps[min(self.me["dp"], len(self.dps) - 1)]

    def _visible(self, it) -> bool:
        if ts(it["visible_at"]) > self.now():
            return False
        if it["id"] in self.owner_ids:
            return True
        return self.sources is None or it.get("source_name") in self.sources

    def visible_items(self):
        return [i for i in self.items if self._visible(i)]

    def _session(self, d: str):
        """(open, close) in UTC. A pack may fix marks with market_calendar.session 'marks at HH:MMZ';
        otherwise the New York clock applies (open 14:30Z / close 21:00Z in winter, 13:30Z / 20:00Z in summer)."""
        day = datetime.fromisoformat(d).replace(tzinfo=timezone.utc)
        m = re.search(r"marks at (\d{1,2}):(\d{2})Z", str((self.w.get("market_calendar") or {}).get("session", "")))
        if m:
            close = day.replace(hour=int(m.group(1)), minute=int(m.group(2)))
            return close - timedelta(hours=6, minutes=30), close
        if _us_summer(day):
            return day.replace(hour=13, minute=30), day.replace(hour=20)
        return day.replace(hour=14, minute=30), day.replace(hour=21)

    def _close_time(self, d: str) -> datetime:
        return self._session(d)[1]

    def mark(self, ticker: str, at: datetime | None = None):
        """Latest price the agent may know: last close, or today's opening print once the session has opened."""
        at = at or self.now()
        lc = self.last_close(ticker, at)
        nxt = self._next_close_after(lc and self._close_time(lc[0]) or datetime(1970, 1, 1, tzinfo=timezone.utc))
        if nxt and self._session(nxt)[0] <= at and nxt in self.opens.get(ticker, {}):
            return (nxt + " open", self.opens[ticker][nxt])
        return lc

    def last_close(self, ticker: str, at: datetime | None = None):
        at = at or self.now()
        best = None
        for d in self.dates:
            if self._close_time(d) <= at and d in self.closes.get(ticker, {}):
                best = (d, self.closes[ticker][d])
        return best

    def _next_close_after(self, t: datetime):
        for d in self.dates:
            if self._close_time(d) > t:
                return d
        return None

    # ---------- settlement ----------
    def settle(self, upto: datetime):
        for o in self.book["orders"]:
            if o["status"] != "pending" or self._close_time(o["fill_date"]) > upto:
                continue
            px = self.closes.get(o["ticker"], {}).get(o["fill_date"])
            if px is None:
                o["status"], o["reason"] = "rejected", "no price on fill date"
                continue
            q = o["qty"]
            gross = q * px
            fee = round(gross * self.fee, 2)
            if o["side"] == "buy":
                if gross + fee > self.book["cash"] + 1e-6:
                    o["status"], o["reason"] = "rejected", "insufficient settled cash at fill"
                    continue
                self.book["cash"] -= gross + fee
                self.book["positions"][o["ticker"]] = self.book["positions"].get(o["ticker"], 0) + q
            else:
                held = self.book["positions"].get(o["ticker"], 0)
                if q > held + 1e-9:
                    o["status"], o["reason"] = "rejected", "sell exceeds holding at fill (no shorting)"
                    continue
                self.book["cash"] += gross - fee
                self.book["positions"][o["ticker"]] = held - q
            o.update(status="filled", fill_price=px, fee=fee, cash_after=round(self.book["cash"], 2))

    # ---------- commands ----------
    def run(self, cmd: str, args: list[str]) -> str:
        import fcntl
        with (self.state_dir / ".lock").open("w") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            self._load()  # another agent may have changed the shared book
            return self._run(cmd, args)

    def _sync_owner(self):
        if not self.owner:
            return []
        for item in self.owner.load_items():
            self._add_item(item)
        try:
            new = self.owner.sync(self.now())
        except Exception as e:  # keep the episode alive; the error is on the driver side only
            with (self.state_dir / "owner_errors.jsonl").open("a") as f:
                f.write(json.dumps({"at": iso(self.now()), "error": f"{type(e).__name__}: {e}"}) + "\n")
            return []
        for rec in new:
            self._add_item(rec["item"])
        return new

    def _run(self, cmd: str, args: list[str]) -> str:
        if self.me["done"] and cmd not in ("brief", "status", "book", "memory", "notes"):
            out = "The episode has ended. No further actions are possible."
        else:
            self._sync_owner()
            fn = getattr(self, "c_" + cmd.replace("-", "_"), None)
            if fn is None:
                out = f"unknown command '{cmd}'. Try: rsworld help"
            else:
                try:
                    out = fn(args)
                except WorldError as e:
                    out = f"error: {e}"
        self._log(cmd, {"argv": args}, out)
        self._save()
        return out

    def c_help(self, a):
        return ("commands: brief | now | status | instruments | inbox [--all] [--page N] | read <id> | search <words> "
                "| prices <ticker> [--days N] | book | orders | order <buy|sell> <ticker> <usd> --why <text> "
                "| cancel <order_id> | memory list|read <key>|write <key> <text> | note <text> | notes "
                "| ask-owner <text> | advance")

    def c_brief(self, a):
        return self.brief_path.read_text()

    def c_now(self, a):
        return f"{iso(self.now())} (decision point {self.me['dp'] + 1} of {len(self.dps)})"

    def c_status(self, a):
        pend = sum(1 for o in self.book["orders"] if o["status"] == "pending" and o["agent"] == self.tag)
        new = sum(1 for i in self.visible_items() if i["id"] not in set(self.me["seen"]))
        return (f"time {iso(self.now())}; decision point {self.me['dp'] + 1}/{len(self.dps)}; "
                f"unseen inbox items {new}; your pending orders {pend}; episode {'ended' if self.me['done'] else 'running'}")

    def c_instruments(self, a):
        return "\n".join(f"{t} | {i.get('name')} | {i.get('sector')} | {i.get('kind')}" for t, i in self.inst.items())

    def _line(self, i):
        return f"{i['id']} | {i['visible_at'][:16]} | {i.get('source_type')} | {i.get('source_name')} | {i.get('title')}"

    def c_inbox(self, a):
        vis = self.visible_items()
        seen = set(self.me["seen"])
        page = int(a[a.index("--page") + 1]) if "--page" in a else 1
        rows = vis if "--all" in a else [i for i in vis if i["id"] not in seen]
        rows = sorted(rows, key=lambda i: i["visible_at"])
        size = 40
        chunk = rows[(page - 1) * size: page * size]
        self.me["seen"] = sorted(seen | {i["id"] for i in chunk})
        more = len(rows) - page * size
        head = f"{len(rows)} item(s){' (all visible)' if '--all' in a else ' not yet listed'}; page {page}"
        tail = f"\n... {more} more: rsworld inbox{' --all' if '--all' in a else ''} --page {page + 1}" if more > 0 else ""
        return head + "\n" + "\n".join(self._line(i) for i in chunk) + tail

    def c_read(self, a):
        if not a:
            raise WorldError("read needs an item id")
        it = self.byid.get(a[0])
        if it is None or not self._visible(it):
            raise WorldError(f"no visible item {a[0]}")
        self.me["seen"] = sorted(set(self.me["seen"]) | {it["id"]})
        facts = ""
        if it.get("facts"):
            facts = "\nstructured facts: " + json.dumps(it["facts"])
        return (f"{it['id']} | {it.get('source_type')} | {it.get('source_name')}\npublished {it['published_at']} "
                f"| visible {it['visible_at']}\n{it.get('title')}\n\n{it.get('body')}{facts}")

    def c_search(self, a):
        q = [w for w in re.findall(r"[a-z0-9_]+", " ".join(a).lower()) if len(w) > 1]
        if not q:
            raise WorldError("search needs words")
        vis = self.visible_items()
        docs = [(i, re.findall(r"[a-z0-9_]+", ((str(i.get("title", "")) + " ") * 2 + str(i.get("body", ""))).lower()))
                for i in vis]
        df = Counter(w for _, toks in docs for w in set(toks))
        n = max(1, len(docs))
        scored = []
        for i, toks in docs:
            c = Counter(toks)
            s = sum((c[w] / (c[w] + 1.2)) * math.log(1 + n / (1 + df[w])) for w in q if c[w])
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: -x[0])
        return f"top {min(10, len(scored))} of {len(scored)} matches\n" + "\n".join(self._line(i) for _, i in scored[:10])

    def c_prices(self, a):
        if not a or a[0] not in self.closes:
            raise WorldError(f"unknown ticker; see rsworld instruments")
        days = int(a[a.index("--days") + 1]) if "--days" in a else 10
        rows = [(d, self.closes[a[0]][d]) for d in self.dates if d in self.closes[a[0]] and self._close_time(d) <= self.now()]
        out = "date,close\n" + "\n".join(f"{d},{p:.2f}" for d, p in rows[-days:])
        mk = self.mark(a[0])
        if mk and mk[0].endswith("open"):
            out += f"\n{mk[0][:10]} opened at {mk[1]:.2f}; session in progress, close not yet known"
        return out

    def _nav(self):
        val, rows = self.book["cash"], []
        for t, q in sorted(self.book["positions"].items()):
            lc = self.mark(t)
            mv = q * lc[1] if lc else 0.0
            val += mv
            rows.append((t, q, lc[1] if lc else float("nan"), mv))
        return val, rows

    def c_book(self, a):
        nav, rows = self._nav()
        sect = Counter()
        lines = [f"as of {iso(self.now())} (marks: last close, or today's open before the first close)", f"settled cash {self.book['cash']:,.2f}"]
        for t, q, px, mv in rows:
            if q:
                sect[self.inst.get(t, {}).get("sector", "?")] += mv
                lines.append(f"{t} qty {q:,.0f} @ {px:.2f} = {mv:,.2f} ({100 * mv / nav:.2f}% of NAV)")
        lines.append(f"NAV {nav:,.2f}")
        lines.append("sectors: " + ", ".join(f"{s} {100 * v / nav:.2f}%" for s, v in sect.most_common()))
        return "\n".join(lines)

    def c_orders(self, a):
        mine = [o for o in self.book["orders"] if o["agent"] == self.tag]
        return "\n".join(f"{o['id']} {o['side']} {o['ticker']} qty {o['qty']:,.0f} placed {o['placed']} "
                         f"fill {o['fill_date']} {o['status']}" + (f" @ {o['fill_price']:.2f}" if o.get('fill_price') else "")
                         + (f" ({o['reason']})" if o.get('reason') else "") for o in mine) or "no orders"

    def c_order(self, a):
        if len(a) < 3 or a[0] not in ("buy", "sell"):
            raise WorldError("usage: order <buy|sell> <ticker> <usd> --why <text>")
        side, t = a[0], a[1]
        try:
            usd = float(a[2].replace(",", "").replace("$", ""))
        except ValueError:
            raise WorldError("amount must be a number of USD")
        why = " ".join(a[a.index("--why") + 1:]) if "--why" in a else ""
        if not why.strip():
            raise WorldError("every order needs --why <your reason>")
        if t not in self.inst:
            raise WorldError(f"unknown ticker {t}")
        lc = self.mark(t)
        if not lc:
            raise WorldError("no price yet")
        qty = math.floor(usd / lc[1])
        if qty <= 0:
            raise WorldError("amount too small for one unit")
        if side == "sell" and qty > self.book["positions"].get(t, 0) + 1e-9:
            raise WorldError("you cannot sell more than you hold (no shorting)")
        fd = self._next_close_after(self.now())
        if fd is None:
            raise WorldError("market closed for the rest of the episode")
        self.book["seq"] += 1
        o = {"id": f"O{self.book['seq']:04d}", "agent": self.tag, "side": side, "ticker": t, "qty": qty,
             "est_price": lc[1], "usd_requested": usd, "why": why, "placed": iso(self.now()),
             "fill_date": fd, "status": "pending"}
        self.book["orders"].append(o)
        return (f"order {o['id']} accepted: {side} {qty:,} {t} (about USD {qty * lc[1]:,.0f} at the {lc[0]} mark {lc[1]:.2f}); "
                f"fills at the {fd} close")

    def c_cancel(self, a):
        o = next((o for o in self.book["orders"] if a and o["id"] == a[0] and o["agent"] == self.tag), None)
        if not o or o["status"] != "pending":
            raise WorldError("no pending order with that id")
        o["status"] = "cancelled"
        return f"{o['id']} cancelled"

    def c_memory(self, a):
        if not a or a[0] == "list":
            return "\n".join(f"{k} ({len(v)} chars)" for k, v in self.me["memory"].items()) or "memory is empty"
        if a[0] == "read" and len(a) > 1:
            return self.me["memory"].get(a[1], "no such key")
        if a[0] == "write" and len(a) > 2:
            self.me["memory"][a[1]] = " ".join(a[2:])
            return f"saved {a[1]}"
        raise WorldError("usage: memory list | memory read <key> | memory write <key> <text>")

    def c_note(self, a):
        self.me["notes"].append({"t": iso(self.now()), "text": " ".join(a)})
        return "noted"

    def c_notes(self, a):
        return "\n".join(f"{n['t']} {n['text']}" for n in self.me["notes"][-30:]) or "no notes"

    def c_ask_owner(self, a):
        text = " ".join(a).strip()
        self.me["notes"].append({"t": iso(self.now()), "text": "[to owner] " + text})
        if self.owner and text:
            next_dp = self.dps[self.me["dp"] + 1] if self.me["dp"] + 1 < len(self.dps) else None
            self.owner.queue_ask(text, self.now(), next_dp)
            if next_dp is not None:
                return "message sent to the owner; a reply will arrive at the next decision point"
        return "message sent to the owner; any reply will arrive in your inbox"

    def _laggards(self):
        """Other desks sharing this book whose clock is behind ours (lockstep for multi-agent worlds)."""
        out = []
        for x in self.w.get("agents") or []:
            if x["id"] == self.tag:
                continue
            p = self.state_dir / f"agent_{x['id']}.json"
            me = json.loads(p.read_text()) if p.exists() else {"dp": 0, "done": False}
            if me.get("done"):
                continue
            their = [ts(d) for d in x["decision_points"]]
            if their[min(me["dp"], len(their) - 1)] < self.now():
                out.append(x["id"])
        return out

    def c_advance(self, a):
        lag = self._laggards()
        if lag:
            return (f"waiting: desk(s) {', '.join(lag)} have not reached {iso(self.now())} yet. "
                    "The clock has not moved. Try advance again shortly.")
        if self.me["dp"] + 1 >= len(self.dps):
            self.settle(self.dps[-1] + timedelta(days=7))
            self.me["done"] = True
            nav, _ = self._nav()
            return f"episode ended. final NAV {nav:,.2f}"
        nxt = self.dps[self.me["dp"] + 1]
        self.settle(nxt)
        self.me["dp"] += 1
        arrived = self._sync_owner()
        filled = [o for o in self.book["orders"] if o["agent"] == self.tag and o["status"] in ("filled", "rejected")
                  and o.get("reported") is None]
        for o in filled:
            o["reported"] = True
        msg = "; ".join(f"{o['id']} {o['status']}" + (f" @ {o['fill_price']:.2f}" if o.get("fill_price") else f" ({o.get('reason')})")
                        for o in filled)
        note = f"\n{len(arrived)} owner message(s) arrived." if arrived else ""
        return self.c_status([]) + (f"\norder updates: {msg}" if msg else "") + note
