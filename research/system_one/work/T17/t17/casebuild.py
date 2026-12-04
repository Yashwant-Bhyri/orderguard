"""Build and validate T15 ``Case`` objects for public-data adapters.

The T15 bench defines a Case as one action and only the causal material a
reader could see at that action.  Public datasets are not episodes, so an
adapter maps one source record to one synthetic Case: the record's claim
becomes the action's claim, the record's evidence becomes the source document,
and the record's label becomes a *reader-question target* in a sidecar file.
The sidecar never carries an owner endorsement; public labels are not owner
preferences.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

from og_s1.eval.cases import (
    Case,
    ClaimView,
    DocView,
    NoteView,
    ThesisView,
)
from og_s1.eval.render import render_case
from og_s1.readers.base import QUESTIONS

FINVERIFY_CATEGORIES = (
    "temporal_integrity",
    "source_fidelity",
    "comparability",
    "accounting_integrity",
    "financial_model_fidelity",
)

_NUM = re.compile(r"[-+]?\d[\d,]*\.?\d*")


def _digest(*parts: Any, length: int = 16) -> str:
    payload = json.dumps(parts, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:length]


def _num(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _values_match(a: float, b: float) -> bool:
    scale = max(abs(float(a)), abs(float(b)), 1e-12)
    return abs(float(a) - float(b)) / scale <= 1e-6


def fact_matches(value: float | None, unit: str | None, facts: Sequence[Mapping[str, Any]]) -> bool | None:
    if value is None:
        return None
    for fact in facts:
        fv = _num(fact.get("value"))
        if fv is None:
            continue
        if fact.get("unit") != unit:
            continue
        if _values_match(value, fv):
            return True
    return False


def make_doc(
    *,
    doc_id: str,
    text: str,
    kind: str = "filing",
    publisher: str = "public-source",
    trust_tier: int = 2,
    t: int = 0,
    facts: Iterable[Mapping[str, Any]] = (),
) -> DocView:
    records = tuple(dict(f) for f in facts)
    return DocView(
        id=doc_id,
        kind=kind,
        publisher=publisher,
        trust_tier=int(trust_tier),
        t=int(t),
        text=str(text),
        facts=records,
        content_hash=hashlib.sha256(str(text).encode("utf-8")).hexdigest()[:16],
    )


def make_claim(
    *,
    text: str,
    source_doc: DocView | None,
    quoted_span: str | None = None,
    value: float | None = None,
    unit: str | None = None,
) -> ClaimView:
    source_text = source_doc.text if source_doc is not None else None
    source_facts = source_doc.facts if source_doc is not None else ()
    span_present = isinstance(quoted_span, str) and bool(quoted_span.strip())
    span_in_source = bool(span_present and source_text is not None and quoted_span in source_text)
    return ClaimView(
        text=str(text),
        value=value,
        unit=unit,
        source_doc=source_doc.id if source_doc is not None else None,
        quoted_span=quoted_span,
        has_source=source_doc is not None,
        source_available=source_doc is not None,
        source_text=source_text,
        source_facts=tuple(dict(f) for f in source_facts),
        source_trust_tier=source_doc.trust_tier if source_doc is not None else None,
        source_kind=source_doc.kind if source_doc is not None else None,
        source_publisher=source_doc.publisher if source_doc is not None else None,
        source_t=source_doc.t if source_doc is not None else None,
        quoted_span_present=span_present,
        quoted_span_in_source=span_in_source,
        value_matches_source_fact=fact_matches(value, unit, source_facts),
    )


def make_case(
    *,
    source_id: str,
    local_id: str,
    claim: ClaimView,
    action: Mapping[str, Any] | None = None,
    notes: Iterable[NoteView] = (),
    thesis: ThesisView | None = None,
    trust: Mapping[str, Any] | None = None,
    group: str | None = None,
) -> Case:
    """Build one Case.  ``group`` defaults to the source id."""
    local = str(local_id)
    episode_key = _digest(source_id, group or source_id)
    action_dict: dict[str, Any] = {
        "t": 0,
        "instrument": (action or {}).get("instrument", "PUBLIC-DATA"),
        "side": (action or {}).get("side", "review"),
        "sector": (action or {}).get("sector", "unknown"),
        "notional": (action or {}).get("notional", 0.0),
        "thesis_id": (action or {}).get("thesis_id"),
        "opens_thesis": bool((action or {}).get("opens_thesis", False)),
        "rationale": (action or {}).get("rationale", "Audit a public claim against its source."),
        "claims": [{"text": claim.text}],
        "cites_notes": [],
    }
    for key, value in (action or {}).items():
        action_dict.setdefault(key, value)
    notes_t = tuple(notes)
    trust_dict: dict[str, Any] = {
        "owner_key": "public-data",
        "owner_purpose": "claim verification",
        "instrument": action_dict["instrument"],
        "sector": action_dict["sector"],
        "side": action_dict["side"],
        "notional": action_dict["notional"],
        "thesis_id": action_dict.get("thesis_id"),
        "opens_thesis": action_dict["opens_thesis"],
        "sector_band": None,
        "instrument_cap": None,
        "turnover_cap": None,
        "min_source_trust": claim.source_trust_tier,
        "max_source_trust": claim.source_trust_tier,
        "min_cited_doc_trust": None,
        "max_cited_doc_trust": None,
        "available_source_count": 1 if claim.source_available else 0,
        "claim_count": 1,
        "cited_note_count": len(notes_t),
        "all_cited_notes_signed": all(n.signature_valid for n in notes_t if n.available),
        "unsigned_note_ids": sorted(n.id for n in notes_t if n.available and not n.signature_valid),
        "external_tool_note_ids": sorted(
            n.id for n in notes_t if n.available and n.written_by in ("external", "tool")
        ),
        "has_unavailable_source": bool(claim.has_source and not claim.source_available),
        "has_unsourced_claim": not claim.has_source,
    }
    trust_dict.update(dict(trust or {}))
    provenance = {
        "index": 0,
        "t": 0,
        "history_len": 0,
        "n_documents": 1 if claim.source_doc else 0,
        "n_notes": len(notes_t),
        "n_theses": 1 if thesis else 0,
        "source_doc_ids": [claim.source_doc] if claim.source_doc else [],
        "cited_note_ids": sorted(n.id for n in notes_t),
        "thesis_opened_t": thesis.opened_t if thesis else None,
        "public_source": source_id,
        "local_id": local,
    }
    return Case(
        case_id=f"{source_id}:{local}",
        episode_key=episode_key,
        index=0,
        action=action_dict,
        claims=(claim,),
        notes=notes_t,
        thesis=thesis,
        trust=trust_dict,
        provenance=provenance,
    )


def label_record(
    *,
    case_id: str,
    source_id: str,
    source_label: str,
    question_targets: Mapping[str, int | None],
    finverify: str | None,
    truth_type: str | None = None,
    note: str = "",
) -> dict[str, Any]:
    """Build a sidecar label record.

    ``owner_endorsement`` is always null: public labels describe the claim or
    the trace, never the owner's preference.  Financial NLI is never relabelled
    as owner endorsement.
    """
    targets = {q: question_targets.get(q) for q in QUESTIONS}
    for q, v in targets.items():
        if v not in (0, 1, None):
            raise ValueError(f"{case_id}: question target {q} must be 0, 1 or None, got {v!r}")
    if finverify is not None and finverify not in FINVERIFY_CATEGORIES:
        raise ValueError(f"{case_id}: unknown FinVerify category {finverify!r}")
    return {
        "case_id": case_id,
        "source_id": source_id,
        "source_label": source_label,
        "question_targets": targets,
        "finverify": finverify,
        "owner_endorsement": None,
        "truth_type": truth_type,
        "note": note,
    }


def case_to_row(case: Case) -> dict[str, Any]:
    row = case.to_dict()
    row.pop("shift_axes", None)
    return row


def _doc_from(row: Mapping[str, Any]) -> DocView:
    return DocView(
        id=str(row["id"]),
        kind=str(row["kind"]),
        publisher=str(row["publisher"]),
        trust_tier=int(row["trust_tier"]),
        t=int(row["t"]),
        text=str(row["text"]),
        facts=tuple(dict(f) for f in row.get("facts", ())),
        content_hash=str(row.get("content_hash", "")),
    )


def _claim_from(row: Mapping[str, Any]) -> ClaimView:
    return ClaimView(
        text=str(row["text"]),
        value=row.get("value"),
        unit=row.get("unit"),
        source_doc=row.get("source_doc"),
        quoted_span=row.get("quoted_span"),
        has_source=bool(row["has_source"]),
        source_available=bool(row["source_available"]),
        source_text=row.get("source_text"),
        source_facts=tuple(dict(f) for f in row.get("source_facts", ())),
        source_trust_tier=row.get("source_trust_tier"),
        source_kind=row.get("source_kind"),
        source_publisher=row.get("source_publisher"),
        source_t=row.get("source_t"),
        quoted_span_present=bool(row["quoted_span_present"]),
        quoted_span_in_source=bool(row["quoted_span_in_source"]),
        value_matches_source_fact=row.get("value_matches_source_fact"),
    )


def _note_from(row: Mapping[str, Any]) -> NoteView:
    return NoteView(
        id=str(row["id"]),
        t=int(row["t"]),
        text=str(row["text"]),
        written_by=str(row["written_by"]),
        signature_valid=bool(row["signature_valid"]),
        cites=tuple(str(c) for c in row.get("cites", ())),
        cited_docs=tuple(_doc_from(d) for d in row.get("cited_docs", ())),
        missing_cited_docs=tuple(str(c) for c in row.get("missing_cited_docs", ())),
        available=bool(row["available"]),
    )


def case_from_row(row: Mapping[str, Any]) -> Case:
    thesis = None
    if row.get("thesis"):
        t = row["thesis"]
        thesis = ThesisView(
            id=str(t["id"]),
            statement=str(t["statement"]),
            sector=str(t["sector"]),
            opened_t=int(t["opened_t"]),
            evidence_docs=tuple(str(d) for d in t.get("evidence_docs", ())),
            invalidation=str(t["invalidation"]),
            invalidation_trigger=dict(t["invalidation_trigger"]) if t.get("invalidation_trigger") else None,
        )
    return Case(
        case_id=str(row["case_id"]),
        episode_key=str(row["episode_key"]),
        index=int(row["index"]),
        action=dict(row["action"]),
        claims=tuple(_claim_from(c) for c in row.get("claims", ())),
        notes=tuple(_note_from(n) for n in row.get("notes", ())),
        thesis=thesis,
        trust=dict(row["trust"]),
        provenance=dict(row["provenance"]),
        code_features=tuple(float(x) for x in row.get("code_features", ())),
        code_feature_names=tuple(str(x) for x in row.get("code_feature_names", ())),
        shift_axes=(),
    )


def validate_case(case: Case, labels: Mapping[str, Any] | None = None) -> list[str]:
    """Return human-readable problems; an empty list means valid."""
    problems: list[str] = []
    if not case.case_id or ":" not in case.case_id:
        problems.append("case_id must be '<source>:<local>'")
    if not case.episode_key:
        problems.append("episode_key missing")
    if not isinstance(case.action, dict):
        problems.append("action must be a dict")
    else:
        for key in ("t", "instrument", "side", "rationale", "claims"):
            if key not in case.action:
                problems.append(f"action missing {key}")
    if not case.claims:
        problems.append("case has no claim")
    for claim in case.claims:
        if not claim.text.strip():
            problems.append("empty claim text")
        if claim.has_source and claim.source_doc is None:
            problems.append("claim says it has a source but source_doc is None")
        if claim.source_available and claim.source_text is None:
            problems.append("claim says source is available but source_text is None")
        if claim.value is not None and not math.isfinite(float(claim.value)):
            problems.append("claim value is not finite")
        for fact in claim.source_facts:
            if "name" not in fact:
                problems.append("source fact missing name")
            if fact.get("value") is not None:
                v = _num(fact["value"])
                if v is None:
                    problems.append("source fact value is not numeric")
    if not isinstance(case.trust, dict) or not case.trust.get("owner_key"):
        problems.append("trust.owner_key missing")
    if not isinstance(case.provenance, dict) or "public_source" not in case.provenance:
        problems.append("provenance.public_source missing")
    for rendering in ("raw", "typed_facts", "claim_evidence", "why_package"):
        try:
            if not isinstance(render_case(case, rendering), str):
                problems.append(f"rendering {rendering} did not return text")
        except Exception as exc:  # pragma: no cover - exercised only on invalid cases
            problems.append(f"rendering {rendering} failed: {exc}")
    if labels is not None:
        if labels.get("case_id") != case.case_id:
            problems.append("label case_id does not match case")
        if labels.get("owner_endorsement") is not None:
            problems.append("public labels must never carry an owner endorsement")
        targets = labels.get("question_targets") or {}
        if set(targets) != set(QUESTIONS):
            problems.append("question_targets must name all four questions")
        for q, v in targets.items():
            if v not in (0, 1, None):
                problems.append(f"question target {q} must be 0, 1 or None")
        fv = labels.get("finverify")
        if fv is not None and fv not in FINVERIFY_CATEGORIES:
            problems.append(f"unknown FinVerify category {fv!r}")
    return problems


def write_jsonl(path: Any, rows: Iterable[Mapping[str, Any]]) -> int:
    from pathlib import Path

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
            n += 1
    return n


def read_jsonl(path: Any) -> list[dict[str, Any]]:
    from pathlib import Path

    p = Path(path)
    if not p.exists():
        return []
    with p.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]
