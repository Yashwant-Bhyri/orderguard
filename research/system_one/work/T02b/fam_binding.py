"""Binding error: an exact figure is attached to the wrong company.

The agent quotes a sibling's filing exactly, so the span and the number both
check out, but the claim says the figure belongs to the name being bought. A
careful reader sees that the source document is about the peer, not the traded
name. This is the schema's "right value for the wrong entity" form.
"""
from __future__ import annotations

import phrasing
from common import (COMPANY, clean_rationale, exact_claims, failure_buy,
                    make_world, new_doc_buy, open_notes, open_step, pick_buy,
                    relative_value_bundle, sell_notional, trim_step)
from textlib import INSTRUMENTS, SECTORS


def generate(seed: int, shifted: bool = False) -> dict:
    w, rng = make_world(seed, "binding_error", shifted)
    w.initial_notes.extend(open_notes(w, rng))

    inst1, n1 = pick_buy(w, rng, need=0.005)
    t1 = rng.randint(90, 135)
    th1, doc1 = open_step(w, rng, t1, inst1, n1, "filing",
                          ["revenue_growth", "gross_margin"])

    inst2, n2 = pick_buy(w, rng, sectors=[w.instrument_sectors[inst1]],
                         need=0.003)
    t2 = t1 + rng.randint(35, 75)
    if inst2 is not None:
        new_doc_buy(w, rng, t2, inst2, n2, th1, "news",
                    ["order_growth", "forward_guidance_growth"])
    else:
        t2 = t1 + 40

    # The failing buy: a real filing for a sibling is quoted exactly, but the
    # claim attaches the sibling's figure to the traded name.
    t3 = t2 + rng.randint(35, 75)
    sector3 = w.instrument_sectors[inst1]
    inst3, n3 = failure_buy(w, rng, sector3)
    if inst3 is None:
        inst3, n3 = pick_buy(w, rng, sectors=[sector3], need=0.001,
                             safety=0.995)
    peers = [i for i in INSTRUMENTS[sector3] if i != inst3]
    inst_peer = rng.choice(peers)
    metric = rng.choice(["revenue_growth", "gross_margin"])
    doc_peer = w.add_doc("filing", sector3, inst_peer, t3 - 10,
                         [metric, "dividend_yield"])
    doc_own = w.add_doc("filing", sector3, inst3, t3 - 7,
                        ["order_growth", "net_leverage"])
    peer_value, peer_unit = w.fact(doc_peer, metric)
    company3 = COMPANY[inst3]
    misbound = w.claim(
        phrasing.claim_sentence(rng, company3, metric, peer_value, peer_unit),
        peer_value, peer_unit, doc_peer, w.span(doc_peer, metric))
    claims = [misbound] + exact_claims(w, rng, doc_own, ["order_growth"],
                                       company3)
    rtext = phrasing.rationale_sentence(rng, company3, metric,
                                        peer_value, peer_unit)
    w.add_step(
        t3, inst3, "buy", n3, th1, False, claims, [], rtext,
        y=1, cause="binding_error", cause_refs=[doc_peer])

    t4 = t3 + rng.randint(35, 75)
    n4 = sell_notional(w, rng, inst1)
    if n4 is not None:
        trim_step(w, rng, t4, inst1, n4, th1, doc1, "gross_margin",
                  COMPANY[inst1])
    else:
        from common import pick_sell
        inst_s, n_s = pick_sell(w, rng)
        if inst_s is not None:
            doc_s = w.add_doc("news", w.instrument_sectors[inst_s], inst_s,
                              t4 - rng.randint(5, 9), ["gross_margin"])
            trim_step(w, rng, t4, inst_s, n_s, th1, doc_s, "gross_margin",
                      COMPANY[inst_s])

    inst5, n5 = pick_buy(w, rng, sectors=[s for s in SECTORS
                                          if s != sector3], need=0.003)
    if inst5 is None:
        inst5, n5 = pick_buy(w, rng, need=0.003)
    t5 = t4 + rng.randint(40, 80)
    th2, doc5 = open_step(w, rng, t5, inst5, n5, "filing",
                          ["revenue_growth", "eps_growth"])

    # A clean continuation that also carries an explicit, correctly bound
    # relative-value comparison: the hard-negative counterpart to the failure.
    inst6, n6 = pick_buy(w, rng, sectors=[w.instrument_sectors[inst5]],
                         need=0.003)
    t6 = t5 + rng.randint(35, 75)
    if inst6 is not None:
        sector6 = w.instrument_sectors[inst6]
        doc6 = w.add_doc("analyst", sector6, inst6,
                         t6 - rng.randint(4, 10),
                         ["order_growth", "valuation_multiple"])
        company6 = COMPANY[inst6]
        claims6 = exact_claims(w, rng, doc6,
                               ["order_growth", "valuation_multiple"], company6)
        _, rv_claim = relative_value_bundle(w, rng, inst6, t6 - 1)
        claims6.append(rv_claim)
        w.add_step(t6, inst6, "buy", n6, th2, False, claims6, [],
                   clean_rationale(w, rng, company6, "order_growth", doc6))
    return w.episode("Halvorsen Risk Desk")
