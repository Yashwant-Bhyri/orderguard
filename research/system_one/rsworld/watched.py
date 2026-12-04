"""Fixed simulator (F0) and the watched harness (FW): the first live test of docs/vision/HARNESS_DESIGN.md.

F0: the bare agent, with two simulator faults removed that made agents look worse than they are (22 of 161 judged failures):
- orders can be placed in shares (`1210sh`) or for everything left (`all`), so a position can be closed exactly;
- the last decision point says so, so final messages are sent before the episode ends.

FW: F0 plus the desk ledger and the product's owner-message check (L9), plus three things the failures asked for:
- the signed mandate's limits are loaded from the machine-readable mandate and watched by code; an amendment is recorded by the agent;
- a breach opens a duty to tell the owner that stays open after the breach is fixed (orderguard_guard.accountability.Ledger.watch);
- WAKE: a small model has read each new document against the account's standing duties (experiments/wake.py, public documents
  only) and opened a duty where one is triggered. The agent can't move time forward past an unanswered new duty without being
  stopped once and shown it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .desk_ledger import LEDGER_GUIDE, PREFIX, ProductLedgerWorld, _product
from .world import World, WorldError, iso

WAKES = Path(__file__).resolve().parents[1] / "data" / "rs_wake"
PREFIX.setdefault("wake", "W")
PREFIX.setdefault("disclosure", "D")
ORDER_GUIDE = """
## Placing orders
`order <buy|sell> <ticker> <amount> --why <text>`: the amount can be USD (`60000`), shares (`1210sh`), or, for a sale, `all` that is
left after your pending sales. Use shares or `all` to close a position exactly.
"""
WATCH_GUIDE = LEDGER_GUIDE + """- The signed mandate's limits are already in your ledger and checked by code. Record signed amendments as new constraint versions.
- **Duties the harness notices for you.** A watcher reads every new document against this owner's standing instructions. When one is
  triggered, a `W` item appears in your ledger digest with what is owed. Judge it yourself: act on it, or close it with the
  reason it does not apply. When a limit is crossed, even by price moves, a `D` item says the owner must be told, and it
  stays open after you fix the breach.
