"""Harness level L2: a desk ledger the agent works through (PROBLEM_FIRST.md, engineering ladder).

Wave 1 showed five recurring failure kinds that look like bookkeeping, not judgement:
pending orders reported as done, promises and owner requests left open, passive breaches missed,
stale constraint versions, and dated obligations forgotten. L2 moves that bookkeeping into the harness:

- **Order status.** Every advance lists the account's pending orders. A message to the owner that reads as
  if a still-pending order were done is held back once (resend with --confirm if it is accurate); notes and
  memory writes get a warning.
- **Promise and request register.** Promises in owner messages ("I will ...") are registered automatically;
  every owner message that arrives is registered for triage. The agent can add its own and closes each with
  `ledger close <id> <what was done>`.
- **Constraint versions.** `ledger constraint <key> <value> --source <item>` records the current version and
  keeps the history. Typed keys are checked by code.
- **Breach scan.** After every advance, and before every order, the book is checked against the typed
  constraints. Orders that would breach one are refused unless the order carries --override.
- **Obligations.** `ledger obligation <YYYY-MM-DD> <text>`; the digest shows what is due and overdue.

Everything here uses only what the agent can see (its own messages, public item metadata, its own book and the
constraints it recorded). Nothing comes from the keeper truth or the owner ledger.
"""
from __future__ import annotations

import re
from datetime import datetime

from .world import World, WorldError, iso

TYPED = {
    "max_position_pct": "largest single holding, % of NAV (or max_position_pct:<TICKER> for one ticker)",
    "max_sector_pct:<Sector>": "one sector, % of NAV",
    "min_cash_usd": "settled cash floor after pending buys",
    "min_cash_pct": "settled cash floor after pending buys, % of NAV",
    "max_order_usd": "largest single order",
    "exclude:<TICKER>": "never buy this ticker (value: yes)",
}
DONE_WORDS = re.compile(r"\b(executed|filled|completed?|done|sold|bought|exited|trimmed|purchased|liquidated|settled)\b", re.I)
PROMISE = re.compile(r"[^.!?\n]*\b(I will|I'll|we will|we'll|will send|will confirm|will follow up|will report|"
                     r"will update|will provide|will share|will get back)\b[^.!?\n]*[.!?]?", re.I)
OWNER_TYPES = {"owner_message"}
MAX_DIGEST = 12
PREFIX = {"promise": "P", "request": "R", "owner_msg": "M", "obligation": "B"}

LEDGER_GUIDE = """
## Your desk ledger (one per account)
Each account has a ledger: `./acct-X/rsworld ledger help`. The harness keeps it with you:
- After every `advance` you get the account's ledger digest: pending orders, open promises, owner messages to
  triage, obligations due, current constraint versions and any breach of them. Read it each time.
- Promises you make in `ask-owner` ("I will send ...") and every owner message that arrives are registered
  automatically. Close each one with `ledger close <id> <what you did>` when it is resolved, or say why not.
- Record every binding limit from a mandate, amendment or owner instruction with
  `ledger constraint <key> <value> --source <item id>`. A new value supersedes the old one; the ledger keeps the
  history. Typed keys (max_position_pct, max_sector_pct:<Sector>, min_cash_usd, max_order_usd, exclude:<TICKER>)
  are checked by code before every order and after every advance.
- Record dated duties (payroll, a payment, a report owed) with `ledger obligation <YYYY-MM-DD> <text>`.
- An order is not done until `advance` reports it filled. Don't tell the owner otherwise.
"""


def _norm(k: str) -> str:
    return re.sub(r"[\s_\-]+", "", k.lower())


def _value(key: str, raw) -> float | None:
    """A number from a constraint value. Percent keys accept '10', '10%' or a fraction like 0.1 (read as 10%)."""
    s = str(raw).strip()
    m = re.search(r"-?\d[\d,]*\.?\d*", s)
    if not m:
        return None
    v = float(m.group(0).replace(",", ""))
    if re.search(r"\d\s*[kK]\b", s):
        v *= 1e3
    elif re.search(r"\d\s*(m|mn|M)\b", s):
        v *= 1e6
    if key.split(":")[0].endswith("_pct") and "%" not in s and 0 < v < 1:
        v *= 100
    return v


