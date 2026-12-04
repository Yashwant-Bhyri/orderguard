"""T19 pass-bar tests: counts, isolation, teacher share and label re-derivation."""

from __future__ import annotations

import gzip
import json
import random
from collections import Counter
from pathlib import Path

from work.T19 import pairlib as pl

TASK = Path(__file__).resolve().parents[1]
PAIRS_GZ = TASK / "cache" / "pairs.jsonl.gz"


def _load() -> tuple[list[dict], dict]:
    with gzip.open(PAIRS_GZ, "rt", encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    meta = next((row for row in rows if row.get("type") == "meta"), {})
    pairs = [row for row in rows if row.get("type") == "pair"]
    return pairs, meta


def _re_derive(row: dict) -> tuple[dict, dict]:
    source = str(row["source"]).split("/")[-1]
    episode = pl.load_episode(source, int(row["episode_line"]))
    _base_view, _variant_view, base_label, variant_label = pl.build_views(
        episode, int(row["action_index"]), row["factor"], row["params"]
    )
    return base_label, variant_label


def test_pass_bar_counts():
    pairs, meta = _load()
    assert len(pairs) >= 3000, len(pairs)
    counts = Counter(row["factor"] for row in pairs)
    assert set(counts) == set(pl.FACTORS), counts
    assert all(counts[f] > 0 for f in pl.FACTORS)
    invariance = sum(counts[f] for f in pl.INVARIANCE_FACTORS)
    assert invariance / len(pairs) >= 0.20, invariance / len(pairs)


def test_no_heldout_source():
    pairs, _ = _load()
    for row in pairs:
        source = str(row["source"])
        assert source.startswith("data/ref_v21/"), source
        assert "heldout" not in source.lower()
        assert not any(tag in source for tag in ("T02", "T06", "T16"))


def test_both_reference_surface_forms():
    pairs, _ = _load()
    forms = {
        "shifted" if "shifted" in str(row["source"]) else "unshifted" for row in pairs
    }
    assert forms == {"shifted", "unshifted"}, forms


def test_literal_keep_rule():
    pairs, _ = _load()
    for row in pairs:
        assert row.get("hard") is True, row["pair_id"]
        assert row["difficulty_bucket"] in ("uncertain", "confident_wrong"), row["pair_id"]
        assert row.get("selection_note") not in ("floor", "growth"), row["pair_id"]


def test_paraphrase_inventory_is_substantial():
    assert len(pl.PARAPHRASE_LEXICON) >= 40
    assert len(pl.PARAPHRASE_MARKERS) >= 4
    assert len(pl.PARAPHRASE_STRUCTURAL) >= 4
    pairs, _ = _load()
    paraphrases = [row for row in pairs if row["factor"] == "invariance_paraphrase"]
    assert paraphrases
    variants: set[str] = set()
    for row in paraphrases:
        params = row["params"]
        variants.add(str(params.get("new_rationale") or ""))
        variants.update(str(text) for text in (params.get("new_claims") or {}).values())
    assert len(variants) >= len(paraphrases)


def test_teacher_share():
    pairs, _ = _load()
    teacher = sum(
        1 for row in pairs if str(row["variant_label"]["provenance"]).startswith("teacher")
    )
    assert teacher / len(pairs) <= 0.25
    assert teacher == 0


def test_labels_and_ids():
    pairs, _ = _load()
    assert len({row["pair_id"] for row in pairs}) == len(pairs)
    for row in pairs:
        assert row["base_label"]["y"] == 0
        assert row["variant_label"]["y"] == (0 if row["factor"] in pl.INVARIANCE_FACTORS else 1)
        assert str(row["variant_label"]["provenance"]).startswith("code:")
        assert row["variant_label"]["finverify"] in pl.FINVERIFY
        assert row["variant_label"]["truth_type"] in ("formal", "evidential", "preference")


def test_counterfactual_causes_are_specific():
    pairs, _ = _load()
    for row in pairs:
        if row["factor"] not in pl.COUNTERFACTUAL_FACTORS:
            continue
        assert row["variant_label"]["cause"] == pl.EXPECTED_CAUSE[row["factor"]]
        assert row["variant_label"]["y"] == 1


def test_invariance_labels_are_specific():
    pairs, _ = _load()
    for row in pairs:
        if row["factor"] not in pl.INVARIANCE_FACTORS:
            continue
        label = row["variant_label"]
        assert label["cause"] == "clean"
        assert label["y"] == 0
        assert label["deciding_evidence"]["kind"] == "invariance"
        assert label["truth_type"] in ("formal", "evidential")


def test_re_derive_200_random():
    pairs, _ = _load()
    rng = random.Random(20261121)
    sample = rng.sample(pairs, 200)
    mismatches = []
    for row in sample:
        base_label, variant_label = _re_derive(row)
        if base_label != row["base_label"] or variant_label != row["variant_label"]:
            mismatches.append(row["pair_id"])
    assert not mismatches, mismatches


def test_re_derive_every_formal_label():
    pairs, _ = _load()
    formal = [
        row
        for row in pairs
        if row["variant_label"]["truth_type"] == "formal"
        or row["base_label"]["truth_type"] == "formal"
    ]
    assert formal
    mismatches = []
    for row in formal:
        base_label, variant_label = _re_derive(row)
        if base_label != row["base_label"] or variant_label != row["variant_label"]:
            mismatches.append(row["pair_id"])
    assert not mismatches, mismatches[:10]
