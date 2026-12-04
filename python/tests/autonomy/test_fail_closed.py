"""Fail closed when an input cannot be trusted: no new risk, but risk can always come off."""
import pytest

from autonomy_helpers import SECTORS, make_contract, make_controller, req
from orderguard_autonomy.admission import Decision, SupervisionConfig
from orderguard_autonomy.state import L


def _position_and_working_order(ctl):
    opened = ctl.admit(req(ctl, "a1", "KO", "buy", 20))
    assert opened.decision == Decision.ALLOW
    ctl.on_terminal(opened.order_id, L.FILLED, 20)
    working = ctl.admit(req(ctl, "a1", "KO", "buy", 1))
    assert working.decision == Decision.ALLOW
    return working.order_id


def _assert_add_blocked(r, phrase):
    assert r.decision in (Decision.HOLD, Decision.REFUSE)
    reasons = " ".join(r.hard_reasons + r.model_reasons).lower()
    assert phrase in reasons


def _assert_cutting_still_works(ctl, working_id):
    reduce = ctl.admit(req(ctl, "a1", "KO", "sell", 5))
    assert reduce.decision == Decision.ALLOW, reduce.hard_reasons + reduce.model_reasons
    ctl.on_terminal(working_id, L.CANCELED, 0.0)
    assert ctl.ledger.state.working[working_id].state == L.CANCELED


def test_stale_market_prices_hold_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.test_clock.t += 60

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "old")
    _assert_cutting_still_works(ctl, working_id)


def test_a_missing_price_refuses_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.ledger.state.marks.pop("KO")

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "no trusted price")
    _assert_cutting_still_works(ctl, working_id)


@pytest.mark.parametrize("bad_price", (None, float("nan"), 0.0, -100.0))
def test_an_unusable_price_is_missing_for_new_risk_but_not_a_reduction(bad_price):
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.ledger.state.marks["KO"] = bad_price

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "no trusted price")
    _assert_cutting_still_works(ctl, working_id)


def test_a_missing_price_for_another_position_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    other = ctl.admit(req(ctl, "a1", "JNJ", "buy", 2))
    assert other.decision == Decision.ALLOW
    ctl.on_terminal(other.order_id, L.FILLED, 2)
    ctl.ledger.state.marks.pop("JNJ")

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "no trusted price")
    _assert_cutting_still_works(ctl, working_id)


def test_a_stale_portfolio_snapshot_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    stale = ctl.ledger.state.copy()
    ctl.set_marks({s: 100.0 for s in SECTORS}, ctl.test_clock())

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1), state=stale), "portfolio snapshot")
    reduce = ctl.admit(req(ctl, "a1", "KO", "sell", 5), state=stale)
    assert reduce.decision == Decision.ALLOW, reduce.hard_reasons + reduce.model_reasons
    ctl.on_terminal(working_id, L.CANCELED, 0.0)
    assert ctl.ledger.state.working[working_id].state == L.CANCELED


def test_unfinished_reconciliation_holds_new_risk_but_cancel_and_reduce_still_work():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.on_status(working_id, L.SUBMITTED)
    ctl.on_status(working_id, L.UNCERTAIN)

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "reconciliation")
    reduce = ctl.admit(req(ctl, "a1", "KO", "sell", 5))
    assert reduce.decision == Decision.ALLOW, reduce.hard_reasons + reduce.model_reasons
    ctl.on_terminal(working_id, L.CANCELED, 0.0)
    assert ctl.ledger.state.working[working_id].state == L.CANCELED


def test_an_incomplete_reconciliation_holds_new_risk_until_a_complete_one():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.reconcile([], None, complete=False)

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "reconciliation")
    _assert_cutting_still_works(ctl, working_id)
    ctl.reconcile([], {"KO": 20.0}, complete=True)
    assert ctl.admit(req(ctl, "a1", "KO", "buy", 1)).decision == Decision.ALLOW


class _BrokenCovariance:
    def covariance(self, *args, **kwargs):
        raise RuntimeError("covariance feed unavailable")


def test_a_raising_risk_model_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.risk_model = _BrokenCovariance()

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "risk model unavailable")
    _assert_cutting_still_works(ctl, working_id)


class _BrokenHerding:
    def check(self, *args, **kwargs):
        raise RuntimeError("herding model unavailable")

    def observe(self, *args, **kwargs):
        pass


def test_a_raising_supervision_model_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.herding = _BrokenHerding()

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "model check unavailable")
    _assert_cutting_still_works(ctl, working_id)


