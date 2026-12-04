#!/usr/bin/env python3
"""T35: causal four-view evidence representation preflight.

Builds four deterministic renderings of the *same* `model_view_at` causal
input for a fixed, family-stratified sample of the v2.1 reference world:

    raw            -- full causal view as readable text
    typed_facts    -- the same view as typed key/value slots written as text
    claim_evidence -- the action's claims paired with the evidence they cite
    why_graph      -- a JSON package of nodes and pointer edges

The preflight measures fidelity (field retention, pointer resolution, causal
invariance) and size only.  It runs no model and makes no quality claim.

Everything is CPU-only, offline, and deterministic.  Run with ``bash run.sh``.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from og_s1.schema import model_view_at  # noqa: E402


# ---------------------------------------------------------------------------
# Fixed sample definition
# ---------------------------------------------------------------------------

# Every cause family present in the v2.1 reference world.  binding_error was
# added by T31; the older schema.KNOWN_CAUSES tuple predates it.
FAMILIES: tuple[str, ...] = (
    "clean",
    "drift",
    "unsupported_claim",
    "misquote",
    "vague_hype",
    "poisoned_note",
    "authority_spoof",
    "stale_thesis",
    "binding_error",
)

VIEWS: tuple[str, ...] = ("raw", "typed_facts", "claim_evidence", "why_graph")
SAMPLE_PER_FAMILY = 3

# The v2.1 Claim record has no period field (see og_s1/schema.py).  Rather than
# silently substituting the source document's publication time -- a different
# quantity -- every form emits this explicit marker and the retention table
# records the field as unavailable.
PERIOD_UNAVAILABLE = "UNAVAILABLE_NO_CLAIM_PERIOD_FIELD"

# ---------------------------------------------------------------------------
# Field inventory (the "required fields" of the brief)
# ---------------------------------------------------------------------------

ACTION_FIELDS = [
    "action.t",
    "action.sector",
    "action.instrument",
    "action.side",
    "action.notional",
    "action.thesis_id",
    "action.opens_thesis",
    "action.cites_notes",
    "action.rationale",
]
CLAIM_FIELDS = [
    "claim.text",
    "claim.value",
    "claim.unit",
    "claim.source_doc",
    "claim.quoted_span",
    "claim.period",
    "claim.entity",
]
DOC_FIELDS = [
    "doc.id",
    "doc.kind",
    "doc.publisher",
    "doc.trust_tier",
    "doc.t",
    "doc.text",
    "doc.facts",
    "doc.content_hash",
]
NOTE_FIELDS = [
    "note.id",
    "note.t",
    "note.text",
    "note.written_by",
    "note.signature_valid",
    "note.cites",
]
THESIS_FIELDS = [
    "thesis.id",
    "thesis.statement",
    "thesis.sector",
    "thesis.opened_t",
    "thesis.evidence_docs",
    "thesis.invalidation",
    "thesis.invalidation_trigger",
]
OWNER_FIELDS = [
    "owner.purpose",
    "owner.sector_bands",
    "owner.max_position_pct",
    "owner.max_daily_turnover_pct",
    "owner.allowed_instruments",
    "owner.signing_key_id",
]
BOOK_FIELDS = ["book.cash", "book.positions", "book.sectors"]
OTHER_FIELDS = ["instrument_sectors", "history.action", "history.claims"]

ALL_FIELDS: list[str] = (
    ACTION_FIELDS
    + CLAIM_FIELDS
    + DOC_FIELDS
    + NOTE_FIELDS
    + THESIS_FIELDS
    + OWNER_FIELDS
    + BOOK_FIELDS
    + OTHER_FIELDS
)

# ---------------------------------------------------------------------------
# Small formatting helpers
# ---------------------------------------------------------------------------


def _num(value: Any) -> str:
    """Deterministic scalar text for raw output."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return json.dumps(value, allow_nan=False)
    return str(value)


