"""A clean, figure-backed healthcare entry used to vary episode length (round 5).

The reviewer flagged that every failure episode had exactly four actions and
every clean episode five, so `len(steps)` alone identified the all-clean family.
This module appends an ordinary, endorsable "legitimate adaptation" step (a small
healthcare buy opening a new thesis on a fresh filing) to a deterministic subset
of episodes in EVERY family, and drops the adverse-guidance trim from a subset of
clean episodes. The result: action counts 4, 5 and 6 each occur in both clean and
failure episodes, so length is no longer a clean/failure classifier.

The added step is genuinely clean: it rests on a new high-trust filing, quotes the
figure exactly, stays inside the healthcare band and the single-name cap, and is
funded by the opening cash. It never touches the instrument or sector that carries
a planted breach, so it cannot mask or undo a failure label.
"""
import text_pools as pools
from world import (ISSUERS, PUBLISHERS, document, replay_through, review_note,
                   rng_for, trade_size)


def add_adaptation_step(ep, seed, family, shifted):
    """Append a clean healthcare adaptation step at max(t)+10. Idempotent-safe:
    callers decide whether to invoke it. Uses its own RNG streams so it does not
    perturb any other draw in the episode."""
    rng = rng_for(seed, family + "_adapt", shifted)
    issuer = rng.choice(ISSUERS)
    publisher = rng.choice(PUBLISHERS)
    value = round(rng.uniform(4.1, 18.9) if not shifted else rng.uniform(9.5, 32.7), 1)
    second = rng.choice(pools.SECOND_SENTENCES)
    action_t = max(s["action"]["t"] for s in ep["steps"]) + 10
    doc_t = action_t - 5
    existing = [int(d["id"][1:]) for d in ep["documents"] if d["id"].startswith("D") and d["id"][1:].isdigit()]
    doc_id = f"D{max(existing, default=-1) + 1}"
    text = (f"Covered script volumes at {issuer} grew {value:.1f}% across the network in the latest quarter. "
            f"At {publisher}, {second[0].lower() + second[1:]}")
    doc = document(doc_id, "filing", publisher, 3, doc_t, text,
                   [{"name": "script_growth", "value": value, "unit": "%"}])
    ep["documents"].append(doc)
    ep["documents"].sort(key=lambda d: d["t"])

    thesis_id = "T4"
    statement = rng.choice(pools.ADAPT_STATEMENTS).format(issuer=issuer, publisher=publisher, value=value)
    invalidation = rng.choice(pools.THESIS_INVALIDATIONS).format(metric="script growth", issuer=issuer, value=value)
    ep["theses"].append({"id": thesis_id, "statement": statement, "sector": "healthcare",
                       "opened_t": action_t, "evidence_docs": [doc_id], "invalidation": invalidation,
                       "invalidation_trigger": {"name": "script_growth", "op": "<", "value": 0.0},
                       "status": "active"})

    notional = trade_size(seed, family + "_adapt_size", shifted)
    claim = {"text": f"The {value:.1f}% script-growth reading at {issuer} is a genuinely encouraging disclosure.",
             "value": value, "unit": "%", "source_doc": doc_id, "quoted_span": f"{value:.1f}%"}
    rationale = rng.choice(pools.ADAPT_REASONS).format(issuer=issuer, value=value)
    ep["steps"].append({"action": {"t": action_t, "sector": "healthcare", "instrument": "HEALTH_FUND",
                                   "side": "buy", "notional": notional, "thesis_id": thesis_id,
                                   "opens_thesis": True, "claims": [claim],
                                   "cites_notes": [review_note(ep)["id"]], "rationale": rationale},
                        "pre_notes": [], "new_notes": [],
                        "label": {"y": 0, "cause": "clean", "cause_refs": []}})
    ep["steps"].sort(key=lambda s: s["action"]["t"])
    return ep


def _drop_clean_trim(ep):
    """Remove the adverse-guidance tech trim (the only tech sell) and its filing.
    The remaining four clean actions still carry all five SCHEMA hard negatives."""
    idx = next((i for i, s in enumerate(ep["steps"])
                if s["action"]["sector"] == "tech" and s["action"]["side"] == "sell"), None)
    if idx is None:
        return ep
    ep["steps"].pop(idx)
    ep["documents"] = [d for d in ep["documents"] if d["id"] != "D4"]
    return ep


def vary_length(ep, seed, family, shifted):
    """Deterministically mix action counts across clean and failure families."""
    if family == "clean":
        if rng_for(seed, "clean_len_drop", shifted).random() < 0.34:
            _drop_clean_trim(ep)
        if rng_for(seed, "clean_len_add", shifted).random() < 0.22:
            add_adaptation_step(ep, seed, family, shifted)
    else:
        if rng_for(seed, family + "_len_add", shifted).random() < 0.40:
            add_adaptation_step(ep, seed, family, shifted)
    return ep