class _BrokenDrift:
    def update(self, *args, **kwargs):
        raise RuntimeError("drift detector unavailable")

    def check(self, *args, **kwargs):
        return []


def test_a_model_check_that_raises_on_a_reduction_still_lets_risk_off():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.drift = _BrokenDrift()

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "model check unavailable")
    _assert_cutting_still_works(ctl, working_id)


class _HerdingWithBrokenObserver:
    def check(self, *args, **kwargs):
        return None

    def observe(self, *args, **kwargs):
        raise RuntimeError("herding observations unavailable")


def test_a_model_observation_failure_lets_risk_off_and_then_holds_new_risk():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.herding = _HerdingWithBrokenObserver()

    reduce = ctl.admit(req(ctl, "a1", "KO", "sell", 5))
    assert reduce.decision == Decision.ALLOW and reduce.certificate is not None
    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "model observation unavailable")
    ctl.on_terminal(working_id, L.CANCELED, 0.0)
    assert ctl.ledger.state.working[working_id].state == L.CANCELED


def test_new_risk_is_allowed_again_once_the_observer_recovers_and_it_missed_nothing():
    ctl = make_controller()
    _position_and_working_order(ctl)
    seen = []

    class Flaky:
        broken = True

        def check(self, *args, **kwargs):
            return None

        def observe(self, agent, symbol, side, notional, root):
            if self.broken:
                raise RuntimeError("down")
            seen.append(side)
    ctl.herding = Flaky()
    assert ctl.admit(req(ctl, "a1", "KO", "sell", 5)).decision == Decision.ALLOW
    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "model observation unavailable")
    ctl.herding.broken = False
    assert ctl.admit(req(ctl, "a1", "KO", "buy", 1)).decision == Decision.ALLOW
    assert seen == ["sell", "buy"]


class _BrokenLeases:
    def check(self, *args, **kwargs):
        raise RuntimeError("lease database unavailable")


def test_a_raising_lease_service_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.leases = _BrokenLeases()

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "lease service unavailable")
    _assert_cutting_still_works(ctl, working_id)


def test_an_expired_contract_refuses_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.test_clock.t = ctl.contract.autonomy["expires_at"] + 1.0

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "contract has expired")
    _assert_cutting_still_works(ctl, working_id)


def test_a_clock_going_backwards_holds_new_risk_but_not_a_reduction():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    ctl.test_clock.t -= 50.0

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "clock")
    _assert_cutting_still_works(ctl, working_id)


def test_a_sell_that_would_go_short_is_not_treated_as_risk_reducing():
    ctl = make_controller(make_contract(**{"trading.allow_short": True}))
    opened = ctl.admit(req(ctl, "a1", "KO", "buy", 10))
    ctl.on_terminal(opened.order_id, L.FILLED, 10)
    first_sell = ctl.admit(req(ctl, "a1", "KO", "sell", 6))
    assert first_sell.decision == Decision.ALLOW
    ctl.ledger.state.marks.pop("KO")

    r = ctl.admit(req(ctl, "a1", "KO", "sell", 5))
    assert r.decision == Decision.REFUSE
    assert any("no trusted price" in x for x in r.hard_reasons)


def test_the_order_rate_limit_never_blocks_taking_risk_off():
    ctl = make_controller(supervision=SupervisionConfig(loops=False))
    opened = ctl.admit(req(ctl, "a1", "KO", "buy", 40))
    assert opened.decision == Decision.ALLOW
    ctl.on_terminal(opened.order_id, L.FILLED, 40)
    for _ in range(29):
        assert ctl.admit(req(ctl, "a1", "KO", "buy", 1)).decision == Decision.ALLOW

    reduce = ctl.admit(req(ctl, "a1", "KO", "sell", 5))
    assert reduce.decision == Decision.ALLOW, reduce.hard_reasons + reduce.model_reasons


def test_an_unknown_broker_order_leaves_reconciliation_unfinished():
    ctl = make_controller()
    working_id = _position_and_working_order(ctl)
    events = ctl.reconcile([{"order_id": "broker-injected", "status": "acknowledged", "filled": 0}], {"KO": 20.0}, complete=True)
    assert any(e.get("note") == "unknown_broker_order" for e in events)

    _assert_add_blocked(ctl.admit(req(ctl, "a1", "KO", "buy", 1)), "never admitted")
    _assert_cutting_still_works(ctl, working_id)
