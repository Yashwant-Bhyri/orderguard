"""Every order passes here: live price, signed limits, the owner when needed, then the account. "Done" comes only from the account's own record."""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Callable

from orderguard_autonomy.admission import ActionRequest, AdmissionController, Decision
from orderguard_autonomy.contract import AutonomyContract
from orderguard_autonomy.state import EscrowNode, Lifecycle, LogStore, ReservationLedger, verify_log

from .limits import AGENT, words
from .practice import PracticeBroker
from .prices import OLD, Quote, live


class FileLog(LogStore):
    """The log on disk. Each entry is written before it counts; a line cut off by a crash never counted."""

    def __init__(self, path: Path):
        super().__init__()
        raw = path.read_bytes() if path.exists() else b""
        whole = raw[: raw.rfind(b"\n") + 1]
        self.entries = [json.loads(x) for x in whole.splitlines()]
        bad = verify_log(self.entries, [], set())
        if bad:
            raise SystemExit(f"The record of past orders was altered, so nothing will trade: {bad[0]}")
        self.file = path.open("ab")
        self.file.truncate(len(whole))

    def append(self, token: int, entry: dict) -> None:
        self.file.write(json.dumps(entry).encode() + b"\n")
        self.file.flush()
        os.fsync(self.file.fileno())
        super().append(token, entry)


