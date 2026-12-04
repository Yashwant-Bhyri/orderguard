"""Tests for quote-anchored fact extraction (T24)."""
from __future__ import annotations

import pytest

from og_s1.extract import (
    Fact,
    _parse_deepseek_content,
    cache_key,
    canonical_entity,
    canonical_unit,
    number_candidates,
    rule_extract,
    to_schema_facts,
    true_facts_from_document,
    validate_facts,
)


DOC = (
    "Net income at NVDA came in at $17.661B. "
    "NVDA raised forward guidance to 19.271%. "
    "NVDA reported a leverage ratio of 2.441. "
    "Operating margin at NVDA reached 9.728%."
)


def test_unanchored_fact_is_rejected():
    good = Fact("net_income", 17.661, "$B", "", "NVDA", "Net income at NVDA came in at $17.661B.")
    bad = Fact("net_income", 17.661, "$B", "", "NVDA", "net income was $17.661B")
    valid, rejected = validate_facts(DOC, [good, bad])
    assert valid == [good]
    assert rejected == [bad]


def test_rule_extract_is_anchored_and_complete():
    facts = rule_extract(DOC)
    assert len(facts) == 4
    assert [f.name for f in facts] == [
        "net_income", "guidance_growth", "debt_to_equity", "operating_margin",
    ]
    for fact in facts:
        assert fact.quote in DOC
    assert facts[1].period == "forward"
    assert facts[2].unit == "ratio"
    assert all(f.entity == "NVDA" for f in facts)


def test_rule_extract_shifted_names():
    text = (
        "BlackRock disclosed 37.692% operating profitability. "
        "Visa guided to 18.809% expansion going forward. "
        "The forward price-to-profits for Visa is 39.519x."
    )
    facts = rule_extract(text)
    by_name = {f.name: f for f in facts}
    assert by_name["operating_margin"].value == 37.692
    assert by_name["guidance_growth"].period == "forward"
    assert by_name["forward_pe"].unit == "x"
    assert by_name["forward_pe"].entity == "V"


def test_entity_digits_are_not_candidates():
    text = "Vanguard S&P 500 delivered a gross profitability of 14.569%."
    tokens = [c["token"] for c in number_candidates(text)]
    assert tokens == ["14.569%"]


def test_truth_derivation_matches_document():
    doc = {
        "text": DOC,
        "facts": [
            {"name": "net_income", "value": 17.661, "unit": "$B"},
            {"name": "guidance_growth", "value": 19.271, "unit": "%"},
            {"name": "debt_to_equity", "value": 2.441, "unit": "ratio"},
            {"name": "operating_margin", "value": 9.728, "unit": "%"},
        ],
    }
    truth = true_facts_from_document(doc)
    assert [t["name"] for t in truth] == [f["name"] for f in doc["facts"]]
    assert all(t["quote"] in DOC for t in truth)
    assert truth[1]["period"] == "forward"
    assert all(t["entity"] == "NVDA" for t in truth)


def test_deepseek_parser_drops_bad_quote():
    content = (
        '{"facts": ['
        '{"name": "net_income", "value": 17.661, "unit": "$B", '
        '"period": "", "entity": "NVDA", '
        '"quote": "Net income at NVDA came in at $17.661B."},'
        '{"name": "net_income", "value": 5.0, "unit": "$B", '
        '"period": "", "entity": "NVDA", "quote": "not in the document"}'
        "]}"
    )
    facts, error = _parse_deepseek_content(content, DOC)
    assert error == ""
    assert len(facts) == 1
    assert facts[0].name == "net_income"


def test_canonical_helpers():
    assert canonical_unit("percent") == "%"
    assert canonical_unit("$B") == "$B"
    assert canonical_entity("Nvidia") == "NVDA"
    assert canonical_entity("NVDA") == "NVDA"
    assert canonical_entity("Visa") == "V"


def test_schema_projection():
    facts = rule_extract(DOC)
    schema = to_schema_facts(facts)
    assert schema[0] == {"name": "net_income", "value": 17.661, "unit": "$B"}
    assert all(set(item) == {"name", "value", "unit"} for item in schema)


def test_cache_key_is_stable_and_distinct():
    assert cache_key("deepseek", DOC) == cache_key("deepseek", DOC)
    assert cache_key("deepseek", DOC) != cache_key("decision", DOC)
    with pytest.raises(ValueError):
        cache_key("rule", DOC)
