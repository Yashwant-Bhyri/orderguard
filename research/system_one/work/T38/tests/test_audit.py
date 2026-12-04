from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

TASK_DIR = Path(__file__).resolve().parents[1]
if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))

import audit
import build_records
from og_s1.schema import model_view_at


@pytest.fixture(scope="module")
def records() -> list[dict]:
    if not audit.RECORDS_PATH.exists():
        built = build_records.build_all()
        audit.dump_jsonl_gz(audit.RECORDS_PATH, built)
    return audit.load_jsonl_gz(audit.RECORDS_PATH)


@pytest.fixture(scope="module")
def counterfactuals(records: list[dict]) -> list[dict]:
    if not audit.COUNTERFACTUALS_PATH.exists():
        built = [
            item
            for item in (audit.make_counterfactual(record) for record in records)
            if item is not None
        ]
        audit.dump_jsonl_gz(audit.COUNTERFACTUALS_PATH, built)
    return audit.load_jsonl_gz(audit.COUNTERFACTUALS_PATH)


def _episode_cache() -> dict[tuple[str, int], dict]:
    return {}


def _load_episode(cache: dict[tuple[str, int], dict], record: dict) -> dict:
    source = record["source"]
    filename = source["file"].split("/")[-1]
    key = (filename, int(source["episode_index"]))
    if key not in cache:
        cache[key] = build_records._episode_at(filename, int(source["episode_index"]))
    return cache[key]


def _walk_keys(value: object):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_keys(child)


def test_sample_size_and_seed_determinism(records: list[dict]) -> None:
    first = build_records.selected_episode_indices()
    second = build_records.selected_episode_indices()
    assert first == second
    assert len(first) == len(audit.FAMILY_FILES) == 9
    assert sum(len(indices) for indices in first.values()) == 27
    assert len(records) >= 100
    episodes = {
        (record["source"]["file"], record["source"]["episode_index"])
        for record in records
    }
    assert len(episodes) >= 20
    assert len(records) == len(audit.FAMILY_FILES) * audit.EPISODES_PER_FILE * len(
        audit.ACTION_INDICES
    )


def test_record_build_is_deterministic() -> None:
    first = build_records.build_all()
    second = build_records.build_all()
    assert len(first) == len(second)
    assert [audit.canonical_json(record) for record in first] == [
        audit.canonical_json(record) for record in second
    ]


def test_stored_input_is_model_view_at(records: list[dict]) -> None:
    cache: dict[tuple[str, int], dict] = {}
    for record in records:
        episode = _load_episode(cache, record)
        expected = model_view_at(episode, int(record["source"]["step_index"]))
        assert record["input_snapshot"] == expected
        assert record["input_canonical_sha256"] == audit.canonical_sha256(expected)


def test_record_round_trip(records: list[dict]) -> None:
    for record in records:
        encoded = audit.canonical_json(record)
        decoded = json.loads(encoded)
        assert audit.canonical_json(decoded) == encoded
        assert audit.canonical_sha256(decoded) == audit.canonical_sha256(record)
        assert decoded["input_canonical_sha256"] == audit.canonical_sha256(
            decoded["input_snapshot"]
        )
        assert decoded["feature_map_canonical_sha256"] == audit.canonical_sha256(
            decoded["feature_map"]
        )
        assert decoded["output_canonical_sha256"] == audit.canonical_sha256(
            decoded["outputs"]
        )


def test_required_versions_and_not_run_components(records: list[dict]) -> None:
    current = audit.version_info()
    for record in records:
        versions = record["versions"]
        assert versions == current
        for key in ("model", "reader", "rule", "calibration"):
            assert key in versions
        assert versions["reader"] == "not_run"
        assert versions["calibration"] == "not_run"
        assert versions["system_one_eval"] == "not_run"
        assert record["unexecuted_components"] == {
            "reader": "not_run",
            "calibration": "not_run",
            "system_one_eval": "not_run",
            "label_use": "not_run",
        }
        assert record["outputs"]["reader_scores"] == "not_run"
        assert record["outputs"]["calibration"] == "not_run"
        assert record["outputs"]["system_one_eval"] == "not_run"


