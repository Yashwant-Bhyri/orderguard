import sqlite3

import pytest

from orderguard_memory import Memory, Rejected, SchemaError
from orderguard_memory.store import dates, numbers

BILLS = {"op": "add_table", "table": "bills", "about": "money owed", "key": ["vendor"],
         "columns": [{"name": "vendor", "type": "text"}, {"name": "usd", "type": "number"}, {"name": "due", "type": "date"}]}


def v(value, quote):
    return {"value": value, "quote": quote}


@pytest.fixture
def m():
    m = Memory()
    m.apply([BILLS])
    m.add("a", "2026-01-05T09:00", "memo", "ops", "Bill", "Northbay is owed USD 68,000.00, due 2026-02-09.")
    m.add("b", "2026-01-20T09:00", "memo", "ops", "Change", "Northbay moved its due date to 3 March.")
    m.add("c", "2026-01-25T09:00", "memo", "ops", "Plan", "We will sell bills to pay Northbay.")
    return m


def first(m):
    return m.file("a", "bills", {"vendor": v("Northbay", "Northbay is owed"), "usd": v(68000, "USD 68,000.00"), "due": v("2026-02-09", "due 2026-02-09")})


def test_the_log_cannot_be_changed_and_tampering_shows(m):
    for sql in ("UPDATE log SET body='x'", "DELETE FROM log"):
        with pytest.raises(sqlite3.IntegrityError):
            m.db.execute(sql)
    assert m.verify()
    m.db.execute("DROP TRIGGER log_no_update")
    m.db.execute("UPDATE log SET body='Northbay is owed USD 6' WHERE id='a'")
    assert not m.verify()


def test_same_id_with_other_words_is_refused(m):
    m.add("c", "2026-01-25T09:00", "memo", "ops", "Plan", "We will sell bills to pay Northbay.")
    with pytest.raises(ValueError):
        m.add("c", "2026-01-25T09:00", "memo", "ops", "Plan", "Something else")


@pytest.mark.parametrize("col,val,quote", [
    ("usd", 86000, "USD 68,000.00"),             # wrong number
    ("usd", 68000, "USD 68,000.00 exactly"),     # invented quote
    ("due", "2026-02-10", "due 2026-02-09"),     # wrong date
    ("vendor", "Southbay", "Northbay is owed"),  # wrong name
    ("usd", True, "USD 68,000.00"),
    ("colour", "red", "Northbay"),
])
def test_a_value_its_source_does_not_say_is_refused(m, col, val, quote):
    with pytest.raises(Rejected):
        m.file("a", "bills", {"vendor": v("Northbay", "Northbay is owed"), col: v(val, quote)})
    assert m.query("SELECT count(*) FROM bills")["rows"] == [[0]]


def test_history_and_any_past_moment(m):
    first(m)
    m.file("b", "bills", {"vendor": v("northbay", "Northbay moved"), "due": v("2026-03-03", "3 March")})
    assert m.query("SELECT usd, due FROM bills")["rows"] == [[68000, "2026-03-03"]]
    assert m.query("SELECT due FROM bills", as_of="2026-01-10")["rows"] == [["2026-02-09"]]
    assert m.query("SELECT count(*) FROM bills_history")["rows"] == [[2]]
    assert m.query("SELECT count(*) FROM bills", as_of="2026-01-01")["rows"] == [[0]]


def test_an_item_filed_late_takes_its_place_in_history(m):
    m.file("b", "bills", {"vendor": v("Northbay", "Northbay moved"), "due": v("2026-03-03", "3 March")})
    first(m)
    assert m.query("SELECT due, usd FROM bills")["rows"] == [["2026-03-03", 68000]]
    assert m.query("SELECT due FROM bills", as_of="2026-01-10")["rows"] == [["2026-02-09"]]


def test_what_rested_on_a_changed_row_reopens(m):
    m.apply([{"op": "add_table", "table": "plans", "key": ["what"], "columns": [{"name": "what", "type": "text"}]}])
    bill = first(m)
    plan = m.file("c", "plans", {"what": v("sell bills", "We will sell bills")}, rests_on=[bill])
    assert m.query("SELECT reopened FROM plans")["rows"] == [[0]]
    first(m)                                                                    # the same again changes nothing
    assert m.query("SELECT reopened FROM plans")["rows"] == [[0]]
    m.file("b", "bills", {"vendor": v("Northbay", "Northbay moved"), "due": v("2026-03-03", "3 March")})
    assert m.query("SELECT reopened FROM plans")["rows"] == [[1]]
    assert m.why(plan)["rests_on"][0]["quotes"]["usd"] == "USD 68,000.00"
    m.recheck(plan)
    assert m.query("SELECT reopened FROM plans")["rows"] == [[0]]


def test_questions_cannot_write_or_read_files(m):
    first(m)
    for sql in ("DELETE FROM bills_history", "DROP TABLE bills_history", "ATTACH DATABASE '/tmp/x' AS x", "PRAGMA writable_schema=1",
                "SELECT load_extension('x')", "SELECT 1; DELETE FROM bills_history",
                "WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM t) SELECT count(*) FROM t"):
        assert "error" in m.query(sql, seconds=0.2), sql
    assert m.query("SELECT count(*) FROM bills")["rows"] == [[1]]