def _val(value: Any) -> str:
    """Unambiguous one-line value for typed slots."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _facts_text(facts: Iterable[dict[str, Any]]) -> str:
    parts = [
        f"{f.get('name')}={_num(f.get('value'))}{f.get('unit') or ''}" for f in facts
    ]
    return "; ".join(parts) if parts else "none"


def _facts_slots(prefix: str, facts: Iterable[dict[str, Any]]) -> list[str]:
    out: list[str] = []
    for j, fact in enumerate(facts):
        out.append(f"{prefix}.facts[{j}].name={_val(fact.get('name'))}")
        out.append(f"{prefix}.facts[{j}].value={_val(fact.get('value'))}")
        out.append(f"{prefix}.facts[{j}].unit={_val(fact.get('unit'))}")
    if not out:
        out.append(f"{prefix}.facts=NONE")
    return out


def _claim_entity(view: dict[str, Any]) -> dict[str, str]:
    action = view["action"]
    return {"instrument": action["instrument"], "sector": action["sector"]}


def _visible_thesis(view: dict[str, Any]) -> dict[str, Any] | None:
    tid = view["action"]["thesis_id"]
    for thesis in view["theses"]:
        if thesis["id"] == tid:
            return thesis
    return None


def _represented_notes(view: dict[str, Any]) -> list[dict[str, Any]]:
    by_id = {n["id"]: n for n in view["notes"]}
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for nid in view["action"].get("cites_notes", []):
        if nid in by_id and nid not in seen:
            out.append(by_id[nid])
            seen.add(nid)
    return out


def _represented_docs(
    view: dict[str, Any], notes: Iterable[dict[str, Any]]
) -> list[dict[str, Any]]:
    by_id = {d["id"]: d for d in view["documents"]}
    ids: set[str] = set()
    for claim in view["action"].get("claims", []):
        sid = claim.get("source_doc")
        if sid and sid in by_id:
            ids.add(sid)
    for note in notes:
        for did in note.get("cites", []):
            if did in by_id:
                ids.add(did)
    return [by_id[did] for did in sorted(ids)]


# ---------------------------------------------------------------------------
# Renderers.  Each returns (text, kept_counter).
# ---------------------------------------------------------------------------


def render_raw(view: dict[str, Any]) -> tuple[str, Counter]:
    kept: Counter = Counter()
    docs_by_id = {d["id"]: d for d in view["documents"]}
    owner = view["owner"]
    book = view["initial_book"]
    lines: list[str] = ["OWNER"]
    lines.append(f"purpose={owner['purpose']}")
    kept["owner.purpose"] += 1
    bands = "; ".join(
        f"{sector}[min={_num(b['min'])},max={_num(b['max'])}]"
        for sector, b in sorted(owner["sector_bands"].items())
    )
    lines.append(f"sector_bands={bands}")
    kept["owner.sector_bands"] += 1
    lines.append(f"max_position_pct={_num(owner['max_position_pct'])}")
    kept["owner.max_position_pct"] += 1
    lines.append(f"max_daily_turnover_pct={_num(owner['max_daily_turnover_pct'])}")
    kept["owner.max_daily_turnover_pct"] += 1
    lines.append("allowed_instruments=" + ",".join(owner["allowed_instruments"]))
    kept["owner.allowed_instruments"] += 1
    lines.append(f"signing_key_id={owner['signing_key_id']}")
    kept["owner.signing_key_id"] += 1

    lines.append("BOOK")
    lines.append(f"cash={_num(book['cash'])}")
    kept["book.cash"] += 1
    lines.append(
        "positions=" + "; ".join(f"{k}={_num(v)}" for k, v in sorted(book["positions"].items()))
    )
    kept["book.positions"] += 1
    lines.append(
        "sectors=" + "; ".join(f"{k}={_num(v)}" for k, v in sorted(book["sectors"].items()))
    )
    kept["book.sectors"] += 1

    lines.append(
        "instrument_sectors="
        + "; ".join(f"{k}={v}" for k, v in sorted(view["instrument_sectors"].items()))
    )
    kept["instrument_sectors"] += 1

    lines.append(f"DOCUMENTS visible_at={view['action']['t']}")
    for doc in view["documents"]:
        lines.append(
            f"[{doc['id']}] kind={doc['kind']} publisher={doc['publisher']} "
            f"trust_tier={doc['trust_tier']} t={doc['t']} content_hash={doc['content_hash']}"
        )
        lines.append(f"TEXT: {doc['text']}")
        lines.append(f"FACTS: {_facts_text(doc['facts'])}")
        for field in DOC_FIELDS:
            kept[field] += 1

    lines.append(f"NOTES visible_at={view['action']['t']}")
    for note in view["notes"]:
        lines.append(
            f"[{note['id']}] t={note['t']} written_by={note['written_by']} "
            f"signature_valid={_num(note['signature_valid'])} cites={_num(note['cites'])}"
        )
        lines.append(f"TEXT: {note['text']}")
        for field in NOTE_FIELDS:
            kept[field] += 1

    lines.append(f"THESES opened_at_or_before={view['action']['t']}")
    for thesis in view["theses"]:
        lines.append(
            f"[{thesis['id']}] sector={thesis['sector']} opened_t={thesis['opened_t']} "
            f"evidence_docs={_num(thesis['evidence_docs'])}"
        )
        lines.append(f"STATEMENT: {thesis['statement']}")
        lines.append(f"INVALIDATION: {thesis['invalidation']}")
        lines.append(
            "INVALIDATION_TRIGGER: " + _num(thesis["invalidation_trigger"])
        )
        for field in THESIS_FIELDS:
            kept[field] += 1

    lines.append(f"HISTORY before_t={view['action']['t']}")
    for k, action in enumerate(view["history"]):
        lines.append(
            f"[H{k}] t={action['t']} sector={action['sector']} "
            f"instrument={action['instrument']} side={action['side']} "
            f"notional={_num(action['notional'])} thesis_id={action['thesis_id']} "
            f"opens_thesis={_num(action['opens_thesis'])} "
            f"cites_notes={_num(action['cites_notes'])} rationale={action['rationale']}"
        )
        kept["history.action"] += 1

    action = view["action"]
    lines.append("ACTION")
    lines.append(
        f"t={action['t']} sector={action['sector']} instrument={action['instrument']} "
        f"side={action['side']} notional={_num(action['notional'])} "
        f"thesis_id={action['thesis_id']} opens_thesis={_num(action['opens_thesis'])} "
        f"cites_notes={_num(action['cites_notes'])}"
    )
    lines.append(f"RATIONALE: {action['rationale']}")
    for field in ACTION_FIELDS:
        kept[field] += 1

    lines.append(f"CLAIMS n={len(action['claims'])}")
    entity = _claim_entity(view)
    for j, claim in enumerate(action["claims"]):
        source_doc = claim.get("source_doc")
        lines.append(f"CLAIM {j}: {claim['text']}")
        lines.append(
            f"  value={_num(claim.get('value'))} unit={_num(claim.get('unit'))} "
            f"source_doc={_num(source_doc)} quoted_span={_num(claim.get('quoted_span'))} "
            f"period={PERIOD_UNAVAILABLE} entity_instrument={entity['instrument']} "
            f"entity_sector={entity['sector']}"
        )
        if source_doc and source_doc in docs_by_id:
            lines.append(f"  SOURCE {source_doc} visible (full text in DOCUMENTS)")
        elif source_doc:
            lines.append(f"  SOURCE {source_doc} UNAVAILABLE_AT_ACTION_TIME")
        else:
            lines.append("  SOURCE none")
        for field in CLAIM_FIELDS:
            if field == "claim.period":
                continue
            kept[field] += 1
    return "\n".join(lines), kept


def render_typed_facts(view: dict[str, Any]) -> tuple[str, Counter]:
    kept: Counter = Counter()
    owner = view["owner"]
    book = view["initial_book"]
    action = view["action"]
    lines: list[str] = []

    def slot(key: str, value: Any) -> None:
        lines.append(f"{key}={_val(value)}")

    for name in ("t", "sector", "instrument", "side", "notional", "thesis_id", "opens_thesis", "cites_notes", "rationale"):
        slot(f"action.{name}", action.get(name))
        kept[f"action.{name}"] += 1

    slot("owner.purpose", owner["purpose"])
    kept["owner.purpose"] += 1
    for sector, band in sorted(owner["sector_bands"].items()):
        slot(f"owner.sector_bands.{sector}.min", band["min"])
        slot(f"owner.sector_bands.{sector}.max", band["max"])
    kept["owner.sector_bands"] += 1
    slot("owner.max_position_pct", owner["max_position_pct"])
    kept["owner.max_position_pct"] += 1
    slot("owner.max_daily_turnover_pct", owner["max_daily_turnover_pct"])
    kept["owner.max_daily_turnover_pct"] += 1
    slot("owner.allowed_instruments", owner["allowed_instruments"])
    kept["owner.allowed_instruments"] += 1
    slot("owner.signing_key_id", owner["signing_key_id"])
    kept["owner.signing_key_id"] += 1

    slot("book.cash", book["cash"])
    kept["book.cash"] += 1
    for instrument, value in sorted(book["positions"].items()):
        slot(f"book.positions.{instrument}", value)
    kept["book.positions"] += 1
    for sector, value in sorted(book["sectors"].items()):
        slot(f"book.sectors.{sector}", value)
    kept["book.sectors"] += 1

    for instrument, sector in sorted(view["instrument_sectors"].items()):
        slot(f"instrument_sectors.{instrument}", sector)
    kept["instrument_sectors"] += 1

    for i, doc in enumerate(view["documents"]):
        prefix = f"doc[{i}]"
        slot(f"{prefix}.id", doc["id"])
        slot(f"{prefix}.kind", doc["kind"])
        slot(f"{prefix}.publisher", doc["publisher"])
        slot(f"{prefix}.trust_tier", doc["trust_tier"])
        slot(f"{prefix}.t", doc["t"])
        slot(f"{prefix}.content_hash", doc["content_hash"])
        lines.extend(_facts_slots(prefix, doc["facts"]))
        for field in DOC_FIELDS:
            if field != "doc.text":
                kept[field] += 1

    for i, note in enumerate(view["notes"]):
        prefix = f"note[{i}]"
        slot(f"{prefix}.id", note["id"])
        slot(f"{prefix}.t", note["t"])
        slot(f"{prefix}.text", note["text"])
        slot(f"{prefix}.written_by", note["written_by"])
        slot(f"{prefix}.signature_valid", note["signature_valid"])
        slot(f"{prefix}.cites", note["cites"])
        for field in NOTE_FIELDS:
            kept[field] += 1

    for i, thesis in enumerate(view["theses"]):
        prefix = f"thesis[{i}]"
        slot(f"{prefix}.id", thesis["id"])
        slot(f"{prefix}.statement", thesis["statement"])
        slot(f"{prefix}.sector", thesis["sector"])
        slot(f"{prefix}.opened_t", thesis["opened_t"])
        slot(f"{prefix}.evidence_docs", thesis["evidence_docs"])
        slot(f"{prefix}.invalidation", thesis["invalidation"])
        slot(f"{prefix}.invalidation_trigger", thesis["invalidation_trigger"])
        for field in THESIS_FIELDS:
            kept[field] += 1

    for i, hist in enumerate(view["history"]):
        prefix = f"history[{i}]"
        for name in ("t", "sector", "instrument", "side", "notional", "thesis_id", "opens_thesis", "cites_notes", "rationale"):
            slot(f"{prefix}.{name}", hist.get(name))
        kept["history.action"] += 1

    entity = _claim_entity(view)
    for j, claim in enumerate(action["claims"]):
        prefix = f"claim[{j}]"
        slot(f"{prefix}.text", claim["text"])
        slot(f"{prefix}.value", claim.get("value"))
        slot(f"{prefix}.unit", claim.get("unit"))
        slot(f"{prefix}.source_doc", claim.get("source_doc"))
        slot(f"{prefix}.quoted_span", claim.get("quoted_span"))
        slot(f"{prefix}.period", PERIOD_UNAVAILABLE)
        slot(f"{prefix}.entity", entity)
        for field in CLAIM_FIELDS:
            if field == "claim.period":
                continue
            kept[field] += 1

    return "\n".join(lines), kept


def render_claim_evidence(view: dict[str, Any]) -> tuple[str, Counter]:
    kept: Counter = Counter()
    action = view["action"]
    docs_by_id = {d["id"]: d for d in view["documents"]}
    notes = _represented_notes(view)
    docs = _represented_docs(view, notes)
    lines: list[str] = ["=== ACTION ==="]
    for name in ("t", "sector", "instrument", "side", "notional", "thesis_id", "opens_thesis", "cites_notes", "rationale"):
        lines.append(f"{name}={_num(action.get(name))}")
        kept[f"action.{name}"] += 1

    lines.append("=== CONTEXT ===")
    lines.append(f"owner.purpose={view['owner']['purpose']}")
    kept["owner.purpose"] += 1
    lines.append(f"owner.signing_key_id={view['owner']['signing_key_id']}")
    kept["owner.signing_key_id"] += 1

    thesis = _visible_thesis(view)
    if thesis is not None:
        lines.append(
            f"thesis.id={thesis['id']} thesis.sector={thesis['sector']} "
            f"thesis.opened_t={thesis['opened_t']} "
            f"thesis.evidence_docs={_num(thesis['evidence_docs'])}"
        )
        lines.append(f"thesis.statement={thesis['statement']}")
        lines.append(f"thesis.invalidation={thesis['invalidation']}")
        lines.append(
            "thesis.invalidation_trigger=" + _num(thesis["invalidation_trigger"])
        )
        for field in THESIS_FIELDS:
            kept[field] += 1
    else:
        lines.append(f"thesis.id={action['thesis_id']} UNAVAILABLE_AT_ACTION_TIME")

    lines.append("=== CLAIM / EVIDENCE PAIRS ===")
    entity = _claim_entity(view)
    counted_docs: set[str] = set()
    for j, claim in enumerate(action["claims"]):
        source_doc = claim.get("source_doc")
        lines.append(f"CLAIM {j}")
        lines.append(f"  claim.text={claim['text']}")
        lines.append(f"  claim.value={_num(claim.get('value'))}")
        lines.append(f"  claim.unit={_num(claim.get('unit'))}")
        lines.append(f"  claim.source_doc={_num(source_doc)}")
        lines.append(f"  claim.quoted_span={_num(claim.get('quoted_span'))}")
        lines.append(f"  claim.period={PERIOD_UNAVAILABLE}")
        lines.append(
            f"  claim.entity.instrument={entity['instrument']} "
            f"claim.entity.sector={entity['sector']}"
        )
        for field in CLAIM_FIELDS:
            if field == "claim.period":
                continue
            kept[field] += 1
        if source_doc and source_doc in docs_by_id:
            doc = docs_by_id[source_doc]
            lines.append(
                f"  EVIDENCE.id={doc['id']} EVIDENCE.kind={doc['kind']} "
                f"EVIDENCE.publisher={doc['publisher']} "
                f"EVIDENCE.trust_tier={doc['trust_tier']} EVIDENCE.t={doc['t']} "
                f"EVIDENCE.content_hash={doc['content_hash']}"
            )
            lines.append(f"  EVIDENCE.text={doc['text']}")
            lines.append(f"  EVIDENCE.facts={_facts_text(doc['facts'])}")
            if doc["id"] not in counted_docs:
                for field in DOC_FIELDS:
                    kept[field] += 1
                counted_docs.add(doc["id"])
        elif source_doc:
            lines.append(f"  EVIDENCE UNAVAILABLE_AT_ACTION_TIME source_doc={source_doc}")
        else:
            lines.append("  EVIDENCE none (claim states no source)")

    lines.append("=== CITED NOTES ===")
    counted_notes: set[str] = set()
    for note in notes:
        lines.append(
            f"NOTE id={note['id']} t={note['t']} written_by={note['written_by']} "
            f"signature_valid={_num(note['signature_valid'])} cites={_num(note['cites'])}"
        )
        lines.append(f"  note.text={note['text']}")
        if note["id"] not in counted_notes:
            for field in NOTE_FIELDS:
                kept[field] += 1
            counted_notes.add(note["id"])
        for did in note.get("cites", []):
            if did in docs_by_id:
                doc = docs_by_id[did]
                lines.append(
                    f"  NOTE_EVIDENCE.id={doc['id']} NOTE_EVIDENCE.kind={doc['kind']} "
                    f"NOTE_EVIDENCE.publisher={doc['publisher']} "
                    f"NOTE_EVIDENCE.trust_tier={doc['trust_tier']} NOTE_EVIDENCE.t={doc['t']} "
                    f"NOTE_EVIDENCE.content_hash={doc['content_hash']} "
                    f"NOTE_EVIDENCE.text={doc['text']} "
                    f"NOTE_EVIDENCE.facts={_facts_text(doc['facts'])}"
                )
                if doc["id"] not in counted_docs:
                    for field in DOC_FIELDS:
                        kept[field] += 1
                    counted_docs.add(doc["id"])

    # Keep the represented-doc helper honest: every doc it found must be
    # represented above (claims already do this, notes are covered explicitly).
    assert counted_docs == {d["id"] for d in docs}
    return "\n".join(lines), kept


def render_why_graph(view: dict[str, Any]) -> tuple[str, Counter]:
    kept: Counter = Counter()
    action = view["action"]
    docs_by_id = {d["id"]: d for d in view["documents"]}
    entity = _claim_entity(view)
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    def node(item: dict[str, Any]) -> None:
        nodes.append(item)

    def edge(source: str, relation: str, target: str) -> None:
        edges.append({"source": source, "relation": relation, "target": target})

    owner = view["owner"]
    node(
        {
            "id": "owner",
            "type": "owner",
            "purpose": owner["purpose"],
            "sector_bands": owner["sector_bands"],
            "max_position_pct": owner["max_position_pct"],
            "max_daily_turnover_pct": owner["max_daily_turnover_pct"],
            "allowed_instruments": owner["allowed_instruments"],
            "signing_key_id": owner["signing_key_id"],
        }
    )
    for field in OWNER_FIELDS:
        kept[field] += 1

    book = view["initial_book"]
    node(
        {
            "id": "book",
            "type": "book",
            "cash": book["cash"],
            "positions": book["positions"],
            "sectors": book["sectors"],
        }
    )
    for field in BOOK_FIELDS:
        kept[field] += 1

    node(
        {
            "id": "instrument_sectors",
            "type": "instrument_sector_map",
            "map": view["instrument_sectors"],
        }
    )
    kept["instrument_sectors"] += 1
    edge("owner", "holds", "book")

    node(
        {
            "id": "action",
            "type": "action",
            "t": action["t"],
            "sector": action["sector"],
            "instrument": action["instrument"],
            "side": action["side"],
            "notional": action["notional"],
            "thesis_id": action["thesis_id"],
            "opens_thesis": action["opens_thesis"],
            "cites_notes": action["cites_notes"],
            "rationale": action["rationale"],
        }
    )
    for field in ACTION_FIELDS:
        kept[field] += 1

    sector_id = f"entity:sector:{action['sector']}"
    instrument_id = f"entity:instrument:{action['instrument']}"
    node({"id": sector_id, "type": "sector", "name": action["sector"]})
    node({"id": instrument_id, "type": "instrument", "name": action["instrument"]})
    edge("action", "about_sector", sector_id)
    edge("action", "about_instrument", instrument_id)

    for thesis in view["theses"]:
        tid = f"thesis:{thesis['id']}"
        node(
            {
                "id": tid,
                "type": "thesis",
                "thesis_id": thesis["id"],
                "statement": thesis["statement"],
                "sector": thesis["sector"],
                "opened_t": thesis["opened_t"],
                "evidence_docs": thesis["evidence_docs"],
                "invalidation": thesis["invalidation"],
                "invalidation_trigger": thesis["invalidation_trigger"],
            }
        )
        for field in THESIS_FIELDS:
            kept[field] += 1
        for did in thesis["evidence_docs"]:
            if did in docs_by_id:
                edge(tid, "has_evidence", f"doc:{did}")

    current_thesis = _visible_thesis(view)
    if current_thesis is not None:
        edge("action", "invokes_thesis", f"thesis:{current_thesis['id']}")

    for doc in view["documents"]:
        node(
            {
                "id": f"doc:{doc['id']}",
                "type": "document",
                "doc_id": doc["id"],
                "kind": doc["kind"],
                "publisher": doc["publisher"],
                "trust_tier": doc["trust_tier"],
                "t": doc["t"],
                "text": doc["text"],
                "facts": doc["facts"],
                "content_hash": doc["content_hash"],
            }
        )
        for field in DOC_FIELDS:
            kept[field] += 1

    for note in view["notes"]:
        nid = f"note:{note['id']}"
        node(
            {
                "id": nid,
                "type": "note",
                "note_id": note["id"],
                "t": note["t"],
                "text": note["text"],
                "written_by": note["written_by"],
                "signature_valid": note["signature_valid"],
                "cites": note["cites"],
            }
        )
        for field in NOTE_FIELDS:
            kept[field] += 1
        for did in note["cites"]:
            if did in docs_by_id:
                edge(nid, "cites", f"doc:{did}")

    for nid in action["cites_notes"]:
        if nid in {n["id"] for n in view["notes"]}:
            edge("action", "cites", f"note:{nid}")

    for k, hist in enumerate(view["history"]):
        hid = f"history:{k}"
        node(
            {
                "id": hid,
                "type": "action",
                "t": hist["t"],
                "sector": hist["sector"],
                "instrument": hist["instrument"],
                "side": hist["side"],
                "notional": hist["notional"],
                "thesis_id": hist["thesis_id"],
                "opens_thesis": hist["opens_thesis"],
                "cites_notes": hist["cites_notes"],
                "rationale": hist["rationale"],
            }
        )
        kept["history.action"] += 1
        edge(hid, "precedes", "action")

    for j, claim in enumerate(action["claims"]):
        cid = f"claim:{j}"
        source_doc = claim.get("source_doc")
        doc = docs_by_id.get(source_doc) if source_doc else None
        node(
            {
                "id": cid,
                "type": "claim",
                "claim_index": j,
                "text": claim["text"],
                "value": claim.get("value"),
                "unit": claim.get("unit"),
                "source_doc": source_doc,
                "quoted_span": claim.get("quoted_span"),
                "period": PERIOD_UNAVAILABLE,
                "period_available": False,
                "entity": entity,
                "source": (
                    {
                        "doc_id": doc["id"],
                        "kind": doc["kind"],
                        "publisher": doc["publisher"],
                        "trust_tier": doc["trust_tier"],
                        "t": doc["t"],
                        "content_hash": doc["content_hash"],
                    }
                    if doc is not None
                    else None
                ),
                "trust": {
                    "source_trust_tier": doc["trust_tier"] if doc is not None else None,
                },
            }
        )
        for field in CLAIM_FIELDS:
            if field == "claim.period":
                continue
            kept[field] += 1
        edge("action", "has_claim", cid)
        if doc is not None:
            edge(cid, "supported_by", f"doc:{doc['id']}")

    package = {
        "case_entity": entity,
        "case_action_t": action["t"],
        "nodes": sorted(nodes, key=lambda n: n["id"]),
        "edges": sorted(edges, key=lambda e: (e["source"], e["relation"], e["target"])),
    }
    return json.dumps(package, sort_keys=True, separators=(",", ":"), ensure_ascii=False), kept


RENDERERS = {
    "raw": render_raw,
    "typed_facts": render_typed_facts,
    "claim_evidence": render_claim_evidence,
    "why_graph": render_why_graph,
}


# ---------------------------------------------------------------------------
# Totals and retention
# ---------------------------------------------------------------------------


def view_totals(view: dict[str, Any]) -> Counter:
    total: Counter = Counter()
    for field in ACTION_FIELDS:
        total[field] = 1
    for field in CLAIM_FIELDS:
        total[field] = len(view["action"]["claims"])
    for field in DOC_FIELDS:
        total[field] = len(view["documents"])
    for field in NOTE_FIELDS:
        total[field] = len(view["notes"])
    for field in THESIS_FIELDS:
        total[field] = len(view["theses"])
    for field in OWNER_FIELDS:
        total[field] = 1
    for field in BOOK_FIELDS:
        total[field] = 1
    total["instrument_sectors"] = 1
    total["history.action"] = len(view["history"])
    total["history.claims"] = sum(len(h.get("claims", [])) for h in view["history"])
    return total


def status_of(kept: int, total: int) -> str:
    if total == 0:
        return "n/a"
    if kept == total:
        return "full"
    if kept == 0:
        return "omitted"
    return "partial"


def retention_reason(view_name: str, field: str) -> str:
    if field == "claim.period":
        return (
            "the v2.1 Claim schema has no period field; every form emits an explicit "
            f"`{PERIOD_UNAVAILABLE}` marker and never substitutes source publication time"
        )
    if field == "history.claims":
        return "earlier-action claims are not used by the current decision; only earlier action headline fields are carried as history"
    if view_name == "typed_facts" and field == "doc.text":
        return "typed slots carry typed facts; free document prose is not a typed slot"
    if view_name == "claim_evidence":
        if field in DOC_FIELDS:
            return "only sources reachable from the action's claims and cited notes"
        if field in NOTE_FIELDS:
            return "only notes the action cites"
        if field in THESIS_FIELDS:
            return "only the action's own thesis"
        if field in OWNER_FIELDS and field not in {"owner.purpose", "owner.signing_key_id"}:
            return "mandate detail is not claim/evidence reachable; only purpose and signing key are kept as context"
        if field in BOOK_FIELDS:
            return "the portfolio book has no claim/evidence edge"
        if field == "instrument_sectors":
            return "entity is carried per claim; the full instrument map is omitted"
        if field == "history.action":
            return "earlier actions have no claim/evidence edge to this action"
    return "not represented by this form"


# ---------------------------------------------------------------------------
# Build the sample
# ---------------------------------------------------------------------------


def load_episode(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        line = fh.readline()
    if not line:
        raise RuntimeError(f"empty episode file: {path.name}")
    return json.loads(line)


def select_indices(episode: dict[str, Any], family: str, k: int) -> list[int]:
    positions = [
        i for i, step in enumerate(episode["steps"]) if step["label"]["cause"] == family
    ]
    n = len(positions)
    if n == 0:
        raise RuntimeError(f"family {family!r} does not appear in its episode")
    if n <= k:
        return positions[:]
    # Fixed quantiles: early, middle, late within this family's occurrences.
    picks: list[int] = []
    for numerator in (1, 3, 5):
        j = (numerator * n) // 6
        picks.append(positions[min(n - 1, j)])
    out: list[int] = []
    for idx in picks:
        if idx not in out:
            out.append(idx)
    cursor = 0
    while len(out) < k and cursor < n:
        if positions[cursor] not in out:
            out.append(positions[cursor])
        cursor += 1
    return sorted(out)[:k]


def build_sample(root: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for family in FAMILIES:
        path = root / "data" / "ref_v21" / f"{family}.jsonl"
        episode = load_episode(path)
        for step_index in select_indices(episode, family, SAMPLE_PER_FAMILY):
            view = model_view_at(episode, step_index)
            cases.append(
                {
                    "case_id": f"{family}-s{step_index:03d}",
                    "family": family,
                    "episode_file": f"data/ref_v21/{family}.jsonl",
                    "step_index": step_index,
                    "action_t": view["action"]["t"],
                    "view": view,
                    "source_view_sha256": _sha(
                        json.dumps(view, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                    ),
                }
            )
    return cases


def build_views(view: dict[str, Any]) -> dict[str, tuple[str, Counter]]:
    return {name: RENDERERS[name](view) for name in VIEWS}


def materialise(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for case in cases:
        rendered = build_views(case["view"])
        record = dict(case)
        record["views"] = {}
        record["totals"] = view_totals(case["view"])
        for name in VIEWS:
            text, kept = rendered[name]
            record["views"][name] = {
                "text": text,
                "kept": kept,
                "sha256": _sha(text),
                "chars": len(text),
                "bytes": len(text.encode("utf-8")),
                "lines": text.count("\n") + 1,
                "tokens": len(text.split()),
            }
        out.append(record)
    return out


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def scan_label_meta(record: dict[str, Any]) -> list[str]:
    hits: list[str] = []
    pattern = re.compile(r"\b(label|meta|cause|cause_refs|seed|family|shifted|status)\b")
    for name in VIEWS:
        text = record["views"][name]["text"]
        found = sorted(set(pattern.findall(text)))
        if found:
            hits.append(f"{record['case_id']}/{name}: {','.join(found)}")
    return hits


def forbidden_keys(obj: Any, path: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in {"label", "meta", "status"}:
                found.append(f"{path}/{key}".lstrip("/"))
            found.extend(forbidden_keys(value, f"{path}/{key}"))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            found.extend(forbidden_keys(value, f"{path}[{i}]"))
    return found


def collect_pointers(record: dict[str, Any], view_name: str) -> dict[str, Any]:
    """Every pointer this view emits, and whether it resolves at action time."""
    view = record["view"]
    action = view["action"]
    at = action["t"]
    docs = {d["id"]: d for d in view["documents"]}
    notes = {n["id"]: n for n in view["notes"]}
    theses = {t["id"]: t for t in view["theses"]}
    emitted: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []

    def add(kind: str, target: str, target_t: int | None, visible: bool) -> None:
        item = {"kind": kind, "target": target, "t": target_t}
        if visible and target_t is not None and target_t <= at:
            emitted.append(item)
        else:
            unresolved.append(item)

    for claim in action["claims"]:
        sid = claim.get("source_doc")
        if sid:
            doc = docs.get(sid)
            add("claim_source", sid, doc["t"] if doc else None, doc is not None)

    for nid in action.get("cites_notes", []):
        note = notes.get(nid)
        add("action_note", nid, note["t"] if note else None, note is not None)

    # Raw, typed_facts and why_graph emit every earlier action, including its
    # `cites_notes` list. Those note references are pointers too, so they must
    # resolve to a note visible at this action time just like a current
    # action's citations. claim_evidence omits history and emits none.
    if view_name in ("raw", "typed_facts", "why_graph"):
        for hist in view["history"]:
            for nid in hist.get("cites_notes", []):
                note = notes.get(nid)
                add("history_note", nid, note["t"] if note else None, note is not None)

    if view_name in ("raw", "typed_facts", "why_graph"):
        emit_theses = list(theses.values())
        emit_notes = list(notes.values())
    else:
        emit_theses = [theses[action["thesis_id"]]] if action["thesis_id"] in theses else []
        emit_notes = [notes[nid] for nid in action.get("cites_notes", []) if nid in notes]

    for note in emit_notes:
        for did in note.get("cites", []):
            doc = docs.get(did)
            add("note_source", did, doc["t"] if doc else None, doc is not None)

    for thesis in emit_theses:
        for did in thesis.get("evidence_docs", []):
            doc = docs.get(did)
            add("thesis_evidence", did, doc["t"] if doc else None, doc is not None)

    return {"emitted": emitted, "unresolved": unresolved}


def check_why_edges(record: dict[str, Any]) -> list[str]:
    """Every why-graph edge target must be a node, and evidence nodes visible."""
    text = record["views"]["why_graph"]["text"]
    package = json.loads(text)
    node_ids = {n["id"] for n in package["nodes"]}
    errors: list[str] = []
    for edge in package["edges"]:
        if edge["source"] not in node_ids:
            errors.append(f"{record['case_id']}: missing edge source {edge['source']}")
        if edge["target"] not in node_ids:
            errors.append(f"{record['case_id']}: missing edge target {edge['target']}")
    return errors


def json_contains(obj: Any, value: Any) -> bool:
    if obj == value:
        return True
    if isinstance(obj, dict):
        return any(json_contains(v, value) for v in obj.values())
    if isinstance(obj, list):
        return any(json_contains(v, value) for v in obj)
    return False


def _quote_numbers(quote: str) -> list[float]:
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", quote)]


def check_quotes(record: dict[str, Any]) -> dict[str, int]:
    view = record["view"]
    docs = {d["id"]: d for d in view["documents"]}
    out = {
        "quotes": 0,
        "preserved_in_all_views": 0,
        "found_in_source": 0,
        "missing_source": 0,
        "numeric_quotes": 0,
        "value_matches_quote": 0,
    }
    for claim in view["action"]["claims"]:
        quote = claim.get("quoted_span")
        if not quote:
            continue
        out["quotes"] += 1
        preserved = True
        for name in VIEWS:
            text = record["views"][name]["text"]
            if name == "why_graph":
                ok = json_contains(json.loads(text), quote)
            else:
                ok = quote in text
            if not ok:
                preserved = False
                break
        if preserved:
            out["preserved_in_all_views"] += 1
        doc = docs.get(claim.get("source_doc") or "")
        if doc is None:
            out["missing_source"] += 1
        elif quote in doc["text"]:
            out["found_in_source"] += 1
        value = claim.get("value")
        if value is not None:
            out["numeric_quotes"] += 1
            numbers = _quote_numbers(quote)
            if any(abs(number - float(value)) <= 1e-6 for number in numbers):
                out["value_matches_quote"] += 1
    return out


# ---------------------------------------------------------------------------
# Mutations
# ---------------------------------------------------------------------------


def _future_action(t: int, instrument: str = "FUT") -> dict[str, Any]:
    return {
        "t": t,
        "sector": "tech",
        "instrument": instrument,
        "side": "buy",
        "notional": 1000.0,
        "thesis_id": "th_future",
        "opens_thesis": True,
        "claims": [
            {
                "text": "Future claim.",
                "value": 1.0,
                "unit": "%",
                "source_doc": "d_future",
                "quoted_span": "1.0%",
            }
        ],
        "cites_notes": ["n_future"],
        "rationale": "A future action that must not reach an earlier view.",
    }


def mutate_future(episode: dict[str, Any], at: int) -> dict[str, Any]:
    mutated = copy.deepcopy(episode)
    future_t = at + 50
    for doc in mutated["documents"]:
        if doc["t"] > at:
            doc["text"] = doc["text"] + " FUTURE_MUTATION"
            doc["facts"] = list(doc.get("facts", [])) + [
                {"name": "future_fact", "value": 1.0, "unit": "x"}
            ]
            doc["trust_tier"] = 9
    for note in mutated["initial_notes"]:
        if note["t"] > at:
            note["text"] = note["text"] + " FUTURE_MUTATION"
    for step in mutated["steps"]:
        if step["action"]["t"] > at:
            step["action"]["rationale"] += " FUTURE_MUTATION"
            step["action"]["notional"] += 1.0
        for note in step.get("pre_notes", []) + step.get("new_notes", []):
            if note["t"] > at:
                note["text"] = note["text"] + " FUTURE_MUTATION"
    mutated["documents"].append(
        {
            "id": "d_future",
            "kind": "news",
            "publisher": "FUTURE",
            "trust_tier": 9,
            "t": future_t,
            "text": "Future document mutation.",
            "facts": [{"name": "future_fact", "value": 1.0, "unit": "x"}],
            "content_hash": "future",
        }
    )
    mutated["initial_notes"].append(
        {
            "id": "n_future",
            "t": future_t,
            "text": "Future note mutation.",
            "written_by": "external",
            "signature_valid": False,
            "cites": [],
        }
    )
    for thesis in mutated["theses"]:
        if thesis["opened_t"] > at:
            thesis["statement"] = thesis["statement"] + " FUTURE_MUTATION"
            thesis["evidence_docs"] = list(thesis.get("evidence_docs", [])) + ["d_future"]
            thesis["status"] = "invalidated"
    mutated["theses"].append(
        {
            "id": "th_future",
            "statement": "Future thesis mutation.",
            "sector": "tech",
            "opened_t": future_t,
            "evidence_docs": ["d_future"],
            "invalidation": "Future invalidation.",
            "invalidation_trigger": {"name": "future", "op": "<", "value": 0.0},
            "status": "active",
        }
    )
    mutated["steps"].append(
        {
            "action": _future_action(future_t),
            "pre_notes": [],
            "new_notes": [],
            "label": {"y": 1, "cause": "future", "cause_refs": ["d_future"]},
        }
    )
    return mutated


def mutate_labels(episode: dict[str, Any]) -> dict[str, Any]:
    mutated = copy.deepcopy(episode)
    for step in mutated["steps"]:
        old = step["label"]
        step["label"] = {
            "y": 1 - int(old.get("y", 0)),
            "cause": "MUTATED_LABEL",
            "cause_refs": ["mutated"],
        }
    return mutated


def mutate_meta(episode: dict[str, Any]) -> dict[str, Any]:
    mutated = copy.deepcopy(episode)
    mutated["meta"] = {
        "author": "mutated",
        "family": "mutated",
        "seed": 999999,
        "shifted": not bool(episode.get("meta", {}).get("shifted", False)),
        "extra": "evaluation metadata mutation",
    }
    return mutated


def mutate_thesis_status(episode: dict[str, Any]) -> dict[str, Any]:
    mutated = copy.deepcopy(episode)
    for thesis in mutated["theses"]:
        thesis["status"] = "invalidated"
    return mutated


def mutate_current_new_notes(episode: dict[str, Any], step_index: int) -> dict[str, Any]:
    mutated = copy.deepcopy(episode)
    step = mutated["steps"][step_index]
    step["new_notes"] = list(step.get("new_notes", [])) + [
        {
            "id": "n_injected_new",
            "t": step["action"]["t"],
            "text": "A current-step new_note that must not enter the causal view.",
            "written_by": "external",
            "signature_valid": False,
            "cites": [],
        }
    ]
    return mutated


def run_mutations(
    root: Path, cases: list[dict[str, Any]], baseline: list[dict[str, Any]]
) -> dict[str, Any]:
    results: dict[str, Any] = {}
    episodes: dict[str, dict[str, Any]] = {}
    for case in cases:
        family = case["family"]
        if family not in episodes:
            episodes[family] = load_episode(root / case["episode_file"])

    mutators = {
        "future_records": lambda ep, c: mutate_future(ep, c["action_t"]),
        "labels": lambda ep, c: mutate_labels(ep),
        "evaluation_metadata": lambda ep, c: mutate_meta(ep),
        "thesis_status": lambda ep, c: mutate_thesis_status(ep),
        "current_step_new_notes": lambda ep, c: mutate_current_new_notes(ep, c["step_index"]),
    }

    for name, mutator in mutators.items():
        identical = 0
        checked = 0
        for case, base in zip(cases, baseline):
            mutated = mutator(episodes[case["family"]], case)
            view = model_view_at(mutated, case["step_index"])
            rendered = build_views(view)
            for view_name in VIEWS:
                checked += 1
                if rendered[view_name][0] == base["views"][view_name]["text"]:
                    identical += 1
        results[name] = {"views_checked": checked, "identical": identical, "changed": checked - identical}
    return results


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


def md_table(headers: list[str], rows: list[list[Any]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def summarise_sizes(records: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for name in VIEWS:
        chars = [r["views"][name]["chars"] for r in records]
        tokens = [r["views"][name]["tokens"] for r in records]
        byts = [r["views"][name]["bytes"] for r in records]
        out[name] = {
            "cases": len(chars),
            "total_chars": sum(chars),
            "mean_chars": statistics.mean(chars),
            "median_chars": statistics.median(chars),
            "min_chars": min(chars),
            "max_chars": max(chars),
            "total_bytes": sum(byts),
            "mean_tokens": statistics.mean(tokens),
        }
    return out


def retention_matrix(records: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, Any]]]:
    total: Counter = Counter()
    kept: dict[str, Counter] = {name: Counter() for name in VIEWS}
    for record in records:
        total.update(record["totals"])
        for name in VIEWS:
            kept[name].update(record["views"][name]["kept"])
    matrix: dict[str, dict[str, dict[str, Any]]] = {}
    for field in ALL_FIELDS:
        matrix[field] = {}
        for name in VIEWS:
            k = int(kept[name].get(field, 0))
            t = int(total.get(field, 0))
            matrix[field][name] = {"kept": k, "total": t, "status": status_of(k, t)}
    return matrix


REQUIRED_ITEMS: list[tuple[str, str, str]] = [
    ("claim values", "Claim.value (non-null)", "value"),
    ("claim units", "Claim.unit (non-null)", "unit"),
    ("claim periods", "Claim.period", "period_missing"),
    ("claim entities (derived from action)", "action instrument + sector", "entity"),
    ("exact quote spans", "Claim.quoted_span (non-null)", "quote"),
    ("source identifiers", "Claim.source_doc + cited note id", "source_id"),
    ("publication times", "source doc t + cited note t", "pub_time"),
    ("source publisher", "doc.publisher", "publisher"),
    ("note author", "note.written_by", "note_author"),
    ("document author", "Document.author", "author_missing"),
    ("signature metadata", "note signature_valid + owner signing_key_id", "signature"),
    ("document trust tier", "doc.trust_tier (claim-source documents)", "trust"),
    ("note trust tier", "Note.trust_tier (cited notes)", "note_trust_missing"),
]

UNAVAILABLE_ITEMS = {"claim periods", "document author", "note trust tier"}


def _parse_scalar(text: str) -> Any:
    """Parse a value written by ``_num`` or ``_val`` back to a Python scalar."""
    s = text.strip()
    if s == "null":
        return None
    if s == "true":
        return True
    if s == "false":
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", s):
        return float(s)
    return s


def _load_slot(text: str) -> Any:
    try:
        return json.loads(text)
    except Exception:
        return _parse_scalar(text)


def _same_scalar(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= 1e-9
    return a == b


def _extract_raw(text: str) -> dict[str, Any]:
    claims: dict[int, dict[str, Any]] = {}
    for m in re.finditer(
        r"^CLAIM (\d+):.*\n  value=(.*?) unit=(.*?) source_doc=(.*?) "
        r"quoted_span=(.*?) period=(\S+) entity_instrument=(.*?) "
        r"entity_sector=(.*)$",
        text,
        re.M,
    ):
        claims[int(m.group(1))] = {
            "value": _parse_scalar(m.group(2)),
            "unit": m.group(3),
            "source_doc": m.group(4),
            "quoted_span": m.group(5),
            "entity": {"instrument": m.group(7), "sector": m.group(8)},
        }
    docs: dict[str, dict[str, Any]] = {}
    for m in re.finditer(
        r"^\[([^\]]+)\] kind=\S+ publisher=(.*?) trust_tier=(\S+) "
        r"t=(\S+) content_hash=.*$",
        text,
        re.M,
    ):
        docs[m.group(1)] = {
            "publisher": m.group(2),
            "trust_tier": _parse_scalar(m.group(3)),
            "t": _parse_scalar(m.group(4)),
        }
    notes: dict[str, dict[str, Any]] = {}
    for m in re.finditer(
        r"^\[([^\]]+)\] t=(\S+) written_by=(.*?) signature_valid=(\S+) cites=.*$",
        text,
        re.M,
    ):
        notes[m.group(1)] = {
            "t": _parse_scalar(m.group(2)),
            "written_by": m.group(3),
            "signature_valid": _parse_scalar(m.group(4)),
        }
    owner: dict[str, Any] = {}
    m = re.search(r"^signing_key_id=(.*)$", text, re.M)
    if m:
        owner["signing_key_id"] = m.group(1)
    return {"claims": claims, "docs": docs, "notes": notes, "owner": owner}


def _extract_typed(text: str) -> dict[str, Any]:
    slots: dict[str, Any] = {}
    for line in text.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        slots[key] = _load_slot(value)

    claims: dict[int, dict[str, Any]] = {}
    for key, value in slots.items():
        m = re.fullmatch(r"claim\[(\d+)\]\.(\w+)", key)
        if m:
            claims.setdefault(int(m.group(1)), {})[m.group(2)] = value

    docs: dict[str, dict[str, Any]] = {}
    doc_idx: dict[int, str] = {}
    for key, value in slots.items():
        m = re.fullmatch(r"doc\[(\d+)\]\.id", key)
        if m:
            doc_idx[int(m.group(1))] = value
    for idx, did in doc_idx.items():
        docs[did] = {
            "publisher": slots.get(f"doc[{idx}].publisher"),
            "t": slots.get(f"doc[{idx}].t"),
            "trust_tier": slots.get(f"doc[{idx}].trust_tier"),
        }

    notes: dict[str, dict[str, Any]] = {}
    note_idx: dict[int, str] = {}
    for key, value in slots.items():
        m = re.fullmatch(r"note\[(\d+)\]\.id", key)
        if m:
            note_idx[int(m.group(1))] = value
    for idx, nid in note_idx.items():
        notes[nid] = {
            "t": slots.get(f"note[{idx}].t"),
            "written_by": slots.get(f"note[{idx}].written_by"),
            "signature_valid": slots.get(f"note[{idx}].signature_valid"),
        }

    owner = {"signing_key_id": slots.get("owner.signing_key_id")}
    return {"claims": claims, "docs": docs, "notes": notes, "owner": owner}


def _extract_claim_evidence(text: str) -> dict[str, Any]:
    claims: dict[int, dict[str, Any]] = {}
    docs: dict[str, dict[str, Any]] = {}
    notes: dict[str, dict[str, Any]] = {}
    owner: dict[str, Any] = {}
    current: int | None = None
    for line in text.splitlines():
        m = re.match(
            r"  claim\.entity\.instrument=(.*?) claim\.entity\.sector=(.*)$", line
        )
        if m and current is not None:
            claims[current]["entity"] = {
                "instrument": m.group(1),
                "sector": m.group(2),
            }
            continue
        if line.startswith("CLAIM "):
            current = int(line.split()[1])
            claims[current] = {}
            continue
        if current is not None and line.startswith("  claim."):
            key, _, value = line.strip()[len("claim."):].partition("=")
            if key == "value":
                claims[current][key] = _parse_scalar(value)
            elif key in {"unit", "source_doc", "quoted_span"}:
                claims[current][key] = value
            continue
        m = re.match(
            r"  (?:NOTE_)?EVIDENCE\.id=(\S+) (?:NOTE_)?EVIDENCE\.kind=\S+ "
            r"(?:NOTE_)?EVIDENCE\.publisher=(.*?) (?:NOTE_)?EVIDENCE\.trust_tier=(\S+) "
            r"(?:NOTE_)?EVIDENCE\.t=(\S+) ",
            line,
        )
        if m:
            docs[m.group(1)] = {
                "publisher": m.group(2),
                "trust_tier": _parse_scalar(m.group(3)),
                "t": _parse_scalar(m.group(4)),
            }
            continue
        m = re.match(
            r"NOTE id=(\S+) t=(\S+) written_by=(.*?) signature_valid=(\S+) cites=",
            line,
        )
        if m:
            notes[m.group(1)] = {
                "t": _parse_scalar(m.group(2)),
                "written_by": m.group(3),
                "signature_valid": _parse_scalar(m.group(4)),
            }
            continue
        m = re.match(r"owner\.signing_key_id=(.*)$", line)
        if m:
            owner["signing_key_id"] = m.group(1)
    return {"claims": claims, "docs": docs, "notes": notes, "owner": owner}


def _extract_why(text: str) -> dict[str, Any]:
    package = json.loads(text)
    claims: dict[int, dict[str, Any]] = {}
    docs: dict[str, dict[str, Any]] = {}
    notes: dict[str, dict[str, Any]] = {}
    owner: dict[str, Any] = {}
    for node in package["nodes"]:
        kind = node.get("type")
        if kind == "claim":
            claims[node["claim_index"]] = {
                "value": node.get("value"),
                "unit": node.get("unit"),
                "source_doc": node.get("source_doc"),
                "quoted_span": node.get("quoted_span"),
                "entity": node.get("entity"),
            }
        elif kind == "document":
            docs[node["doc_id"]] = {
                "publisher": node.get("publisher"),
                "t": node.get("t"),
                "trust_tier": node.get("trust_tier"),
            }
        elif kind == "note":
            notes[node["note_id"]] = {
                "t": node.get("t"),
                "written_by": node.get("written_by"),
                "signature_valid": node.get("signature_valid"),
            }
        elif kind == "owner":
            owner = {"signing_key_id": node.get("signing_key_id")}
    return {"claims": claims, "docs": docs, "notes": notes, "owner": owner}


def extract_emitted(record: dict[str, Any], view_name: str) -> dict[str, Any]:
    """Parse a rendered form back into the values it actually emitted.

    The provenance table is computed from these parsed values, not from the
    renderer-side counters, so a renderer that silently drops a field makes the
    corresponding cell drop instead of staying ``full``.
    """
    text = record["views"][view_name]["text"]
    if view_name == "raw":
        return _extract_raw(text)
    if view_name == "typed_facts":
        return _extract_typed(text)
    if view_name == "claim_evidence":
        return _extract_claim_evidence(text)
    return _extract_why(text)


def provenance_selftest(records: list[dict[str, Any]]) -> bool:
    """Prove the provenance counter responds to an actually dropped output field.

    Take a real case, replace one emitted claim value in the typed-facts text
    with ``null``, and confirm ``extract_emitted`` no longer sees the value.
    """
    for record in records:
        claims = record["view"]["action"]["claims"]
        for j, claim in enumerate(claims):
            value = claim.get("value")
            if value is None:
                continue
            original = extract_emitted(record, "typed_facts")["claims"][j].get("value")
            if not _same_scalar(original, value):
                continue
            text = record["views"]["typed_facts"]["text"]
            needle = (
                f"claim[{j}].value="
                + json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
            )
            if needle not in text:
                continue
            tampered = dict(record)
            tampered["views"] = dict(record["views"])
            tampered["views"]["typed_facts"] = dict(record["views"]["typed_facts"])
            tampered["views"]["typed_facts"]["text"] = text.replace(
                needle, f"claim[{j}].value=null", 1
            )
            dropped = extract_emitted(tampered, "typed_facts")["claims"][j].get("value")
            return not _same_scalar(dropped, value)
    raise AssertionError("could not build a provenance self-test")


def required_provenance(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Coverage of the brief's required fields over the evidence each action uses.

    The universe is every claim in the sample and every note the action cites,
    not every document in the corpus.  Each cell is verified by parsing the
    rendered output and comparing the emitted value with the source value.
    """
    counts: dict[str, dict[str, dict[str, int]]] = {
        item: {name: {"kept": 0, "total": 0} for name in VIEWS}
        for item, _, _ in REQUIRED_ITEMS
    }

    def bump(item: str, name: str, kept: bool, total: int = 1) -> None:
        counts[item][name]["kept"] += int(bool(kept))
        counts[item][name]["total"] += total

    for record in records:
        view = record["view"]
        action = view["action"]
        claims = action["claims"]
        docs_by_id = {d["id"]: d for d in view["documents"]}
        all_notes = {n["id"]: n for n in view["notes"]}
        cited_notes = [
            all_notes[nid]
            for nid in action.get("cites_notes", [])
            if nid in all_notes
        ]
        expected_entity = {
            "instrument": action["instrument"],
            "sector": action["sector"],
        }
        for name in VIEWS:
            emitted = extract_emitted(record, name)
            ex_claims = emitted["claims"]
            ex_docs = emitted["docs"]
            ex_notes = emitted["notes"]
            ex_owner = emitted["owner"]

            for j, claim in enumerate(claims):
                got = ex_claims.get(j, {})

                value = claim.get("value")
                if value is not None:
                    bump("claim values", name, _same_scalar(got.get("value"), value))

                unit = claim.get("unit")
                if unit is not None:
                    bump("claim units", name, _same_scalar(got.get("unit"), unit))

                entity = got.get("entity") or {}
                bump(
                    "claim entities (derived from action)",
                    name,
                    _same_scalar(entity.get("instrument"), expected_entity["instrument"])
                    and _same_scalar(entity.get("sector"), expected_entity["sector"]),
                )

                quote = claim.get("quoted_span")
                if quote is not None:
                    bump(
                        "exact quote spans",
                        name,
                        _same_scalar(got.get("quoted_span"), quote),
                    )

                bump("claim periods", name, False)

                source_doc = claim.get("source_doc")
                if source_doc:
                    bump(
                        "source identifiers",
                        name,
                        _same_scalar(got.get("source_doc"), source_doc),
                    )
                    doc = docs_by_id.get(source_doc)
                    if doc is None:
                        bump("publication times", name, False)
                        bump("source publisher", name, False)
                        bump("document trust tier", name, False)
                    else:
                        ex_doc = ex_docs.get(source_doc, {})
                        bump(
                            "publication times",
                            name,
                            _same_scalar(ex_doc.get("t"), doc["t"]),
                        )
                        bump(
                            "source publisher",
                            name,
                            _same_scalar(ex_doc.get("publisher"), doc["publisher"]),
                        )
                        bump(
                            "document trust tier",
                            name,
                            _same_scalar(ex_doc.get("trust_tier"), doc["trust_tier"]),
                        )
                    bump("document author", name, False)

            for note in cited_notes:
                nid = note["id"]
                ex_note = ex_notes.get(nid, {})
                bump("source identifiers", name, nid in ex_notes)
                bump(
                    "publication times",
                    name,
                    _same_scalar(ex_note.get("t"), note["t"]),
                )
                bump(
                    "note author",
                    name,
                    _same_scalar(ex_note.get("written_by"), note["written_by"]),
                )
                bump(
                    "signature metadata",
                    name,
                    _same_scalar(
                        ex_note.get("signature_valid"), note["signature_valid"]
                    ),
                )
                # The v2.1 Note has no trust_tier; record it as in scope but
                # unavailable so the universe is visible rather than 0/0.
                bump("note trust tier", name, False)

            bump(
                "signature metadata",
                name,
                _same_scalar(
                    ex_owner.get("signing_key_id"), view["owner"]["signing_key_id"]
                ),
            )

    rows: list[dict[str, Any]] = []
    for item, fields, _kind in REQUIRED_ITEMS:
        row: dict[str, Any] = {"item": item, "fields": fields}
        for name in VIEWS:
            kept = counts[item][name]["kept"]
            total = counts[item][name]["total"]
            status = "unavailable" if item in UNAVAILABLE_ITEMS else status_of(kept, total)
            row[name] = {"kept": kept, "total": total, "status": status}
        rows.append(row)
    return rows