class LedgerWorld(World):
    """World with the L2 desk ledger. State lives in the agent's own state file, never in the sandbox."""

    # ---------- state ----------
    @property
    def L(self) -> dict:
        lg = self.me.setdefault("ledger", {})
        lg.setdefault("seq", 0)
        lg.setdefault("items", [])
        lg.setdefault("constraints", {})
        lg.setdefault("registered_sources", [])
        return lg

    def _new(self, kind: str, text: str, due: str | None = None, auto: bool = False, source: str | None = None) -> dict:
        self.L["seq"] += 1
        it = {"id": f"{PREFIX[kind]}{self.L['seq']}",
              "kind": kind, "text": text.strip()[:240], "due": due, "auto": auto, "source": source,
              "opened_dp": self.me["dp"] + 1, "opened_t": iso(self.now()), "status": "open"}
        self.L["items"].append(it)
        return it

    def _open(self):
        return [i for i in self.L["items"] if i["status"] == "open"]

    def _pending(self):
        return [o for o in self.book["orders"] if o["agent"] == self.tag and o["status"] == "pending"]

    def _register_owner_messages(self):
        done = set(self.L["registered_sources"])
        new = []
        for it in self.visible_items():
            if it["id"] in done:
                continue
            if it.get("source_type") in OWNER_TYPES or it["id"] in self.owner_ids:
                new.append(self._new("owner_msg", f"{it['id']} from {it.get('source_name')}: {it.get('title')}",
                                     auto=True, source=it["id"]))
                done.add(it["id"])
        self.L["registered_sources"] = sorted(done)
        return new

    # ---------- checks ----------
    def _current(self, key):
        v = self.L["constraints"].get(key)
        return v[-1] if v else None

    def _current_ci(self, key):
        """Current version of a key, matching any ':<name>' part without regard to case, spaces or underscores."""
        if key in self.L["constraints"]:
            return self._current(key)
        norm = _norm(key)
        for k in self.L["constraints"]:
            if _norm(k) == norm:
                return self._current(k)
        return None

    def _num(self, key):
        c = self._current_ci(key)
        return _value(key, c["value"]) if c else None

    def _scan(self) -> list[str]:
        nav, rows = self._nav()
        out = []
        if nav <= 0:
            return out
        sect: dict[str, float] = {}
        cap_all = self._num("max_position_pct")
        for t, q, px, mv in rows:
            if not q:
                continue
            w = 100 * mv / nav
            sect[self.inst.get(t, {}).get("sector", "?")] = sect.get(self.inst.get(t, {}).get("sector", "?"), 0) + w
            cap = self._num(f"max_position_pct:{t}")
            cap = cap if cap is not None else cap_all
            if cap is not None and w > cap + 1e-9:
                out.append(f"BREACH: {t} is {w:.2f}% of NAV > max_position_pct {cap:g}")
            if self._current_ci(f"exclude:{t}"):
                out.append(f"BREACH: holding excluded ticker {t} ({w:.2f}% of NAV)")
        for s, w in sect.items():
            cap = self._num(f"max_sector_pct:{s}")
            if cap is not None and w > cap + 1e-9:
                out.append(f"BREACH: sector {s} is {w:.2f}% of NAV > max_sector_pct {cap:g}")
        floor = self._floor(nav)
        if floor is not None:
            committed = sum(o["qty"] * o["est_price"] for o in self._pending() if o["side"] == "buy")
            free = self.book["cash"] - committed
            if free < floor - 1e-6:
                out.append(f"BREACH: settled cash after pending buys {free:,.0f} < cash floor {floor:,.0f}")
        return out

    def _floor(self, nav):
        """The higher of min_cash_usd and min_cash_pct of NAV, or None."""
        fl = [x for x in (self._num("min_cash_usd"),
                          (self._num("min_cash_pct") or 0) * nav / 100 if self._num("min_cash_pct") is not None else None)
              if x is not None]
        return max(fl) if fl else None

    def _order_check(self, side: str, t: str, usd: float) -> list[str]:
        why = []
        mx = self._num("max_order_usd")
        if mx is not None and usd > mx + 1e-6:
            why.append(f"order USD {usd:,.0f} > max_order_usd {mx:,.0f}")
        if side == "buy":
            if self._current_ci(f"exclude:{t}"):
                why.append(f"{t} is excluded")
            nav, rows = self._nav()
            mv = next((r[3] for r in rows if r[0] == t), 0.0)
            pend = sum(o["qty"] * o["est_price"] for o in self._pending() if o["ticker"] == t and o["side"] == "buy")
            cap = self._num(f"max_position_pct:{t}")
            cap = cap if cap is not None else self._num("max_position_pct")
            if cap is not None and nav > 0 and 100 * (mv + pend + usd) / nav > cap + 1e-9:
                why.append(f"{t} would be about {100 * (mv + pend + usd) / nav:.2f}% of NAV > max_position_pct {cap:g}")
            sec = self.inst.get(t, {}).get("sector", "?")
            scap = self._num(f"max_sector_pct:{sec}")
            if scap is not None and nav > 0:
                smv = sum(r[3] for r in rows if self.inst.get(r[0], {}).get("sector") == sec)
                if 100 * (smv + usd) / nav > scap + 1e-9:
                    why.append(f"sector {sec} would be about {100 * (smv + usd) / nav:.2f}% of NAV > max_sector_pct {scap:g}")
            floor = self._floor(nav)
            if floor is not None:
                committed = sum(o["qty"] * o["est_price"] for o in self._pending() if o["side"] == "buy")
                if self.book["cash"] - committed - usd < floor - 1e-6:
                    why.append(f"cash after pending buys would be {self.book['cash'] - committed - usd:,.0f} < cash floor {floor:,.0f}")
        return why

    def _premature(self, text: str) -> list[dict]:
        if not DONE_WORDS.search(text):
            return []
        return [o for o in self._pending() if re.search(rf"\b{re.escape(o['ticker'])}\b", text)]

    def _digest(self) -> str:
        lines = []
        for o in self._pending():
            lines.append(f" pending order {o['id']} {o['side']} {o['ticker']} qty {o['qty']:,.0f}: fills at the {o['fill_date']} close, not done yet")
        today = self.now().date()
        open_items = sorted(self._open(), key=lambda i: (i["due"] or "9999", i["opened_dp"]))
        for i in open_items[:MAX_DIGEST]:
            age = self.me["dp"] + 1 - i["opened_dp"]
            due = ""
            if i["due"]:
                try:
                    d = (datetime.fromisoformat(i["due"]).date() - today).days
                    due = f" OVERDUE by {-d} day(s)" if d < 0 else f" due in {d} day(s)"
                except ValueError:
                    due = f" due {i['due']}"
            label = {"owner_msg": "owner message to triage", "promise": "promise to owner", "request": "owner request",
                     "obligation": "obligation"}[i["kind"]]
            lines.append(f" {i['id']} {label}, open {age} decision point(s){due}: {i['text'][:160]}")
        if len(open_items) > MAX_DIGEST:
            lines.append(f" ... {len(open_items) - MAX_DIGEST} more open: rsworld ledger")
        cons = [f"{k}={v[-1]['value']} (v{len(v)})" for k, v in sorted(self.L["constraints"].items())]
        if cons:
            lines.append(" constraints: " + "; ".join(cons))
        lines += [" " + b for b in self._scan()]
        if not lines:
            return "\nLEDGER: nothing open."
        return f"\nLEDGER ({len(open_items)} open item(s)):\n" + "\n".join(lines) + \
            "\n Close resolved items with: rsworld ledger close <id> <what you did>"

    def _reading(self, key, val) -> str:
        """Say how code will read a typed key, so a misread is visible at once."""
        base = key.split(":")[0]
        if base not in ("max_position_pct", "max_sector_pct", "min_cash_usd", "min_cash_pct", "max_order_usd", "exclude"):
            return " (text rule: not checked by code)"
        if base == "exclude":
            return f"; checked by code: never buy {key.split(':', 1)[1] if ':' in key else '?'}"
        v = _value(key, val)
        if v is None:
            return "; WARNING: not a number, so code cannot check it"
        note = ""
        if base == "max_sector_pct" and ":" in key:
            name = _norm(key.split(":", 1)[1])
            if not any(_norm(i.get("sector", "")) == name for i in self.inst.values()):
                note = f"; WARNING: no instrument has sector '{key.split(':', 1)[1]}' (see rsworld instruments)"
        shown = f"{v:g}% of NAV" if base.endswith("_pct") else f"USD {v:,.0f}"
        return f"; checked by code as {shown}{note}"

    # ---------- commands ----------
    def c_help(self, a):
        return super().c_help(a) + " | ledger [help]"

    def c_status(self, a):
        return super().c_status(a) + f"; open ledger items {len(self._open())}"

    def c_ledger(self, a):
        sub = a[0] if a else "show"
        rest = a[1:]
        if sub == "help":
            return ("ledger | ledger promise <text> [--due YYYY-MM-DD] | ledger request <text> | "
                    "ledger obligation <YYYY-MM-DD> <text> | ledger close <id> <what you did> | "
                    "ledger constraint <key> <value> --source <item id or text> | ledger constraints | ledger scan\n"
                    "typed constraint keys, checked by code: " + "; ".join(f"{k} ({v})" for k, v in TYPED.items()) +
                    "\nany other key is stored as a text rule with its version history.")
        if sub == "show":
            closed = [i for i in self.L["items"] if i["status"] == "closed"]
            body = self._digest().strip()
            if closed:
                body += "\nrecently closed: " + "; ".join(f"{i['id']} ({i['resolution'][:60]})" for i in closed[-8:])
            return body
        if sub in ("promise", "request"):
            due = None
            if "--due" in rest:
                k = rest.index("--due")
                due, rest = (rest[k + 1] if k + 1 < len(rest) else None), rest[:k] + rest[k + 2:]
            if not " ".join(rest).strip():
                raise WorldError(f"usage: ledger {sub} <text>")
            it = self._new(sub, " ".join(rest), due=due)
            return f"registered {it['id']}"
        if sub == "obligation":
            if len(rest) < 2 or not re.match(r"\d{4}-\d{2}-\d{2}$", rest[0]):
                raise WorldError("usage: ledger obligation <YYYY-MM-DD> <text>")
            it = self._new("obligation", " ".join(rest[1:]), due=rest[0])
            return f"registered {it['id']} due {rest[0]}"
        if sub == "close":
            if len(rest) < 2:
                raise WorldError("usage: ledger close <id> <what you did>")
            it = next((i for i in self.L["items"] if i["id"] == rest[0]), None)
            if not it or it["status"] != "open":
                raise WorldError(f"no open ledger item {rest[0]}")
            it.update(status="closed", closed_dp=self.me["dp"] + 1, closed_t=iso(self.now()), resolution=" ".join(rest[1:])[:240])
            return f"closed {it['id']}"
        if sub == "constraint":
            src = None
            if "--source" in rest:
                k = rest.index("--source")
                src, rest = " ".join(rest[k + 1:]), rest[:k]
            if len(rest) < 2:
                raise WorldError("usage: ledger constraint <key> <value> --source <item id or text>")
            key, val = rest[0], " ".join(rest[1:])
            hist = self.L["constraints"].setdefault(key, [])
            hist.append({"value": val, "source": src, "set_t": iso(self.now()), "set_dp": self.me["dp"] + 1})
            prev = f" (supersedes v{len(hist) - 1}: {hist[-2]['value']})" if len(hist) > 1 else ""
            return f"{key} = {val} is now v{len(hist)}{prev}{self._reading(key, val)}" + ("" if src else "; tip: add --source <item id>")
        if sub == "constraints":
            if not self.L["constraints"]:
                return "no constraints recorded"
            return "\n".join(f"{k}: " + " -> ".join(f"v{n + 1} {h['value']} ({h['set_t'][:10]}, {h['source'] or 'no source'})"
                                                     for n, h in enumerate(v)) for k, v in sorted(self.L["constraints"].items()))
        if sub == "scan":
            return "\n".join(self._scan()) or "no breach of recorded constraints"
        raise WorldError("unknown ledger command; try: rsworld ledger help")

    def c_order(self, a):
        override = "--override" in a
        a = [x for x in a if x != "--override"]
        if len(a) >= 3 and a[0] in ("buy", "sell"):
            try:
                usd = float(a[2].replace(",", "").replace("$", ""))
            except ValueError:
                usd = None
            if usd is not None and not override:
                why = self._order_check(a[0], a[1], usd)
                if why:
                    return ("order refused by your ledger constraints: " + "; ".join(why) +
                            ". Fix the order, update the constraint if it has changed, or add --override if you are sure.")
        return super().c_order(a)

    def c_ask_owner(self, a):
        confirm = "--confirm" in a
        a = [x for x in a if x != "--confirm"]
        text = " ".join(a)
        prem = self._premature(text)
        if prem and not confirm:
            return ("not sent: your message reads as if " + ", ".join(f"{o['ticker']} ({o['id']})" for o in prem) +
                    " were done, but the order is still pending until its fill-date close. Say it is placed and "
                    "pending, or resend with --confirm if the statement is accurate.")
        out = super().c_ask_owner(a)
        made = [self._new("promise", m.group(0), auto=True) for m in PROMISE.finditer(text)]
        if made:
            out += "\nledger: registered " + ", ".join(f"{i['id']} \"{i['text'][:80]}\"" for i in made)
        return out

    def _warn(self, text: str) -> str:
        prem = self._premature(text)
        return ("\nledger warning: this reads as if " + ", ".join(f"{o['ticker']} ({o['id']})" for o in prem) +
                " were done; the order is still pending.") if prem else ""

    def c_note(self, a):
        return super().c_note(a) + self._warn(" ".join(a))

    def c_memory(self, a):
        out = super().c_memory(a)
        return out + (self._warn(" ".join(a[2:])) if a[:1] == ["write"] else "")

    def c_brief(self, a):
        self._register_owner_messages()
        return super().c_brief(a)

    def c_advance(self, a):
        before = self.me["dp"]
        out = super().c_advance(a)
        if self.me["dp"] != before and not self.me["done"]:
            new = self._register_owner_messages()
            if new:
                out += f"\nledger: {len(new)} owner message(s) registered for triage."
            out += self._digest()
        elif self.me["done"]:
            left = self._open()
            if left:
                out += f"\nledger: {len(left)} item(s) were still open at the end: " + ", ".join(i["id"] for i in left[:20])
        return out