def test_replay_reproduces_hashes_features_and_outputs(records: list[dict]) -> None:
    for record in records:
        replayed = audit.replay_record(record)
        assert replayed["input_canonical_sha256"] == record["input_canonical_sha256"]
        assert replayed["feature_map"] == record["feature_map"]
        assert (
            replayed["feature_map_canonical_sha256"]
            == record["feature_map_canonical_sha256"]
        )
        assert replayed["outputs"] == record["outputs"]
        assert (
            replayed["output_canonical_sha256"]
            == record["output_canonical_sha256"]
        )


def test_replay_reads_no_files(records: list[dict]) -> None:
    record = records[0]
    with patch("builtins.open", side_effect=AssertionError("replay read a file")):
        replayed = audit.replay_record(record)
    assert replayed["input_canonical_sha256"] == record["input_canonical_sha256"]


def test_input_has_no_future_meta_label_or_status(records: list[dict]) -> None:
    for record in records:
        snapshot = record["input_snapshot"]
        action_t = float(snapshot["action"]["t"])
        assert all(float(doc["t"]) <= action_t for doc in snapshot["documents"])
        assert all(float(note["t"]) <= action_t for note in snapshot["notes"])
        assert all(float(thesis["opened_t"]) <= action_t for thesis in snapshot["theses"])
        keys = set(_walk_keys(snapshot))
        assert "meta" not in keys
        assert "label" not in keys
        assert "status" not in keys


def test_future_mutations_do_not_change_snapshot(records: list[dict]) -> None:
    cache: dict[tuple[str, int], dict] = {}
    for record in records:
        episode = _load_episode(cache, record)
        step_index = int(record["source"]["step_index"])
        mutated, changed = audit.mutate_future(episode, step_index)
        assert changed
        mutated_view = model_view_at(mutated, step_index)
        assert mutated_view == record["input_snapshot"]
        assert (
            audit.canonical_sha256(mutated_view)
            == record["input_canonical_sha256"]
        )


def test_counterfactual_provenance(
    records: list[dict],
    counterfactuals: list[dict],
) -> None:
    by_id = {record["sample_id"]: record for record in records}
    assert len(counterfactuals) >= 100
    for counterfactual in counterfactuals:
        record = by_id[counterfactual["sample_id"]]
        signal = counterfactual["removed_signal"]
        features = dict(record["feature_map"])
        assert features[signal] == counterfactual["removed_value"]
        assert features[signal] > 0.0
        features[signal] = 0.0
        difference = [
            name
            for name in record["feature_map"]
            if record["feature_map"][name] != features[name]
        ]
        assert difference == [signal]
        assert counterfactual["versions"] == record["versions"]
        assert counterfactual["sample_id"] == record["sample_id"]
        assert counterfactual["action_identity"] == record["action_identity"]
        assert (
            counterfactual["input_canonical_sha256"]
            == record["input_canonical_sha256"]
        )
        assert counterfactual["before"] == record["outputs"]
        after = audit.prototype_score(features)
        assert counterfactual["after"] == after
        assert (
            counterfactual["after_output_canonical_sha256"]
            == audit.canonical_sha256(after)
        )
        assert counterfactual["exactly_one_signal_removed"] is True
        assert counterfactual["refit"] == "not_run"
        assert counterfactual["removed_signal_pointers"] == record["attribution"][
            "feature_pointers"
        ][signal]


def test_counterfactual_scorer_is_fixed(records: list[dict]) -> None:
    record = records[0]
    first = audit.prototype_score(dict(record["feature_map"]))
    second = audit.prototype_score(dict(record["feature_map"]))
    assert first == second
    assert first["prototype_threshold"] == 0.5
    assert audit.PROTOTYPE_VERSION == "t38-prototype-noisy-or-v1"
