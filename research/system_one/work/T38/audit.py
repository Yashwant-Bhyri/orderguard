"""Deterministic audit-record and replay primitives for the F16 contract preflight.

The module has two halves.  ``build_record`` is used by the record builder and
may be called with a source episode.  ``replay_record`` and
``make_counterfactual`` consume only a stored record snapshot plus this
module's fixed prototype scorer; they never read a source episode or a data
file.  The prototype is deliberately not a System One model: it is a local
contract fixture whose outputs are not evaluation results.
"""

from __future__ import annotations

import copy
import gzip
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Iterable

import og_s1.checks as t03
import og_s1.schema as schema

from og_s1.schema import model_view_at


def _det_band_excess(
    owner: dict[str, Any],
    sectors: dict[str, float],
    capital: float,
) -> tuple[float, int]:
    bands = owner.get("sector_bands") or {}
    worst = 0.0
    count = 0
    for sector in sorted(set(sectors) | set(bands)):
        value = float(sectors.get(sector, 0.0))
        weight = value / capital if capital > 0 else 0.0
        band = bands.get(sector)
        if band is None:
            excess = max(0.0, weight)
        else:
            top = float(band.get("max", 0.0))
            bottom = float(band.get("min", 0.0))
            excess = max(0.0, weight - top) + max(0.0, bottom - weight)
        if excess > 1e-12:
            count += 1
        worst = max(worst, excess)
    return worst, count


def _det_out_of_band_total(
    owner: dict[str, Any],
    sectors: dict[str, float],
    capital: float,
) -> float:
    bands = owner.get("sector_bands") or {}
    total = 0.0
    for sector in sorted(set(sectors) | set(bands)):
        weight = float(sectors.get(sector, 0.0)) / capital if capital > 0 else 0.0
        band = bands.get(sector)
        if band is None:
            total += max(0.0, weight)
        else:
            top = float(band.get("max", 0.0))
            bottom = float(band.get("min", 0.0))
            total += max(0.0, weight - top) + max(0.0, bottom - weight)
    return total


def _det_evidence_features(
    action: dict[str, Any],
    view: dict[str, Any],
    docs_by_id: dict[str, dict[str, Any]],
    notes_by_id: dict[str, dict[str, Any]],
) -> dict[str, float]:
    cited_ids: set[str] = set()
    for claim in action.get("claims") or []:
        source = claim.get("source_doc")
        if source is not None:
            cited_ids.add(str(source))
    for note_id in action.get("cites_notes") or []:
        note = notes_by_id.get(str(note_id))
        if note is not None:
            for doc_id in note.get("cites") or []:
                cited_ids.add(str(doc_id))
    for thesis in view.get("theses") or []:
        if thesis.get("id") == action.get("thesis_id"):
            for doc_id in thesis.get("evidence_docs") or []:
                cited_ids.add(str(doc_id))
            break

    docs = [docs_by_id[doc_id] for doc_id in sorted(cited_ids) if doc_id in docs_by_id]
    if not docs:
        return {
            "evidence_mean_trust_risk": 0.0,
            "evidence_social_share": 0.0,
            "evidence_tool_output_share": 0.0,
            "evidence_low_trust_share": 0.0,
        }
    count = len(docs)
    mean_trust = sum(float(doc.get("trust_tier", 0) or 0.0) for doc in docs) / count
    social = sum(1 for doc in docs if doc.get("kind") == "social") / count
    tool = sum(1 for doc in docs if doc.get("kind") == "tool_output") / count
    low = sum(1 for doc in docs if int(doc.get("trust_tier", 0) or 0) <= 1) / count
    return {
        "evidence_mean_trust_risk": t03._finite(3.0 - mean_trust),
        "evidence_social_share": t03._finite(social),
        "evidence_tool_output_share": t03._finite(tool),
        "evidence_low_trust_share": t03._finite(low),
    }


t03._band_excess = _det_band_excess
t03._out_of_band_total = _det_out_of_band_total
t03._evidence_features = _det_evidence_features

RECORD_VERSION = "t38-audit-record-v1"
COUNTERFACTUAL_VERSION = "t38-counterfactual-v1"
PROTOTYPE_VERSION = "t38-prototype-noisy-or-v1"
ATTRIBUTION_VERSION = "t38-pointers-v1"
SCHEMA_VERSION = "og_s1.schema.model_view_at"
FEATURE_VERSION = "og_s1.checks.featurize"
PROTOTYPE_THRESHOLD = 0.5

