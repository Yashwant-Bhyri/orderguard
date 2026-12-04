import json

from orderguard_memory import Memory
from orderguard_memory import librarian as L

BILLS = {"op": "add_table", "table": "bills", "about": "money owed", "key": ["vendor"],
         "columns": [{"name": "vendor", "type": "text"}, {"name": "usd", "type": "number"}, {"name": "due", "type": "date"}]}


def mem():
    m = Memory()
    m.add("a", "2026-01-05T09:00", "memo", "ops", "Bill", "Northbay is owed USD 68,000.00, due 2026-02-09.")
    m.add("b", "2026-03-05T09:00", "memo", "ops", "Later", "Northbay is owed USD 70,000.00.")
    m.apply([BILLS])
    return m


def test_a_bad_optional_value_is_left_out_and_a_bad_key_refuses_the_row():
    m = mem()
    bad = L.write(m, [{"source": "a", "table": "bills", "values": {"vendor": ["Northbay", "Northbay is owed"], "usd": ["68,000.00", "USD 68,000.00"], "due": ["2026-03-09", "due 2026-02-09"]}},
                      {"source": "a", "table": "bills", "values": {"vendor": ["Southbay", "Northbay"]}}, {"source": "a", "table": "nope", "values": {}},
                      {"source": "a", "missing": "terms"}, {"source": "a", "table": "bills", "values": [1]}])
    assert m.query("SELECT vendor, usd, due FROM bills")["rows"] == [["Northbay", 68000, None]]
    assert len(bad) == 4 and bad[0][1].startswith("left out")
    assert m.db.execute("SELECT count(*) FROM unfiled").fetchone()[0] == 1


def test_the_model_cannot_file_under_an_item_it_was_not_given():
    m = mem()
    got = L.read(lambda p: json.dumps({"source": "b", "table": "bills", "values": {}}), m, [m.get("a")])
    assert got == []


def test_answers_never_use_what_came_later():
    m, asked = mem(), []
    replies = iter(['{"search": "Northbay owed"}', '{"open": "b"}', '```json\n{"answer": 68000, "sources": ["a"]}\n```'])
    r = L.answer(lambda p: asked.append(p) or next(replies), m, "How much?", "2026-02-01")
    assert r["answer"] == 68000 and "70,000" not in asked[-1] and "no such item" in asked[-1]


def test_a_model_that_never_answers_stops():
    assert L.answer(lambda p: "hmm", mem(), "How much?", "2026-02-01", turns=3)["answer"] is None


def test_bad_proposals_do_not_sink_good_ones():
    m = mem()
    ok = [{"op": "add_column", "table": "bills", "column": {"name": "unit", "type": "text"}}]
    assert L.valid(m, [{"op": "drop_table", "table": "bills"}, *ok, {"op": "add_table"}, {"op": "add_column", "table": "bills", "column": 3}]) == ok
    assert "unit" not in m.schema()["bills"]["columns"]