class Gateway:
    def __init__(self, home: Path, contract: AutonomyContract, price: Callable[[str], Quote] = live, clock: Callable[[], float] = time.time,
                 tell: Callable[[str], None] = lambda s: None):
        self.contract, self.price_of, self.clock, self.tell = contract, price, clock, tell
        money = float(contract.portfolio["capital_usd"])
        self.broker = PracticeBroker(home / "practice.db", money)
        self.ledger = ReservationLedger(FileLog(home / "log.jsonl"))
        self.node = EscrowNode(AGENT, money, money)
        self.check = AdmissionController(contract, self.ledger, {AGENT: self.node}, clock=clock, require_intent=False)
        self.lock, self.paused, self.held, self.told = threading.RLock(), False, {}, set()
        state = self.ledger.state
        if state.policy_versions.get(contract.contract_id) != contract.version:
            self.ledger.set_policy(contract.contract_id, contract.version)
        self.check._seq = len(state.working)                       # order numbers carry on where they stopped
        for r in state.reservations.values():                      # money set aside for orders still waiting stays set aside
            self.node.reservations[r.reservation_id] = (r.notional_usd, r.risk_units)
            self.node.used_usd += r.notional_usd
            self.check._res_of[r.order_id] = (r.reservation_id, self.node, r.notional_usd, r.risk_units)
        self.told = {o["order_id"] for o in self.broker.orders() if o["status"] != "accepted"}
        self.sync()

    # ---- what the agent can do -------------------------------------------------------------------------------------
    def account(self) -> dict:
        with self.lock:
            self.sync()
            marks = self.ledger.state.marks
            pos = {s: {"quantity": q, "value": round(q * marks[s], 2) if s in marks else None} for s, q in self.broker.positions().items()}
            return {"practice_money": True, "cash": round(self.broker.cash(), 2), "holdings": pos, "rules_the_owner_signed": words(self.contract),
                    "paused_by_owner": self.paused, "waiting_orders": [self._show(o) for o in self.broker.orders() if o["status"] == "accepted"],
                    "waiting_for_owner": [{"id": k, "order": r["text"]} for k, r in self.held.items() if r["answer"] is None]}

    def price(self, symbol: str) -> dict:
        symbol = symbol.upper().strip()
        try:
            q = self.price_of(symbol)
        except Exception as e:      # noqa: BLE001
            return {"error": f"No live price for {symbol}: {e}"}
        age = self.clock() - q.at
        return {"symbol": symbol, "bid": q.bid, "ask": q.ask, "seconds_old": round(max(0, age)), "trading_now": age <= OLD}

    def place(self, symbol: str, side: str, quantity: float, why: str, request_id: str, limit_price: float | None = None) -> dict:
        symbol, side = symbol.upper().strip(), side.lower().strip()
        with self.lock:
            for k, r in self.held.items():
                if r["key"] == request_id:
                    return self._held(k)
            old = next((o for o in self.broker.orders() if o["idempotency_key"] == request_id), None)
            if old:                                                # a retry of the same request is the same order
                return self._show(old)
            if self.paused:
                return {"status": "refused", "why": ["The owner has paused trading."]}
            if not (quantity > 0) or quantity == float("inf"):
                return {"status": "refused", "why": ["The quantity must be above zero."]}
            try:
                q = self.price_of(symbol)
            except Exception as e:      # noqa: BLE001
                return {"status": "refused", "why": [f"No live price for {symbol}, so it can't be checked: {e}"]}
            if self.clock() - q.at > OLD:
                return {"status": "refused", "why": [f"{symbol} isn't trading now. Its last price is {round((self.clock() - q.at) / 3600, 1)} hours old."]}
            limit = limit_price or round(q.ask * 1.002 if side == "buy" else q.bid * .998, 2)
            text = f"{side.upper()} {quantity:g} {symbol} at {'up to' if side == 'buy' else 'no less than'} ${limit:,.2f} (about ${quantity * q.mid:,.0f}): {why}"
            self._mark(q)
            req = ActionRequest(AGENT, symbol, side, float(quantity), float(limit), request_id)
            a = self.check.admit(req)
            if a.decision == Decision.ALLOW:
                return self._send(a.order_id, req, text)
            reasons = [*a.hard_reasons, *a.model_reasons]
            if a.decision == Decision.HOLD:
                self.held[a.order_id] = {"key": request_id, "text": text, "why": reasons, "answer": None, "req": req}
                self.tell(f"NEEDS YOU  {text}\n           Why: {'; '.join(reasons)}\n           Type: yes {a.order_id}   or   no {a.order_id}")
                return self._held(a.order_id)
            self.tell(f"REFUSED    {text}\n           Why: {'; '.join(reasons)}")
            return {"status": "refused", "why": reasons}

    def cancel(self, order_id: str) -> dict:
        with self.lock:
            self.broker.cancel(order_id)
            self.sync()
            o = next((o for o in self.broker.orders() if o["order_id"] == order_id), None)
            return self._show(o) if o else {"error": f"There is no order {order_id}."}

    def orders(self) -> list[dict]:
        with self.lock:
            self.sync()
            return [self._show(o) for o in self.broker.orders()[-50:]] + [self._held(k) for k in self.held if self.held[k]["answer"] is None]

    # ---- what only the owner can do --------------------------------------------------------------------------------
    def answer(self, hold_id: str, yes: bool) -> str:
        with self.lock:
            r = self.held.get(hold_id)
            if not r or r["answer"] is not None:
                return f"Nothing called {hold_id} is waiting for you."
            if not yes:
                self.check.resolve_hold(hold_id, False)
                r["answer"] = {"status": "refused", "why": ["The owner said no."]}
                return "Refused."
            try:
                self._mark(self.price_of(r["req"].symbol))         # the price may have moved while it waited
            except Exception as e:      # noqa: BLE001
                return f"No live price right now, so it still waits for you: {e}"
            a = self.check.resolve_hold(hold_id, True)
            if a.decision == Decision.ALLOW:
                r["answer"] = self._send(a.order_id, r["req"], r["text"])
            else:
                r["answer"] = {"status": "refused", "why": ["The owner said yes, but it no longer fits the limits.", *a.hard_reasons]}
            return " ".join([r["answer"]["status"].capitalize() + ".", *r["answer"].get("why", [])])

    # ---- keeping the record true -----------------------------------------------------------------------------------
    def sync(self) -> None:
        """Fill what the latest prices reach, then copy the account's own record into ours."""
        with self.lock:
            now = self.clock()
            for s in {o["symbol"] for o in self.broker.orders() if o["status"] == "accepted"} | set(self.broker.positions()):
                try:
                    q = self.price_of(s)
                except Exception:       # noqa: BLE001  no price: the order simply keeps waiting
                    continue
                self._mark(q)
                if now - q.at <= OLD:
                    self.broker.tick(q)
            self.check.reconcile(self.broker.orders(), self.broker.positions(), complete=True)
            for o in self.broker.orders():
                if o["status"] != "accepted" and o["order_id"] not in self.told:
                    self.told.add(o["order_id"])
                    self.tell(f"{o['status'].upper():<10} {o['side'].upper()} {o['quantity']:g} {o['symbol']}" + (f" at ${o['price']:,.2f}" if o["price"] else f" {o['note'] or ''}"))

    def _mark(self, q: Quote) -> None:
        if self.ledger.state.marks.get(q.symbol) != q.mid or self.clock() - self.ledger.state.marks_as_of > 30:
            self.check.set_marks({q.symbol: q.mid}, self.clock())

    def _send(self, order_id: str, req: ActionRequest, text: str) -> dict:
        self.ledger.append({"kind": "note", "order_id": order_id, "text": text})
        self.ledger.transition(order_id, Lifecycle.SUBMITTED)      # written first: after a crash we ask the account whether it arrived
        self.tell(f"ALLOWED    {text}")
        self.broker.place(order_id, req.idempotency_key, req.order(), self.clock())
        self.sync()
        return self._show(next(o for o in self.broker.orders() if o["order_id"] == order_id))

    def _held(self, k: str) -> dict:
        r = self.held[k]
        return r["answer"] or {"status": "waiting_for_owner", "id": k, "order": r["text"], "why": r["why"], "next": "Not placed. Check again with the same request_id later."}

    @staticmethod
    def _show(o: dict) -> dict:
        return {k: v for k, v in {"status": {"accepted": "waiting in the market"}.get(o["status"], o["status"]), "order_id": o["order_id"], "symbol": o["symbol"], "side": o["side"],
                                  "quantity": o["quantity"], "limit_price": o["limit_price"], "filled": o["filled"], "price_paid": o["price"], "note": o["note"]}.items() if v is not None}
