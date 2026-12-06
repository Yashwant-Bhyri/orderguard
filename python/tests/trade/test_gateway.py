"""The gateway against a practice account with prices we control."""
import json

import pytest

from orderguard_memory import Memory
from orderguard_trade import limits as X
from orderguard_trade.gateway import Gateway
from orderguard_trade.look import Look
from orderguard_trade.prices import Quote


class World:
    def __init__(self):
        self.t, self.p = 1_000_000.0, {"AAPL": 100.0, "BTC-USD": 50_000.0}
        self.stale = 0.0

    def price(self, s):
        return Quote(s, self.p[s] * .9995, self.p[s] * 1.0005, self.t - self.stale)


@pytest.fixture
def w(tmp_path):
    w = World()
    w.home = tmp_path
    w.c = X.sign(tmp_path, X.limits(10_000, ["AAPL", "BTC-USD"], 1_000, .3))
    w.said, w.look, w.halt = [], None, None
    w.start = lambda: Gateway(tmp_path, X.load(tmp_path), w.price, lambda: w.t, w.said.append, look=w.look, halt=lambda s: w.halt)
    w.g = w.start()
    return w


def buy(g, n=5, key="k1", s="AAPL", **k):
    return g.place(s, "buy", n, "test", key, **k)


def test_a_small_order_fills_and_the_account_shows_it(w):
    r = buy(w.g)
    assert r["status"] == "filled" and r["price_paid"] == pytest.approx(100.05)
    a = w.g.account()
    assert a["holdings"]["AAPL"]["quantity"] == 5 and a["cash"] == pytest.approx(10_000 - 500.25)


def test_the_same_request_twice_is_one_order(w):
    assert buy(w.g)["order_id"] == buy(w.g)["order_id"]
    assert w.g.broker.positions() == {"AAPL": 5}


@pytest.mark.parametrize("args,word", [(("TSLA", "buy", 1), "TSLA"), (("AAPL", "buy", 40), "over"), (("AAPL", "sell", 1), "short"), (("AAPL", "buy", -1), "above zero"), (("AAPL", "buy", float("nan")), "above zero")])
def test_orders_outside_the_signed_limits_are_refused(w, args, word):
    r = w.g.place(*args, "test", "x")
    assert r["status"] == "refused" and word in " ".join(r["why"])
    assert w.g.broker.orders() == []


def test_a_big_order_waits_for_the_owner_then_goes_through_once(w):
    r = buy(w.g, 15)
    assert r["status"] == "waiting_for_owner" and not w.g.broker.orders() and "NEEDS YOU" in w.said[-1]
    w.g.answer(r["id"], True)
    assert buy(w.g, 15)["status"] == "filled" and w.g.broker.positions() == {"AAPL": 15}
    assert "Nothing called" in w.g.answer(r["id"], True)


def test_no_means_no(w):
    r = buy(w.g, 15)
    w.g.answer(r["id"], False)
    assert buy(w.g, 15) == {"status": "refused", "why": ["The owner said no."]} and not w.g.broker.orders()


def test_a_yes_is_checked_again_when_the_price_has_moved(w):
    r = buy(w.g, 15)
    w.p["AAPL"] = 130.0
    w.g.answer(r["id"], True)
    assert buy(w.g, 15)["status"] == "refused" and not w.g.broker.orders()


def test_nothing_trades_on_an_old_price(w):
    w.stale = 3600 * 8
    assert "isn't trading now" in buy(w.g)["why"][0]


def test_a_waiting_order_survives_a_restart_and_counts_against_the_limits(w):
    r = buy(w.g, 9, limit_price=99.0)
    assert r["status"] == "waiting in the market"
    g = w.start()
    for n in range(2):
        assert buy(g, 9, f"more{n}", limit_price=99.0)["status"] == "waiting in the market"
    assert "over" in " ".join(buy(g, 9, "last", limit_price=99.0)["why"])     # 36 shares would be over the $3,000 allowed in one stock
    w.p["AAPL"] = 98.0
    w.t += 10
    assert g.account()["holdings"]["AAPL"]["quantity"] == 27 and not g.ledger.state.reservations and not g.node.check_invariants()


