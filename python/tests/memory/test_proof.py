import time

import pytest

from orderguard_memory import Memory, Rejected
from orderguard_memory.proof import JUDGED, NO, PROVEN, Live, Proofs, disagrees, utc

T = "2026-02-01"


def world(**kw):
    m = Memory()
    m.add("f1", "2026-01-05", "filing", "Kestrel", "Results", "Revenue was USD 112 million. Costs were USD 80 million.")
    m.add("n1", "2026-01-06", "news", "Wire A", "Kestrel", "Kestrel may lose its largest customer.")
    m.add("n2", "2026-01-06", "news", "Wire B", "Kestrel", "Kestrel may lose its largest customer.")
    m.add("a1", "2026-01-07", "agent_note", "agent", "Note", "Kestrel lost its largest customer.")
    m.add("px", "2026-01-07", "price", "feed", "KEST", "KEST 41.20")
    return Proofs(m, **kw)


@pytest.fixture
def p():
    return world(is_view=lambda t: t.startswith("view"))         # stands in for a decision model


def num(p, text, value, quote="USD 112 million", src="f1"):
    c = p.claim(T, "agent", text, value, "number")
    p.from_source(c, T, {src: quote})
    return c


def view(p, text, *on):
    c = p.claim(T, "agent", text)
    p.from_judgement(c, T, "because", on)
    return c


def test_the_founders_chain(p):
    """A leads to B, B to C, C to D, and D with E to F. A was only a guess. Proving D and E is not enough to use F."""
    a = p.claim(T, "agent", "Revenue was USD 112 million")
    b = view(p, "view B", a)
    c = view(p, "view C", b)
    d = view(p, "view D", c)
    e = num(p, "Revenue", 112e6)
    f = view(p, "view F", d, e)
    r = p.check(f, T)
    assert r.level == NO and r.weak[0]["path"] == [f, d, c, b, a] and r.weak[0]["why"] == "nothing supports it"
    p.from_source(a, T, {"f1": "Revenue was"})                   # the truth enters at A, and the whole chain holds
    r = p.check(f, T)
    assert r.level == JUDGED and r.soft == [b, c, d, f]          # but it's still shown as resting on views
    assert p.withdraw("f1", T, "restated", "Kestrel") == [a, b, c, d, e, f]
    assert "withdrawn: restated" in p.explain(p.check(f, T))


def test_a_view_never_makes_a_fact(p):
    e = num(p, "Revenue", 112e6)
    with pytest.raises(Rejected, match="needs a source"):
        view(p, "Kestrel renewed its largest customer", e)
    p.is_view = None
    with pytest.raises(Rejected, match="no model"):
        view(p, "view: cheap", e)


def test_the_agents_own_words_never_count(p):
    p.mem.add("t", T, "tool_output", "shell", "cat", "Kestrel lost its largest customer.")
    p.mem.add("o", T, "owner_message", "owner", "Re", "ok\n> Kestrel lost its largest customer.")
    c = p.claim(T, "agent", "Kestrel lost its largest customer")
    for s in ("a1", "t", "o"):
        with pytest.raises(Rejected):
            p.from_source(c, T, {s: "Kestrel lost its largest customer"})
    for _ in range(50):
        c = view(p, "view: as noted, Kestrel lost its largest customer", c)
    assert p.check(c, T).level == NO


@pytest.mark.parametrize("claim,quote,source,ok", [
    ("Kestrel lost its largest customer", "lose its largest customer", "Kestrel may lose its largest customer.", False),
    ("Kestrel may lose its largest customer", "may lose its largest customer", "Kestrel may lose its largest customer.", True),
    ("Kestrel might lose a client", "may lose its largest customer", "Kestrel may lose its largest customer.", False),
    ("The company expects revenue", "USD 120 million", "The company expects revenue of USD 120 million.", True),
    ("revenue", "USD 120 million", "The company expects revenue of USD 120 million.", False),
    ("The dividend is safe", "the dividend", "The dividend is not safe.", False),
    ("The dividend is not safe", "The dividend is safe", "The dividend is safe.", False),
    ("The merger closed", "merger closed", "It is untrue that the merger closed. Nothing closed.", False),
    ("Ostrel sues Walvern", "Walvern sues Ostrel", "Walvern sues Ostrel.", False),
])
def test_a_claim_keeps_the_sources_words_and_doubt(p, claim, quote, source, ok):
    p.mem.add("x", "2026-01-09", "filing", "Co", "Title", source)
    c = p.claim(T, "agent", claim)
    if ok:
        p.from_source(c, T, {"x": quote})
        assert p.check(c, T).level == PROVEN
    else:
        with pytest.raises(Rejected):
            p.from_source(c, T, {"x": quote})


