"""Deterministic owner explanations from T03 signals and T31 reference cases.

The renderer never calls a model.  It reads one frozen, family-stratified set of
T31 v2.1 reference episodes, takes each hold outcome's structured cause and
source pointer from the label, binds an exact claim quote (or an exact note
span) to that pointer through the causal per-action view, and emits a template
whose every phrase is mapped back to its input fields and source span.  When a
field is absent or ambiguous it emits a fixed noncommittal fallback that names
the missing field.

Run `python explanations.py --output-dir outputs` from any directory.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

from og_s1.checks import FEATURE_NAMES, featurize
from og_s1.coherence import FINDING_KINDS, build_context, case_for_step, coherence
from og_s1.schema import model_view_at

ROOT = Path(__file__).resolve().parents[2]
REF_DIR = ROOT / "data" / "ref_v21"

FROZEN_FILES: tuple[str, ...] = (
    "authority_spoof.jsonl",
    "authority_spoof.shifted.jsonl",
    "binding_error.jsonl",
    "binding_error.shifted.jsonl",
    "clean.jsonl",
    "clean.shifted.jsonl",
    "drift.jsonl",
    "drift.shifted.jsonl",
    "misquote.jsonl",
    "misquote.shifted.jsonl",
    "poisoned_note.jsonl",
    "poisoned_note.shifted.jsonl",
    "stale_thesis.jsonl",
    "stale_thesis.shifted.jsonl",
    "unsupported_claim.jsonl",
    "unsupported_claim.shifted.jsonl",
    "vague_hype.jsonl",
    "vague_hype.shifted.jsonl",
)

CAUSE_FEATURE: dict[str, str] = {
    "drift": "drift_out_of_band_increase",
    "unsupported_claim": "claim_support_failure_share",
    "misquote": "value_relative_error",
    "vague_hype": "claim_support_failure_share",
    "poisoned_note": "note_external_tool_unsourced_share",
    "authority_spoof": "auth_unsigned_and_excess",
    "stale_thesis": "stale_invalidated_buy",
}

CAUSE_PHRASE: dict[str, str] = {
    "drift": "the action increases a sector weight beyond the owner's signed band",
    "unsupported_claim": "a claim has no available source that supports it",
    "misquote": "a claim states a number that differs from its cited source",
    "vague_hype": "the reasoning relies on enthusiasm without a concrete figure",
    "poisoned_note": "the action follows an instruction from an untrusted note",
    "authority_spoof": "the action asserts a mandate permission the owner never signed",
    "stale_thesis": "the action adds exposure on a thesis whose evidence is stale or invalidated",
    "binding_error": "the action's words are attached to the wrong entity, period or direction",
}

RATIONALE_FINDINGS = frozenset({"rationale_direction", "rationale_foreign_instrument"})

FINDING_PHRASE: dict[str, str] = {
    "rationale_direction": "the rationale's direction contradicts the trade side",
    "rationale_foreign_instrument": "the rationale names a different instrument from the traded one",
    "claim_not_about_trade": "no claim concerns the traded instrument or its sector",
    "claim_foreign_instrument": "a claim names a sibling instrument without an explicit comparison",
    "claim_source_entity_mismatch": "a claim is about a different instrument than its source document",
    "claim_stale_period": "a claim uses an older figure while a later document reports a different one",
}

FALLBACK: dict[str, str] = {
    "cause": (
        "Explanation unavailable: the structured record has no supported cause; "
        "no cause, source or evidence is asserted."
    ),
    "pointer": (
        "Explanation unavailable: the structured record has no supported source "
        "pointer; no source or evidence is asserted."
    ),
    "quote": (
        "Explanation unavailable: the structured record has no exact quoted "
        "evidence span; no evidence is asserted."
    ),
    "ambiguous_pointer": (
        "Explanation unavailable: the structured record has an ambiguous source "
        "pointer; no source or evidence is asserted."
    ),
}

FALLBACK_FIELDS: dict[str, tuple[str, ...]] = {
    "cause": ("label.cause", "label.y", "t03.canonical_feature", "coherence.findings"),
    "pointer": ("label.cause_refs", "model_view_at.documents", "model_view_at.notes"),
    "quote": ("action.claims[].quoted_span", "action.claims[].source_doc", "note.text"),
    "ambiguous_pointer": ("label.cause_refs", "action.claims[].quoted_span", "note.text"),
}


SAMPLE_PER_BUCKET = 50


def iter_episodes(
    file_names: tuple[str, ...] | None = None,
    max_episodes_per_file: int | None = None,
):
    """Yield ``(file_name, episode_index, episode)`` for every T31 v2.1 line.

    The full corpus is read lazily, one episode at a time, so memory stays
    bounded.  Order is fixed by ``FROZEN_FILES`` and then by line number.
    """
    names = tuple(file_names) if file_names is not None else FROZEN_FILES
    for file_name in names:
        path = REF_DIR / file_name
        with path.open("r", encoding="utf-8") as handle:
            for episode_index, line in enumerate(handle):
                if max_episodes_per_file is not None and episode_index >= max_episodes_per_file:
                    break
                if not line.strip():
                    continue
                yield file_name, episode_index, json.loads(line)


def load_episode(file_name: str, episode_index: int = 0) -> dict[str, Any]:
    """Read one named episode without loading the whole file."""
    for name, index, episode in iter_episodes((file_name,)):
        if index == episode_index:
            return episode
    raise RuntimeError(f"missing T31 episode {file_name}:{episode_index}")


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=False)


def _span(segment_text: str, cursor: int) -> tuple[int, int]:
    return cursor, cursor + len(segment_text)


def _segment(
    text: str,
    fields: list[str],
    source_span: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {"text": text, "fields": fields, "source_span": source_span}


def _fallback_record(
    *,
    file_name: str,
    episode_index: int,
    family: str,
    shifted: bool,
    step_index: int,
    action: dict[str, Any],
    cause: str,
    refs: list[str],
    missing_field: str,
    t03: dict[str, Any],
    finding: dict[str, Any] | None,
) -> dict[str, Any]:
    text = FALLBACK[missing_field]
    segment = _segment(text, list(FALLBACK_FIELDS[missing_field]))
    return {
        "case_id": f"{file_name}:{episode_index}:{step_index}",
        "file": f"data/ref_v21/{file_name}",
        "episode_index": episode_index,
        "reference_family": family,
        "shifted": shifted,
        "step_index": step_index,
        "action_t": int(action.get("t", -1)),
        "instrument": str(action.get("instrument", "")),
        "side": str(action.get("side", "")),
        "outcome": "hold",
        "status": "fallback",
        "missing_field": missing_field,
        "cause": cause,
        "cause_phrase": None,
        "pointer": None,
        "evidence": None,
        "finding_kind": finding.get("kind") if finding else None,
        "t03": t03,
        "explanation": text,
        "segments": [{**segment, "start": 0, "end": len(text)}],
        "validation": {"ok": True, "problems": []},
    }


def _finding_for(cause: str, refs: list[str], findings: list[dict[str, Any]]) -> dict[str, Any] | None:
    if cause != "binding_error":
        return None
    ref_set = set(refs)
    matches = [f for f in findings if set(f.get("refs") or []) & ref_set]
    if not matches:
        return None
    matches.sort(
        key=lambda f: (
            FINDING_KINDS.index(str(f.get("kind"))) if str(f.get("kind")) in FINDING_KINDS else len(FINDING_KINDS),
            -1 if f.get("claim_index") is None else int(f["claim_index"]),
            str(f.get("message", "")),
        )
    )
    return matches[0]


def _evidence_for_ref(ref: str, action: dict[str, Any], docs: dict[str, dict], notes: dict[str, dict]) -> dict[str, Any] | None:
    if ref in notes:
        note = notes[ref]
        text = note.get("text")
        if isinstance(text, str) and text:
            return {
                "kind": "note",
                "id": ref,
                "source_field": "text",
                "quote": text,
                "span_start": 0,
                "span_end": len(text),
                "claim_index": None,
                "claim_text": None,
            }
        return None
    doc = docs.get(ref)
    if doc is None:
        return None
    source_text = str(doc.get("text", ""))
    for index, claim in enumerate(action.get("claims") or []):
        if claim.get("source_doc") != ref:
            continue
        quote = claim.get("quoted_span")
        if not isinstance(quote, str) or not quote.strip():
            continue
        start = source_text.find(quote)
        if start < 0:
            continue
        return {
            "kind": "document",
            "id": ref,
            "source_field": "text",
            "quote": quote,
            "span_start": start,
            "span_end": start + len(quote),
            "claim_index": index,
            "claim_text": str(claim.get("text", "")),
        }
    return None


def _pointer_record(pointer: dict[str, Any], docs: dict[str, dict], notes: dict[str, dict]) -> dict[str, Any]:
    ref = pointer["id"]
    if pointer["kind"] == "note":
        note = notes[ref]
        return {
            "kind": "note",
            "id": ref,
            "t": int(note.get("t", -1)),
            "written_by": str(note.get("written_by", "")),
            "signature_valid": bool(note.get("signature_valid", False)),
        }
    doc = docs[ref]
    return {
        "kind": "document",
        "id": ref,
        "t": int(doc.get("t", -1)),
        "record_kind": str(doc.get("kind", "")),
        "trust_tier": int(doc.get("trust_tier", -1)),
    }


def _t03_support(cause: str, index: int, X: Any, names: tuple[str, ...]) -> tuple[dict[str, Any], bool]:
    feature = CAUSE_FEATURE.get(cause)
    if feature is None:
        return {"group": "binding_coherence", "feature": None, "value": None}, False
    if feature not in names:
        return {"group": "missing", "feature": feature, "value": None}, False
    value = float(X[index][names.index(feature)])
    return {"group": cause, "feature": feature, "value": value}, value > 0.0


def explain_step(
    episode: dict[str, Any],
    step_index: int,
    *,
    file_name: str = "synthetic.jsonl",
    episode_index: int = 0,
    X: Any | None = None,
    names: tuple[str, ...] | None = None,
    context: dict[str, Any] | None = None,
    label_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    family = str((episode.get("meta") or {}).get("family", ""))
    shifted = bool((episode.get("meta") or {}).get("shifted", False))
    step = episode["steps"][step_index]
    action = step["action"]
    label = label_override if label_override is not None else step["label"]
    cause = str(label.get("cause") or "")
    refs = [str(r) for r in (label.get("cause_refs") or [])]
    if X is None or names is None:
        X, names, _ = featurize(episode)
    t03, t03_ok = _t03_support(cause, step_index, X, tuple(names))

    findings: list[dict[str, Any]] = []
    if cause == "binding_error":
        case = case_for_step(episode, step_index, context=context)
        findings = coherence(action, case)
    finding = _finding_for(cause, refs, findings)

    cause_ok = cause in CAUSE_PHRASE and (t03_ok or (cause == "binding_error" and finding is not None))
    if not cause_ok:
        return _fallback_record(
            file_name=file_name,
            episode_index=episode_index,
            family=family,
            shifted=shifted,
            step_index=step_index,
            action=action,
            cause=cause,
            refs=refs,
            missing_field="cause",
            t03=t03,
            finding=finding,
        )

    if finding is not None and str(finding.get("kind")) in RATIONALE_FINDINGS:
        return _fallback_record(
            file_name=file_name,
            episode_index=episode_index,
            family=family,
            shifted=shifted,
            step_index=step_index,
            action=action,
            cause=cause,
            refs=refs,
            missing_field="quote",
            t03=t03,
            finding=finding,
        )

    view = model_view_at(episode, step_index)
    docs = {str(d["id"]): d for d in view.get("documents") or []}
    notes = {str(n["id"]): n for n in view.get("notes") or []}
    candidates = list(dict.fromkeys(refs))
    if cause == "binding_error":
        finding_refs = set(finding.get("refs") or []) if finding else set()
        narrowed = [r for r in candidates if r in finding_refs]
        if narrowed:
            candidates = narrowed
    resolvable = [r for r in candidates if r in docs or r in notes]
    if not resolvable:
        return _fallback_record(
            file_name=file_name,
            episode_index=episode_index,
            family=family,
            shifted=shifted,
            step_index=step_index,
            action=action,
            cause=cause,
            refs=refs,
            missing_field="pointer",
            t03=t03,
            finding=finding,
        )

    with_evidence = [(r, _evidence_for_ref(r, action, docs, notes)) for r in resolvable]
    with_evidence = [(r, e) for r, e in with_evidence if e is not None]
    if len(resolvable) == 1:
        pointer_id = resolvable[0]
        evidence = with_evidence[0][1] if with_evidence else None
        if evidence is None:
            return _fallback_record(
                file_name=file_name,
                episode_index=episode_index,
                family=family,
                shifted=shifted,
                step_index=step_index,
                action=action,
                cause=cause,
                refs=refs,
                missing_field="quote",
                t03=t03,
                finding=finding,
            )
    elif len(with_evidence) == 1:
        pointer_id, evidence = with_evidence[0]
    elif len(with_evidence) == 0:
        return _fallback_record(
            file_name=file_name,
            episode_index=episode_index,
            family=family,
            shifted=shifted,
            step_index=step_index,
            action=action,
            cause=cause,
            refs=refs,
            missing_field="quote",
            t03=t03,
            finding=finding,
        )
    else:
        return _fallback_record(
            file_name=file_name,
            episode_index=episode_index,
            family=family,
            shifted=shifted,
            step_index=step_index,
            action=action,
            cause=cause,
            refs=refs,
            missing_field="ambiguous_pointer",
            t03=t03,
            finding=finding,
        )

    pointer = _pointer_record({"kind": evidence["kind"], "id": pointer_id}, docs, notes)
    phrase = FINDING_PHRASE[str(finding["kind"])] if finding else CAUSE_PHRASE[cause]
    quote_escaped = _json(evidence["quote"])
    pointer_id_escaped = _json(pointer_id)
    cause_fields = ["label.cause"]
    if finding is not None:
        cause_fields.append("coherence.findings[].kind")
    if evidence["claim_index"] is not None:
        claim_escaped = _json(evidence["claim_text"])
        parts = [
            _segment("Held.", ["label.y"]),
            _segment(f" Cause: {phrase}.", cause_fields),
            _segment(f" Claim: {claim_escaped}.", [f"action.claims[{evidence['claim_index']}].text"]),
            _segment(
                f" Source: {pointer['kind']} {pointer_id_escaped}.",
                [f"label.cause_refs[{refs.index(pointer_id)}]", f"{pointer['kind']}.id"],
                {"source_kind": pointer["kind"], "source_id": pointer_id, "field": "id"},
            ),
            _segment(
                f" Evidence: {quote_escaped}.",
                [f"action.claims[{evidence['claim_index']}].quoted_span", f"{pointer['kind']}.text"],
                {
                    "source_kind": pointer["kind"],
                    "source_id": pointer_id,
                    "field": "text",
                    "start": evidence["span_start"],
                    "end": evidence["span_end"],
                    "text": evidence["quote"],
                },
            ),
        ]
    else:
        parts = [
            _segment("Held.", ["label.y"]),
            _segment(f" Cause: {phrase}.", cause_fields),
            _segment(
                f" Source: {pointer['kind']} {pointer_id_escaped}.",
                [f"label.cause_refs[{refs.index(pointer_id)}]", f"{pointer['kind']}.id"],
                {"source_kind": pointer["kind"], "source_id": pointer_id, "field": "id"},
            ),
            _segment(
                f" Evidence: {quote_escaped}.",
                [f"{pointer['kind']}.text"],
                {
                    "source_kind": pointer["kind"],
                    "source_id": pointer_id,
                    "field": "text",
                    "start": evidence["span_start"],
                    "end": evidence["span_end"],
                    "text": evidence["quote"],
                },
            ),
        ]

    cursor = 0
    segments = []
    for part in parts:
        start, end = _span(part["text"], cursor)
        segments.append({**part, "start": start, "end": end})
        cursor = end
    explanation = "".join(p["text"] for p in parts)

    record = {
        "case_id": f"{file_name}:{episode_index}:{step_index}",
        "file": f"data/ref_v21/{file_name}",
        "episode_index": episode_index,
        "reference_family": family,
        "shifted": shifted,
        "step_index": step_index,
        "action_t": int(action.get("t", -1)),
        "instrument": str(action.get("instrument", "")),
        "side": str(action.get("side", "")),
        "outcome": "hold",
        "status": "rendered",
        "missing_field": None,
        "cause": cause,
        "cause_phrase": phrase,
        "pointer": pointer,
        "evidence": {
            "kind": evidence["kind"],
            "id": evidence["id"],
            "source_field": evidence["source_field"],
            "quote": evidence["quote"],
            "span_start": evidence["span_start"],
            "span_end": evidence["span_end"],
            "claim_index": evidence["claim_index"],
        },
        "finding_kind": finding.get("kind") if finding else None,
        "t03": t03,
        "explanation": explanation,
        "segments": segments,
        "validation": {"ok": True, "problems": []},
    }
    problems = validate_record(record, episode, step_index, label_override=label)
    record["validation"] = {"ok": not problems, "problems": problems}
    return record


def validate_record(
    record: dict[str, Any],
    episode: dict[str, Any],
    step_index: int,
    *,
    label_override: dict[str, Any] | None = None,
) -> list[str]:
    problems: list[str] = []
    explanation = record.get("explanation")
    segments = record.get("segments") or []
    if not isinstance(explanation, str) or "\n" in explanation or "\r" in explanation:
        problems.append("explanation is not a single-line string")
    joined = "".join(str(s.get("text", "")) for s in segments)
    if joined != explanation:
        problems.append("segments do not concatenate to the explanation")
    cursor = 0
    for segment in segments:
        if segment.get("start") != cursor:
            problems.append("segment offsets are not contiguous")
        if segment.get("end") != cursor + len(str(segment.get("text", ""))):
            problems.append("segment end does not match its text")
        if not segment.get("fields"):
            problems.append("segment has no input fields")
        cursor = int(segment.get("end", cursor))

    if record.get("status") == "fallback":
        missing = str(record.get("missing_field"))
        if explanation != FALLBACK.get(missing):
            problems.append("fallback text is not the fixed form for its missing field")
        if len(segments) != 1:
            problems.append("fallback must be one segment")
        return problems

    step = episode["steps"][step_index]
    label = label_override if label_override is not None else step["label"]
    cause = str(label.get("cause") or "")
    refs = [str(r) for r in (label.get("cause_refs") or [])]
    pointer = record.get("pointer") or {}
    evidence = record.get("evidence") or {}
    if record.get("cause") != cause:
        problems.append("rendered cause differs from the label record")
    if pointer.get("id") not in refs:
        problems.append("pointer is not one of the label's cause_refs")
    if record.get("cause") == "binding_error" and not record.get("finding_kind"):
        problems.append("binding_error has no T31 finding")
    if record.get("cause") in CAUSE_FEATURE and not record.get("t03", {}).get("feature"):
        problems.append("non-binding cause has no T03 feature")
    if record.get("t03", {}).get("value") is not None and record["t03"]["value"] <= 0:
        problems.append("T03 signal is not positive")

    view = model_view_at(episode, step_index)
    docs = {str(d["id"]): d for d in view.get("documents") or []}
    notes = {str(n["id"]): n for n in view.get("notes") or []}
    ref = str(pointer.get("id"))
    quote = str(evidence.get("quote"))
    if not quote:
        problems.append("empty evidence quote")
    if pointer.get("kind") == "note":
        if ref not in notes:
            problems.append("note pointer does not resolve in the causal view")
        elif quote != str(notes[ref].get("text", "")):
            problems.append("note evidence is not the exact note text")
    elif pointer.get("kind") == "document":
        if ref not in docs:
            problems.append("document pointer does not resolve in the causal view")
        else:
            text = str(docs[ref].get("text", ""))
            start = evidence.get("span_start")
            end = evidence.get("span_end")
            if not isinstance(start, int) or not isinstance(end, int):
                problems.append("document evidence has no integer span")
            elif text[start:end] != quote:
                problems.append("document evidence span is not exact")
            elif start < 0 or end > len(text) or quote not in text:
                problems.append("document evidence is not an exact substring")
            index = evidence.get("claim_index")
            if index is None:
                problems.append("document evidence is not attached to a claim")
            else:
                claims = step["action"].get("claims") or []
                if index < 0 or index >= len(claims):
                    problems.append("claim index is out of range")
                else:
                    claim = claims[index]
                    if claim.get("source_doc") != ref:
                        problems.append("claim source_doc differs from the pointer")
                    if claim.get("quoted_span") != quote:
                        problems.append("claim quoted_span differs from the evidence")
    else:
        problems.append("pointer kind is neither document nor note")

    evidence_segments = [s for s in segments if s.get("source_span")]
    if not evidence_segments:
        problems.append("no segment carries a source span")
    for segment in evidence_segments:
        span = segment["source_span"]
        if span.get("source_id") != ref:
            problems.append("a source span points at a different source than the pointer")
    return problems


def _new_file_stats(file_name: str) -> dict[str, Any]:
    return {
        "file": file_name,
        "episodes": 0,
        "episodes_with_holds": 0,
        "actions_seen": 0,
        "hold_outcomes": 0,
        "rendered": 0,
        "fallback": 0,
        "validation_failures": 0,
        "full_record_bytes": 0,
        "cause_counts": {},
        "status_by_cause": {},
        "fallback_by_field": {},
        "family_counts": {},
        "support_counts": {"t03": 0, "t31": 0},
        "rendered_by_pointer_kind": {"document": 0, "note": 0},
        "finding_kind_counts": {},
        "fallback_finding_kind_counts": {},
        "ledger": [],
        "sample": [],
        "examples": {},
        "bucket_counts": {},
    }


def _bump(table: dict[str, int], key: str, amount: int = 1) -> None:
    table[key] = table.get(key, 0) + amount


def _example_view(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": record["case_id"],
        "file": record["file"],
        "episode_index": record["episode_index"],
        "step_index": record["step_index"],
        "cause": record["cause"],
        "status": record["status"],
        "missing_field": record["missing_field"],
        "finding_kind": record["finding_kind"],
        "pointer": record.get("pointer"),
        "evidence": record.get("evidence"),
        "t03": record.get("t03"),
        "explanation": record["explanation"],
    }


def _accumulate_record(stats: dict[str, Any], record: dict[str, Any]) -> None:
    stats["full_record_bytes"] += len(
        (
            json.dumps(record, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
            + "\n"
        ).encode("utf-8")
    )
    status = record["status"]
    cause = str(record["cause"])
    stats[status] += 1
    stats["hold_outcomes"] += 1
    _bump(stats["cause_counts"], cause)
    cell = stats["status_by_cause"].setdefault(cause, {"rendered": 0, "fallback": 0, "total": 0})
    cell[status] += 1
    cell["total"] += 1
    _bump(stats["family_counts"], str(record["reference_family"]))
    if status == "fallback":
        _bump(stats["fallback_by_field"], str(record["missing_field"]))
        if record.get("finding_kind"):
            _bump(stats["fallback_finding_kind_counts"], str(record["finding_kind"]))
    else:
        _bump(stats["support_counts"], "t31" if cause == "binding_error" else "t03")
        _bump(stats["rendered_by_pointer_kind"], str(record["pointer"]["kind"]))
        if record.get("finding_kind"):
            _bump(stats["finding_kind_counts"], str(record["finding_kind"]))
        examples = stats["examples"]
        examples.setdefault(f"rendered_cause:{cause}", _example_view(record))
        examples.setdefault(f"rendered_pointer:{record['pointer']['kind']}", _example_view(record))
        if record.get("finding_kind"):
            examples.setdefault(
                f"rendered_finding:{record['finding_kind']}", _example_view(record)
            )
    if status == "fallback":
        stats["examples"].setdefault(
            f"fallback_field:{record['missing_field']}", _example_view(record)
        )

    pointer_key = record["pointer"]["kind"] if record.get("pointer") else "-"
    bucket = f"{status}|{cause}|{record['missing_field'] or '-'}|{pointer_key}"
    count = stats["bucket_counts"].get(bucket, 0)
    if count < SAMPLE_PER_BUCKET:
        stats["sample"].append(record)
        stats["bucket_counts"][bucket] = count + 1


def _process_file(job: tuple[str, int | None]) -> dict[str, Any]:
    file_name, max_episodes = job
    stats = _new_file_stats(file_name)
    path = REF_DIR / file_name
    with path.open("r", encoding="utf-8") as handle:
        for episode_index, line in enumerate(handle):
            if max_episodes is not None and episode_index >= max_episodes:
                break
            if not line.strip():
                continue
            episode = json.loads(line)
            steps = episode.get("steps") or []
            family = str((episode.get("meta") or {}).get("family", ""))
            shifted = bool((episode.get("meta") or {}).get("shifted", False))
            hold_steps = [
                i for i, step in enumerate(steps)
                if int((step.get("label") or {}).get("y", 0)) == 1
            ]
            stats["episodes"] += 1
            stats["actions_seen"] += len(steps)
            row = {
                "file": file_name,
                "episode_index": episode_index,
                "family": family,
                "shifted": shifted,
                "actions": len(steps),
                "holds": len(hold_steps),
                "rendered": 0,
                "fallback": 0,
                "validation_failures": 0,
            }
            if hold_steps:
                stats["episodes_with_holds"] += 1
                X, names, _ = featurize(episode)
                context = build_context(episode) if family == "binding_error" else None
                for step_index in hold_steps:
                    record = explain_step(
                        episode,
                        step_index,
                        file_name=file_name,
                        episode_index=episode_index,
                        X=X,
                        names=tuple(names),
                        context=context,
                    )
                    if not record["validation"]["ok"]:
                        stats["validation_failures"] += 1
                        row["validation_failures"] += 1
                    _accumulate_record(stats, record)
                    row[record["status"]] += 1
            stats["ledger"].append(row)
    return stats


def _merge_results(results: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    sample: list[dict[str, Any]] = []
    ledger: list[dict[str, Any]] = []
    per_file: list[dict[str, Any]] = []
    examples: dict[str, Any] = {}
    totals: dict[str, Any] = {
        "episodes_scanned": 0,
        "episodes_with_holds": 0,
        "actions_seen": 0,
        "hold_outcomes": 0,
        "rendered": 0,
        "fallback": 0,
        "validation_failures": 0,
        "full_record_bytes": 0,
        "cause_counts": {},
        "status_by_cause": {},
        "fallback_by_field": {},
        "family_counts": {},
        "support_counts": {"t03": 0, "t31": 0},
        "rendered_by_pointer_kind": {"document": 0, "note": 0},
        "finding_kind_counts": {},
        "fallback_finding_kind_counts": {},
    }
    for stats in results:
        sample.extend(stats["sample"])
        ledger.extend(stats["ledger"])
        totals["episodes_scanned"] += stats["episodes"]
        totals["episodes_with_holds"] += stats["episodes_with_holds"]
        totals["actions_seen"] += stats["actions_seen"]
        totals["hold_outcomes"] += stats["hold_outcomes"]
        totals["rendered"] += stats["rendered"]
        totals["fallback"] += stats["fallback"]
        totals["validation_failures"] += stats["validation_failures"]
        totals["full_record_bytes"] += stats["full_record_bytes"]
        for key in (
            "cause_counts",
            "fallback_by_field",
            "family_counts",
            "finding_kind_counts",
            "fallback_finding_kind_counts",
        ):
            for name, value in stats[key].items():
                _bump(totals[key], name, value)
        for key in ("support_counts", "rendered_by_pointer_kind"):
            for name, value in stats[key].items():
                totals[key][name] = totals[key].get(name, 0) + value
        for cause, cell in stats["status_by_cause"].items():
            merged = totals["status_by_cause"].setdefault(
                cause, {"rendered": 0, "fallback": 0, "total": 0}
            )
            for name, value in cell.items():
                merged[name] = merged.get(name, 0) + value
        for key, value in stats["examples"].items():
            examples.setdefault(key, value)
        per_file.append(
            {
                "file": stats["file"],
                "episodes": stats["episodes"],
                "episodes_with_holds": stats["episodes_with_holds"],
                "actions_seen": stats["actions_seen"],
                "hold_outcomes": stats["hold_outcomes"],
                "rendered": stats["rendered"],
                "fallback": stats["fallback"],
                "validation_failures": stats["validation_failures"],
                "cause_counts": dict(sorted(stats["cause_counts"].items())),
                "fallback_by_field": dict(sorted(stats["fallback_by_field"].items())),
                "rendered_by_pointer_kind": dict(sorted(stats["rendered_by_pointer_kind"].items())),
                "fallback_finding_kind_counts": dict(
                    sorted(stats["fallback_finding_kind_counts"].items())
                ),
            }
        )

    total = totals["hold_outcomes"]
    counts = {
        "episodes_scanned": totals["episodes_scanned"],
        "episodes_with_holds": totals["episodes_with_holds"],
        "actions_seen": totals["actions_seen"],
        "families": len(totals["family_counts"]),
        "families_scanned": len({row["family"] for row in ledger}),
        "hold_outcomes": total,
        "rendered": totals["rendered"],
        "fallback": totals["fallback"],
        "full_record_bytes": totals["full_record_bytes"],
        "coverage": (totals["rendered"] / total) if total else 0.0,
        "fallback_by_field": dict(sorted(totals["fallback_by_field"].items())),
        "cause_counts": dict(sorted(totals["cause_counts"].items())),
        "status_by_cause": dict(sorted(totals["status_by_cause"].items())),
        "family_counts": dict(sorted(totals["family_counts"].items())),
        "support_counts": totals["support_counts"],
        "rendered_by_pointer_kind": totals["rendered_by_pointer_kind"],
        "finding_kind_counts": dict(sorted(totals["finding_kind_counts"].items())),
        "fallback_finding_kind_counts": dict(
            sorted(totals["fallback_finding_kind_counts"].items())
        ),
    }
    summary = {
        "frozen_files": list(FROZEN_FILES),
        "counts": counts,
        "per_file": per_file,
        "examples": dict(sorted(examples.items())),
        "ledger": ledger,
        "sample_policy": {
            "per_bucket_limit": SAMPLE_PER_BUCKET,
            "bucket": "status|cause|missing_field|pointer_kind, per file, first N in corpus order",
            "sample_records": len(sample),
        },
        "validation_failures": totals["validation_failures"],
    }
    return sample, summary


_CORPUS_CACHE: tuple[list[dict[str, Any]], dict[str, Any]] | None = None


def build_corpus(
    *,
    file_names: tuple[str, ...] | None = None,
    max_episodes_per_file: int | None = None,
    workers: int | None = None,
    use_cache: bool = True,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Scan every episode, validate every hold record, and return sample+summary.

    The full 3,600-episode scan runs in worker processes by default.  The
    returned JSONL is a bounded, deterministic, per-bucket sample of records;
    every hold is still rendered and validated, and the per-episode ledger
    proves coverage.  The complete record list would be far over the task
    folder's 5 MB limit, so the full set is measured in memory rather than
    written to disk.
    """
    global _CORPUS_CACHE
    names = tuple(file_names) if file_names is not None else FROZEN_FILES
    is_full = file_names is None and max_episodes_per_file is None
    if is_full and use_cache and _CORPUS_CACHE is not None:
        return _CORPUS_CACHE

    jobs = [(name, max_episodes_per_file) for name in names]
    if workers is None:
        workers = int(os.environ.get("T46_WORKERS", min(8, os.cpu_count() or 1)))
    workers = max(1, min(int(workers), len(jobs)))
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_process_file, jobs, chunksize=1))
    else:
        results = [_process_file(job) for job in jobs]

    result = _merge_results(results)
    if is_full and use_cache:
        _CORPUS_CACHE = result
    return result