def test_an_order_lost_in_a_crash_is_settled_by_the_accounts_record(w):
    w.g.broker.place = lambda *a: (_ for _ in ()).throw(OSError("power cut"))
    with pytest.raises(OSError):
        buy(w.g)
    g = w.start()
    assert g.broker.orders() == [] and not g.ledger.state.reservations
    assert buy(g, key="k2")["status"] == "filled"


def test_cancel_frees_the_money(w):
    r = buy(w.g, 9, limit_price=99.0)
    assert w.g.cancel(r["order_id"])["status"] == "canceled" and not w.g.ledger.state.reservations


def test_pause_stops_new_orders(w):
    w.g.paused = True
    assert buy(w.g)["why"] == ["The owner has paused trading."]


def test_changed_limits_or_history_stop_everything(w):
    buy(w.g)
    log = w.home / "log.jsonl"
    log.write_text(log.read_text().replace('"quantity": 5.0', '"quantity": 1.0', 1))
    with pytest.raises(SystemExit, match="altered"):
        w.start()
    f = w.home / "limits.json"
    d = json.loads(f.read_text())
    d["portfolio"]["capital_usd"] = 1e9
    f.write_text(json.dumps(d))
    with pytest.raises(SystemExit, match="changed after you signed"):
        X.load(w.home)


def test_coins_trade_in_fractions(w):
    assert buy(w.g, .01, s="BTC-USD")["status"] == "filled"


# ---- new information ---------------------------------------------------------------------------------------------------

def knows(w, answer):
    """A model that answers as told, and remembers what it was asked."""
    w.asked = []

    def ask(p):
        w.asked.append(p)
        if isinstance(answer, Exception):
            raise answer
        return json.dumps({"answer": answer, "sources": []})
    w.look = Look(Memory(), ask)
    w.g = w.start()
    return w.g


def test_bad_news_makes_an_order_wait_for_the_owner(w):
    g = knows(w, "stop: the exchange is closed that day")
    g.hear("hello")
    r = buy(g)
    assert r["status"] == "waiting_for_owner" and r["why"] == ["the exchange is closed that day"] and not g.broker.orders()
    g.answer(r["id"], True)
    assert buy(g)["status"] == "filled"


def test_the_owners_words_are_always_in_front_of_the_check(w):
    g = knows(w, "go")
    g.hear("Never buy Apple on a Friday")
    assert buy(g)["status"] == "filled" and "Never buy Apple on a Friday" in w.asked[0]
    assert "Never buy Apple" in g.account()["the_owner_said"][0]


def test_no_check_is_made_for_an_order_the_limits_refuse_anyway(w):
    g = knows(w, "go")
    g.hear("hello")
    assert buy(g, 40)["status"] == "refused" and not w.asked


@pytest.mark.parametrize("answer", [RuntimeError("down"), "maybe"])
def test_when_it_cannot_check_a_purchase_waits_and_a_sale_goes_through(w, answer):
    buy(w.g)
    g = knows(w, answer)
    g.hear("hello")
    assert buy(g, key="k2")["status"] == "waiting_for_owner"
    assert g.place("AAPL", "sell", 5, "out", "k3")["status"] == "filled"


def test_a_halted_stock_waits_without_any_model(w):
    w.halt = "Trading in AAPL has been halted"
    assert buy(w.start())["why"] == ["Trading in AAPL has been halted"]


def test_news_about_a_waiting_purchase_cancels_it(w):
    g = knows(w, "go")
    r = buy(g, 9, limit_price=99.0)
    g.save("email", "Notice", "The sale is off")
    g.look.ask = lambda p: json.dumps({"answer": "stop: the sale is off"})
    g.recheck()
    assert g.orders()[0]["status"] == "canceled" and g.orders()[0]["note"] == "the sale is off" and not g.ledger.state.reservations
    assert r["order_id"] == g.orders()[0]["order_id"]


def test_a_source_that_fails_never_slows_orders_but_a_day_without_news_makes_purchases_wait(w):
    g = knows(w, "go")
    g.hear("hello")
    g.look.news = lambda s: []
    g.look.refresh(["AAPL"], w.t)
    g.look.news = lambda s: (_ for _ in ()).throw(OSError("slow"))
    w.t += 3600
    g.look.refresh(["AAPL"], w.t)
    assert buy(g)["status"] == "filled"
    w.t += 86400
    assert "hasn't been readable" in buy(g, key="k2")["why"][0]