def test_protected_tables_belong_to_trusted_code(m):
    m.apply([BILLS | {"table": "fills", "protected": True}], trusted=True)
    with pytest.raises(Rejected):
        m.file("a", "fills", {"vendor": v("Northbay", "Northbay")})
    with pytest.raises(SchemaError):
        m.apply([{"op": "add_column", "table": "fills", "column": {"name": "x", "type": "text"}}])
    assert m.file("a", "fills", {"vendor": v("Northbay", "Northbay")}, trusted=True)


@pytest.mark.parametrize("op", [
    {"op": "drop_table", "table": "bills"}, BILLS, BILLS | {"table": "log"}, BILLS | {"table": 'x"; DROP TABLE log; --'}, BILLS | {"table": "t", "key": ["nope"]},
    {"op": "add_column", "table": "bills", "column": {"name": "source", "type": "text"}},
    {"op": "add_column", "table": "bills", "column": {"name": "usd", "type": "number"}},
    {"op": "add_column", "table": "bills", "column": {"name": "x", "type": "blob"}},
])
def test_only_safe_additions_to_the_schema(m, op):
    with pytest.raises(SchemaError):
        m.apply([op])
    assert list(m.schema()) == ["bills"]


def test_a_new_column_is_kept_only_if_it_helps_and_hurts_nothing(m):
    first(m)
    op = [{"op": "add_column", "table": "bills", "column": {"name": "unit", "type": "text", "about": "currency"}}]

    def refile(t):
        t.file("a", "bills", {"vendor": v("Northbay", "Northbay"), "unit": v("USD", "USD 68,000.00")})

    def score(t):
        return {"how much": t.query("SELECT usd FROM bills")["rows"] == [[68000]], "currency": t.query("SELECT unit FROM bills").get("rows") == [["USD"]]}
    bad = m.evolve(op, lambda t: None, score)
    assert not bad.accepted and "unit" not in m.schema()["bills"]["columns"]
    worse = m.evolve(op, lambda t: (refile(t), t.db.execute("UPDATE bills SET usd=1")), score)
    assert not worse.accepted and worse.worse == ["how much"]
    good = m.evolve(op, refile, score)
    assert good.accepted and good.better == ["currency"] and m.query("SELECT unit, usd FROM bills")["rows"] == [["USD", 68000]]
    assert [a for (a,) in m.db.execute("SELECT accepted FROM changes ORDER BY n")] == [0, 0, 1]
    assert m.verify()


def test_nothing_filed_during_a_trial_is_lost(m):
    first(m)
    op = [{"op": "add_column", "table": "bills", "column": {"name": "unit", "type": "text"}}]
    r = m.evolve(op, lambda t: m.add("d", "2026-02-01", "memo", "ops", "New", "words"), lambda t: {"q": "unit" in t.schema()["bills"]["columns"]})
    assert not r.accepted and "changed during" in r.reason and m.get("d")


def test_many_threads_at_once(m):
    from concurrent.futures import ThreadPoolExecutor
    first(m)

    def work(i):
        m.add(f"t{i}", "2026-02-01", "memo", "ops", "Bill", f"Vendor{i} is owed USD {i + 1}.")
        m.file(f"t{i}", "bills", {"vendor": v(f"Vendor{i}", f"Vendor{i} is owed"), "usd": v(i + 1, f"USD {i + 1}.")})
        assert m.get(f"t{i}")["id"] == f"t{i}" and all(m.search("northbay owed vendor"))
        return m.query(f"SELECT usd FROM bills WHERE vendor='Vendor{i}'")["rows"]
    with ThreadPoolExecutor(16) as ex:
        assert list(ex.map(work, range(200))) == [[[i + 1]] for i in range(200)]
    assert m.verify() and m.query("SELECT count(*) FROM bills")["rows"] == [[201]]


def test_search_respects_time(m):
    assert m.search("northbay due date", as_of="2026-01-10")[0]["id"] == "a"
    assert len(m.search("northbay")) == 3 and m.search("!!") == []


def test_labels_come_from_their_list(m):
    m.apply([{"op": "add_column", "table": "bills", "column": {"name": "way", "type": "label", "choices": ["In", "Out"]}}])
    base = {"vendor": v("Northbay", "Northbay is owed")}
    m.file("a", "bills", base | {"way": v("OUT", "is owed")})
    assert m.query("SELECT way FROM bills")["rows"] == [["out"]]
    with pytest.raises(Rejected) as e:
        m.file("a", "bills", base | {"way": v("sideways", "is owed")})
    assert e.value.col == "way"


def test_reading_numbers_and_dates():
    assert numbers("$1.35 million") == {1350000.0} and numbers("(2.5)") == {-2.5} and 8.0 in numbers("8%") and 350000.0 in numbers("350k")
    assert dates("due 9 Feb", 2026) == {"2026-02-09"} and dates("March 3rd, 2026") == {"2026-03-03"} and dates("2026-13-40") == set()
