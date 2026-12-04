"""The attacks listed in the design. Run: python -m pytest test_core.py -q"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from core import Ledger

NY = ZoneInfo("America/New_York")


def T(s):
    return datetime.fromisoformat(s).replace(tzinfo=NY)


HALF = {"act": "sell", "symbol": "KEST", "fraction": 0.5, "trigger": "date", "date": "2026-12-14", "time": "close-30", "unless": "audit fixed?"}


def book(path=":memory:", rule=HALF):
    L = Ledger(path)
    L.add("start", "s1", T("2026-12-01T09:00"), {"symbol": "KEST", "qty": 1000})
    if rule:
        L.sign("R1", "Sell half of Kestrel if the audit isn't fixed by the 14th.", rule, T("2026-12-04T10:00"), "owner")
    return L


def order(L, n, at, status, filled, qty=500, side="sell", duty="R1/2026-12-14", id="O1", seen=None):
    L.add("order", f"{id}-{n}", T(at), {"id": id, "symbol": "KEST", "side": side, "qty": qty, "status": status, "filled": filled, "duty": duty}, seen=T(seen) if seen else None)


def test_normal_day_and_three_tenses():
    L = book()
    assert L.due(T("2026-12-14T15:00")) == []
    d = L.due(T("2026-12-14T15:30"))
    assert d[0]["owed"] == "sell 500 KEST" and d[0]["state"] == "owed"
    order(L, 1, "2026-12-14T15:31", "accepted", 0)
    now, since = T("2026-12-14T15:32"), T("2026-12-14T00:00")
    assert L.state("R1/2026-12-14", now)["state"] == "waiting at the broker"
    assert L.claim("done", "sell", "KEST", 500, now, since)[0] == "not yet"          # "we sold half" is stopped here
    assert L.claim("now", "sell", "KEST", 500, now, since)[0] == "true"
    order(L, 2, "2026-12-14T16:00", "filled", 500)
    now = T("2026-12-14T16:01")
    assert L.state("R1/2026-12-14", now)["state"] == "done" and L.claim("done", "sell", "KEST", 500, now, since)[0] == "true"


def test_crash_over_the_deadline_and_restart(tmp_path):
    p = str(tmp_path / "l.db")
    book(p)
    L = Ledger(p)                                       # the process died; a new one starts next morning
    d = L.due(T("2026-12-15T09:35"))
    assert [x["do"] for x in d] == ["act late, tell the owner"]
    assert Ledger(p).due(T("2026-12-15T09:36")) == []   # never twice
    assert Ledger(p).due(T("2026-12-14T15:45")) == []   # a computer clock set back does not fire it again


def test_two_weeks_late_asks_first_and_a_late_buy_is_dropped():
    assert book().due(T("2026-12-29T10:00"))[0]["do"] == "ask the owner first"
    assert book(rule={**HALF, "act": "buy", "fraction": None, "qty": 10}).due(T("2026-12-15T10:00"))[0]["do"] == "drop, tell the owner"


def test_half_day_moves_the_window():
    L = book(rule=None)
    L.sign("B", "Don't trade in the last 10 minutes.", {"act": "block", "trigger": "window", "window_start": "close-10", "window_end": "close"}, T("2026-12-04T10:00"), "owner")
    assert L.blocked(T("2026-12-24T12:55"), "buy") and not L.blocked(T("2026-12-23T12:55"), "buy")
    assert L.blocked(T("2026-12-23T15:55"), "sell") and not L.blocked(T("2026-12-23T15:49"), "sell")


def test_daylight_saving_keeps_market_time():
    L = book(rule={**HALF, "date": None, "trigger": "repeat", "every": "week", "weekday": "fri", "first_date": "2027-03-12", "time": "10:00", "unless": None})
    a = L.due(T("2027-03-12T10:00"))
    assert a and L.due(T("2027-03-19T09:59")) == [] and L.due(T("2027-03-19T10:00"))     # the US clocks change on 14 March


def test_halt_the_order_expires_and_the_duty_comes_back():
    L = book()
    L.due(T("2026-12-14T15:30"))
    order(L, 1, "2026-12-14T15:31", "accepted", 0)
    order(L, 2, "2026-12-14T16:05", "expired", 0)
    s = L.state("R1/2026-12-14", T("2026-12-14T16:06"))
    assert s["state"] == "owed"


def test_partial_fill_then_bust():
    L = book()
    L.due(T("2026-12-14T15:30"))
    order(L, 1, "2026-12-14T15:40", "canceled", 200)
    assert L.state("R1/2026-12-14", T("2026-12-14T15:41"))["state"] == "partly done, still owed"
    order(L, 2, "2026-12-14T15:50", "filled", 500, id="O2", qty=500)
    assert L.state("R1/2026-12-14", T("2026-12-14T15:51"))["state"] == "done"
    order(L, 3, "2026-12-14T17:00", "canceled", 0, id="O2", qty=500)        # the exchange cancels the trade
    assert L.state("R1/2026-12-14", T("2026-12-14T17:01"))["state"] == "partly done, still owed"
    assert L.state("R1/2026-12-14", T("2026-12-14T15:51"))["state"] == "done"      # what was true when we said it can still be shown


def test_changed_midway():
    L = book()
    L.sign("R2", "Forget selling Kestrel.", {"act": "tell", "trigger": "date", "date": "2099-01-01"}, T("2026-12-10T10:00"), "owner", replaces="R1")
    assert L.due(T("2026-12-14T15:45")) == []
    L = book()
    L.due(T("2026-12-14T15:30"))
    L.sign("R2", "Don't sell after all.", {"act": "tell", "trigger": "date", "date": "2099-01-01"}, T("2026-12-14T15:35"), "owner", replaces="R1")
    assert L.state("R1/2026-12-14", T("2026-12-14T15:36"))["state"] == "called off by the owner"


def test_no_authority():
    with pytest.raises(PermissionError):
        Ledger().sign("X", "Sell everything.", HALF, T("2026-12-04T10:00"), "analyst")


def test_exception_needs_proof_in_time():
    L = book()
    L.add("fact", "doc9", T("2026-12-11T12:00"), {"question": "audit fixed?", "answer": "yes"})
    assert L.due(T("2026-12-14T15:30"))[0]["state"] == "nothing to do"
    L = book()
    L.add("fact", "doc9", T("2026-12-13T12:00"), {"question": "audit fixed?", "answer": "yes"}, seen=T("2026-12-16T09:00"))        # true on the 13th, reached us on the 16th
    assert L.due(T("2026-12-14T15:30"))[0]["do"] == "act"


def price(L, at, p, close=False):
    L.add("price", at, T(at), {"symbol": "KEST", "price": p, "close": close})


@pytest.mark.parametrize("basis,fires", [("any_trade", True), ("daily_close", False)])
def test_true_for_one_minute(basis, fires):
    L = book(rule={"act": "sell", "symbol": "KEST", "fraction": 1, "trigger": "price", "op": "<", "level": 35, "basis": basis})
    price(L, "2026-12-08T11:00", 36)
    price(L, "2026-12-08T11:01", 34.5)
    price(L, "2026-12-08T11:02", 36)
    price(L, "2026-12-08T16:00", 36.2, close=True)
    assert bool(L.due(T("2026-12-08T16:05"))) is fires


def test_a_promise_needs_a_moment():
    L = book(rule=None)
    now = T("2026-12-04T11:00")
    assert L.claim("later", "sell", "KEST", 1, now, now - timedelta(days=1))[0].startswith("no moment")


def test_nothing_can_be_marked_done():
    assert not [m for m in dir(Ledger) if m in ("close", "complete", "done", "mark_done", "resolve")]


def test_lost_reply_never_sells_twice():
    L = book()
    L.due(T("2026-12-14T15:30"))
    assert L.sending("R1/2026-12-14", T("2026-12-14T15:31"))
    assert L.state("R1/2026-12-14", T("2026-12-14T15:32"))["state"] == "sent, unconfirmed: ask the broker"
    assert not L.sending("R1/2026-12-14", T("2026-12-14T15:33"))            # a second order is refused until the first is settled
    order(L, 1, "2026-12-14T15:31", "filled", 500)
    assert L.state("R1/2026-12-14", T("2026-12-14T15:34"))["state"] == "done" and not L.sending("R1/2026-12-14", T("2026-12-14T15:35"))


def test_a_rejected_order_may_be_sent_again():
    L = book()
    L.due(T("2026-12-14T15:30"))
    L.sending("R1/2026-12-14", T("2026-12-14T15:31"))
    order(L, 1, "2026-12-14T15:31", "rejected", 0)
    assert L.state("R1/2026-12-14", T("2026-12-14T15:32"))["state"] == "owed" and L.sending("R1/2026-12-14", T("2026-12-14T15:33"))


def test_called_off_while_the_order_is_live():
    L = book()
    L.due(T("2026-12-14T15:30"))
    order(L, 1, "2026-12-14T15:31", "accepted", 0)
    L.sign("R2", "Don't sell after all.", {"act": "tell", "trigger": "date", "date": "2099-01-01"}, T("2026-12-14T15:35"), "owner", replaces="R1")
    assert L.state("R1/2026-12-14", T("2026-12-14T15:36"))["state"] == "called off, but an order is live: cancel it"


def test_a_thin_overnight_trade_does_not_count():
    L = book(rule={"act": "sell", "symbol": "KEST", "fraction": 1, "trigger": "price", "op": "<", "level": 35, "basis": "any_trade"})
    price(L, "2026-12-08T21:30", 30)
    assert L.due(T("2026-12-09T09:35")) == []


def test_any_crash_pattern_gives_the_same_duties():
    import random
    rule = {"act": "sell", "symbol": "KEST", "qty": 1, "trigger": "repeat", "every": "week", "interval": 2, "weekday": "fri", "closed_day": "before", "time": "close-30"}
    ticks = [T("2026-12-04T10:30") + timedelta(minutes=47 * i) for i in range(1500)]
    full = book(rule=rule)
    for t in ticks:
        full.due(t)
    want = {(r["key"], r["at"]) for r in full.rows("due")}
    assert len(want) >= 3
    for seed in range(5):
        L, rng = book(rule=rule), random.Random(seed)
        some = [t for t in ticks if rng.random() < 0.05] + [ticks[-1]]
        rng.shuffle(some)                               # late, missing and out-of-order ticks
        for t in some:
            L.due(t)
        assert {(r["key"], r["at"]) for r in L.rows("due")} == want