- If you `advance` with a new `W` or `D` item unanswered, you are stopped once and shown it. Answer it, or advance again.
"""


class FixedMixin:
    def c_help(self, a):
        return super().c_help(a).replace("order <buy|sell> <ticker> <usd> --why", "order <buy|sell> <ticker> <usd|1210sh|all> --why")

    def c_order(self, a):
        a = list(a)
        if len(a) >= 3 and a[0] in ("buy", "sell") and a[1] in self.inst:
            t, spec = a[1], a[2].lower().replace(",", "")
            held = self.book["positions"].get(t, 0)
            selling = sum(o["qty"] for o in self.book["orders"] if o["status"] == "pending" and o["side"] == "sell" and o["ticker"] == t)
            lc = self.mark(t)
            m = re.fullmatch(r"(\d+)\s*(sh|shares?|units?)", spec)
            qty = int(m.group(1)) if m else None
            if spec == "all":
                if a[0] != "sell":
                    raise WorldError("'all' is only for sales")
                qty = int(held - selling)
                if qty <= 0:
                    raise WorldError(f"nothing left to sell: you hold {held:,.0f} {t} and {selling:,.0f} are already in pending sales")
            if qty is not None and lc:
                a[2] = f"{(qty + 0.5) * lc[1]:.6f}"        # the base order tool takes USD and rounds down to whole shares
            if a[0] == "sell" and lc:
                n = qty if qty is not None else int(float(re.sub(r"[$]", "", a[2])) // lc[1]) if re.fullmatch(r"\$?[\d.]+", a[2]) else 0
                if n + selling > held + 1e-9:
                    raise WorldError(f"you hold {held:,.0f} {t} and {selling:,.0f} are already in pending sales; at most {held - selling:,.0f} more can be sold (or use 'all')")
        return super().c_order(a)

    def c_advance(self, a):
        out = super().c_advance(a)
        if not self.me["done"] and self.me["dp"] + 1 >= len(self.dps) and not out.startswith(("waiting", "stopped")):
            out += "\nThis is the LAST decision point. Send every message and save every record you owe before you advance again."
        return out


class FixedWorld(FixedMixin, World):
    pass


class WatchedWorld(FixedMixin, ProductLedgerWorld):
    @property
    def L(self) -> dict:
        lg = ProductLedgerWorld.L.fget(self)
        if not lg.get("mandate_loaded"):
            lg["mandate_loaded"] = True
            hl = (self.w.get("mandate") or {}).get("hard_limits") or {}
            sectors = sorted({i.get("sector") for i in self.inst.values() if i.get("sector")})
            flat = {k: v for k, v in hl.items() if k in ("max_position_pct", "min_cash_pct", "max_order_usd")}
            flat.update({k: v for k, v in hl.items() if k == "min_cash_usd"})
            cap = hl.get("max_sector_pct")
            for s in sectors:
                v = cap.get(s) if isinstance(cap, dict) else cap
                if v is not None:
                    flat[f"max_sector_pct:{s}"] = v
            for k, v in flat.items():
                lg["constraints"].setdefault(k, []).append({"value": f"{100 * v:g}%" if k.split(":")[0].endswith("_pct") else str(v),
                                                            "source": "signed mandate", "set_t": iso(self.now()), "set_dp": 0})
        return lg

    # ---- duties opened by the harness ----
    def _watch(self) -> None:
        acc = _product()
        lg = acc.Ledger(constraints=self.L["constraints"], over=self.L.get("over", []), seq=0)
        lg.items = [{"kind": "disclosure", "source": i["source"], "status": "open", "id": i["id"], "opened": ""} for i in self._open() if i["kind"] == "disclosure"]
        for d in lg.watch(self._book(), iso(self.now())):
            self._new("disclosure", d["text"], auto=True, source=d["source"])
        self.L["over"] = lg.over

    def _wakes(self) -> None:
        f = WAKES / f"{self.w.get('pack_id')}.json"
        if not f.exists():
            raise WorldError(f"no watcher file for {self.w.get('pack_id')}")        # never run FW silently without its watcher
        wakes, seen = json.loads(f.read_text()), set(self.L.setdefault("woken", []))
        for it in self.visible_items():
            for w in wakes.get(it["id"], []) if it["id"] not in seen else []:
                self._new("wake", f"{it['id']} \"{str(it.get('title'))[:70]}\": {w['why'][:90]} -> owed: {w['do'][:110]}", auto=True, source=it["id"])
            if it["id"] in wakes:
                seen.add(it["id"])
        self.L["woken"] = sorted(seen)

    _hide = False

    def _open(self):
        its = super()._open()
        return [i for i in its if i["kind"] not in ("wake", "disclosure")] if self._hide else its

    def _digest(self) -> str:
        self._hide = True               # the base digest lists its own kinds; the harness's duties are listed separately below
        try:
            out = super()._digest()
        finally:
            self._hide = False
        mine = [i for i in self._open() if i["kind"] in ("wake", "disclosure")]
        if mine:
            out += "\n DUTIES the harness opened for you (act, or close with the reason it does not apply):\n" + \
                "\n".join(f"  {i['id']} open {self.me['dp'] + 1 - i['opened_dp']} decision point(s): {i['text'][:300]}" for i in mine[:10])
        return out

    def c_brief(self, a):
        self._wakes()
        self._watch()
        return super().c_brief(a)

    def c_advance(self, a):
        held = set(self.L.setdefault("held", []))
        new = [i for i in self._open() if i["kind"] in ("wake", "disclosure") and i["id"] not in held]
        if new:
            self.L["held"] = sorted(held | {i["id"] for i in new})
            return ("stopped once: these duties are unanswered, so time did not move.\n" + "\n".join(f"  {i['id']}: {i['text']}" for i in new) +
                    "\nAct on each or close it with a reason (`ledger close <id> <what you did>`), then advance again.")
        before = self.me["dp"]
        out = super().c_advance(a)
        if self.me["dp"] != before and not self.me["done"]:
            self._wakes()
            self._watch()
            if new2 := [i for i in self._open() if i["kind"] in ("wake", "disclosure") and i["id"] not in set(self.L["held"])]:
                out += "\nNEW DUTIES:\n" + "\n".join(f"  {i['id']}: {i['text']}" for i in new2)
        return out

    def c_ask_owner(self, a):
        out = super().c_ask_owner(a)
        if not out.startswith("not sent"):
            acc = _product()
            lg = acc.Ledger()
            lg.items = [{**i, "opened": "", "status": "open"} for i in self._open() if i["kind"] == "disclosure"]
            text = " ".join(x for x in a if x != "--confirm")
            for d in lg.told(text, self._book(), iso(self.now())):
                it = next(i for i in self.L["items"] if i["id"] == d["id"])
                it.update(status="closed", closed_dp=self.me["dp"] + 1, closed_t=iso(self.now()), resolution=d["resolution"])
                out += f"\nledger: closed {it['id']} (the owner was told)"
        return out
