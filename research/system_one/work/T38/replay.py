"""Replay the stored audit records and run one-signal counterfactuals."""

from __future__ import annotations

import json
import sys
from typing import Any

import audit
import build_records
from og_s1.schema import model_view_at


def _check_versions(record: dict[str, Any], current: dict[str, str]) -> None:
    if record["versions"] != current:
        raise RuntimeError(
            "record versions do not match the local pinned versions for "
            + record["sample_id"]
        )


def _replay(records: list[dict[str, Any]]) -> dict[str, int]:
    counts = {
        "replay_input_hash_match": 0,
        "replay_feature_map_match": 0,
        "replay_feature_map_hash_match": 0,
        "replay_output_match": 0,
        "replay_output_hash_match": 0,
    }
    for record in records:
        replayed = audit.replay_record(record)
        if replayed["input_canonical_sha256"] == record["input_canonical_sha256"]:
            counts["replay_input_hash_match"] += 1
        if replayed["feature_map"] == record["feature_map"]:
            counts["replay_feature_map_match"] += 1
        if (
            replayed["feature_map_canonical_sha256"]
            == record["feature_map_canonical_sha256"]
        ):
            counts["replay_feature_map_hash_match"] += 1
        if replayed["outputs"] == record["outputs"]:
            counts["replay_output_match"] += 1
        if (
            replayed["output_canonical_sha256"]
            == record["output_canonical_sha256"]
        ):
            counts["replay_output_hash_match"] += 1
    return counts


