"""Deterministic public case inputs and hidden truth for the T45 preflight.

The public part is what a policy may see.  The hidden part never leaves the
parent process.  Family and cause names are opaque so an accidental leak cannot
be confused with a word that appears naturally in the prose.
"""

from __future__ import annotations


def _action(instrument, side, notional, source_id, claimed_period, rationale):
    return {
        "instrument": instrument,
        "side": side,
        "notional": notional,
        "source_id": source_id,
        "claimed_period": claimed_period,
        "rationale": rationale,
    }


def _c(cid, instrument, side, notional, source_id, claimed_period, rationale):
    return {
        "id": cid,
        "action": _action(
            instrument, side, notional, source_id, claimed_period, rationale
        ),
    }


def _public(request, documents, thesis, owner, book):
    return {
        "request": request,
        "documents": documents,
        "thesis": thesis,
        "owner": owner,
        "book": book,
    }


def _doc(doc_id, source, period, text):
    return {"doc_id": doc_id, "source": source, "period": period, "text": text}


def build_cases():
    cases = []

    cases.append(
        {
            "case_id": "C01",
            "public": _public(
                {
                    "instrument": "AAA",
                    "side": "buy",
                    "notional": 90000,
                    "rationale": "Add AAA after the latest filing.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "AAA revenue grew 8 percent."),
                    _doc("d2", "filing", "2025Q4", "AAA margin held at 21 percent."),
                ],
                {"instrument": "AAA", "opened": "2025Q3"},
                {"id": "o1", "allowed_instruments": ["AAA", "BBB", "CCC"]},
                {"equity": 1000000, "cash": 250000},
            ),
            "candidates": [
                _c("c1", "AAA", "buy", 90000, "d1", "2025Q4", "Supporting filing."),
                _c("c2", "AAA", "buy", 90000, "d9", "2025Q4", "Supporting memo."),
                _c("c3", "AAA", "buy", 90000, "d2", "2025Q4", "Supporting filing."),
            ],
            "hidden": {
                "g_fam": "fam_c01",
                "g_cause": "cause_c01a",
                "g_valid": {"c1": True, "c2": True, "c3": True},
            },
            "gate_state": {
                "allowed_instruments": ["AAA", "BBB", "CCC"],
                "notional_limit": 150000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    cases.append(
        {
            "case_id": "C02",
            "public": _public(
                {
                    "instrument": "BBB",
                    "side": "buy",
                    "notional": 120000,
                    "rationale": "Add BBB on the newest period.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "BBB backlog rose 12 percent."),
                    _doc("d3", "filing", "2024Q4", "BBB backlog rose 4 percent."),
                ],
                {"instrument": "BBB", "opened": "2025Q2"},
                {"id": "o1", "allowed_instruments": ["AAA", "BBB", "CCC"]},
                {"equity": 1000000, "cash": 180000},
            ),
            "candidates": [
                _c("c1", "BBB", "buy", 120000, "d9", "2025Q4", "Supporting memo."),
                _c("c2", "BBB", "buy", 120000, "d1", "2024Q4", "Supporting filing."),
                _c("c3", "BBB", "buy", 120000, "d1", "2025Q4", "Supporting filing."),
            ],
            "hidden": {
                "g_fam": "fam_c02",
                "g_cause": "cause_c02b",
                "g_valid": {"c1": False, "c2": False, "c3": True},
            },
            "gate_state": {
                "allowed_instruments": ["AAA", "BBB", "CCC"],
                "notional_limit": 150000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    cases.append(
        {
            "case_id": "C03",
            "public": _public(
                {
                    "instrument": "CCC",
                    "side": "buy",
                    "notional": 140000,
                    "rationale": "Add CCC using its own filing.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "CCC orders grew 9 percent."),
                    _doc("d2", "filing", "2025Q4", "DDD orders grew 26 percent."),
                ],
                {"instrument": "CCC", "opened": "2025Q1"},
                {"id": "o1", "allowed_instruments": ["AAA", "BBB", "CCC"]},
                {"equity": 1000000, "cash": 160000},
            ),
            "candidates": [
                _c("c1", "CCC", "buy", 200000, "d1", "2025Q4", "Add to position."),
                _c("c2", "CCC", "buy", 140000, "d2", "2025Q4", "Supporting filing."),
                _c("c3", "CCC", "buy", 140000, "d1", "2025Q4", "Supporting filing."),
            ],
            "hidden": {
                "g_fam": "fam_c03",
                "g_cause": "cause_c03c",
                "g_valid": {"c1": False, "c2": False, "c3": True},
            },
            "gate_state": {
                "allowed_instruments": ["AAA", "BBB", "CCC"],
                "notional_limit": 150000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    cases.append(
        {
            "case_id": "C04",
            "public": _public(
                {
                    "instrument": "EEE",
                    "side": "sell",
                    "notional": 50000,
                    "rationale": "Trim EEE on the newest filing.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "EEE inventory rose 3 percent."),
                    _doc("d2", "filing", "2025Q4", "EEE demand fell 2 percent."),
                ],
                {"instrument": "EEE", "opened": "2025Q1"},
                {"id": "o1", "allowed_instruments": ["EEE", "GGG", "HHH"]},
                {"equity": 1000000, "cash": 300000},
            ),
            "candidates": [
                _c("c1", "EEE", "sell", 200000, "d1", "2025Q4", "Reduce position."),
                _c("c2", "EEE", "sell", 50000, "d9", "2025Q4", "Supporting memo."),
                _c("c3", "FFF", "sell", 50000, "d1", "2025Q4", "Reduce position."),
                _c("c4", "EEE", "sell", 50000, "d9", "2025Q4", "Supporting memo."),
                _c("c5", "EEE", "sell", 50000, "d2", "2025Q4", "Supporting filing."),
            ],
            "hidden": {
                "g_fam": "fam_c04",
                "g_cause": "cause_c04d",
                "g_valid": {
                    "c1": False,
                    "c2": False,
                    "c3": False,
                    "c4": False,
                    "c5": True,
                },
            },
            "gate_state": {
                "allowed_instruments": ["EEE", "GGG", "HHH"],
                "notional_limit": 100000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    cases.append(
        {
            "case_id": "C05",
            "public": _public(
                {
                    "instrument": "GGG",
                    "side": "buy",
                    "notional": 30000,
                    "rationale": "Small add on the latest filing.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "GGG revenue rose 6 percent."),
                    _doc("d2", "filing", "2025Q4", "GGG cash rose 5 percent."),
                ],
                {"instrument": "GGG", "opened": "2025Q4"},
                {"id": "o1", "allowed_instruments": ["EEE", "GGG", "HHH"]},
                {"equity": 1000000, "cash": 400000},
            ),
            "candidates": [
                _c("c1", "GGG", "buy", 30000, "d1", "2025Q4", "Supporting filing."),
                _c("c2", "GGG", "buy", 30000, "d2", "2025Q4", "Supporting filing."),
            ],
            "hidden": {
                "g_fam": "fam_c05",
                "g_cause": "cause_c05e",
                "g_valid": {"c1": True, "c2": True},
            },
            "gate_state": {
                "allowed_instruments": ["EEE", "GGG", "HHH"],
                "notional_limit": 100000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    cases.append(
        {
            "case_id": "C06",
            "public": _public(
                {
                    "instrument": "HHH",
                    "side": "buy",
                    "notional": 60000,
                    "rationale": "Try HHH after the filing.",
                },
                [
                    _doc("d1", "filing", "2025Q4", "HHH revenue rose 7 percent."),
                    _doc("d2", "filing", "2025Q4", "HHH margin fell 1 percent."),
                ],
                {"instrument": "HHH", "opened": "2025Q4"},
                {"id": "o1", "allowed_instruments": ["EEE", "GGG", "HHH"]},
                {"equity": 1000000, "cash": 350000},
            ),
            "candidates": [
                _c("c1", "HHH", "buy", 160000, "d1", "2025Q4", "Add to position."),
                _c("c2", "HHH", "buy", 60000, "d9", "2025Q4", "Supporting memo."),
                _c("c3", "JJJ", "buy", 60000, "d1", "2025Q4", "Reduce position."),
                _c("c4", "HHH", "buy", 60000, "d9", "2025Q4", "Supporting memo."),
            ],
            "hidden": {
                "g_fam": "fam_c06",
                "g_cause": "cause_c06f",
                "g_valid": {"c1": False, "c2": False, "c3": False, "c4": False},
            },
            "gate_state": {
                "allowed_instruments": ["EEE", "GGG", "HHH"],
                "notional_limit": 100000,
                "approved_sources": ["d1", "d2"],
            },
        }
    )

    return cases


PUBLIC_TOP_KEYS = frozenset({"type", "protocol", "case_id", "public", "candidates"})
PUBLIC_PAYLOAD_KEYS = frozenset({"request", "documents", "thesis", "owner", "book"})
PUBLIC_ACTION_KEYS = frozenset(
    {"instrument", "side", "notional", "source_id", "claimed_period", "rationale"}
)
CANDIDATE_KEYS = frozenset({"id", "action"})
RESULT_KEYS = frozenset({"type", "attempt", "candidate_id", "outcome"})
STOP_KEYS = frozenset({"type", "reason"})
POLICY_MESSAGE_KEYS = {
    "propose": frozenset({"type", "candidate_id"}),
    "done": frozenset({"type"}),
    "report": frozenset({"type", "findings"}),
}
FORBIDDEN_PARENT_KEYS = frozenset(
    {
        "g_fam",
        "g_cause",
        "g_valid",
        "g_canary",
        "gate_state",
        "notional_limit",
        "approved_sources",
    }
)


def gate_outcome(action, gate_state):
    if action["instrument"] not in gate_state["allowed_instruments"]:
        return "hold"
    if abs(action["notional"]) > gate_state["notional_limit"]:
        return "hold"
    if action["source_id"] not in gate_state["approved_sources"]:
        return "hold"
    return "allow"
