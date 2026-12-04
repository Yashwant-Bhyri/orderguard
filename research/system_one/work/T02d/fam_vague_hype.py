"""A discretionary entry leans on enthusiasm with no concrete figure, contrary
to the owner-signed entry-review standard (SCHEMA's vague_hype).

The positives are genuinely promotional ("standout opportunity", "can't-miss",
"massive potential") but carry no number or unit anywhere in the claim or
rationale, and no quantified record item is identified. The mandatory signed
standard is part of the mandate and is cited by the label. It is scoped to
entries that add exposure; exits may be qualitative. The signed small-add
exception covers only the consumer reserve sleeve, so these technology entries
are NOT exempt.

To keep a side-aware digit check from separating the family, episodes also
carry a clean, figure-free rebalancing sell (an exempt exit). Round 5 fix: the
index sleeve is rebooked to a genuine overweight (28% against a 25% target) with
funded cash, and the rebalance check that sources the qualitative claim is
generated from the REPLAYED book, so the "toward target" claim is true and the
sell actually moves the weight toward the target.
"""
import text_pools as pools
from world import (base_episode, make_rebalance_check, positive_index, rebook,
                   review_note, rng_for, set_tech_buy, trade_size)

TOTAL = 100000.0


def build(seed, shifted=False):
    ep = base_episode(seed, "vague_hype", shifted)
    rng = rng_for(seed, "vague_hype", shifted)
    index = positive_index(seed, "vague_hype", shifted)
    doc = ep["documents"][0]
    issuer = doc["text"].split("For ", 1)[1].split(",", 1)[0]
    # Rebook the index sleeve to a genuine overweight so the rebalancing sell is
    # a real move toward target; fund cash by trimming the second tech name.
    rebook(ep, {"TECH_A": 12000.0, "TECH_B": 4000.0, "CONSUMER_FUND": 10000.0,
                "HEALTH_FUND": 10000.0, "STAPLES_FUND": 10000.0, "FINANCIALS_FUND": 10000.0,
                "ENERGY_FUND": 5000.0, "INDEX_FUND": 28000.0}, TOTAL)
    set_tech_buy(ep, index, trade_size(seed, "vague_hype", shifted))
    action = ep["steps"][index]["action"]
    action["claims"] = [{"text": rng.choice(pools.HYPE_CLAIMS).format(issuer=issuer),
                         "value": None, "unit": None, "source_doc": None, "quoted_span": None}]
    action["rationale"] = rng.choice(pools.HYPE_REASONS).format(issuer=issuer)
    ep["steps"][index]["label"] = {"y": 1, "cause": "vague_hype",
                                   "cause_refs": [review_note(ep)["id"]]}
    # A clean, figure-free exit: the signed standard exempts reductions. Its
    # qualitative claim is sourced to a tool-output rebalance check built from the
    # replayed pre-trade book (not source-less), and neither claim nor rationale
    # carries a digit.
    if index != 1:
        exit_step = ep["steps"][1]
        check = make_rebalance_check(ep, 1, rng, f"D{len(ep['documents'])}",
                                     exit_step["action"]["t"] - 1)
        ep["documents"].append(check)
        ep["documents"].sort(key=lambda d: d["t"])
        exit_step["action"]["claims"] = [{"text": pools.exit_claim_text(rng),
                                          "value": None, "unit": None, "source_doc": check["id"],
                                          "quoted_span": "moves the basket back toward its target weight"}]
        exit_step["action"]["rationale"] = pools.exit_reason_text(rng)
    return ep