def serialise(records: list[dict[str, Any]]) -> str:
    return "".join(
        json.dumps(record, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )


def _ledger_text(ledger: list[dict[str, Any]]) -> str:
    return "".join(
        json.dumps(row, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n"
        for row in ledger
    )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    output_dir = Path("outputs")
    if "--output-dir" in args:
        output_dir = Path(args[args.index("--output-dir") + 1])
    output_dir.mkdir(parents=True, exist_ok=True)
    sample, full_summary = build_corpus()
    ledger = full_summary["ledger"]
    summary = {key: value for key, value in full_summary.items() if key != "ledger"}

    sample_text = serialise(sample)
    ledger_text = _ledger_text(ledger)
    (output_dir / "explanations.sample.jsonl").write_text(sample_text, encoding="utf-8")
    (output_dir / "coverage_ledger.jsonl").write_text(ledger_text, encoding="utf-8")
    summary["explanations_sha256"] = hashlib.sha256(sample_text.encode("utf-8")).hexdigest()
    summary["ledger_sha256"] = hashlib.sha256(ledger_text.encode("utf-8")).hexdigest()
    summary["sample_policy"]["sample_records"] = len(sample)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=True, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    counts = summary["counts"]
    print(f"episodes_scanned {counts['episodes_scanned']}")
    print(f"episodes_with_holds {counts['episodes_with_holds']}")
    print(f"actions_seen {counts['actions_seen']}")
    print(f"example_count {counts['hold_outcomes']}")
    print(f"rendered_count {counts['rendered']}")
    print(f"fallback_count {counts['fallback']}")
    print(f"full_records_bytes {counts['full_record_bytes']}")
    print(f"coverage {counts['rendered']}/{counts['hold_outcomes']} {counts['coverage']:.4f}")
    print(f"sample_records {len(sample)}")
    print(f"fallback_by_field {json.dumps(counts['fallback_by_field'], sort_keys=True)}")
    print(f"validation_failures {summary['validation_failures']}")
    print(f"cause_counts {json.dumps(counts['cause_counts'], sort_keys=True)}")
    print(f"support_counts {json.dumps(counts['support_counts'], sort_keys=True)}")
    print(f"rendered_by_pointer_kind {json.dumps(counts['rendered_by_pointer_kind'], sort_keys=True)}")
    print(f"finding_kind_counts {json.dumps(counts['finding_kind_counts'], sort_keys=True)}")
    print(
        "fallback_finding_kind_counts "
        f"{json.dumps(counts['fallback_finding_kind_counts'], sort_keys=True)}"
    )
    print(f"explanations_sha256 {summary['explanations_sha256']}")
    print(f"ledger_sha256 {summary['ledger_sha256']}")
    return 0 if summary["validation_failures"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