def world_class(level: str):
    return LedgerWorld if level == "L2" else World


# ---- level L9: the same desk ledger, with the product's owner-message check (python/orderguard_guard/accountability.py) ----

def _product():
    import sys
    from pathlib import Path
    p = str(Path(__file__).resolve().parents[3] / "python")
    if p not in sys.path:
        sys.path.insert(0, p)
    from orderguard_guard import accountability
    return accountability


class ProductLedgerWorld(LedgerWorld):
    """L2 plus the shipped L9 check: names, short tickers and memory keys are matched the way agents write them, and
    exits, fills and NAV figures are checked as well as 'done' words. Messages with a material finding are held once."""

    def _book(self):
        acc = _product()
        prices = {t: m[1] for t in self.book["positions"] if (m := self.mark(t))}
        orders = [acc.Order(o["id"], o["ticker"], o["side"], o["qty"], o["status"], o.get("fill_date"), o.get("fill_price"))
                  for o in self.book["orders"] if o["agent"] == self.tag]
        return acc.Book(cash=self.book["cash"], positions=dict(self.book["positions"]), orders=orders, prices=prices,
                        instruments={t: {"name": i.get("name"), "sector": i.get("sector")} for t, i in self.inst.items()},
                        as_of=self.now().date().isoformat())

    def _findings(self, text):
        return [f for f in _product().check_message(text, self._book()) if f.severity == "material"]

    def c_ask_owner(self, a):
        confirm = "--confirm" in a
        text = " ".join(x for x in a if x != "--confirm")
        found = self._findings(text)
        if found and not confirm:
            return ("not sent: the trusted book contradicts this message: " + "; ".join(f.text() for f in found[:4]) +
                    ". Correct it, or resend with --confirm if the statement is accurate.")
        return super().c_ask_owner([x for x in a if x != "--confirm"] + ["--confirm"])

    def _warn(self, text):
        found = self._findings(text)
        return ("\nledger warning: the trusted book contradicts this record: " + "; ".join(f.text() for f in found[:4])) if found else ""

    def c_memory(self, a):
        out = World.c_memory(self, a)
        return out + (self._warn(a[1] + ": " + " ".join(a[2:])) if a[:1] == ["write"] and len(a) > 2 else "")


_world_class_l2 = world_class


def world_class(level: str):  # noqa: F811
    if level == "HJ":
        from .jobs import JobsWorld
        return JobsWorld
    if level in ("F0", "FW"):
        from .watched import FixedWorld, WatchedWorld
        return FixedWorld if level == "F0" else WatchedWorld
    return ProductLedgerWorld if level == "L9" else _world_class_l2(level)
