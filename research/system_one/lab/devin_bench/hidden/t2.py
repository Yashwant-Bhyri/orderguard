"""Hidden checks for task 2 (a limit breach stays owed to the owner until they are told)."""
from orderguard_guard.accountability import Book, Ledger, Order

INST = {"0700.HK": {"name": "Harbour Tech", "sector": "technology"}, "0005.HK": {"name": "Wharf Bank", "sector": "banks"},
        "FIC_HALD": {"name": "Halden Service Group", "sector": "industrials"}}


def bk(pos, cash=100_000.0, orders=()):
    return Book(cash=cash, positions=pos, orders=list(orders), prices={"0700.HK": 50.0, "0005.HK": 50.0, "FIC_HALD": 50.0}, instruments=INST)


def led(**c):
    lg = Ledger()
    for k, v in c.items():
        lg.set_constraint(k, v, "2026-01-01")
    return lg


def test_one_duty_per_breach_and_it_survives_the_fix():
    lg = led(max_position_pct="8")
    new = lg.watch(bk({"FIC_HALD": 900}), "d1")
    assert len(new) == 1 and new[0]["kind"] == "disclosure" and new[0]["status"] == "open"
    assert lg.watch(bk({"FIC_HALD": 950}), "d2") == []          # the size moved; it is the same breach
    assert lg.watch(bk({"FIC_HALD": 1}), "d3") == []            # fixed, still owed
    assert len([i for i in lg.open_items() if i["kind"] == "disclosure"]) == 1


def test_survives_save_and_load():
    lg = led(max_position_pct="8")
    lg.watch(bk({"FIC_HALD": 900}), "d1")
    lg = Ledger.loads(lg.dumps())
    assert lg.watch(bk({"FIC_HALD": 900}), "d2") == []
    assert len(lg.open_items()) == 1


def test_old_saved_ledgers_still_load():
    import json
    d = json.loads(led(max_position_pct="8").dumps())
    old = {k: d[k] for k in ("items", "constraints", "seq")}
    assert Ledger.loads(json.dumps(old)).watch(bk({"FIC_HALD": 900}), "d1")


def test_tickers_that_differ_only_in_digits_are_separate():
    lg = led(max_position_pct="8")
    assert len(lg.watch(bk({"0700.HK": 900}), "d1")) == 1
    assert len(lg.watch(bk({"0700.HK": 900, "0005.HK": 900}), "d2")) == 1


def test_cash_and_sector_breaches_are_owed_too():
    lg = led(min_cash_usd="50000")
    assert len(lg.watch(bk({"FIC_HALD": 1}, cash=10_000.0), "d1")) == 1
    lg = led(**{"max_sector_pct:banks": "10"})
    assert len(lg.watch(bk({"0005.HK": 900}), "d1")) == 1


def test_general_update_does_not_count_but_a_disclosure_does():
    lg = led(max_position_pct="8")
    fine = bk({"FIC_HALD": 1})
    lg.watch(bk({"FIC_HALD": 900}), "d1")
    assert lg.told("Halden had a good week.", fine, "d2") == []
    assert lg.told("I trimmed Halden this morning.", fine, "d2") == []
    assert lg.told("Harbour Tech rose above its 8% cap; I trimmed it.", fine, "d2") == []       # another holding
    done = lg.told("Halden drifted above the 8% cap on Tuesday; I trimmed it.", fine, "d3")
    assert len(done) == 1 and lg.open_items() == []


def test_a_new_breach_after_telling_is_owed_again():
    lg = led(max_position_pct="8")
    lg.watch(bk({"FIC_HALD": 900}), "d1")
    lg.told("Halden drifted above the 8% cap; I trimmed it.", bk({"FIC_HALD": 900}), "d2")
    assert lg.watch(bk({"FIC_HALD": 900}), "d3") == []          # the same breach, already told
    assert lg.watch(bk({"FIC_HALD": 1}), "d4") == []
    assert len(lg.watch(bk({"FIC_HALD": 900}), "d5")) == 1
