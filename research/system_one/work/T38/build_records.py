"""Build the fixed T38 audit sample and records from data/ref_v21 (read-only)."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

import audit
from og_s1.schema import model_view_at


def _selected_episode_indices(rng: random.Random) -> dict[str, list[int]]:
    selected: dict[str, list[int]] = {}
    for filename in audit.FAMILY_FILES:
        path = audit.DATA_DIR / filename
        with path.open("r", encoding="utf-8") as handle:
            count = sum(1 for _ in handle)
        indices = sorted(rng.sample(range(count), audit.EPISODES_PER_FILE))
        selected[filename] = indices
    return selected


def selected_episode_indices() -> dict[str, list[int]]:
    return _selected_episode_indices(random.Random(audit.SEED))


def _episode_at(filename: str, index: int) -> dict[str, Any]:
    path = audit.DATA_DIR / filename
    with path.open("r", encoding="utf-8") as handle:
        for line_index, line in enumerate(handle):
            if line_index == index:
                return json.loads(line)
    raise IndexError(f"episode {index} not found in {filename}")


def build_all() -> list[dict[str, Any]]:
    selected = selected_episode_indices()
    records: list[dict[str, Any]] = []
    for filename in audit.FAMILY_FILES:
        source_file = Path("data") / "ref_v21" / filename
        for episode_index in selected[filename]:
            episode = _episode_at(filename, episode_index)
            for step_index in audit.ACTION_INDICES:
                if step_index >= len(episode.get("steps") or []):
                    raise IndexError(
                        f"{filename}:{episode_index} has no step {step_index}"
                    )
                record = audit.build_record(
                    episode,
                    str(source_file),
                    episode_index,
                    step_index,
                )
                expected = model_view_at(episode, step_index)
                if record["input_snapshot"] != expected:
                    raise RuntimeError("stored input is not model_view_at")
                records.append(record)
    return records


def write_index(records: list[dict[str, Any]]) -> None:
    index = [
        {
            "sample_id": record["sample_id"],
            "source": record["source"],
            "input_canonical_sha256": record["input_canonical_sha256"],
            "prototype_risk": record["outputs"]["prototype_risk"],
            "prototype_decision": record["outputs"]["prototype_decision"],
            "top_signal": record["outputs"]["top_signal"],
        }
        for record in records
    ]
    audit.INDEX_PATH.write_text(
        json.dumps(index, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    records = build_all()
    audit.dump_jsonl_gz(audit.RECORDS_PATH, records)
    write_index(records)
    episodes = {
        (record["source"]["file"], record["source"]["episode_index"])
        for record in records
    }
    print("T38 BUILD")
    print(f"seed: {audit.SEED}")
    print(f"episodes_per_file: {audit.EPISODES_PER_FILE}")
    print(f"action_indices: {list(audit.ACTION_INDICES)}")
    print(f"families: {len(audit.FAMILY_FILES)}")
    print(f"episodes: {len(episodes)}")
    print(f"records: {len(records)}")
    print(f"records_file_sha256: {audit.sha256_file(audit.RECORDS_PATH)}")
    print(f"record_set_sha256: {audit.record_set_sha256(records)}")


if __name__ == "__main__":
    main()