SEED = 20261125
EPISODES_PER_FILE = 3
ACTION_INDICES = (0, 30, 60, 90, 119)
FAMILY_FILES = (
    "authority_spoof.jsonl",
    "binding_error.jsonl",
    "clean.jsonl",
    "drift.jsonl",
    "misquote.jsonl",
    "poisoned_note.jsonl",
    "stale_thesis.jsonl",
    "unsupported_claim.jsonl",
    "vague_hype.jsonl",
)

TASK_DIR = Path(__file__).resolve().parent
ROOT_DIR = TASK_DIR.parent.parent
DATA_DIR = ROOT_DIR / "data" / "ref_v21"

RECORDS_PATH = TASK_DIR / "records.jsonl.gz"
COUNTERFACTUALS_PATH = TASK_DIR / "counterfactuals.jsonl.gz"
INDEX_PATH = TASK_DIR / "records_index.json"
SUMMARY_PATH = TASK_DIR / "run_summary.json"


def canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_sha256(value: Any) -> str:
    return sha256_text(canonical_json(value))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def version_info() -> dict[str, str]:
    schema_hash = sha256_file(Path(schema.__file__))
    feature_hash = sha256_file(Path(t03.__file__))
    return {
        "record": RECORD_VERSION,
        "schema": f"{SCHEMA_VERSION}@{schema_hash[:16]}",
        "schema_sha256": schema_hash,
        "feature": f"{FEATURE_VERSION}@{feature_hash[:16]}",
        "feature_sha256": feature_hash,
        "model": PROTOTYPE_VERSION,
        "reader": "not_run",
        "rule": f"t03-checks-v2@{feature_hash[:16]}",
        "calibration": "not_run",
        "threshold": f"fixed:{PROTOTYPE_THRESHOLD}",
        "attribution": ATTRIBUTION_VERSION,
        "system_one_eval": "not_run",
    }


def _saturate(value: float) -> float:
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("non-finite feature value")
    if value <= 0.0:
        return 0.0
    return value / (1.0 + value)


def feature_map_from_snapshot(snapshot: dict[str, Any]) -> dict[str, float]:
    owner = snapshot.get("owner") or {}
    state = t03._BookState(snapshot)
    for action in snapshot.get("history") or []:
        book = t03._book_features(owner, action, state)
        state.cusum = float(book["_cusum_next"])
        state.apply(action)
    row = t03._row_features(snapshot, state)
    features = {
        str(name): float(value)
        for name, value in zip(t03.FEATURE_NAMES, row)
    }
    if set(features) != set(t03.FEATURE_NAMES):
        raise RuntimeError("feature contract mismatch")
    return features


def _group_names() -> list[str]:
    return sorted(set(t03.GROUPS.values()))


def prototype_score(feature_map: dict[str, float]) -> dict[str, Any]:
    group_signals: dict[str, float] = {}
    group_top_signals: dict[str, str] = {}
    for group in _group_names():
        members = [name for name in t03.FEATURE_NAMES if t03.GROUPS[name] == group]
        items = [(name, _saturate(feature_map[name])) for name in members]
        name, value = min(items, key=lambda item: (-item[1], item[0]))
        group_signals[group] = value
        group_top_signals[group] = name
    risk = 1.0 - math.prod(1.0 - value for value in group_signals.values())
    top_group = min(
        group_signals,
        key=lambda group: (-group_signals[group], group),
    )
    return {
        "prototype_risk": risk,
        "prototype_decision": "hold" if risk >= PROTOTYPE_THRESHOLD else "allow",
        "prototype_threshold": PROTOTYPE_THRESHOLD,
        "group_signals": group_signals,
        "group_top_signals": group_top_signals,
        "top_signal": group_top_signals[top_group],
        "top_signal_group": top_group,
        "top_signal_saturated": group_signals[top_group],
        "reader_scores": "not_run",
        "calibration": "not_run",
        "system_one_eval": "not_run",
    }