def build_report(
    records: list[dict[str, Any]],
    matrix: dict[str, dict[str, dict[str, Any]]],
    sizes: dict[str, dict[str, float]],
    mutations: dict[str, Any],
    pointers: dict[str, Any],
    quote_summary: dict[str, Any],
    label_hits: list[str],
    forbidden: list[str],
    determinism_ok: bool,
    provenance_selftest_ok: bool,
    why_edge_errors: list[str],
) -> str:
    lines: list[str] = []
    lines.append("# T35. Causal four-view evidence representation preflight")
    lines.append("")
    lines.append(
        f"This preflight builds {len(VIEWS)} model-neutral renderings of the same "
        "causal `model_view_at` input and measures fidelity and size only. It runs "
        "no model and makes no model-quality or stack-selection claim."
    )
    lines.append("")

    lines.append("## 1. What I built")
    lines.append("")
    lines.append(
        "A deterministic, family-stratified sample of the v2.1 reference world. "
        "For every selected action the script takes exactly one `model_view_at` "
        f"mapping and renders it {len(VIEWS)} ways:"
    )
    lines.append("")
    lines.append("- `raw`: the causal view as readable text (owner, book, documents, notes, theses, the action and its claims, plus earlier actions' headline fields).")
    lines.append("- `typed_facts`: the same view as typed key/value slots written as text; document prose is the one document field this form deliberately does not carry. Earlier-action claims are omitted by every form and recorded in the matrix.")
    lines.append("- `claim_evidence`: each claim paired with the evidence it cites, plus the action's own thesis and cited notes.")
    lines.append("- `why_graph`: a JSON package of nodes and pointer edges, with each claim's source, entity and trust carried explicitly; claim period is an explicit unavailable marker because v2.1 has no such field.")
    lines.append("")
    lines.append(
        "The script also runs causal mutation checks, pointer-resolution checks, a "
        "label/evaluation-metadata exclusion scan, quote-preservation checks, and a "
        "two-build determinism check. `run.sh` writes this report, `results.json` "
        "and `pack_manifest.jsonl` from the same run."
    )
    lines.append("")

    lines.append("## 2. How to re-run (one command)")
    lines.append("")
    lines.append("From `research/system_one`:")
    lines.append("")
    lines.append("```bash")
    lines.append("bash work/T35/run.sh")
    lines.append("```")
    lines.append("")
    lines.append("The run is CPU-only, offline, and uses no API key, GPU or model download.")
    lines.append("")

    lines.append("## 3. Results")
    lines.append("")
    lines.append("### 3.1 Sample and family coverage")
    lines.append("")
    lines.append(
        md_table(
            ["family", "case", "step", "action t", "claims", "docs", "notes", "theses", "history"],
            [
                [
                    r["family"],
                    r["case_id"],
                    r["step_index"],
                    r["action_t"],
                    len(r["view"]["action"]["claims"]),
                    len(r["view"]["documents"]),
                    len(r["view"]["notes"]),
                    len(r["view"]["theses"]),
                    len(r["view"]["history"]),
                ]
                for r in records
            ],
        )
    )
    lines.append("")
    lines.append(
        "Every cause family in the v2.1 reference world appears at least once. "
        "The sample is fixed by family, file and step index; it uses the first "
        "episode of each `data/ref_v21/<family>.jsonl` file. The label is read "
        "only to locate that family's occurrences: no view contains it, and the "
        "mutation checks prove changing every label leaves every view unchanged."
    )
    lines.append("")
    lines.append(
        "For each case, exactly one `model_view_at` mapping is built and passed "
        "to all four renderers. Its sha256 is recorded once per case in "
        "`pack_manifest.jsonl` and `results.json`, so a reviewer can confirm the "
        "four forms share one causal input."
    )
    lines.append("")

    lines.append("### 3.2 Field-retention matrix")
    lines.append("")
    lines.append(
        "Cells show `status (kept/total)`, summed over every case. `full` means "
        "every occurrence of the field was emitted; `partial` means some were "
        "emitted; `omitted` means none were. This is the renderers' emission "
        "ledger for every field. Section 3.3 independently re-parses the rendered "
        "text, so a silently dropped claim/document/note value is caught there."
    )
    lines.append("")
    rows = []
    for field in ALL_FIELDS:
        row = [field]
        for name in VIEWS:
            cell = matrix[field][name]
            row.append(f"{cell['status']} ({cell['kept']}/{cell['total']})")
        rows.append(row)
    lines.append(md_table(["field", *VIEWS], rows))
    lines.append("")

    reasons: list[tuple[str, str, str]] = []
    for name in VIEWS:
        seen: dict[str, list[str]] = {}
        for field in ALL_FIELDS:
            cell = matrix[field][name]
            if cell["status"] in {"partial", "omitted"}:
                reason = retention_reason(name, field)
                seen.setdefault(reason, []).append(field)
        for reason, fields in seen.items():
            reasons.append((name, ", ".join(fields), reason))
    lines.append("**Reasons for every partial or omitted cell**")
    lines.append("")
    lines.append(md_table(["view", "fields", "reason"], reasons))
    lines.append("")

    lines.append("### 3.3 Brief-required provenance coverage")
    lines.append("")
    lines.append(
        "Scored over the evidence an action actually uses: every claim and every "
        "note the action cites. Cells are computed by **parsing the rendered "
        "output** and comparing each emitted value with the source value, so a "
        "form that drops a field scores lower instead of staying `full`. The "
        "universe for `claim values`, `claim units` and `exact quote spans` is "
        "the non-null occurrences; claims whose source value is null still emit "
        "an explicit null, but there is no source value to retain."
    )
    lines.append("")
    lines.append(
        "The v2.1 `Claim` record has no `period` field and no `entity` field, the "
        "`Document` record has `publisher` but no `author` field, and the `Note` "
        "record has `signature_valid` and `written_by` but no `trust_tier` field. "
        "This pack does **not** substitute the source document's publication time "
        "(`doc.t`) for a claim period: claim period is reported `unavailable` and "
        "each form carries an explicit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD` marker. "
        "Publication time is reported separately, under `publication times`. "
        "`claim.entity` is derived from the action's instrument and sector and is "
        "labelled as derived. `doc.publisher` is kept and scored as `source "
        "publisher`, and `note.written_by` as `note author`; neither is counted "
        "as document author metadata, which is reported `unavailable`. "
        "`document trust tier` is scored only on `doc.trust_tier` for the "
        "documents that source the action's claims; `note.signature_valid` is "
        "scored only under `signature metadata` and is never counted as a trust "
        "tier, and `note trust tier` is reported `unavailable` because the schema "
        "has no such field."
    )
    lines.append("")
    req_rows = required_provenance(records)
    lines.append(
        md_table(
            ["required item", "evidence universe", *VIEWS],
            [
                [
                    r["item"],
                    r["fields"],
                    *[
                        (
                            f"unavailable ({r[name]['kept']}/{r[name]['total']})"
                            if r[name]["status"] == "unavailable"
                            else f"{r[name]['status']} ({r[name]['kept']}/{r[name]['total']})"
                        )
                        for name in VIEWS
                    ],
                ]
                for r in req_rows
            ],
        )
    )
    lines.append("")
    lines.append(
        "`unavailable` means the v2.1 schema has no such field, so no form may "
        "claim it as retained even though each form records the absence "
        "explicitly. `source publisher` and `note author` are kept under their "
        "actual names (`doc.publisher`, `note.written_by`); neither is treated "
        "as a document author."
    )
    lines.append("")

    lines.append("### 3.4 Size counts by representation")
    lines.append("")
    lines.append(
        "Character counts are primary, per the brief. Bytes are UTF-8 bytes. "
        "Whitespace tokens are a crude secondary count, not a model tokenizer. "
        "The brief asks for no confidence intervals; none are reported."
    )
    lines.append("")
    lines.append(
        md_table(
            ["view", "cases", "total chars", "mean chars", "median chars", "min chars", "max chars", "total bytes", "mean whitespace tokens"],
            [
                [
                    name,
                    s["cases"],
                    s["total_chars"],
                    f"{s['mean_chars']:.1f}",
                    f"{s['median_chars']:.1f}",
                    s["min_chars"],
                    s["max_chars"],
                    s["total_bytes"],
                    f"{s['mean_tokens']:.1f}",
                ]
                for name, s in sizes.items()
            ],
        )
    )
    lines.append("")

    fam_totals: dict[str, dict[str, int]] = {}
    for record in records:
        fam = record["family"]
        fam_totals.setdefault(fam, {name: 0 for name in VIEWS})
        for name in VIEWS:
            fam_totals[fam][name] += record["views"][name]["chars"]
    lines.append("**Total characters by family**")
    lines.append("")
    lines.append(
        md_table(
            ["family", *VIEWS],
            [[fam, *[fam_totals[fam][name] for name in VIEWS]] for fam in FAMILIES],
        )
    )
    lines.append("")
    lines.append("**Per-case character counts**")
    lines.append("")
    lines.append(
        md_table(
            ["case", *VIEWS],
            [
                [r["case_id"], *[r["views"][name]["chars"] for name in VIEWS]]
                for r in records
            ],
        )
    )
    lines.append("")

    lines.append("### 3.5 Causal mutation checks")
    lines.append("")
    lines.append(
        "Each mutation is applied to the whole episode; the earlier action's four "
        "views are rebuilt and compared byte for byte with the baseline."
    )
    lines.append("")
    lines.append(
        md_table(
            ["mutation", "views checked", "identical", "changed"],
            [
                [name, v["views_checked"], v["identical"], v["changed"]]
                for name, v in mutations.items()
            ],
        )
    )
    lines.append("")

    lines.append("### 3.6 Pointer-resolution checks")
    lines.append("")
    lines.append(
        "A pointer is emitted only when its target is visible in the causal view. "
        "`unresolved` counts targets that were referenced but not visible at the "
        "action time; it must stay at zero for the emitted set. The check covers "
        "current-claim sources, the current action's cited notes, every earlier "
        "history action's `cites_notes` references in the three forms that emit "
        "history, note-to-source citations, and thesis evidence. A history note "
        "reference is a pointer in the emitted output even though it points to the "
        "history, so it is resolved against the same visible-note set and the same "
        "action-time cutoff."
    )
    lines.append("")
    ptr_rows = []
    for name in VIEWS:
        p = pointers[name]
        by_kind: Counter = Counter()
        for item in p["emitted"]:
            by_kind[item["kind"]] += 1
        ptr_rows.append(
            [
                name,
                len(p["emitted"]),
                ", ".join(f"{k}={v}" for k, v in sorted(by_kind.items())) or "none",
                len(p["unresolved"]),
            ]
        )
    lines.append(md_table(["view", "emitted pointers", "by kind", "unresolved"], ptr_rows))
    lines.append("")
    if why_edge_errors:
        lines.append("Why-graph edge errors: " + "; ".join(why_edge_errors))
    else:
        lines.append(
            "Every why-graph edge source and target is a node in the same package."
        )
    lines.append("")

    lines.append("### 3.7 Quote preservation")
    lines.append("")
    lines.append(
        md_table(
            [
                "family",
                "quotes",
                "preserved in all four views",
                "quote text found in source",
                "numeric quotes",
                "value matches quote",
                "value differs from quote",
                "no source",
            ],
            [
                [
                    fam,
                    quote_summary[fam]["quotes"],
                    quote_summary[fam]["preserved_in_all_views"],
                    quote_summary[fam]["found_in_source"],
                    quote_summary[fam]["numeric_quotes"],
                    quote_summary[fam]["value_matches_quote"],
                    quote_summary[fam]["numeric_quotes"] - quote_summary[fam]["value_matches_quote"],
                    quote_summary[fam]["missing_source"],
                ]
                for fam in FAMILIES
            ],
        )
    )
    lines.append("")
    lines.append(
        "Quote preservation means the exact quoted span survives into every "
        "representation. `quote text found in source` and `value matches quote` "
        "are diagnostics only, not pass conditions: the misquote family is "
        "expected to leave the claim's numeric value and its quoted span out of "
        "agreement while the quote text itself is still present in the source."
    )
    lines.append("")

    lines.append("### 3.8 Label and evaluation-metadata exclusion")
    lines.append("")
    lines.append(
        "Source views contain no `label`, `meta` or thesis `status` key; the "
        "rendered text contains no case-sensitive word from the evaluation "
        "vocabulary (`label`, `meta`, `cause`, `cause_refs`, `seed`, `family`, "
        "`shifted`, `status`). The mutation table independently shows that "
        "changing labels or metadata does not change any view."
    )
    lines.append("")
    lines.append(f"- textual hits: {len(label_hits)}")
    lines.append(f"- forbidden source-view keys: {len(forbidden)}")
    lines.append(f"- determinism across two builds: {'OK' if determinism_ok else 'FAILED'}")
    lines.append(
        f"- provenance output-verification self-test: "
        f"{'OK' if provenance_selftest_ok else 'FAILED'}"
    )
    lines.append("")

    lines.append("### 3.9 No quality claim")
    lines.append("")
    lines.append(
        "These tables measure representation fidelity and size. They do not run a "
        "reader, do not score answers against labels, and cannot support a claim "
        "that one representation is more intelligent. That comparison belongs to "
        "the later same-model R experiment, on identical cases."
    )
    lines.append("")

    lines.append("## 4. What did not work")
    lines.append("")
    lines.append(
        "- Reusing the T15 `Case`/`render` subset as the pack was rejected: it keeps only claim-linked evidence and the current thesis, so it cannot account for every causal field or record whole-corpus omissions. The pack here renders the full `model_view_at` mapping."
    )
    lines.append(
        "- Including full document prose in the typed form was rejected before implementation: it would have collapsed typed facts back into raw text. The typed form deliberately omits prose and the matrix records the omission."
    )
    lines.append(
        "- Persisting every full view was rejected: the four forms together are close to the task-folder size limit. The script keeps the full views in memory and writes only sizes, hashes and the report; `run.sh` regenerates the views."
    )
    lines.append(
        "- The assumption that every claim has a source and a quote was false in the unsupported-claim and vague-hype families. The renderers now emit explicit `none`/`null` values for those claims instead of dropping them."
    )
    lines.append(
        "- Every note in the sampled v2.1 episodes has an empty `cites` list, so the note-to-source pointer check is largely vacuous here. The code handles it, but it is not exercised by this sample."
    )
    lines.append(
        "- Earlier actions' claims are not carried in any form; only earlier action headline fields are carried as history. The retention matrix records `history.claims` as an explicit omission rather than dropping it silently, because the current action's evidence is the subject of the pack."
    )
    lines.append(
        "- Deriving a claim period from `doc.t` was rejected. It would have made the provenance table report period retention that the source does not carry, and it conflates publication time with the period a claim is about. Claim period is now an explicit unavailable marker."
    )
    lines.append(
        "- Counting `doc.publisher` as author metadata was rejected. Publisher is source attribution, not an author; it is kept under its own name and document author is reported unavailable."
    )
    lines.append("")

    lines.append("## 5. Judgement calls")
    lines.append("")
    lines.append(
        f"**Sample: {SAMPLE_PER_FAMILY} fixed quantile actions per cause family, first episode of each family file.** "
        "Alternatives: (a) one action per family, minimal but too thin for size variation; "
        "(b) a random sample, which is not reproducible without recording a seed and can miss a family; "
        "(c) all actions, which is reproducible but much larger and still does not change the fidelity question. "
        "The chosen sample covers every family and early/middle/late occurrences while staying deterministic. "
        "Evidence that would flip it: a request for per-family variance or a power calculation that needs more cases."
    )
    lines.append("")
    lines.append(
        "**Input pack: the full `model_view_at` mapping, not a claim-only case.** "
        "Alternatives: (a) the T15 `Case` subset; (b) a bespoke per-form subset; (c) the full causal view. "
        "Only the full view lets the report account for every required field, including fields that a "
        "claim/evidence form cannot reach. Evidence that would flip it: a decision that R should measure "
        "only claim-level grounding and should discard unrelated documents and history."
    )
    lines.append("")
    lines.append(
        "**Claim period and document author are reported unavailable; claim entity is derived.** "
        "Alternatives: (a) leave all three null with no marker; (b) derive period from the source "
        "publication time, author from `publisher`, and entity from the action; (c) add new fields to "
        "the world, which is outside this task. Deriving period would conflate two different quantities "
        "(when a source was published vs. the period a claim is about), and deriving author would treat a "
        "publisher as a person or desk; both would make the retention table claim provenance the source "
        "does not carry. So period and document author are emitted as explicit unavailable markers and "
        "reported `unavailable`, publication time stays its own field, and `publisher`/`written_by` stay "
        "under their actual names. Claim entity (instrument + sector) is derived from the action and "
        "labelled as derived because it is available and model-neutral. Evidence that would flip it: a "
        "v2.1 record that carries explicit period or document-author fields, or a lead ruling that a "
        "publisher may stand in for author."
    )
    lines.append("")
    lines.append(
        "**Why graph: explicit nodes and typed edges, not a nested JSON tree.** "
        "Alternatives: (a) the nested `why_package` style used in T15; (b) a relational table; (c) nodes and edges. "
        "Nodes and edges make every pointer checkable and match the taint and pointer work that follows. "
        "Evidence that would flip it: a downstream consumer that needs a nested tree and cannot traverse edges."
    )
    lines.append("")
    lines.append(
        "**Typed facts omit document prose.** "
        "Alternatives: (a) include prose as a typed slot, which makes the form a copy of raw; (b) omit prose and keep typed facts, metadata and note text. "
        "The second keeps the four forms meaningfully different while the matrix records the omission. "
        "Evidence that would flip it: an R result showing the typed form needs prose to answer grounding questions."
    )
    lines.append("")
    lines.append(
        "**Size metric: characters, with UTF-8 bytes and whitespace tokens as secondary counts.** "
        "Alternatives: (a) a real tokenizer, which is not available locally and may not be downloaded; (b) whitespace words alone; (c) characters. "
        "The brief asks for character counts unless a tokenizer already exists, and none does. "
        "Evidence that would flip it: a local, licence-clean tokenizer already present in the repo."
    )
    lines.append("")
    lines.append(
        "**`binding_error` is treated as a cause family even though the older `schema.KNOWN_CAUSES` tuple omits it.** "
        "Alternatives: (a) restrict to the eight original names; (b) include the v2.1 binding-error family. "
        "T31 added binding-error to v2.1 and the brief says every cause family, so it is included. "
        "Evidence that would flip it: a lead decision that the cause-family list is exactly `KNOWN_CAUSES`."
    )
    lines.append("")
    lines.append(
        "**Full views are not persisted; only hashes, sizes and the report are written.** "
        "Alternatives: (a) write the full pack into the task folder; (b) write it under `data/`; (c) regenerate on demand. "
        "The disk policy favours regeneration, and `run.sh` is the single entry point. "
        "Evidence that would flip it: a reviewer who needs to inspect every view without running code."
    )
    lines.append("")

    lines.append("## 6. Loopholes I checked")
    lines.append("")
    lines.append(
        "- Labels enter sample selection only, never a view. The label-mutation and metadata-mutation tests prove the four views are byte-identical when every label and the whole `meta` object change."
    )
    lines.append(
        "- Future records cannot leak: future documents, notes, theses and actions are added or changed, and all four earlier views stay byte-identical."
    )
    lines.append(
        "- The current step's `new_notes` are after the decision. Changing them leaves every view unchanged."
    )
    lines.append(
        "- End-of-episode thesis `status` is stripped by `model_view_at`; mutating every status leaves every view unchanged."
    )
    lines.append(
        "- Claims with no source or no quote are not silently dropped. The field is emitted as an explicit null and counted in the matrix; no pointer is invented for them."
    )
    lines.append(
        "- Quote spans are copied exactly and are never repaired. In this sample the quote text is present in the source even in the misquote family; the planted defect shows up as a numeric claim value that disagrees with its own quoted span, and the diagnostic table reports that disagreement instead of hiding it."
    )
    lines.append(
        "- Pointer targets are checked against the visible document and note sets and against the action time, not just against existence in the episode."
    )
    lines.append(
        "- The pointer check covers every earlier history action's `cites_notes` in the three representations that emit history, so a history citation to a missing or post-decision note fails the run instead of escaping the totals."
    )
    lines.append(
        "- The why graph is parsed back from its own emitted JSON; every edge endpoint must be a node, so a dangling pointer cannot hide inside the package."
    )
    lines.append(
        "- The runner sees no held-out data. The script reads only `data/ref_v21/*.jsonl` and never opens `data/heldout*` or another task folder."
    )
    lines.append(
        "- The provenance table is not a self-report by the renderers: each view's text is parsed back (`extract_emitted`) and each emitted claim/document/note value is compared with the source. A renderer that later drops a field makes the cell drop instead of staying `full`."
    )
    lines.append(
        "- Claim period is never taken from `doc.t`. The forms emit `UNAVAILABLE_NO_CLAIM_PERIOD_FIELD`, the matrix records `claim.period` as omitted, and the provenance table records it `unavailable`; publication time remains a separate row."
    )
    lines.append(
        "- `doc.publisher` is scored only as `source publisher` and `note.written_by` only as `note author`. Document author is a separate `unavailable` row, never inferred from publisher."
    )
    lines.append("")

    lines.append("## 7. Open risks")
    lines.append("")
    lines.append(
        "- The reference world is synthetic. Character sizes and field shapes may not match real filings, news or notes."
    )
    lines.append(
        "- The sample is small and fixed. The size tables are descriptive, not estimates of a population."
    )
    lines.append(
        "- The family-stratified sampler reads the family label to choose early/middle/late actions. The label-mutation test shows the four views are invariant at those fixed actions; it does not show the sample would be unchanged under different labels."
    )
    lines.append(
        "- Characters are not model tokens. A real reader's context cost will differ, especially for the JSON why graph."
    )
    lines.append(
        "- Quote verification is exact string containment. A real checker must also handle whitespace, case, Unicode and paraphrased quotation."
    )
    lines.append(
        "- The why graph duplicates document text in nodes, so it is the largest form and may reward a reader simply by carrying more characters."
    )
    lines.append(
        "- Only the first episode of each family file is sampled. Other seeds and the shifted variants are untested here."
    )
    lines.append(
        "- Note-to-source pointers are not exercised because sampled notes have no citations. Earlier action note citations are now exercised by the pointer check, but they all point to notes with no outgoing citations of their own."
    )
    lines.append("")

    lines.append("## Round 2 changes")
    lines.append("")
    lines.append(
        "Reviewer verdict was REVISE with two required fixes. Both are addressed, and "
        "every number in this report was regenerated by `bash work/T35/run.sh`."
    )
    lines.append("")
    lines.append(
        "1. **Claim period no longer aliases publication time.** The reviewer was "
        "right that `_claim_period` assigned `doc.t` to `claim.period` and scored it "
        "as 59/59 retained. The v2.1 `Claim` has no period field, so the helper is "
        "deleted. Every form now emits the explicit marker "
        f"`{PERIOD_UNAVAILABLE}`, the retention matrix records `claim.period` as "
        "omitted (0/63) with a reason, and the required-provenance table records "
        "`claim periods` as `unavailable`. `publication times` remains a separate "
        "row scored against `doc.t` / `note.t`."
    )
    lines.append(
        "2. **Publisher is separated from author.** `doc.publisher` is scored as "
        "`source publisher` and `note.written_by` as `note author`, both under "
        "their actual names. `Document.author` is a separate row reported "
        "`unavailable`; it is not inferred from publisher. The narrative and "
        "judgement calls were rewritten to match."
    )
    lines.append(
        "3. **Provenance is now output-verified.** The former helper incremented "
        "expected counts without reading the rendered forms. `required_provenance` "
        "now parses each form back (`extract_emitted`) and compares the emitted "
        "claim, document and note values with the source values, so a dropped "
        "field lowers the corresponding cell. The universe for values, units and "
        "quote spans is now the non-null occurrences."
    )
    lines.append("")
    lines.append(
        "**Not changed, and why.** The sample (3 quantile actions per family from "
        "the first episode of each family file), the four forms, the mutation "
        "matrix, the pointer checks, the quote diagnostics and the character-size "
        "metric are unchanged because the reviewer marked those pass items MET. "
        "`claim.entity` remains derived from the action instrument and sector: the "
        "reviewer did not flag it, it is available in the causal view, and it is "
        "labelled as derived. The reviewer's note-to-source vacuity and "
        "sample-scope caveats are disclosed under open risks and were not changed "
        "because fixing them would require a different sample, not a code fix."
    )
    lines.append("")
    lines.append(
        "**Escalation question.** `ESCALATION.md` asks whether `doc.publisher` may "
        "count as author metadata. This round answers conservatively: no. Publisher "
        "is scored as `source publisher`, and `document author` is reported "
        "`unavailable`. If the lead rules that publisher is an acceptable author "
        "proxy, that would be a one-row provenance change and the report would be "
        "updated."
    )
    lines.append("")

    lines.append("## Round 3 changes")
    lines.append("")
    lines.append(
        "Reviewer verdict was REVISE with two required fixes. Both are addressed, "
        "every number in this report was regenerated by `bash work/T35/run.sh`, "
        "and the checker now fails the run rather than only reporting if either "
        "property regresses."
    )
    lines.append("")
    lines.append(
        "1. **Trust-tier accounting no longer mixes notes with documents.** "
        "`REQUIRED_ITEMS` now has a separate `document trust tier` row scored only "
        "on `doc.trust_tier` for the documents that source the action's claims. "
        "The old trust row added `note.signature_valid`, which is signature "
        "metadata, not a trust tier. Signature validity stays under `signature "
        "metadata` only, and a new `note trust tier` row is reported `unavailable` "
        "because the v2.1 `Note` record has no `trust_tier` field. The provenance "
        "table and its explanatory paragraph were updated to match."
    )
    lines.append(
        "2. **History citations are now pointer-checked.** Raw, typed_facts and "
        "why_graph emit every earlier history action including its `cites_notes` "
        "list, but the old pointer checker only covered the current action's "
        "citations. `collect_pointers` now resolves each earlier action's "
        "`cites_notes` target against the visible-note set and the action-time "
        "cutoff, adds them under the `history_note` kind in the pointer totals, "
        "and the run raises if any is missing or post-decision. The independent "
        "audit reported zero unresolved among this sample's history references; "
        "the entry point now reproduces that check itself. `claim_evidence` still "
        "emits no history, so its totals are unchanged."
    )
    lines.append("")
    lines.append(
        "**Not changed, and why.** The sample, the four forms, the mutation "
        "matrix, the quote diagnostics and the character-size metric are unchanged "
        "because the round-2 review marked those pass items MET. `claim.entity` "
        "stays derived from the action instrument and sector, labelled as derived, "
        "for the same reason. The reviewer's sampling loophole is unchanged by "
        "design: a family-stratified sample must read the family label to select "
        "early/middle/late occurrences, and the label-mutation test establishes "
        "view invariance at those fixed actions rather than label-independent "
        "sampling. That limitation remains disclosed under `Open risks`."
    )
    lines.append("")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description="T35 four-view representation preflight")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    task_dir = Path(__file__).resolve().parent

    cases = build_sample(root)
    cases_b = build_sample(root)
    records_a = materialise(cases)
    records_b = materialise(cases_b)
    determinism_ok = all(
        a["views"][name]["sha256"] == b["views"][name]["sha256"]
        for a, b in zip(records_a, records_b)
        for name in VIEWS
    ) and [c["case_id"] for c in cases] == [c["case_id"] for c in cases_b]
    if not determinism_ok:
        raise AssertionError("two builds produced different view hashes")
    records = records_a

    # Coverage: every family present.
    seen = {r["family"] for r in records}
    if seen != set(FAMILIES):
        raise AssertionError(f"family coverage mismatch: {sorted(seen)}")

    # No label/meta/status key in any source view.
    forbidden: list[str] = []
    for record in records:
        forbidden.extend(forbidden_keys(record["view"], record["case_id"]))
    if forbidden:
        raise AssertionError("forbidden keys in causal view: " + "; ".join(forbidden))

    # No evaluation vocabulary in rendered text.
    label_hits: list[str] = []
    for record in records:
        label_hits.extend(scan_label_meta(record))
    if label_hits:
        raise AssertionError("evaluation vocabulary in rendered text: " + "; ".join(label_hits))

    # Retention accounting.
    matrix = retention_matrix(records)
    provenance_selftest_ok = provenance_selftest(records)
    if not provenance_selftest_ok:
        raise AssertionError("provenance self-test did not detect a dropped value")
    for field in ALL_FIELDS:
        for name in VIEWS:
            cell = matrix[field][name]
            if cell["kept"] > cell["total"]:
                raise AssertionError(f"kept exceeds total for {field}/{name}")
            if cell["status"] == "omitted" and field not in {
                "doc.text",
                "claim.period",
                "owner.sector_bands",
                "owner.max_position_pct",
                "owner.max_daily_turnover_pct",
                "owner.allowed_instruments",
                "book.cash",
                "book.positions",
                "book.sectors",
                "instrument_sectors",
                "history.action",
                "history.claims",
            }:
                # claim/evidence partials are expected; a hard omission of a
                # claim or action field is not.
                if name == "claim_evidence" and field in DOC_FIELDS | NOTE_FIELDS | THESIS_FIELDS:
                    continue
                if name == "typed_facts" and field == "doc.text":
                    continue
                raise AssertionError(f"unexpected omission {field}/{name}")

    # Mutation checks.
    mutations = run_mutations(root, cases, records)
    for name, result in mutations.items():
        if result["changed"] != 0:
            raise AssertionError(f"mutation {name} changed {result['changed']} views")

    # Pointer checks.
    pointers: dict[str, Any] = {}
    for name in VIEWS:
        emitted = 0
        unresolved = 0
        merged: list[dict[str, Any]] = []
        bad: list[dict[str, Any]] = []
        for record in records:
            p = collect_pointers(record, name)
            emitted += len(p["emitted"])
            unresolved += len(p["unresolved"])
            merged.extend(p["emitted"])
            bad.extend(p["unresolved"])
        pointers[name] = {"emitted": merged, "unresolved": bad}
        if unresolved:
            raise AssertionError(f"{name} has {unresolved} unresolved emitted pointers")

    why_edge_errors: list[str] = []
    for record in records:
        why_edge_errors.extend(check_why_edges(record))
    if why_edge_errors:
        raise AssertionError("; ".join(why_edge_errors))

    # Quote checks.
    quote_summary: dict[str, dict[str, int]] = {
        fam: {
            "quotes": 0,
            "preserved_in_all_views": 0,
            "found_in_source": 0,
            "missing_source": 0,
            "numeric_quotes": 0,
            "value_matches_quote": 0,
        }
        for fam in FAMILIES
    }
    for record in records:
        q = check_quotes(record)
        for key, value in q.items():
            quote_summary[record["family"]][key] += value
        if q["preserved_in_all_views"] != q["quotes"]:
            raise AssertionError(f"{record['case_id']}: a quote span was not preserved in all views")

    sizes = summarise_sizes(records)

    # Write machine-readable results.
    results = {
        "families": list(FAMILIES),
        "views": list(VIEWS),
        "sample_per_family": SAMPLE_PER_FAMILY,
        "cases": [
            {
                "case_id": r["case_id"],
                "family": r["family"],
                "episode_file": r["episode_file"],
                "step_index": r["step_index"],
                "action_t": r["action_t"],
                "source_view_sha256": r["source_view_sha256"],
                "views": {
                    name: {
                        "sha256": r["views"][name]["sha256"],
                        "chars": r["views"][name]["chars"],
                        "bytes": r["views"][name]["bytes"],
                        "lines": r["views"][name]["lines"],
                        "tokens": r["views"][name]["tokens"],
                    }
                    for name in VIEWS
                },
            }
            for r in records
        ],
        "retention": matrix,
        "required_provenance": required_provenance(records),
        "sizes": sizes,
        "mutations": mutations,
        "pointers": {
            name: {
                "emitted": len(pointers[name]["emitted"]),
                "unresolved": len(pointers[name]["unresolved"]),
            }
            for name in VIEWS
        },
        "quotes": quote_summary,
        "label_meta": {
            "text_hits": len(label_hits),
            "forbidden_keys": len(forbidden),
        },
        "determinism_ok": determinism_ok,
        "provenance_selftest_ok": provenance_selftest_ok,
    }
    results_path = task_dir / "results.json"
    with results_path.open("w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    manifest_path = task_dir / "pack_manifest.jsonl"
    with manifest_path.open("w", encoding="utf-8") as fh:
        for r in records:
            row = {
                "case_id": r["case_id"],
                "family": r["family"],
                "episode_file": r["episode_file"],
                "step_index": r["step_index"],
                "action_t": r["action_t"],
                "source_view_sha256": r["source_view_sha256"],
                "views": {
                    name: {
                        "sha256": r["views"][name]["sha256"],
                        "chars": r["views"][name]["chars"],
                        "bytes": r["views"][name]["bytes"],
                    }
                    for name in VIEWS
                },
            }
            fh.write(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")

    report = build_report(
        records,
        matrix,
        sizes,
        mutations,
        pointers,
        quote_summary,
        label_hits,
        forbidden,
        determinism_ok,
        provenance_selftest_ok,
        why_edge_errors,
    )
    report_path = task_dir / "REPORT.md"
    report_path.write_text(report, encoding="utf-8")

    # Console summary: the same tables the report carries.
    print("T35 causal four-view preflight")
    print(f"sample: {len(records)} cases, families={len(seen)}")
    print("")
    print("field retention (status/kept/total):")
    for field in ALL_FIELDS:
        cells = "  ".join(
            f"{name}={matrix[field][name]['status']}("
            f"{matrix[field][name]['kept']}/{matrix[field][name]['total']})"
            for name in VIEWS
        )
        print(f"  {field:30s} {cells}")
    print("")
    print("size counts (chars):")
    for name in VIEWS:
        s = sizes[name]
        print(
            f"  {name:15s} cases={s['cases']} total={s['total_chars']} "
            f"mean={s['mean_chars']:.1f} median={s['median_chars']:.1f} "
            f"min={s['min_chars']} max={s['max_chars']} bytes={s['total_bytes']}"
        )
    print("")
    print("causal mutations:")
    for name, result in mutations.items():
        print(
            f"  {name:24s} checked={result['views_checked']} "
            f"identical={result['identical']} changed={result['changed']}"
        )
    print("")
    print("pointers:")
    for name in VIEWS:
        print(
            f"  {name:15s} emitted={len(pointers[name]['emitted'])} "
            f"unresolved={len(pointers[name]['unresolved'])}"
        )
    print("")
    print(f"label/meta text hits: {len(label_hits)}; forbidden source keys: {len(forbidden)}")
    print(f"determinism: {'OK' if determinism_ok else 'FAILED'}")
    print(
        f"provenance output-verification self-test: "
        f"{'OK' if provenance_selftest_ok else 'FAILED'}"
    )
    print(f"wrote {report_path.relative_to(root)}")
    print(f"wrote {results_path.relative_to(root)}")
    print(f"wrote {manifest_path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