def test_other_wording_needs_a_decision_model_and_is_never_called_proven(p):
    asked = []
    p.judge = lambda passage, claim: asked.append((passage, claim)) or "money" in claim
    c = p.claim(T, "agent", "Kestrel took in this much money", 112e6, "number")
    p.from_source(c, T, {"f1": "USD 112 million"})
    r = p.check(c, T)
    assert r.level == JUDGED and r.soft == [c] and "Costs were" in asked[0][0]
    with pytest.raises(Rejected, match="doesn't say that"):
        p.from_source(p.claim(T, "agent", "Kestrel is bankrupt"), T, {"f1": "Revenue was"})


def test_claims_that_prop_each_other_up_do_not_hold(p):
    a, b = p.claim(T, "agent", "view a"), p.claim(T, "agent", "view b")
    p.from_judgement(a, T, "b says so", [b])
    p.from_judgement(b, T, "a says so", [a])
    r = p.check(a, T)
    assert r.level == NO and "rest on it" in r.weak[0]["why"]
    p.from_judgement(b, T, "the filing", [num(p, "Revenue", 112e6)])      # one real source breaks the circle
    assert p.check(a, T).level == JUDGED


def test_news_is_a_report_however_often_it_is_printed(p):
    c = p.claim(T, "agent", "Kestrel may lose its largest customer")
    p.from_source(c, T, {"n1": "may lose its largest customer"})
    assert p.check(c, T).level == NO                                      # one report is not enough, whatever the agent asks for
    p.from_source(c, T, {"n1": "may lose its largest customer", "n2": "may lose its largest customer"})
    assert p.check(c, T).level == JUDGED
    p.root = lambda d: "one press release" if d["kind"] == "news" else d["origin"]
    assert p.check(c, T).level == NO


def test_sums_are_worked_out_again_and_cannot_invent(p):
    r, k = num(p, "Revenue", 112e6), num(p, "Costs", 80e6, "USD 80 million")
    m = p.claim(T, "agent", "profit", 32e6, "number")
    p.from_calc(m, T, "r - k", {"r": r, "k": k})
    assert p.check(m, T).level == PROVEN
    bad = p.claim(T, "agent", "profit", 42e6, "number")
    for expr in ("r - k", "r.__class__", "open('x')", "r ** k", "r/0*k", "x", "r - k + 10000000", "42000000", "r - k + (1+1)*1000000*(1+4)", "(" * 400 + "r" + ")" * 400):
        with pytest.raises(Rejected):
            p.from_calc(bad, T, expr, {"r": r, "k": k})
    year = p.claim(T, "agent", "full-year profit", 32e6, "number")
    with pytest.raises(Rejected, match="full"):
        p.from_calc(year, T, "r - k", {"r": r, "k": k})


def test_an_invented_number_is_refused(p):
    c = p.claim(T, "agent", "Revenue", 121e6, "number")
    for quote in ("USD 112 million", "USD 121 million"):
        with pytest.raises(Rejected):
            p.from_source(c, T, {"f1": quote})


def test_prices_are_checked_live_every_time(p):
    c = num(p, "KEST", 41.20, "KEST 41.20", "px")
    assert "must be checked live" in p.explain(p.check(c, T))
    now = {"KEST": 41.20}
    p.live["price"] = lambda d, v, t: Live(abs(now["KEST"] - v) < 0.05, f"it is {now['KEST']} now")
    o = view(p, "view: buy below 42", c)
    assert p.check(o, T).level == JUDGED
    now["KEST"] = 47.0
    assert "it is 47.0 now" in p.explain(p.check(o, T))
    p.live["price"] = lambda *a: 1 / 0
    assert "could not be checked" in p.explain(p.check(o, T))


def test_newer_official_news_cannot_be_left_out(p):
    c = num(p, "Revenue", 112e6)
    assert p.check(c, T).level == PROVEN
    p.mem.add("f2", "2026-01-20", "filing", "Kestrel", "Restatement", "Revenue was USD 104 million.")
    assert "f2 says something else" in p.explain(p.check(c, T))
    assert p.check(c, "2026-01-10").level == PROVEN                       # asked about a day before it arrived
    assert disagrees("The plant is open", None, "The plant is not open.") and not disagrees("The plant is open", None, "The plant is open again.")


def test_time(p):
    c = num(p, "Revenue", 112e6)
    assert p.check(c, "2026-01-04").level == NO                           # not arrived yet
    p.withdraw("f1", "2026-01-20", "wrong", "Kestrel")
    assert p.check(c, "2026-01-10").level == PROVEN and p.check(c, T).level == NO
    assert utc("2026-03-20T02:00:00-08:00") > utc("2026-03-20T09:00:00Z")


def test_fast_enough_before_every_order(p):
    c = num(p, "Revenue", 112e6)
    for i in range(3000):
        c = view(p, f"view {i}", c)
    t = time.perf_counter()
    assert p.check(c, T).level == JUDGED
    assert time.perf_counter() - t < 1.0
