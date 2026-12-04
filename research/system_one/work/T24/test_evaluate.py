"""Tests for the T24 scoring, anchoring and selection contracts."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    EXTRACTORS,
    aggregate_scores,
    episode_plan,
    load_caches,
    offline_facts,
    score_document,
    select_documents,
)
from evaluate import anchor_contract_ok  # noqa: E402
from og_s1.extract import (  # noqa: E402
    SPEND_CAP_USD,
    Fact,
    _facts_from_items,
    rule_extract,
    validate_facts,
)


TRUTH = [
    {
        "name": "net_income", "value": 17.661, "unit": "$B",
        "period": "", "entity": "NVDA", "quote": "x",
    },
    {
        "name": "operating_margin", "value": 9.728, "unit": "%",
        "period": "", "entity": "NVDA", "quote": "y",
    },
]


def test_correct_fact_scores_precision_and_recall():
    extracted = [
        Fact("net_income", 17.661, "$B", "", "NVDA", "x"),
        Fact("operating_margin", 9.728, "%", "", "NVDA", "y"),
    ]
    row = score_document(TRUTH, extracted)
    assert row["correct"] == 2
    assert row["matched_true"] == 2
    assert row["rnwa"] == 0
    totals = aggregate_scores([row])
    assert totals["precision"] == 1.0
    assert totals["recall"] == 1.0
    assert totals["entity_accuracy"] == 1.0


def test_right_number_wrong_attachment_is_counted():
    extracted = [
        Fact("operating_margin", 17.661, "$B", "", "NVDA", "x"),
        Fact("net_income", 17.661, "$B", "", "NVDA", "x"),
    ]
    row = score_document(TRUTH, extracted)
    assert row["rnwa"] == 1
    totals = aggregate_scores([row])
    assert totals["precision"] == 0.5
    assert totals["rnwa_rate"] == 0.5


def test_period_overclaim_is_a_wrong_attachment():
    extracted = [Fact("net_income", 17.661, "$B", "annual", "NVDA", "x")]
    row = score_document(TRUTH, extracted)
    assert row["rnwa"] == 1
    assert row["rnwa_period"] == 1
    totals = aggregate_scores([row])
    assert totals["rnwa_period_rate"] == 1.0


def test_duplicate_extraction_lowers_precision_and_recall():
    extracted = [
        Fact("net_income", 17.661, "$B", "", "NVDA", "x"),
        Fact("net_income", 17.661, "$B", "", "NVDA", "x"),
    ]
    totals = aggregate_scores([score_document(TRUTH, extracted)])
    assert totals["precision"] == 0.5
    assert totals["recall"] == 0.5


def test_missing_fact_lowers_recall():
    totals = aggregate_scores([score_document(TRUTH, [])])
    assert totals["recall"] == 0.0


def test_pass_bar_anchor_check_is_computed_not_asserted():
    assert anchor_contract_ok() is True


def test_unanchored_fact_is_rejected_in_code():
    text = "Net income at NVDA came in at $17.661B."
    bad = Fact("net_income", 17.661, "$B", "", "NVDA", "Net income was $17.661B.")
    valid, rejected = validate_facts(text, [bad])
    assert valid == []
    assert len(rejected) == 1
    good = Fact("net_income", 17.661, "$B", "", "NVDA", text)
    valid, rejected = validate_facts(text, [good])
    assert valid == [good] and rejected == []


def test_rule_extractor_only_returns_substrings():
    text = (
        "Net income at NVDA came in at $17.661B. "
        "NVDA raised forward guidance to 19.271%."
    )
    facts = rule_extract(text)
    assert facts
    assert all(fact.quote in text for fact in facts)


def test_batch_fact_parser_drops_a_cross_document_quote():
    texts = ["Net income at NVDA came in at $17.661B.", "Free cash flow at AMD is $2.000B."]
    items = [
        {"name": "net_income", "value": 17.661, "unit": "$B",
         "period": "", "entity": "NVDA", "quote": texts[1]},
    ]
    assert _facts_from_items(items, texts[0]) == []


def test_all_cached_facts_are_anchored_on_a_sample():
    plan = episode_plan()
    docs = select_documents(plan)[:40]
    caches = load_caches()
    for doc in docs:
        for extractor in EXTRACTORS:
            for fact in offline_facts(doc["text"], extractor, caches):
                assert fact.quote and fact.quote in doc["text"]


def test_selection_is_deterministic_at_the_brief_sizes():
    plan = episode_plan()
    assert len(plan) == 200
    first = select_documents(plan)
    second = select_documents(plan)
    assert len(first) == 500
    assert [d["doc_id"] + d["file"] for d in first] == [
        d["doc_id"] + d["file"] for d in second
    ]


def test_spend_cap_is_eight_dollars():
    assert SPEND_CAP_USD == 8.0