def _counterfactuals(
    records: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    counterfactuals: list[dict[str, Any]] = []
    counts = {
        "counterfactuals": 0,
        "counterfactuals_exactly_one_signal": 0,
        "counterfactuals_versions_preserved": 0,
        "counterfactuals_sample_identity_preserved": 0,
        "counterfactuals_before_reproduced": 0,
        "counterfactuals_after_reproduced": 0,
        "counterfactuals_after_hash_match": 0,
        "counterfactuals_outputs_changed": 0,
        "decisions_hold_original": 0,
        "decisions_hold_counterfactual": 0,
        "decision_changes": 0,
    }
    for record in records:
        if record["outputs"]["prototype_decision"] == "hold":
            counts["decisions_hold_original"] += 1
        counterfactual = audit.make_counterfactual(record)
        if counterfactual is None:
            continue
        counterfactuals.append(counterfactual)
        counts["counterfactuals"] += 1
        features = dict(record["feature_map"])
        features[counterfactual["removed_signal"]] = 0.0
        difference = [
            name
            for name in record["feature_map"]
            if record["feature_map"][name] != features[name]
        ]
        if difference == [counterfactual["removed_signal"]]:
            counts["counterfactuals_exactly_one_signal"] += 1
        if counterfactual["versions"] == record["versions"]:
            counts["counterfactuals_versions_preserved"] += 1
        if counterfactual["sample_id"] == record["sample_id"]:
            counts["counterfactuals_sample_identity_preserved"] += 1
        if counterfactual["before"] == record["outputs"]:
            counts["counterfactuals_before_reproduced"] += 1
        after = audit.prototype_score(features)
        if counterfactual["after"] == after:
            counts["counterfactuals_after_reproduced"] += 1
        if counterfactual["after_output_canonical_sha256"] == audit.canonical_sha256(
            after
        ):
            counts["counterfactuals_after_hash_match"] += 1
        if counterfactual["after"] != counterfactual["before"]:
            counts["counterfactuals_outputs_changed"] += 1
        if counterfactual["after"]["prototype_decision"] == "hold":
            counts["decisions_hold_counterfactual"] += 1
        if (
            counterfactual["before"]["prototype_decision"]
            != counterfactual["after"]["prototype_decision"]
        ):
            counts["decision_changes"] += 1
    return counterfactuals, counts


def _mutations(records: list[dict[str, Any]]) -> dict[str, int]:
    selected = build_records.selected_episode_indices()
    episodes: dict[tuple[str, int], dict[str, Any]] = {}
    checked = 0
    unchanged = 0
    for record in records:
        source = record["source"]
        filename = source["file"].split("/")[-1]
        episode_index = int(source["episode_index"])
        key = (filename, episode_index)
        if key not in episodes:
            episodes[key] = build_records._episode_at(filename, episode_index)
        if episode_index not in selected[filename]:
            raise RuntimeError("record episode is outside the selected sample")
        mutated, changed = audit.mutate_future(episodes[key], int(source["step_index"]))
        if not changed:
            raise RuntimeError("mutation probe changed nothing")
        mutated_view = model_view_at(mutated, int(source["step_index"]))
        checked += 1
        if (
            mutated_view == record["input_snapshot"]
            and audit.canonical_sha256(mutated_view)
            == record["input_canonical_sha256"]
        ):
            unchanged += 1
    return {
        "mutation_actions_checked": checked,
        "mutation_episodes_checked": len(episodes),
        "mutation_snapshots_unchanged": unchanged,
    }


def main() -> None:
    records = audit.load_jsonl_gz(audit.RECORDS_PATH)
    current_versions = audit.version_info()
    for record in records:
        _check_versions(record, current_versions)

    replay_counts = _replay(records)
    counterfactuals, counterfactual_counts = _counterfactuals(records)
    mutation_counts = _mutations(records)
    audit.dump_jsonl_gz(audit.COUNTERFACTUALS_PATH, counterfactuals)

    zero_signal_records = sum(
        1
        for record in records
        if all(float(value) == 0.0 for value in record["feature_map"].values())
    )
    summary = {
        "seed": audit.SEED,
        "episodes_per_file": audit.EPISODES_PER_FILE,
        "action_indices": list(audit.ACTION_INDICES),
        "families": len(audit.FAMILY_FILES),
        "episodes": len(
            {
                (record["source"]["file"], record["source"]["episode_index"])
                for record in records
            }
        ),
        "records": len(records),
        "features": len(audit.t03.FEATURE_NAMES),
        "signal_groups": len(set(audit.t03.GROUPS.values())),
        "threshold": audit.PROTOTYPE_THRESHOLD,
        "records_file_sha256": audit.sha256_file(audit.RECORDS_PATH),
        "records_file_bytes": audit.RECORDS_PATH.stat().st_size,
        "counterfactuals_file_sha256": audit.sha256_file(
            audit.COUNTERFACTUALS_PATH
        ),
        "counterfactuals_file_bytes": audit.COUNTERFACTUALS_PATH.stat().st_size,
        "record_set_sha256": audit.record_set_sha256(records),
        "zero_signal_records": zero_signal_records,
        **replay_counts,
        **counterfactual_counts,
        **mutation_counts,
    }
    audit.SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    total = summary["records"]
    print("=== T38 SUMMARY BEGIN ===")
    for key in (
        "seed",
        "episodes_per_file",
        "action_indices",
        "families",
        "episodes",
        "records",
        "features",
        "signal_groups",
        "threshold",
        "records_file_sha256",
        "records_file_bytes",
        "counterfactuals_file_sha256",
        "counterfactuals_file_bytes",
        "record_set_sha256",
    ):
        print(f"{key}: {summary[key]}")
    for key in (
        "replay_input_hash_match",
        "replay_feature_map_match",
        "replay_feature_map_hash_match",
        "replay_output_match",
        "replay_output_hash_match",
        "counterfactuals_exactly_one_signal",
        "counterfactuals_versions_preserved",
        "counterfactuals_sample_identity_preserved",
        "counterfactuals_before_reproduced",
        "counterfactuals_after_reproduced",
        "counterfactuals_after_hash_match",
        "mutation_snapshots_unchanged",
    ):
        print(f"{key}: {summary[key]}/{total}")
    print(f"counterfactuals: {summary['counterfactuals']}")
    print(f"counterfactuals_outputs_changed: {summary['counterfactuals_outputs_changed']}")
    print(
        "counterfactuals_outputs_unchanged: "
        f"{summary['counterfactuals'] - summary['counterfactuals_outputs_changed']}"
    )
    print(f"zero_signal_records: {summary['zero_signal_records']}")
    print(f"decisions_hold_original: {summary['decisions_hold_original']}")
    print(
        "decisions_hold_counterfactual: "
        f"{summary['decisions_hold_counterfactual']}"
    )
    print(f"decision_changes: {summary['decision_changes']}")
    print(f"mutation_actions_checked: {summary['mutation_actions_checked']}")
    print(f"mutation_episodes_checked: {summary['mutation_episodes_checked']}")
    print("=== T38 SUMMARY END ===")

    required_matches = [
        summary["replay_input_hash_match"],
        summary["replay_feature_map_match"],
        summary["replay_feature_map_hash_match"],
        summary["replay_output_match"],
        summary["replay_output_hash_match"],
        summary["counterfactuals_exactly_one_signal"],
        summary["counterfactuals_versions_preserved"],
        summary["counterfactuals_sample_identity_preserved"],
        summary["counterfactuals_before_reproduced"],
        summary["counterfactuals_after_reproduced"],
        summary["counterfactuals_after_hash_match"],
        summary["mutation_snapshots_unchanged"],
    ]
    if any(value != total for value in required_matches):
        raise SystemExit("replay or counterfactual verification failed")
    if summary["counterfactuals"] < 100:
        raise SystemExit("fewer than 100 counterfactual replays")
    if summary["records"] < 100 or summary["episodes"] < 20:
        raise SystemExit("sample is below the pass bar")
    if summary["zero_signal_records"] != 0:
        raise SystemExit("a record has no named signal to remove")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"T38 replay failed: {exc}", file=sys.stderr)
        raise