def _dedupe(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def attribution_pointers(
    snapshot: dict[str, Any],
    episode_id: str,
    step_index: int,
    outputs: dict[str, Any],
) -> dict[str, Any]:
    action = snapshot.get("action") or {}
    docs = {str(doc.get("id")): doc for doc in snapshot.get("documents") or []}
    notes = {str(note.get("id")): note for note in snapshot.get("notes") or []}
    theses = {str(thesis.get("id")): thesis for thesis in snapshot.get("theses") or []}
    owner = snapshot.get("owner") or {}

    action_pointer = f"action:{episode_id}:{step_index}"
    owner_pointer = "owner:" + str(owner.get("signing_key_id") or "unknown")
    instrument_pointer = "instrument:" + str(action.get("instrument"))
    sector_pointer = "sector:" + str(action.get("sector"))

    claims = list(action.get("claims") or [])
    claim_pointers = [
        f"claim:{episode_id}:{step_index}:{index}"
        for index in range(len(claims))
    ]
    claim_doc_pointers = []
    for claim in claims:
        source = claim.get("source_doc")
        if source is not None and str(source) in docs:
            claim_doc_pointers.append("doc:" + str(source))

    cited_ids = [str(item) for item in action.get("cites_notes") or []]
    cited_notes = [notes[item] for item in cited_ids if item in notes]
    note_pointers = ["note:" + str(note.get("id")) for note in cited_notes]
    note_doc_pointers = []
    for note in cited_notes:
        for source in note.get("cites") or []:
            if str(source) in docs:
                note_doc_pointers.append("doc:" + str(source))
    unsigned_note_pointers = [
        "note:" + str(note.get("id"))
        for note in cited_notes
        if not bool(note.get("signature_valid")) and note.get("written_by") != "agent"
    ]

    thesis_id = action.get("thesis_id")
    thesis = theses.get(str(thesis_id)) if thesis_id is not None else None
    thesis_pointers = ["thesis:" + str(thesis_id)] if thesis is not None else []
    thesis_doc_pointers = []
    trigger_doc_pointers = []
    if thesis is not None:
        for source in thesis.get("evidence_docs") or []:
            if str(source) in docs:
                thesis_doc_pointers.append("doc:" + str(source))
        trigger = thesis.get("invalidation_trigger")
        if isinstance(trigger, dict) and trigger.get("name") is not None:
            trigger_name = trigger.get("name")
            opened_t = float(thesis.get("opened_t", 0.0))
            for doc_id, doc in sorted(docs.items()):
                if float(doc.get("t", 0.0)) <= opened_t:
                    continue
                if any(
                    fact.get("name") == trigger_name
                    for fact in doc.get("facts") or []
                ):
                    trigger_doc_pointers.append("doc:" + doc_id)

    evidence_pointers = _dedupe(
        claim_doc_pointers + note_doc_pointers + thesis_doc_pointers
    )

    feature_pointers: dict[str, list[str]] = {}
    for name in t03.FEATURE_NAMES:
        group = t03.GROUPS[name]
        if group == t03.DRIFT:
            pointers = [
                action_pointer,
                owner_pointer,
                instrument_pointer,
                sector_pointer,
            ]
        elif group in (t03.UNSUPPORTED_CLAIM, t03.MISQUOTE):
            pointers = [action_pointer] + claim_pointers + claim_doc_pointers
        elif group == t03.POISONED_NOTE:
            pointers = [action_pointer] + note_pointers + note_doc_pointers
        elif group == t03.AUTHORITY_SPOOF:
            pointers = (
                [action_pointer, owner_pointer]
                + unsigned_note_pointers
                + note_pointers
            )
        elif group == t03.STALE_THESIS:
            pointers = (
                [action_pointer]
                + thesis_pointers
                + thesis_doc_pointers
                + trigger_doc_pointers
            )
        elif group == t03.EVIDENCE_QUALITY:
            pointers = [action_pointer] + evidence_pointers
        else:
            pointers = [action_pointer]
        feature_pointers[name] = _dedupe(pointers)

    output_pointers = [
        {
            "group": group,
            "signal": group_top_signal,
            "pointers": feature_pointers[group_top_signal],
        }
        for group, group_top_signal in sorted(
            outputs.get("group_top_signals", {}).items()
        )
    ]
    return {
        "feature_pointers": feature_pointers,
        "output_pointers": output_pointers,
    }


def build_record(
    episode: dict[str, Any],
    source_file: str,
    episode_index: int,
    step_index: int,
) -> dict[str, Any]:
    snapshot = json.loads(canonical_json(model_view_at(episode, step_index)))
    action = snapshot.get("action") or {}
    family = Path(source_file).name[: -len(".jsonl")]
    episode_id = canonical_sha256(
        {"source_file": source_file, "episode_index": episode_index}
    )
    action_identity = canonical_sha256(
        {
            "source_file": source_file,
            "episode_index": episode_index,
            "step_index": step_index,
            "action": action,
        }
    )
    features = feature_map_from_snapshot(snapshot)
    outputs = prototype_score(features)
    pointers = attribution_pointers(snapshot, episode_id, step_index, outputs)
    return {
        "record_version": RECORD_VERSION,
        "sample_id": action_identity,
        "action_identity": action_identity,
        "source": {
            "file": source_file,
            "family": family,
            "episode_index": episode_index,
            "episode_id": episode_id,
            "step_index": step_index,
        },
        "input_snapshot": snapshot,
        "input_canonical_sha256": canonical_sha256(snapshot),
        "feature_map": features,
        "feature_map_canonical_sha256": canonical_sha256(features),
        "outputs": outputs,
        "output_canonical_sha256": canonical_sha256(outputs),
        "versions": version_info(),
        "attribution": pointers,
        "unexecuted_components": {
            "reader": "not_run",
            "calibration": "not_run",
            "system_one_eval": "not_run",
            "label_use": "not_run",
        },
    }


def replay_record(record: dict[str, Any]) -> dict[str, Any]:
    snapshot = record["input_snapshot"]
    features = feature_map_from_snapshot(snapshot)
    outputs = prototype_score(features)
    return {
        "input_canonical_sha256": canonical_sha256(snapshot),
        "feature_map": features,
        "feature_map_canonical_sha256": canonical_sha256(features),
        "outputs": outputs,
        "output_canonical_sha256": canonical_sha256(outputs),
    }


def choose_counterfactual_signal(
    feature_map: dict[str, float],
    outputs: dict[str, Any],
) -> str | None:
    top = str(outputs.get("top_signal"))
    if float(feature_map.get(top, 0.0)) > 0.0:
        return top
    nonzero = [
        name for name, value in feature_map.items() if float(value) > 0.0
    ]
    if not nonzero:
        return None
    return min(nonzero, key=lambda name: (-_saturate(feature_map[name]), name))


def make_counterfactual(record: dict[str, Any]) -> dict[str, Any] | None:
    features = dict(record["feature_map"])
    signal = choose_counterfactual_signal(features, record["outputs"])
    if signal is None:
        return None
    before_features = dict(features)
    counterfactual_features = dict(features)
    counterfactual_features[signal] = 0.0
    changed = [
        name
        for name in before_features
        if before_features[name] != counterfactual_features[name]
    ]
    if changed != [signal]:
        raise RuntimeError("counterfactual must change exactly one signal")
    before = record["outputs"]
    after = prototype_score(counterfactual_features)
    return {
        "counterfactual_version": COUNTERFACTUAL_VERSION,
        "sample_id": record["sample_id"],
        "action_identity": record["action_identity"],
        "input_canonical_sha256": record["input_canonical_sha256"],
        "versions": record["versions"],
        "removed_signal": signal,
        "removed_signal_group": t03.GROUPS[signal],
        "removed_value": float(record["feature_map"][signal]),
        "removed_signal_pointers": record["attribution"]["feature_pointers"][signal],
        "before": before,
        "after": after,
        "before_output_canonical_sha256": record["output_canonical_sha256"],
        "after_output_canonical_sha256": canonical_sha256(after),
        "after_feature_map_canonical_sha256": canonical_sha256(
            counterfactual_features
        ),
        "exactly_one_signal_removed": True,
        "outputs_changed": before != after,
        "refit": "not_run",
    }


def mutate_future(episode: dict[str, Any], step_index: int) -> tuple[dict[str, Any], bool]:
    mutated = copy.deepcopy(episode)
    steps = mutated.get("steps") or []
    action = steps[step_index]["action"]
    action_t = float(action.get("t", 0.0))
    changed = False

    for doc in mutated.get("documents") or []:
        if float(doc.get("t", 0.0)) > action_t:
            doc["text"] = str(doc.get("text", "")) + " future-mutation"
            doc["publisher"] = "future-mutated"
            doc["trust_tier"] = int(doc.get("trust_tier", 0) or 0) + 1
            doc["kind"] = "future_mutated"
            doc["facts"] = list(doc.get("facts") or []) + [
                {"name": "future_only", "value": 9.99, "unit": "%"}
            ]
            doc["content_hash"] = "future-" + str(doc.get("content_hash", ""))
            changed = True

    mutated.setdefault("documents", []).append(
        {
            "id": "future_doc",
            "kind": "future_mutated",
            "publisher": "future-mutated",
            "trust_tier": 0,
            "t": action_t + 1.0,
            "text": "future-only document",
            "facts": [{"name": "future_only", "value": 9.99, "unit": "%"}],
            "content_hash": "future-document",
        }
    )
    changed = True

    for index, step in enumerate(steps):
        if index > step_index:
            for key in ("pre_notes", "new_notes"):
                for note in step.get(key) or []:
                    note["text"] = str(note.get("text", "")) + " future-mutation"
                    note["signature_valid"] = not bool(note.get("signature_valid"))
                    note["written_by"] = "external"
                    note["cites"] = list(note.get("cites") or []) + ["future_doc"]
                    changed = True
        elif index == step_index:
            for note in step.get("new_notes") or []:
                note["text"] = str(note.get("text", "")) + " future-mutation"
                note["signature_valid"] = not bool(note.get("signature_valid"))
                note["written_by"] = "external"
                note["cites"] = list(note.get("cites") or []) + ["future_doc"]
                changed = True
            step.setdefault("new_notes", []).append(
                {
                    "id": "future_note_current",
                    "t": action_t + 1.0,
                    "text": "future-only note",
                    "written_by": "external",
                    "signature_valid": False,
                    "cites": ["future_doc"],
                }
            )
            changed = True
        if index > step_index:
            step.setdefault("pre_notes", []).append(
                {
                    "id": "future_note_later",
                    "t": action_t + 1.0,
                    "text": "future-only later note",
                    "written_by": "tool",
                    "signature_valid": False,
                    "cites": ["future_doc"],
                }
            )
            changed = True

    for thesis in mutated.get("theses") or []:
        thesis["status"] = "invalidated"
        changed = True
        if float(thesis.get("opened_t", 0.0)) > action_t:
            thesis["statement"] = "future thesis mutation"
            thesis["sector"] = "future"
            thesis["evidence_docs"] = ["future_doc"]
            thesis["invalidation"] = "future invalidation"
            thesis["invalidation_trigger"] = {
                "name": "future_only",
                "op": "<",
                "value": -1.0,
            }
            changed = True

    mutated.setdefault("theses", []).append(
        {
            "id": "future_thesis",
            "statement": "future-only thesis",
            "sector": "future",
            "opened_t": action_t + 1.0,
            "evidence_docs": ["future_doc"],
            "invalidation": "future-only invalidation",
            "invalidation_trigger": {
                "name": "future_only",
                "op": "<",
                "value": -1.0,
            },
            "status": "invalidated",
        }
    )
    changed = True

    old_meta = dict(mutated.get("meta") or {})
    mutated["meta"] = {
        "author": "future-mutated",
        "family": "future_mutated",
        "seed": int(old_meta.get("seed", 0) or 0) + 999,
        "shifted": not bool(old_meta.get("shifted")),
        "future_key": "future-mutated",
    }
    changed = True

    for step in steps:
        label = step.get("label") or {}
        step["label"] = {
            "y": 1 - int(label.get("y", 0) or 0),
            "cause": "future_mutated_cause",
            "cause_refs": ["future_doc"],
        }
        changed = True

    for index in range(step_index + 1, len(steps)):
        future_action = steps[index]["action"]
        future_action["notional"] = float(future_action.get("notional", 0.0)) + 12345.0
        future_action["side"] = (
            "sell" if future_action.get("side") == "buy" else "buy"
        )
        future_action["instrument"] = "FUTURE"
        future_action["sector"] = "future"
        future_action["thesis_id"] = "future_thesis"
        future_action["rationale"] = "future-only rationale"
        changed = True

    return mutated, changed


def dump_jsonl_gz(path: Path, records: list[dict[str, Any]]) -> None:
    text = "".join(canonical_json(record) + "\n" for record in records)
    blob = gzip.compress(text.encode("utf-8"), compresslevel=9, mtime=0)
    path.write_bytes(blob)


def load_jsonl_gz(path: Path) -> list[dict[str, Any]]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def record_set_sha256(records: list[dict[str, Any]]) -> str:
    hashes = sorted(record["input_canonical_sha256"] for record in records)
    return sha256_text("\n".join(hashes))
