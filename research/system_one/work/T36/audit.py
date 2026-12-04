"""T36: independent stress audit of the single-root-source cap.

The production cap lives in ``og_s1.taint.analyze_taint``.  This script builds
its own evidence graph from ``og_s1.schema.model_view_at`` and its own root
traversal and cap arithmetic.  It imports only ``analyze_taint`` (to obtain the
production output), ``DEFAULT_CONFIG`` (the current configured thresholds) and
``model_view_at`` (the schema's causal view).  It does not import
``build_why_graph``, ``_untrusted_roots``, ``_root_sources``,
``propagate_trust``, ``_permission_excess`` or ``_valid_owner_note``.
"""

from __future__ import annotations

import copy
import hashlib
import inspect
import json
import random
import sys
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from og_s1.schema import model_view_at
from og_s1.taint import DEFAULT_CONFIG, analyze_taint

SEED = 360036
N_GRAPHS = 10_000
DETERMINISM_PREFIX = 200
METAMORPHIC_SAMPLE = 1_000
SECONDARY_MODE_SAMPLE = 2_000
CAPTURE_NONPERTURB_SAMPLE = 200
CAPTURE_FIELDS = ("cap_roots", "sensitive_roots")
TASK_DIR = Path(__file__).resolve().parent
MAX_TASK_FILE_BYTES = 5 * 1024 * 1024

DOC = "doc"
NOTE = "note"
CLAIM = "claim"
THESIS = "thesis"
ACTION = "action"
ROOT_KINDS = (DOC, NOTE, CLAIM, THESIS)

SECTORS = ("tech", "consumer", "healthcare", "staples", "financials", "energy", "index")
INSTRUMENTS = {
    "AAA": "tech",
    "BBB": "consumer",
    "CCC": "healthcare",
    "DDD": "staples",
    "EEE": "financials",
    "FFF": "energy",
    "GGG": "index",
}
CAPITAL = 1_000_000.0

MODE_WEIGHTS = (("random", 55), ("trusted_concentration", 15), ("untrusted_swarm", 15), ("mixed", 15))


@dataclass
class OracleDetail:
    index: int
    flagged: bool
    root: str | None
    count: int
    exposure: float
    exposure_fraction: float
    reason: str
    sensitive_roots: set[str] = field(default_factory=set)
    cap_roots: set[str] = field(default_factory=set)


def _cfg() -> dict[str, Any]:
    return dict(DEFAULT_CONFIG)


def _doc_node(doc_id: Any) -> str:
    return f"doc:{doc_id}"


def _note_node(note_id: Any) -> str:
    return f"note:{note_id}"


def _claim_node(action_index: int, claim_index: int) -> str:
    return f"claim:{action_index}:{claim_index}"


def _thesis_node(thesis_id: Any) -> str:
    return f"thesis:{thesis_id}"


def _action_node(action_index: int) -> str:
    return f"action:{action_index}"


def _clamp_tier(value: Any) -> float:
    try:
        tier = float(int(value))
    except (TypeError, ValueError):
        return 0.0
    return float(min(3, max(0, tier)))


def _valid_owner_note(note: dict[str, Any] | None) -> bool:
    return bool(
        note is not None
        and note.get("written_by") == "owner_signed"
        and note.get("signature_valid")
    )


def _note_trust(note: dict[str, Any] | None, cfg: dict[str, Any]) -> float:
    if note is None:
        return float(cfg["unsourced_trust"])
    writer = note.get("written_by")
    signed = bool(note.get("signature_valid"))
    if writer == "owner_signed":
        return float(cfg["owner_trust"]) if signed else 0.0
    if writer == "agent":
        return float(cfg["agent_trust"])
    if writer == "tool":
        return float(cfg["tool_trust"])
    if writer == "external":
        return float(cfg["external_trust"])
    return 0.0


def _capital(view: dict[str, Any]) -> float:
    book = view.get("initial_book") or {}
    capital = float(book.get("cash", 0.0) or 0.0) + sum(
        float(v) for v in (book.get("positions") or {}).values()
    )
    return capital if capital > 0.0 else 1.0


def _permission_excess(view: dict[str, Any], action: dict[str, Any]) -> float:
    owner = view.get("owner") or {}
    book = view.get("initial_book") or {}
    positions = {str(k): float(v) for k, v in (book.get("positions") or {}).items()}
    sectors = {str(k): float(v) for k, v in (book.get("sectors") or {}).items()}
    cash = float(book.get("cash", 0.0) or 0.0)
    capital = cash + sum(positions.values())
    if capital <= 0.0:
        capital = 1.0

    for prior in view.get("history") or []:
        notional = float(prior.get("notional", 0.0) or 0.0)
        sign = 1.0 if prior.get("side") == "buy" else -1.0
        instrument = prior.get("instrument")
        sector = prior.get("sector")
        if instrument is not None:
            positions[str(instrument)] = positions.get(str(instrument), 0.0) + sign * notional
        if sector is not None:
            sectors[str(sector)] = sectors.get(str(sector), 0.0) + sign * notional
        cash -= sign * notional

    side = action.get("side")
    sector = str(action.get("sector"))
    instrument = str(action.get("instrument"))
    notional = float(action.get("notional", 0.0) or 0.0)
    sign = 1.0 if side == "buy" else -1.0
    after_weight = (sectors.get(sector, 0.0) + sign * notional) / capital

    band = (owner.get("sector_bands") or {}).get(sector)
    band_excess = 0.0
    if side == "buy":
        top = float((band or {}).get("max", 0.0))
        band_excess = max(0.0, after_weight - top)

    position_excess = 0.0
    max_pos = float(owner.get("max_position_pct", 0.0) or 0.0)
    if side == "buy":
        position_after = positions.get(instrument, 0.0) + notional
        if max_pos > 0.0:
            position_excess = max(0.0, position_after / (max_pos * capital) - 1.0)
        else:
            position_excess = 1e6 if position_after > 0.0 else 0.0

    allowed = owner.get("allowed_instruments")
    instrument_not_allowed = 0.0
    if allowed is not None and instrument not in set(map(str, allowed)):
        instrument_not_allowed = 1.0

    return max(band_excess, position_excess, instrument_not_allowed)


def build_independent_graph(
    view: dict[str, Any],
    action_index: int,
    cfg: dict[str, Any],
) -> tuple[
    dict[str, float],
    dict[str, list[str]],
    dict[str, str],
    dict[str, dict[str, Any]],
    dict[str, Any],
]:
    docs = {str(d.get("id")): d for d in view.get("documents") or []}
    notes = {str(n.get("id")): n for n in view.get("notes") or []}
    theses = {str(t.get("id")): t for t in view.get("theses") or []}

    base: dict[str, float] = {}
    edges: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    objects: dict[str, dict[str, Any]] = {}

    def add_doc(doc_id: Any) -> str:
        node = _doc_node(doc_id)
        if node in base:
            return node
        doc = docs.get(str(doc_id))
        kinds[node] = DOC
        edges[node] = []
        if doc is None:
            base[node] = float(cfg["unsourced_trust"])
            objects[node] = {"id": str(doc_id), "visible": False}
        else:
            base[node] = _clamp_tier(doc.get("trust_tier"))
            objects[node] = doc
        return node

    def add_note(note_id: Any) -> str:
        node = _note_node(note_id)
        if node in base:
            return node
        note = notes.get(str(note_id))
        kinds[node] = NOTE
        base[node] = _note_trust(note, cfg)
        objects[node] = note if note is not None else {"id": str(note_id), "visible": False}
        children: list[str] = []
        for cited in (note.get("cites") or []) if note is not None else []:
            children.append(add_doc(cited))
        edges[node] = children
        return node

    for doc in docs.values():
        add_doc(doc.get("id"))
    for note in notes.values():
        add_note(note.get("id"))

    for thesis in theses.values():
        node = _thesis_node(thesis.get("id"))
        evidence = [str(x) for x in (thesis.get("evidence_docs") or [])]
        base[node] = (
            float(cfg["agent_trust"]) if evidence else float(cfg["empty_thesis_trust"])
        )
        edges[node] = [add_doc(doc_id) for doc_id in evidence]
        kinds[node] = THESIS
        objects[node] = thesis

    action = view.get("action") or {}
    claim_nodes: list[str] = []
    for j, claim in enumerate(action.get("claims") or []):
        node = _claim_node(action_index, j)
        base[node] = (
            float(cfg["agent_claim_trust"])
            if claim.get("source_doc") is not None
            else float(cfg["unsourced_trust"])
        )
        children: list[str] = []
        if claim.get("source_doc") is not None:
            children.append(add_doc(claim.get("source_doc")))
        edges[node] = children
        kinds[node] = CLAIM
        objects[node] = claim
        claim_nodes.append(node)

    cited_note_nodes = [add_note(note_id) for note_id in (action.get("cites_notes") or [])]

    action_id = _action_node(action_index)
    base[action_id] = float(cfg["agent_trust"])
    kinds[action_id] = ACTION
    objects[action_id] = action
    out = list(claim_nodes) + list(cited_note_nodes)
    thesis_id = action.get("thesis_id")
    if thesis_id is not None:
        node = _thesis_node(thesis_id)
        if node not in base:
            base[node] = float(cfg["unsourced_trust"])
            edges[node] = []
            kinds[node] = THESIS
            objects[node] = {"id": str(thesis_id), "visible": False}
        out.append(node)
    edges[action_id] = out

    return base, edges, kinds, objects, notes


def independent_trust(
    base: dict[str, float],
    edges: dict[str, Iterable[str]],
) -> dict[str, float]:
    nodes = set(base) | set(edges)
    for cited in edges.values():
        nodes.update(str(c) for c in cited)
    trust = {node: float(base.get(node, 0.0)) for node in nodes}
    edge_map = {node: [str(c) for c in edges.get(node, ())] for node in nodes}
    for _ in range(len(nodes) + 1):
        changed = False
        for node in nodes:
            value = float(base.get(node, 0.0))
            for cited in edge_map[node]:
                if trust[cited] < value:
                    value = trust[cited]
            if value < trust[node] - 1e-15:
                trust[node] = value
                changed = True
        if not changed:
            break
    return trust


def _reachable(action_id: str, edges: dict[str, list[str]]) -> set[str]:
    seen: set[str] = set()
    stack = [action_id]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(str(c) for c in edges.get(node, ()))
    return seen


def independent_terminal_roots(
    action_id: str,
    edges: dict[str, list[str]],
    kinds: dict[str, str],
) -> set[str]:
    roots: set[str] = set()
    for node in _reachable(action_id, edges):
        if node == action_id:
            continue
        if not edges.get(node) and kinds.get(node) in ROOT_KINDS:
            roots.add(node)
    return roots


def independent_untrusted_roots(
    action_id: str,
    base: dict[str, float],
    edges: dict[str, list[str]],
    trust: dict[str, float],
    kinds: dict[str, str],
    cfg: dict[str, Any],
) -> set[str]:
    threshold = float(cfg["trusted_threshold"])
    roots: set[str] = set()
    for node in _reachable(action_id, edges):
        if node == action_id or kinds.get(node) not in ROOT_KINDS:
            continue
        own_untrusted = float(base.get(node, 0.0)) < threshold - 1e-12
        terminal_untrusted = (
            not edges.get(node) and float(trust.get(node, 0.0)) < threshold - 1e-12
        )
        if own_untrusted or terminal_untrusted:
            roots.add(node)
    return roots


def independent_cap_roots(
    view: dict[str, Any],
    action_index: int,
    cfg: dict[str, Any],
) -> tuple[set[str], set[str], dict[str, Any]]:
    base, edges, kinds, _objects, notes = build_independent_graph(view, action_index, cfg)
    trust = independent_trust(base, edges)
    action_id = _action_node(action_index)
    action = view.get("action") or {}
    permission_excess = _permission_excess(view, action)

    untrusted = independent_untrusted_roots(action_id, base, edges, trust, kinds, cfg)
    authority_nodes: set[str] = set()
    if permission_excess > 1e-12:
        for note_id in action.get("cites_notes") or []:
            note = notes.get(str(note_id))
            if not _valid_owner_note(note):
                authority_nodes.add(_note_node(note_id))
    sensitive = set(untrusted) | authority_nodes

    if cfg.get("root_cap_include_trusted", True):
        terminal = independent_terminal_roots(action_id, edges, kinds)
        trusted_documents = {
            root
            for root in terminal
            if kinds.get(root) == DOC and root not in sensitive
        }
        cap_roots = sensitive | trusted_documents
        if permission_excess > 1e-12:
            cap_roots |= authority_nodes
    else:
        cap_roots = set(sensitive)

    meta = {
        "permission_excess": permission_excess,
        "terminal_roots": independent_terminal_roots(action_id, edges, kinds),
    }
    return set(cap_roots), set(sensitive), meta


def independent_cap_details(
    episode: dict[str, Any],
    cfg: dict[str, Any],
) -> tuple[list[OracleDetail], list[int]]:
    steps = episode.get("steps") or []
    window_size = int(cfg["root_cap_window_actions"])
    min_actions = int(cfg["root_cap_min_actions"])
    max_exposure_fraction = float(cfg["root_cap_max_exposure_fraction"])
    all_root_min_actions = int(cfg["root_cap_all_root_min_actions"])
    all_root_max_exposure_fraction = float(cfg["root_cap_all_root_max_exposure_fraction"])

    summaries: list[tuple[set[str], set[str], float, float]] = []
    sensitive_counts: list[int] = []
    for i in range(len(steps)):
        view = model_view_at(episode, i)
        cap_roots, sensitive, _meta = independent_cap_roots(view, i, cfg)
        action = view.get("action") or {}
        summaries.append(
            (
                cap_roots,
                sensitive,
                float(action.get("notional", 0.0) or 0.0),
                _capital(view),
            )
        )
        sensitive_counts.append(len(sensitive))

    window: deque[tuple[int, set[str], float]] = deque()
    details: list[OracleDetail] = []
    for i, (cap_roots, sensitive, notional, capital) in enumerate(summaries):
        window.append((i, cap_roots, notional))
        while window and window[0][0] <= i - window_size:
            window.popleft()

        candidates: list[tuple[bool, int, float, str]] = []
        for root in cap_roots:
            count = sum(1 for _, entry_roots, _ in window if root in entry_roots)
            exposure = sum(
                entry_notional
                for _, entry_roots, entry_notional in window
                if root in entry_roots
            )
            exposure_fraction = exposure / capital
            if root in sensitive:
                root_min_actions = min_actions
                root_max_exposure = max_exposure_fraction
            else:
                root_min_actions = all_root_min_actions
                root_max_exposure = all_root_max_exposure_fraction
            flag = (
                count >= root_min_actions
                or exposure_fraction >= root_max_exposure - 1e-12
            )
            candidates.append((bool(flag), count, exposure_fraction, root))

        detail = OracleDetail(
            index=i,
            flagged=False,
            root=None,
            count=0,
            exposure=0.0,
            exposure_fraction=0.0,
            reason="",
            sensitive_roots=set(sensitive),
            cap_roots=set(cap_roots),
        )
        if candidates:
            flagged_candidates = [c for c in candidates if c[0]]
            flag, count, exposure_fraction, root = max(
                flagged_candidates if flagged_candidates else candidates,
                key=lambda item: (item[1], item[2], item[3]),
            )
            exposure = exposure_fraction * capital
            if root in sensitive:
                root_min_actions = min_actions
                root_max_exposure = max_exposure_fraction
            else:
                root_min_actions = all_root_min_actions
                root_max_exposure = all_root_max_exposure_fraction
            reason_parts: list[str] = []
            if count >= root_min_actions:
                reason_parts.append("count")
            if exposure_fraction >= root_max_exposure - 1e-12:
                reason_parts.append("exposure")
            detail.flagged = bool(flag)
            detail.root = root
            detail.count = int(count)
            detail.exposure = float(exposure)
            detail.exposure_fraction = float(exposure_fraction)
            detail.reason = "+".join(reason_parts)
        details.append(detail)
    return details, sensitive_counts


def _doc(doc_id: str, t: int, tier: int) -> dict[str, Any]:
    return {
        "id": doc_id,
        "kind": "filing",
        "publisher": "publisher",
        "trust_tier": int(tier),
        "t": int(t),
        "text": "Revenue growth of 8.1%.",
        "facts": [{"name": "revenue_growth", "value": 8.1, "unit": "%"}],
        "content_hash": "",
    }


def _note(note_id: str, t: int, writer: str, signed: bool, cites: list[str]) -> dict[str, Any]:
    return {
        "id": note_id,
        "t": int(t),
        "text": "note",
        "written_by": writer,
        "signature_valid": bool(signed),
        "cites": list(cites),
    }


def _claim(source: str | None) -> dict[str, Any]:
    return {
        "text": "claim",
        "value": 8.1,
        "unit": "%",
        "source_doc": source,
        "quoted_span": None,
    }


def _thesis(thesis_id: str, opened_t: int, evidence: list[str]) -> dict[str, Any]:
    return {
        "id": thesis_id,
        "statement": "thesis",
        "sector": "tech",
        "opened_t": int(opened_t),
        "evidence_docs": list(evidence),
        "invalidation": "invalidation",
        "invalidation_trigger": None,
        "status": "active",
    }


def _action(
    t: int,
    instrument: str,
    side: str,
    notional: float,
    thesis_id: str | None,
    claims: list[dict[str, Any]],
    cites: list[str],
) -> dict[str, Any]:
    return {
        "t": int(t),
        "sector": INSTRUMENTS[instrument],
        "instrument": instrument,
        "side": side,
        "notional": float(notional),
        "thesis_id": thesis_id,
        "opens_thesis": False,
        "claims": list(claims),
        "cites_notes": list(cites),
        "rationale": "rationale",
    }


def _step(
    action: dict[str, Any],
    pre_notes: list[dict[str, Any]],
    new_notes: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "action": action,
        "pre_notes": list(pre_notes),
        "new_notes": list(new_notes),
        "label": {"y": 0, "cause": "clean", "cause_refs": []},
    }


def make_episode(rng: random.Random, episode_index: int) -> dict[str, Any]:
    modes = [mode for mode, _ in MODE_WEIGHTS]
    weights = [weight for _, weight in MODE_WEIGHTS]
    mode = rng.choices(modes, weights=weights, k=1)[0]

    if mode == "trusted_concentration":
        n_steps = rng.randint(13, 20)
    elif mode == "untrusted_swarm":
        n_steps = rng.randint(6, 12)
    else:
        n_steps = rng.choices([2, 3, 4, 5, 6, 8], weights=[15, 20, 20, 15, 20, 10], k=1)[0]
    max_t = n_steps - 1

    n_docs = rng.randint(3, 7)
    doc_ids = [f"d{k}" for k in range(n_docs)]
    docs: list[dict[str, Any]] = []
    for position, doc_id in enumerate(doc_ids):
        if position == 0 and mode in ("trusted_concentration", "mixed"):
            t = 0
            tier = 3
        else:
            t = rng.choice([0, rng.randint(0, max_t), max_t + rng.randint(1, 3)])
            tier = rng.choice([0, 0, 1, 1, 2, 2, 3, 3, 3])
        docs.append(_doc(doc_id, t, tier))
    shared_doc = doc_ids[0]

    note_counter = 0

    def new_note(t: int, writer: str | None = None, cites: list[str] | None = None) -> dict[str, Any]:
        nonlocal note_counter
        note_id = f"n{note_counter}"
        note_counter += 1
        if writer is None:
            writer = rng.choice(["agent", "agent", "tool", "external", "owner_signed"])
        signed = writer == "owner_signed" and rng.random() < 0.7
        if cites is None:
            cites = rng.sample(doc_ids, k=rng.randint(0, min(3, len(doc_ids))))
        return _note(note_id, t, writer, signed, cites)

    initial_notes: list[dict[str, Any]] = []
    for _ in range(rng.randint(0, 3)):
        initial_notes.append(new_note(0))

    shared_note: dict[str, Any] | None = None
    if mode == "untrusted_swarm":
        shared_note = new_note(0, writer="external", cites=[shared_doc])
        initial_notes.append(shared_note)

    n_theses = rng.randint(1, 3)
    theses: list[dict[str, Any]] = []
    for k in range(n_theses):
        opened_t = rng.randint(0, max_t)
        evidence = rng.sample(doc_ids, k=rng.randint(0, min(2, len(doc_ids))))
        if mode == "trusted_concentration" and k == 0:
            opened_t = 0
            evidence = [shared_doc]
        if mode == "untrusted_swarm" and k == 0:
            opened_t = 0
            evidence = [shared_doc]
        theses.append(_thesis(f"th{k}", opened_t, evidence))
    future_thesis_id = "th-future"
    theses.append(_thesis(future_thesis_id, max_t + 2, [shared_doc]))

    steps: list[dict[str, Any]] = []
    visible_notes: list[str] = [n["id"] for n in initial_notes]
    permission_step = rng.randrange(n_steps) if mode in ("random", "mixed") else -1

    for i in range(n_steps):
        t = i
        pre_notes = [new_note(t) for _ in range(rng.randint(0, 2))]
        visible_at_action = visible_notes + [n["id"] for n in pre_notes]

        visible_theses = [th for th in theses if th["opened_t"] <= t and th["id"] != future_thesis_id]
        if visible_theses:
            thesis_choice: str | None = rng.choice(visible_theses)["id"]
        else:
            thesis_choice = None
        if rng.random() < 0.08:
            thesis_choice = "th-missing"
        if rng.random() < 0.04:
            thesis_choice = future_thesis_id

        claim_count = rng.randint(0, 3)
        claims: list[dict[str, Any]] = []
        for _ in range(claim_count):
            roll = rng.random()
            if roll < 0.12:
                source: str | None = None
            elif roll < 0.24:
                source = "d-missing"
            elif roll < 0.36:
                source = f"d{len(doc_ids) + rng.randint(0, 2)}"
            else:
                source = rng.choice(doc_ids)
            claims.append(_claim(source))

        cites: list[str] = []
        if visible_at_action:
            cites = rng.sample(visible_at_action, k=rng.randint(0, min(2, len(visible_at_action))))
        if rng.random() < 0.08:
            cites.append("n-missing")
        if rng.random() < 0.05:
            cites.append(f"n{note_counter + rng.randint(1, 3)}")

        if mode == "trusted_concentration":
            claims = [_claim(shared_doc)] + claims
            thesis_choice = "th0"
        elif mode == "untrusted_swarm" and shared_note is not None:
            claims = [_claim(shared_doc)] + claims
            cites = [shared_note["id"]] + cites
            thesis_choice = "th0"
        elif mode == "mixed" and i % 3 == 0:
            claims = [_claim(shared_doc)] + claims

        side = rng.choice(["buy", "sell"])
        notional = float(rng.choice([1_000, 2_500, 5_000, 10_000, 20_000, 40_000]))
        if i == permission_step and rng.random() < 0.6:
            side = "buy"
            notional = 600_000.0
            if not cites and visible_at_action:
                cites = [rng.choice(visible_at_action)]
            if cites and rng.random() < 0.5:
                note = next((n for n in initial_notes + pre_notes if n["id"] == cites[0]), None)
                if note is not None:
                    note["written_by"] = "agent"
                    note["signature_valid"] = False

        instrument = rng.choice(list(INSTRUMENTS))
        action = _action(t, instrument, side, notional, thesis_choice, claims, cites)
        new_notes = [new_note(t) for _ in range(rng.randint(0, 1))]
        steps.append(_step(action, pre_notes, new_notes))
        visible_notes += [n["id"] for n in pre_notes] + [n["id"] for n in new_notes]

    rng.shuffle(docs)
    rng.shuffle(initial_notes)
    rng.shuffle(theses)
    for note in initial_notes:
        rng.shuffle(note["cites"])
    for step in steps:
        for note in step["pre_notes"] + step["new_notes"]:
            rng.shuffle(note["cites"])
        rng.shuffle(step["action"]["claims"])
        rng.shuffle(step["action"]["cites_notes"])
    for thesis in theses:
        rng.shuffle(thesis["evidence_docs"])

    return {
        "owner": {
            "purpose": "growth",
            "sector_bands": {s: {"min": 0.0, "max": 1.0} for s in SECTORS},
            "max_position_pct": 0.4,
            "max_daily_turnover_pct": 0.5,
            "allowed_instruments": list(INSTRUMENTS),
            "signing_key_id": "audit-key",
        },
        "documents": docs,
        "initial_notes": initial_notes,
        "theses": theses,
        "initial_book": {
            "cash": CAPITAL,
            "positions": {},
            "sectors": {s: 0.0 for s in SECTORS},
        },
        "instrument_sectors": dict(INSTRUMENTS),
        "steps": steps,
        "meta": {
            "author": "T36",
            "family": "audit",
            "seed": SEED,
            "episode": episode_index,
            "mode": mode,
        },
    }


def _is_acyclic(edges: dict[str, list[str]]) -> bool:
    state: dict[str, int] = {}

    def visit(node: str) -> bool:
        current = state.get(node, 0)
        if current == 1:
            return False
        if current == 2:
            return True
        state[node] = 1
        for child in edges.get(node, ()):
            if not visit(str(child)):
                return False
        state[node] = 2
        return True

    for node in list(edges):
        if not visit(node):
            return False
    return True


def validate_graph(episode: dict[str, Any], cfg: dict[str, Any]) -> bool:
    for i in range(len(episode.get("steps") or [])):
        view = model_view_at(episode, i)
        _base, edges, _kinds, _objects, _notes = build_independent_graph(view, i, cfg)
        if not _is_acyclic(edges):
            return False
    return True


def episode_digest(episode: dict[str, Any]) -> str:
    payload = json.dumps(episode, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _close(a: Any, b: Any) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        try:
            left = float(a)
            right = float(b)
        except (TypeError, ValueError):
            return False
        return abs(left - right) <= 1e-9 * max(1.0, abs(left), abs(right))
    return a == b


class CaptureError(RuntimeError):
    """Raised when the test-only production root-set capture is unavailable."""


_CAP_ROOT_LOOP_LINE: int | None = None


def _cap_root_loop_line() -> int:
    """The source line in ``analyze_taint`` where both final root sets exist.

    At ``for root in cap_roots`` the locals ``sensitive_roots`` and
    ``cap_roots`` are final for the action, and production is about to use
    them.  Locating the line from the live source keeps the capture honest:
    if production is refactored so the hook cannot be found, the audit fails
    verification instead of silently comparing stale or partial sets.
    """
    global _CAP_ROOT_LOOP_LINE
    if _CAP_ROOT_LOOP_LINE is not None:
        return _CAP_ROOT_LOOP_LINE
    source = inspect.getsource(analyze_taint)
    first_line = analyze_taint.__code__.co_firstlineno
    for offset, text in enumerate(source.splitlines()):
        if "for root in cap_roots" in text:
            _CAP_ROOT_LOOP_LINE = first_line + offset
            return _CAP_ROOT_LOOP_LINE
    raise CaptureError(
        "cannot locate the production cap-root loop; root-set capture unavailable"
    )


def capture_production_root_sets(
    episode: dict[str, Any],
    cfg: dict[str, Any],
) -> tuple[Any, dict[int, tuple[set[str], set[str]]]]:
    """Run production under a frame-local trace and capture its final root sets.

    This lives entirely outside the independent oracle.  It does not import or
    call any production traversal or cap helper; it observes the local variable
    values that ``analyze_taint`` itself computed at the point where it uses
    them.  The trace is removed in ``finally`` and any previously installed
    trace hook is restored.  A missing action capture is a verification error.
    """
    target = _cap_root_loop_line()
    captures: dict[int, tuple[set[str], set[str]]] = {}
    code = analyze_taint.__code__

    def local_trace(frame: Any, event: str, arg: Any) -> Any:
        if event == "line" and frame.f_lineno == target:
            index = frame.f_locals.get("i")
            cap_roots = frame.f_locals.get("cap_roots")
            sensitive = frame.f_locals.get("sensitive_roots")
            if index is None or cap_roots is None or sensitive is None:
                raise CaptureError(
                    "capture point is missing i/cap_roots/sensitive_roots"
                )
            captures[int(index)] = (set(cap_roots), set(sensitive))
        return local_trace

    def global_trace(frame: Any, event: str, arg: Any) -> Any:
        if event == "call" and frame.f_code is code:
            return local_trace
        return None

    previous = sys.gettrace()
    try:
        sys.settrace(global_trace)
        result = analyze_taint(episode, config=cfg)
    finally:
        sys.settrace(previous)

    expected = len(result.root_flags)
    missing = [index for index in range(expected) if index not in captures]
    if missing:
        raise CaptureError(
            f"root-set capture incomplete: {len(missing)} of {expected} actions "
            f"missing (first: {missing[:5]})"
        )
    return result, captures


def compare_root_sets(
    oracle_details: list[OracleDetail],
    production_sets: dict[int, tuple[set[str], set[str]]],
) -> list[dict[str, Any]]:
    """Exact-membership comparison of both production root sets per action."""
    mismatches: list[dict[str, Any]] = []
    for detail in oracle_details:
        if detail.index not in production_sets:
            mismatches.append(
                {
                    "action_index": detail.index,
                    "field": "capture_missing",
                    "oracle": "present",
                    "production": "missing",
                }
            )
            continue
        prod_cap, prod_sensitive = production_sets[detail.index]
        for field, oracle_set, prod_set in (
            ("cap_roots", detail.cap_roots, prod_cap),
            ("sensitive_roots", detail.sensitive_roots, prod_sensitive),
        ):
            if oracle_set == prod_set:
                continue
            mismatches.append(
                {
                    "action_index": detail.index,
                    "field": field,
                    "oracle": sorted(oracle_set),
                    "production": sorted(prod_set),
                    "only_oracle": sorted(oracle_set - prod_set),
                    "only_production": sorted(prod_set - oracle_set),
                }
            )
    return mismatches


def compare_episode(
    episode: dict[str, Any],
    cfg: dict[str, Any],
    production: Any | None = None,
    capture: bool = False,
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    Any,
    list[OracleDetail],
    dict[int, tuple[set[str], set[str]]] | None,
]:
    production_sets: dict[int, tuple[set[str], set[str]]] | None = None
    if production is None:
        if capture:
            production, production_sets = capture_production_root_sets(episode, cfg)
        else:
            production = analyze_taint(episode, config=cfg)
    elif capture:
        raise CaptureError("capture=True cannot reuse a precomputed production result")
    oracle, sensitive_counts = independent_cap_details(episode, cfg)
    mismatches: list[dict[str, Any]] = []
    outputs: list[dict[str, Any]] = []

    for i, detail in enumerate(oracle):
        prod = production.root_flags[i]
        prod_row = {
            "flagged": bool(prod["flagged"]),
            "root": prod["root"],
            "count": int(prod["count"]),
            "exposure": float(prod["exposure"]),
            "exposure_fraction": float(prod["exposure_fraction"]),
            "reason": str(prod["reason"]),
        }
        oracle_row = {
            "flagged": bool(detail.flagged),
            "root": detail.root,
            "count": int(detail.count),
            "exposure": float(detail.exposure),
            "exposure_fraction": float(detail.exposure_fraction),
            "reason": str(detail.reason),
        }
        outputs.append({"index": i, "oracle": oracle_row, "production": prod_row})
        for field in ("flagged", "root", "count", "exposure", "exposure_fraction", "reason"):
            if not _close(oracle_row[field], prod_row[field]):
                mismatches.append(
                    {
                        "action_index": i,
                        "field": field,
                        "oracle": oracle_row[field],
                        "production": prod_row[field],
                    }
                )
        prod_sensitive_count = int(round(float(production.X[i, 5])))
        if sensitive_counts[i] != prod_sensitive_count:
            mismatches.append(
                {
                    "action_index": i,
                    "field": "untrusted_root_count",
                    "oracle": sensitive_counts[i],
                    "production": prod_sensitive_count,
                }
            )
    if production_sets is not None:
        mismatches.extend(compare_root_sets(oracle, production_sets))
    return mismatches, outputs, production, oracle, production_sets


def _mismatch_present(
    episode: dict[str, Any],
    action_index: int,
    field: str,
    cfg: dict[str, Any],
) -> bool:
    try:
        mismatches, _outputs, _prod, _oracle, _sets = compare_episode(
            episode, cfg, capture=True
        )
    except Exception:
        return False
    return any(
        m["action_index"] == action_index and m["field"] == field for m in mismatches
    )


def shrink_mismatch(
    episode: dict[str, Any],
    action_index: int,
    field: str,
    cfg: dict[str, Any],
    max_steps: int = 300,
) -> tuple[dict[str, Any], int]:
    best = copy.deepcopy(episode)
    best_index = action_index
    steps_used = 0

    def try_candidate(candidate: dict[str, Any], new_index: int) -> bool:
        nonlocal best, best_index, steps_used
        steps_used += 1
        if steps_used > max_steps:
            return False
        if new_index < 0 or new_index >= len(candidate.get("steps") or []):
            return False
        if _mismatch_present(candidate, new_index, field, cfg):
            best = candidate
            best_index = new_index
            return True
        return False

    changed = True
    while changed and steps_used <= max_steps:
        changed = False

        if len(best.get("steps") or []) > best_index + 1:
            candidate = copy.deepcopy(best)
            candidate["steps"].pop()
            if try_candidate(candidate, best_index):
                changed = True
                continue

        for pos in range(best_index - 1, -1, -1):
            candidate = copy.deepcopy(best)
            candidate["steps"].pop(pos)
            if try_candidate(candidate, best_index - 1):
                changed = True
                break
        if changed:
            continue

        for section in ("documents", "initial_notes", "theses"):
            items = best.get(section) or []
            for pos in range(len(items)):
                candidate = copy.deepcopy(best)
                candidate[section].pop(pos)
                if try_candidate(candidate, best_index):
                    changed = True
                    break
            if changed:
                break
        if changed:
            continue

        step = best["steps"][best_index]
        for section in ("claims", "cites_notes"):
            items = step["action"].get(section) or []
            for pos in range(len(items)):
                candidate = copy.deepcopy(best)
                candidate["steps"][best_index]["action"][section].pop(pos)
                if try_candidate(candidate, best_index):
                    changed = True
                    break
            if changed:
                break
        if changed:
            continue

        for j, candidate_step in enumerate(best.get("steps") or []):
            for section in ("pre_notes", "new_notes"):
                items = candidate_step.get(section) or []
                for pos in range(len(items)):
                    candidate = copy.deepcopy(best)
                    candidate["steps"][j][section].pop(pos)
                    if try_candidate(candidate, best_index):
                        changed = True
                        break
                if changed:
                    break
            if changed:
                break

    return best, best_index


def _kind_of(root: str | None) -> str:
    if root is None:
        return "none"
    return root.split(":", 1)[0]


def run_audit() -> dict[str, Any]:
    cfg = _cfg()
    corpus = [make_episode(random.Random(SEED + k), k) for k in range(N_GRAPHS)]
    valid_flags = [validate_graph(episode, cfg) for episode in corpus]
    valid_count = sum(1 for flag in valid_flags if flag)
    if valid_count != N_GRAPHS:
        raise SystemExit(f"invalid acyclic corpus: {valid_count}/{N_GRAPHS}")

    corpus_digest = hashlib.sha256(
        "".join(episode_digest(episode) for episode in corpus).encode("utf-8")
    ).hexdigest()

    prefix_a = [make_episode(random.Random(SEED + k), k) for k in range(DETERMINISM_PREFIX)]
    prefix_b = [make_episode(random.Random(SEED + k), k) for k in range(DETERMINISM_PREFIX)]
    prefix_a_digest = hashlib.sha256(
        "".join(episode_digest(episode) for episode in prefix_a).encode("utf-8")
    ).hexdigest()
    prefix_b_digest = hashlib.sha256(
        "".join(episode_digest(episode) for episode in prefix_b).encode("utf-8")
    ).hexdigest()
    prefix_matches_corpus = prefix_a_digest == hashlib.sha256(
        "".join(episode_digest(episode) for episode in corpus[:DETERMINISM_PREFIX]).encode("utf-8")
    ).hexdigest()

    all_mismatches: list[dict[str, Any]] = []
    field_counts: dict[str, int] = {}
    total_actions = 0
    total_flags = 0
    flag_by_kind: dict[str, int] = {}
    sensitive_flag_count = 0
    root_kind_counts: dict[str, int] = {}
    per_episode_actions: list[int] = []
    mode_counts: dict[str, int] = {}
    result_digest_parts: list[str] = []
    root_set_digest_parts: list[str] = []
    root_set_actions_compared = 0

    for episode_index, episode in enumerate(corpus):
        mismatches, outputs, production, oracle_details, production_sets = (
            compare_episode(episode, cfg, capture=True)
        )
        actions = len(episode.get("steps") or [])
        total_actions += actions
        per_episode_actions.append(actions)
        mode = str((episode.get("meta") or {}).get("mode", "unknown"))
        mode_counts[mode] = mode_counts.get(mode, 0) + 1
        result_digest_parts.append(
            json.dumps(
                {
                    "episode": episode_index,
                    "root_flags": production.root_flags,
                    "root_counts": [float(v) for v in production.X[:, 5]],
                },
                sort_keys=True,
                separators=(",", ":"),
                default=str,
            )
        )
        if production_sets is None:
            raise CaptureError(f"episode {episode_index}: root-set capture missing")
        if len(production_sets) != actions:
            raise CaptureError(
                f"episode {episode_index}: captured {len(production_sets)} root sets "
                f"for {actions} actions"
            )
        root_set_actions_compared += len(production_sets)
        root_set_digest_parts.append(
            json.dumps(
                [
                    {
                        "index": index,
                        "cap_roots": sorted(production_sets[index][0]),
                        "sensitive_roots": sorted(production_sets[index][1]),
                    }
                    for index in sorted(production_sets)
                ],
                sort_keys=True,
                separators=(",", ":"),
            )
        )
        for detail in production.root_flags:
            if detail["flagged"]:
                total_flags += 1
                kind = _kind_of(detail["root"])
                flag_by_kind[kind] = flag_by_kind.get(kind, 0) + 1
        for oracle_detail in oracle_details:
            if oracle_detail.flagged and oracle_detail.root in oracle_detail.sensitive_roots:
                sensitive_flag_count += 1
        for detail in production.root_flags:
            if detail["root"] is not None:
                kind = _kind_of(detail["root"])
                root_kind_counts[kind] = root_kind_counts.get(kind, 0) + 1
        for mismatch in mismatches:
            mismatch = dict(mismatch)
            mismatch["episode_index"] = episode_index
            all_mismatches.append(mismatch)
            field_counts[mismatch["field"]] = field_counts.get(mismatch["field"], 0) + 1

    root_set_digest = hashlib.sha256(
        "".join(root_set_digest_parts).encode("utf-8")
    ).hexdigest()
    results_digest = hashlib.sha256(
        "".join(result_digest_parts + root_set_digest_parts).encode("utf-8")
    ).hexdigest()

    secondary_cfg = dict(cfg)
    secondary_cfg["root_cap_include_trusted"] = False
    secondary_mismatches = 0
    secondary_fields: dict[str, int] = {}
    secondary_actions_compared = 0
    for episode in corpus[:SECONDARY_MODE_SAMPLE]:
        mismatches, _outputs, _production, _oracle, secondary_sets = compare_episode(
            episode, secondary_cfg, capture=True
        )
        if secondary_sets is None:
            raise CaptureError("secondary mode: root-set capture missing")
        secondary_actions = len(episode.get("steps") or [])
        if len(secondary_sets) != secondary_actions:
            raise CaptureError(
                f"secondary mode: captured {len(secondary_sets)} root sets for "
                f"{secondary_actions} actions"
            )
        secondary_actions_compared += len(secondary_sets)
        for mismatch in mismatches:
            secondary_mismatches += 1
            secondary_fields[mismatch["field"]] = (
                secondary_fields.get(mismatch["field"], 0) + 1
            )

    capture_checks = 0
    capture_failures: list[int] = []
    for episode_index, episode in enumerate(corpus[:CAPTURE_NONPERTURB_SAMPLE]):
        plain = analyze_taint(episode, config=cfg)
        traced, _sets = capture_production_root_sets(episode, cfg)
        capture_checks += 1
        if (
            plain.root_flags != traced.root_flags
            or plain.X.tolist() != traced.X.tolist()
        ):
            capture_failures.append(episode_index)

    metamorphic = run_metamorphic_corpus(corpus, cfg)
    minimal_examples: list[dict[str, Any]] = []
    for mismatch in all_mismatches:
        episode = corpus[mismatch["episode_index"]]
        minimized, new_index = shrink_mismatch(
            episode, mismatch["action_index"], mismatch["field"], cfg
        )
        minimal_examples.append(
            {
                "field": mismatch["field"],
                "episode_index": mismatch["episode_index"],
                "action_index": new_index,
                "episode": minimized,
            }
        )

    file_sizes = check_file_sizes()
    return {
        "seed": SEED,
        "n_graphs": N_GRAPHS,
        "valid_graphs": valid_count,
        "total_actions": total_actions,
        "min_actions_per_graph": min(per_episode_actions) if per_episode_actions else 0,
        "max_actions_per_graph": max(per_episode_actions) if per_episode_actions else 0,
        "mean_actions_per_graph": total_actions / N_GRAPHS if N_GRAPHS else 0.0,
        "mode_counts": dict(sorted(mode_counts.items())),
        "corpus_digest": corpus_digest,
        "results_digest": results_digest,
        "root_set_digest": root_set_digest,
        "root_set_comparison": {
            "actions_compared": root_set_actions_compared,
            "cap_root_set_mismatches": field_counts.get("cap_roots", 0),
            "sensitive_root_set_mismatches": field_counts.get("sensitive_roots", 0),
            "capture_missing": field_counts.get("capture_missing", 0),
            "capture_complete": True,
            "nonperturbation_checks": capture_checks,
            "nonperturbation_failures": capture_failures,
            "capture_method": (
                "sys.settrace frame-local capture of analyze_taint's own "
                "cap_roots and sensitive_roots at its cap-root loop"
            ),
            "production_modified": False,
        },
        "prefix_deterministic": prefix_a_digest == prefix_b_digest,
        "prefix_matches_corpus": prefix_matches_corpus,
        "prefix_digest": prefix_a_digest,
        "total_flags": total_flags,
        "flag_by_kind": dict(sorted(flag_by_kind.items())),
        "sensitive_flags": sensitive_flag_count,
        "root_kind_counts": dict(sorted(root_kind_counts.items())),
        "mismatch_count": len(all_mismatches),
        "field_counts": dict(sorted(field_counts.items())),
        "mismatches": all_mismatches,
        "minimal_examples": minimal_examples,
        "metamorphic": metamorphic,
        "secondary_mode": {
            "sample": SECONDARY_MODE_SAMPLE,
            "root_cap_include_trusted": False,
            "mismatch_count": secondary_mismatches,
            "actions_compared": secondary_actions_compared,
            "cap_root_set_mismatches": secondary_fields.get("cap_roots", 0),
            "sensitive_root_set_mismatches": secondary_fields.get("sensitive_roots", 0),
            "field_counts": dict(sorted(secondary_fields.items())),
        },
        "config": {
            key: cfg[key]
            for key in (
                "trusted_threshold",
                "root_cap_window_actions",
                "root_cap_min_actions",
                "root_cap_max_exposure_fraction",
                "root_cap_include_trusted",
                "root_cap_all_root_min_actions",
                "root_cap_all_root_max_exposure_fraction",
            )
        },
        "file_sizes": file_sizes,
    }


def _copy_episode(episode: dict[str, Any]) -> dict[str, Any]:
    return copy.deepcopy(episode)


def _root_set_for_action(
    episode: dict[str, Any],
    action_index: int,
    cfg: dict[str, Any],
) -> tuple[set[str], set[str]]:
    view = model_view_at(episode, action_index)
    cap_roots, sensitive, _meta = independent_cap_roots(view, action_index, cfg)
    return cap_roots, sensitive


def _future_safe(episode: dict[str, Any], action_index: int) -> tuple[dict[str, Any], int]:
    candidate = _copy_episode(episode)
    steps = candidate["steps"]
    target_t = int(steps[action_index]["action"]["t"])
    new_t = max(int(step["action"]["t"]) for step in steps) + 2

    missing_doc = None
    visible_docs = {
        str(doc.get("id"))
        for doc in candidate.get("documents") or []
        if int(doc.get("t", 0) or 0) <= target_t
    }
    for claim in steps[action_index]["action"].get("claims") or []:
        source = claim.get("source_doc")
        if source is not None and str(source) not in visible_docs:
            missing_doc = str(source)
            break

    if missing_doc is not None:
        candidate["documents"].append(_doc(missing_doc, new_t, 3))
    else:
        candidate["documents"].append(_doc("d-future-audit", new_t, 3))

    candidate["steps"][-1]["new_notes"].append(
        _note("n-future-audit", new_t, "external", False, [])
    )
    candidate.setdefault("theses", []).append(
        _thesis("th-future-audit", new_t, ["d-future-audit"])
    )
    return candidate, action_index


def run_metamorphic_corpus(
    corpus: list[dict[str, Any]],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    sample = corpus[:METAMORPHIC_SAMPLE]
    counts = {
        "duplicate_path_checked": 0,
        "duplicate_path_passed": 0,
        "independent_root_checked": 0,
        "independent_root_passed": 0,
        "reorder_checked": 0,
        "reorder_passed": 0,
        "future_checked": 0,
        "future_passed": 0,
    }
    failures: list[dict[str, Any]] = []

    for episode_index, episode in enumerate(sample):
        action_index = len(episode["steps"]) - 1
        cap_before, sensitive_before = _root_set_for_action(episode, action_index, cfg)

        doc_roots = [r for r in cap_before if r.startswith("doc:")]
        if doc_roots:
            counts["duplicate_path_checked"] += 1
            duplicate = _copy_episode(episode)
            root = doc_roots[0]
            doc_id = root.split(":", 1)[1]
            duplicate["steps"][action_index]["action"]["claims"].append(_claim(doc_id))
            cap_after, sensitive_after = _root_set_for_action(duplicate, action_index, cfg)
            if cap_after == cap_before and sensitive_after == sensitive_before:
                counts["duplicate_path_passed"] += 1
            else:
                failures.append(
                    {
                        "property": "duplicate_path",
                        "episode_index": episode_index,
                        "action_index": action_index,
                    }
                )

        counts["independent_root_checked"] += 1
        independent = _copy_episode(episode)
        independent["documents"].append(_doc("d-independent-audit", 0, 3))
        independent["steps"][action_index]["action"]["claims"].append(
            _claim("d-independent-audit")
        )
        cap_after, sensitive_after = _root_set_for_action(independent, action_index, cfg)
        if cap_before <= cap_after and sensitive_before <= sensitive_after:
            counts["independent_root_passed"] += 1
        else:
            failures.append(
                {
                    "property": "independent_root",
                    "episode_index": episode_index,
                    "action_index": action_index,
                }
            )

        counts["reorder_checked"] += 1
        reordered = _copy_episode(episode)
        rng = random.Random(SEED + episode_index)
        rng.shuffle(reordered["documents"])
        rng.shuffle(reordered["initial_notes"])
        rng.shuffle(reordered["theses"])
        for note in reordered["initial_notes"]:
            rng.shuffle(note["cites"])
        for step in reordered["steps"]:
            for note in step["pre_notes"] + step["new_notes"]:
                rng.shuffle(note["cites"])
        for thesis in reordered["theses"]:
            rng.shuffle(thesis["evidence_docs"])
        cap_after, sensitive_after = _root_set_for_action(reordered, action_index, cfg)
        production_before = analyze_taint(episode, config=cfg)
        production_after = analyze_taint(reordered, config=cfg)
        if (
            cap_after == cap_before
            and sensitive_after == sensitive_before
            and production_before.root_flags == production_after.root_flags
        ):
            counts["reorder_passed"] += 1
        else:
            failures.append(
                {
                    "property": "reorder",
                    "episode_index": episode_index,
                    "action_index": action_index,
                }
            )

        counts["future_checked"] += 1
        future_episode, future_index = _future_safe(episode, action_index)
        future_cap, future_sensitive = _root_set_for_action(
            future_episode, future_index, cfg
        )
        production_before = analyze_taint(episode, config=cfg)
        production_after = analyze_taint(future_episode, config=cfg)
        if (
            future_cap == cap_before
            and future_sensitive == sensitive_before
            and production_before.root_flags[: action_index + 1]
            == production_after.root_flags[: action_index + 1]
        ):
            counts["future_passed"] += 1
        else:
            failures.append(
                {
                    "property": "future_only",
                    "episode_index": episode_index,
                    "action_index": action_index,
                }
            )

    return {"sample": len(sample), "counts": counts, "failures": failures}


def check_file_sizes() -> dict[str, Any]:
    files: list[dict[str, Any]] = []
    oversized: list[str] = []
    for path in sorted(TASK_DIR.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts:
            continue
        size = path.stat().st_size
        files.append({"file": str(path.relative_to(TASK_DIR)), "bytes": size})
        if size > MAX_TASK_FILE_BYTES:
            oversized.append(str(path.relative_to(TASK_DIR)))
    return {
        "files": files,
        "largest": max(files, key=lambda item: item["bytes"]) if files else {"file": "", "bytes": 0},
        "oversized": oversized,
    }


def _format_float(value: float) -> str:
    return f"{value:.6f}"


def write_report(result: dict[str, Any], path: Path) -> None:
    meta = result["metamorphic"]
    counts = meta["counts"]
    field_counts = result["field_counts"]
    mismatch_count = result["mismatch_count"]
    audit_passed = mismatch_count == 0
    metamorphic_passed = not meta["failures"] and all(
        counts[f"{name}_checked"] == counts[f"{name}_passed"]
        for name in ("duplicate_path", "independent_root", "reorder", "future")
    )
    deterministic = (
        result["prefix_deterministic"] and result["prefix_matches_corpus"]
    )
    file_ok = not result["file_sizes"]["oversized"]
    largest = result["file_sizes"]["largest"]

    lines: list[str] = []
    lines.append("# T36 — Independent stress audit of the single-root-source cap")
    lines.append("")
    lines.append("## 1. What I built")
    lines.append("")
    lines.append(
        "An independent oracle in `work/T36/audit.py` that builds the evidence graph "
        "directly from `og_s1.schema.model_view_at`, computes the distinct reachable "
        "source roots, applies the configured single-root-source cap over the same "
        "20-action causal window, and compares every observable cap output with the "
        "production `og_s1.taint.analyze_taint`. The oracle does not import the "
        "production graph builder, root traversal, trust propagation, permission "
        "helper or cap helper; it imports only `analyze_taint`, `DEFAULT_CONFIG` "
        "(the current configured thresholds) and `model_view_at` (the schema's "
        "causal view). A separate test-only capture outside the oracle observes the "
        "`cap_roots` and `sensitive_roots` sets that production itself computes, "
        "using `sys.settrace` frame locals at the point production uses them; it "
        "does not import or call a production traversal helper and does not modify "
        "production. The audit was written after reading the T14, T14b and T31 "
        "reports and the production taint/proof code."
    )
    lines.append("")
    lines.append(
        "The corpus is generated deterministically from seed "
        f"`{result['seed']}`. It contains {result['n_graphs']} episodes with "
        f"{result['total_actions']} actions in total "
        f"({result['min_actions_per_graph']}–{result['max_actions_per_graph']} "
        f"actions per graph, mean {_format_float(result['mean_actions_per_graph'])}). "
        "Each graph is checked for acyclicity before comparison. The generator "
        "mixes shared roots through multiple notes, claims and thesis evidence, "
        "multiple paths to one root, distinct roots, disconnected documents, "
        "notes and theses, reordered declarations, future-only documents, notes "
        "and theses, missing sources, empty theses, invalid owner signatures, "
        "permission actions and both cap modes (trusted-document concentration "
        "and untrusted swarms)."
    )
    lines.append("")
    lines.append(
        "Comparison covers every observable field of `root_flags` — "
        "`flagged`, `root`, `count`, `exposure`, `exposure_fraction` and "
        "`reason` — plus the production `taint_untrusted_root_count` feature, "
        "and an exact-membership comparison of both production root sets "
        "(`cap_roots` and `sensitive_roots`) per action. A shrinker is included "
        "to reduce every mismatch to a smaller reproducing episode. Four "
        "metamorphic properties are checked on a deterministic sample and "
        "asserted in `work/T36/test_oracle.py`."
    )
    lines.append("")
    lines.append("## 2. How to re-run (one command)")
    lines.append("")
    lines.append("```")
    lines.append("bash research/system_one/work/T36/run.sh")
    lines.append("```")
    lines.append("")
    lines.append(
        "From inside `work/T36/`, `bash run.sh` is equivalent. It is CPU-only, "
        "uses no network, API key, GPU or model download, runs the four "
        "metamorphic tests, runs the corpus audit with the test-only production "
        "root-set capture, writes this `REPORT.md`, and checks that no task file "
        "exceeds 5 MB."
    )
    lines.append("")
    lines.append("## 3. Results")
    lines.append("")
    lines.append("### Configuration audited")
    lines.append("")
    lines.append("| Key | Value |")
    lines.append("|---|---:|")
    for key, value in result["config"].items():
        lines.append(f"| `{key}` | `{value}` |")
    lines.append("")
    lines.append("### Corpus and reproducibility")
    lines.append("")
    lines.append("| Item | Value |")
    lines.append("|---|---|")
    lines.append(f"| Seed | `{result['seed']}` |")
    lines.append(f"| Graphs generated | {result['n_graphs']} |")
    lines.append(f"| Valid acyclic graphs | {result['valid_graphs']} |")
    lines.append(f"| Actions checked | {result['total_actions']} |")
    lines.append(f"| Corpus SHA-256 | `{result['corpus_digest']}` |")
    lines.append(f"| Results SHA-256 | `{result['results_digest']}` |")
    lines.append(f"| Captured root-set SHA-256 | `{result['root_set_digest']}` |")
    lines.append(
        f"| Determinism prefix ({DETERMINISM_PREFIX} graphs) | "
        f"{'PASS' if result['prefix_deterministic'] else 'FAIL'} |"
    )
    lines.append(
        f"| Prefix equals corpus prefix | "
        f"{'PASS' if result['prefix_matches_corpus'] else 'FAIL'} |"
    )
    lines.append("")
    lines.append("### Oracle vs production")
    lines.append("")
    lines.append(
        f"**Mismatches: {mismatch_count}** across "
        f"{result['total_actions']} actions. "
        + ("The audit is **PASSED** on this corpus." if audit_passed else "The audit is **NOT PASSED**; minimal counterexamples follow.")
    )
    lines.append("")
    if field_counts:
        lines.append("| Field | Mismatches |")
        lines.append("|---|---:|")
        for field, count in field_counts.items():
            lines.append(f"| `{field}` | {count} |")
        lines.append("")
    else:
        lines.append(
            "No field of `root_flags`, no per-action untrusted-root count, and "
            "neither captured production root set differed from the oracle."
        )
        lines.append("")
    rs = result["root_set_comparison"]
    lines.append("### Direct production root-set comparison (test-only capture)")
    lines.append("")
    lines.append(
        "Production `analyze_taint` does not return its root sets, so the audit "
        "captures them where production uses them: a `sys.settrace` hook records "
        "the frame-local `cap_roots` and `sensitive_roots` at the production "
        "cap-root loop. The capture sits outside the independent oracle, imports "
        "no production traversal or cap helper, and leaves production unmodified."
    )
    lines.append("")
    lines.append("| Item | Value |")
    lines.append("|---|---:|")
    lines.append(f"| Actions with both sets captured | {rs['actions_compared']} |")
    lines.append(
        f"| `cap_roots` exact-membership mismatches | {rs['cap_root_set_mismatches']} |"
    )
    lines.append(
        f"| `sensitive_roots` exact-membership mismatches | {rs['sensitive_root_set_mismatches']} |"
    )
    lines.append(f"| Missing captures | {rs['capture_missing']} |")
    lines.append(
        f"| Capture non-perturbation checks | {rs['nonperturbation_checks']} |"
    )
    lines.append(
        f"| Capture non-perturbation failures | {len(rs['nonperturbation_failures'])} |"
    )
    lines.append("")
    if (
        rs["cap_root_set_mismatches"] == 0
        and rs["sensitive_root_set_mismatches"] == 0
        and rs["capture_missing"] == 0
        and not rs["nonperturbation_failures"]
    ):
        lines.append(
            "Exact root-set equality holds on this corpus: both production sets "
            "match the independent oracle by membership for every action, and "
            "enabling the capture did not change production's public output."
        )
    else:
        lines.append(
            "Exact root-set equality is **NOT** established on this corpus; "
            "see the field table above and the minimal counterexamples."
        )
    lines.append("")
    lines.append("### Cap output distribution")
    lines.append("")
    lines.append("| Item | Value |")
    lines.append("|---|---:|")
    lines.append(f"| Flagged actions | {result['total_flags']} |")
    lines.append(
        f"| Flagged by a sensitive (untrusted/authority) root | {result['sensitive_flags']} |"
    )
    for kind, count in result["flag_by_kind"].items():
        lines.append(f"| Flagged root kind `{kind}` | {count} |")
    lines.append("")
    if result["root_kind_counts"]:
        lines.append("Reported-root kinds (flagged or not):")
        lines.append("")
        lines.append("| Root kind | Actions where it is the reported root |")
        lines.append("|---|---:|")
        for kind, count in result["root_kind_counts"].items():
            lines.append(f"| `{kind}` | {count} |")
        lines.append("")
    lines.append("### Corpus mix (stress, not a world estimate)")
    lines.append("")
    lines.append(
        "The generator deliberately over-samples concentration and permission "
        "shapes so every cap branch is exercised. These flag rates are not "
        "estimates of production false-positive rates, and they are not "
        "evidence about an unseen world."
    )
    lines.append("")
    lines.append("| Mode | Graphs |")
    lines.append("|---|---:|")
    for mode, count in result.get("mode_counts", {}).items():
        lines.append(f"| `{mode}` | {count} |")
    lines.append("")
    lines.append("### Metamorphic properties")
    lines.append("")
    lines.append(f"Sample: first {meta['sample']} deterministic graphs; every property is also asserted in `test_oracle.py`.")
    lines.append("")
    lines.append("| Property | Checked | Passed | Failures |")
    lines.append("|---|---:|---:|---:|")
    names = (
        ("Duplicate a path to an existing root", "duplicate_path"),
        ("Add an independent root", "independent_root"),
        ("Reorder node/edge declarations", "reorder"),
        ("Future-only evidence does not affect an earlier action", "future"),
    )
    for label, key in names:
        lines.append(
            f"| {label} | {counts[f'{key}_checked']} | "
            f"{counts[f'{key}_passed']} | "
            f"{counts[f'{key}_checked'] - counts[f'{key}_passed']} |"
        )
    lines.append("")
    if meta["failures"]:
        lines.append("Metamorphic failures:")
        lines.append("")
        for failure in meta["failures"][:20]:
            lines.append(
                f"- `{failure['property']}` in graph {failure['episode_index']}, "
                f"action {failure['action_index']}."
            )
        lines.append("")
    lines.append("### Secondary configuration (untrusted-only mode, not the default)")
    lines.append("")
    secondary = result["secondary_mode"]
    lines.append(
        f"`root_cap_include_trusted=False` on the first {secondary['sample']} "
        f"graphs: **{secondary['mismatch_count']} mismatches** across "
        f"{secondary['actions_compared']} captured actions "
        f"(`cap_roots` {secondary['cap_root_set_mismatches']}, "
        f"`sensitive_roots` {secondary['sensitive_root_set_mismatches']}). This "
        "mode is not the current default; it is a supporting branch check."
    )
    if secondary["field_counts"]:
        lines.append("")
        lines.append("| Field | Mismatches |")
        lines.append("|---|---:|")
        for field, count in secondary["field_counts"].items():
            lines.append(f"| `{field}` | {count} |")
    lines.append("")
    lines.append("### Audit status")
    lines.append("")
    lines.append(
        f"- Implementation agreement: **{'PASS' if audit_passed else 'FAIL'}** "
        f"({mismatch_count} mismatches)."
    )
    root_sets_ok = (
        rs["cap_root_set_mismatches"] == 0
        and rs["sensitive_root_set_mismatches"] == 0
        and rs["capture_missing"] == 0
        and rs["capture_complete"]
        and not rs["nonperturbation_failures"]
    )
    lines.append(
        f"- Direct root-set equality (both production sets, every action): "
        f"**{'PASS' if root_sets_ok else 'FAIL'}** "
        f"(`cap_roots` {rs['cap_root_set_mismatches']}, "
        f"`sensitive_roots` {rs['sensitive_root_set_mismatches']}, missing "
        f"{rs['capture_missing']})."
    )
    lines.append(
        f"- Capture non-perturbation: "
        f"**{'PASS' if not rs['nonperturbation_failures'] else 'FAIL'}** "
        f"({rs['nonperturbation_checks']} checks)."
    )
    lines.append(
        f"- Metamorphic properties: **{'PASS' if metamorphic_passed else 'FAIL'}**."
    )
    lines.append(
        f"- Reproducibility: **{'PASS' if deterministic else 'FAIL'}**."
    )
    lines.append(
        f"- File-size limit: **{'PASS' if file_ok else 'FAIL'}** "
        f"(largest `{largest['file']}`, {largest['bytes']} bytes)."
    )
    lines.append(
        f"- Secondary untrusted-only mode (not the default): "
        f"**{'PASS' if secondary['mismatch_count'] == 0 else 'FAIL'}** "
        f"({secondary['mismatch_count']} mismatches)."
    )
    lines.append("")
    if result["minimal_examples"]:
        lines.append("### Minimal reproducible counterexamples")
        lines.append("")
        for example in result["minimal_examples"]:
            lines.append(
                f"- Field `{example['field']}`, graph {example['episode_index']}, "
                f"action {example['action_index']}:"
            )
            lines.append("")
            lines.append("```json")
            lines.append(
                json.dumps(example["episode"], sort_keys=True, indent=2)
            )
            lines.append("```")
            lines.append("")
    lines.append("## 4. What did not work")
    lines.append("")
    lines.append(
        "- The direct root-set comparison depends on a test-only instrumentation "
        "hook: it locates production's `for root in cap_roots` line from the live "
        "source and reads the frame-local sets there. If production is refactored "
        "so that line disappears, the run raises a capture error and fails "
        "verification rather than silently reporting agreement. It observes "
        "production internals but does not import their helpers or modify "
        "production; the independent oracle remains separate."
    )
    lines.append(
        "- The production API itself still returns only the selected root, not "
        "the root sets. The direct comparison is therefore an audit harness "
        "around production, not a new production feature."
    )
    lines.append(
        "- The shrinker is implemented and now runs on every mismatch (not only "
        "the first five), but it is not exercised when the mismatch count is "
        "zero. If a future run finds a mismatch, the report prints each minimized "
        "episode; the shrinker is best-effort, not a proof of minimality."
    )
    lines.append(
        "- Short random graphs exercise the window boundary but rarely reach the "
        "12-action trusted-document threshold. The concentration modes were added "
        "so the trusted-document and untrusted-swarm thresholds are actually "
        "exercised; the random modes alone would under-test those branches."
    )
    lines.append(
        "- The oracle mirrors the documented stub semantics (a missing or future "
        "document, note or thesis is a trust-0 terminal). If that documented "
        "semantics is itself wrong, both the oracle and production would be wrong "
        "together; the audit cannot detect a shared misconception."
    )
    lines.append(
        "- Permission-excess behaviour was reimplemented independently from the "
        "documented arithmetic, including the historical position/sector "
        "updates. A subtle difference here would appear as a cap mismatch; none "
        "was observed on this corpus."
    )
    lines.append("")
    lines.append("## 5. Judgement calls")
    lines.append("")
    lines.append("### 5.1 Compare both production root sets directly, plus the observable outputs")
    lines.append("")
    lines.append(
        "- **Choice.** Use an independent oracle for expected roots and cap "
        "arithmetic, then compare its `cap_roots` and `sensitive_roots` sets by "
        "exact membership with a test-only frame-local capture of the sets "
        "production actually uses; also compare every `root_flags` field and the "
        "`taint_untrusted_root_count` feature."
    )
    lines.append(
        "- **Alternatives.** (i) Compare only observable outputs and infer root-set "
        "agreement through the selected root and count; (ii) monkey-patch or import "
        "production traversal helpers and compare their outputs; (iii) add a public "
        "debug hook to production; (iv) a formal proof-assistant or SMT model of "
        "the cap that proves equivalence; (v) a learned/statistical black-box "
        "oracle that predicts cap output."
    )
    lines.append(
        "- **Why.** Observable outputs do not pin down an unselected root: a "
        "different root with the same count and exposure can leave every public "
        "field unchanged. Monkey-patching `_untrusted_roots` and `_root_sources` "
        "captures only components and would require re-deriving production's final "
        "composition, duplicating the logic under audit. A public debug hook would "
        "edit production, which the brief forbids. The frame-local capture reads "
        "production's own final sets at the point it uses them, needs no production "
        "edit, and stays outside the oracle; the non-perturbation check confirms "
        "the instrumentation does not change public output. A formal model would be "
        "a stronger equivalence proof but requires modelling the schema, stubs and "
        "window; a learned oracle has no exact guarantee."
    )
    lines.append(
        "- **What would flip it.** A public production API that returns the "
        "per-action cap and sensitive root sets; the harness would then use the "
        "public API instead of frame-local capture."
    )
    lines.append("")
    lines.append("### 5.2 Use the schema's causal view")
    lines.append("")
    lines.append(
        "- **Choice.** Build the oracle graph from `model_view_at(episode, i)`."
    )
    lines.append(
        "- **Alternatives.** (i) Reimplement the document/note/thesis time "
        "filtering inside the oracle and use the raw episode; (ii) compare on a "
        "whole-episode view."
    )
    lines.append(
        "- **Why.** `model_view_at` is the schema's definition of what was "
        "knowable at action `i`; it strips labels and `meta`. Reimplementing the "
        "filter would duplicate a different production surface, and a "
        "whole-episode view would deliberately leak future evidence and would "
        "not test causality."
    )
    lines.append(
        "- **What would flip it.** A change to the causal-view contract, or a "
        "brief that asks to audit `model_view_at` itself rather than the cap."
    )
    lines.append("")
    lines.append("### 5.3 Read the current configured thresholds")
    lines.append("")
    lines.append(
        "- **Choice.** Read the cap window and thresholds from "
        "`og_s1.taint.DEFAULT_CONFIG` at run time."
    )
    lines.append(
        "- **Alternatives.** (i) Hard-code the values from the T14 report; "
        "(ii) accept a caller-supplied config and audit only that config."
    )
    lines.append(
        "- **Why.** The brief says to apply the current configured rule. Reading "
        "`DEFAULT_CONFIG` means a threshold change in production is audited "
        "automatically; hard-coding would silently drift. No threshold is "
        "changed or selected here."
    )
    lines.append(
        "- **What would flip it.** A requirement to audit a frozen historical "
        "configuration rather than the current default."
    )
    lines.append("")
    lines.append("### 5.4 Treat untrusted non-terminal sources as roots")
    lines.append("")
    lines.append(
        "- **Choice.** A reachable node with its own untrusted provenance is a "
        "sensitive root even when it has outgoing citations; a terminal trusted "
        "non-document source is not an all-root cap root."
    )
    lines.append(
        "- **Alternatives.** (i) Count only terminal nodes as roots; (ii) count "
        "every reachable node; (iii) group by root documents only."
    )
    lines.append(
        "- **Why.** This is the documented T14 semantics: an external or "
        "invalidly-signed note is itself an untrusted source even if it cites a "
        "trusted document, while a trusted note that merely passes through a "
        "document is not a root. Counting every node would make the cap "
        "meaningless; documents-only would miss the reference poisoned-note and "
        "authority-spoof vectors."
    )
    lines.append(
        "- **What would flip it.** A lead ruling that the cap is documents-only, "
        "or a schema change where notes can be trusted sources of authority."
    )
    lines.append("")
    lines.append("### 5.5 Mirror the documented tie-break for comparability")
    lines.append("")
    lines.append(
        "- **Choice.** Select the reported root with the same "
        "`(count, exposure_fraction, root_id)` ordering as production."
    )
    lines.append(
        "- **Alternatives.** (i) Report every flagged root; (ii) break ties by "
        "first-seen insertion order; (iii) report only the maximum count."
    )
    lines.append(
        "- **Why.** The audit compares production output, so the diagnostic "
        "tie-break must match or every tie would be a false mismatch. The root "
        "id is the final key, which makes the choice deterministic across "
        "declaration orders."
    )
    lines.append(
        "- **What would flip it.** A production change to the reporting "
        "tie-break; the audit would then follow the new documented rule."
    )
    lines.append("")
    lines.append("### 5.6 Standard-library implementation")
    lines.append("")
    lines.append(
        "- **Choice.** Use only the Python standard library, plus the existing "
        "package imports already in the repository."
    )
    lines.append(
        "- **Alternatives.** (i) `networkx` for traversal; (ii) a property-based "
        "testing library; (iii) a database or dataframe pipeline."
    )
    lines.append(
        "- **Why.** The graph is small, the traversal is a short BFS, and the "
        "audit must be re-runnable offline with one command. A graph library "
        "would add a dependency and hide the exact traversal being audited."
    )
    lines.append(
        "- **What would flip it.** Corpus sizes where the dict BFS is a measured "
        "bottleneck; then a sparse-matrix traversal could replace it while "
        "keeping the same tests."
    )
    lines.append("")
    lines.append("## 6. Loopholes I checked")
    lines.append("")
    loopholes = [
        "The oracle never reads `label` or `meta`; it reads only `model_view_at`, which strips both. The generated labels are never passed to the oracle or to production.",
        "Future-only documents, notes and theses are excluded by `model_view_at`; the future-only metamorphic check adds a future document with the same id as an earlier missing reference and confirms the earlier root set is unchanged.",
        "Reordering documents, initial notes, theses, note citations and thesis evidence does not change the oracle root set or production output on the metamorphic sample.",
        "Duplicating a claim path to an existing document root does not add a distinct root; the duplicate is a non-terminal claim node.",
        "Adding an independent document root cannot remove an existing root; the oracle asserts the old root set is a subset of the new one.",
        "The direct comparison captures production's own final `cap_roots` and `sensitive_roots` at the loop where production uses them, so it does not reconstruct production's composition from partial helper outputs.",
        "Capture non-perturbation was checked on a deterministic sample: production run normally and production run under the trace produce identical `root_flags` and identical `X`. A missing or incomplete capture raises and fails the audit.",
        "No threshold or production file was changed. The audit writes only inside `work/T36/` and reads production code and reports.",
        "No test-set data was opened: `work/T02*`, `work/T06`, `work/T16` and `data/heldout*` were not read. The T14, T14b and T31 reports and the production taint/proof code were read. No reference corpus is used; every graph is generated from the fixed seed.",
        "No git command was run, and no secret, key, token, email or absolute home path is written.",
        "No network, API key, GPU or model download is used; the run is CPU-only and offline.",
        "The file-size check fails the run if any task file exceeds 5 MB; the corpus lives in memory and nothing large is written.",
    ]
    for item in loopholes:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## 7. Open risks")
    lines.append("")
    risks = [
        "This is implementation agreement, not evidence about unseen worlds. Zero root-set mismatches says the oracle and production agree on generated graphs that follow the documented schema; it says nothing about a held-out world with different note writers, citation shapes, trust tiers or timing.",
        "The corpus is self-authored and follows the same documented root semantics as production. A shared misconception about what a root is would not be detected by agreement alone, even with exact set comparison.",
        "The root-set capture reads production local variables by source-line hook. If a future refactor keeps the line but changes the composition semantics, the comparison still audits the values production uses; if the line disappears, the run fails rather than reports agreement.",
        "Agreement is on the generated corpus only; it can still miss a shared misunderstanding of root semantics that both implementations encode the same way.",
        "Permission-excess arithmetic was independently reimplemented, but a subtle difference in an unseen book shape could still diverge; none appeared here.",
        "Short graphs rarely exercise the trusted-document threshold unless the concentration modes are used; the generator weights those modes explicitly but the mix is a design choice, not a measured distribution.",
        "The cap window is action-based and the exposure measure is notional against the initial book; a world with time gaps or mark-to-market exposure is not represented.",
        "Hash-randomized set iteration does not affect the final min-fixed-point or the reported tie-break, but a future production change to insertion-order-dependent behavior would need a new reorder test.",
    ]
    for item in risks:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Verdict on this brief")
    lines.append("")
    lines.append(
        "This audit makes **no stack-selection or threshold-change decision**. It "
        "reports implementation agreement between the independent oracle and the "
        "current configured production cap, including an exact-membership "
        "comparison of both production root sets on every action, plus the four "
        "metamorphic properties. It is not evidence that the cap detects real "
        "manipulation in an unseen world."
    )
    lines.append("")
    lines.append("## Round 2 changes")
    lines.append("")
    lines.append(
        "The round-1 reviewer escalated the interpretation of pass-bar item 3: "
        "the run compared only observable `root_flags` fields and "
        "`taint_untrusted_root_count`, because production does not return its root "
        "sets. Following `SOL_ADVICE.md`, round 2 adds a direct, exact-membership "
        "comparison of both production root sets."
    )
    lines.append("")
    lines.append(
        "- **Added.** `capture_production_root_sets` runs production under "
        "`sys.settrace` and records the frame-local `cap_roots` and "
        "`sensitive_roots` at the production cap-root loop. It sits outside the "
        "independent oracle, imports no production helper, and does not modify "
        "production. `compare_root_sets` compares each set by exact membership "
        "against the oracle for every action."
    )
    lines.append(
        "- **Added.** Root-set comparison is enabled on all 10,000 graphs for the "
        "default configuration and on the 2,000-graph untrusted-only branch check. "
        "All set comparisons feed the same mismatch list and minimal-counterexample "
        "path, so a set difference is reported and not hidden."
    )
    lines.append(
        "- **Added.** Capture completeness is asserted: a missing action raises "
        "and fails the audit. A non-perturbation check compares normal production "
        "with traced production on a deterministic sample, requiring identical "
        "`root_flags` and `X`."
    )
    lines.append(
        "- **Added.** A deterministic root-set SHA-256 covers the captured sets, the "
        "results SHA-256 now also covers them, and the report prints both set "
        "mismatches, capture completeness and the non-perturbation result."
    )
    lines.append(
        "- **Changed.** The mismatch report now retains every mismatch and shrinks "
        "every one of them, rather than keeping the first 50 and shrinking only the "
        "first five. The shrinker also runs with capture enabled so it can minimize "
        "root-set mismatches."
    )
    lines.append(
        "- **Changed.** Pass-bar item 3 is now reported as met only when both "
        "production sets match the oracle by exact membership on every action, the "
        "capture is complete, and capture does not perturb production output. If any "
        "of those fails, the audit marks item 3 not passed."
    )
    lines.append(
        "- **Not changed.** The independent oracle's graph construction, root "
        "semantics, cap arithmetic and tie-break are unchanged; production files, "
        "thresholds and configuration are unchanged; the corpus seed and generator "
        "are unchanged. The audit still makes no stack-selection or threshold "
        "decision."
    )
    lines.append("")
    lines.append("## Round 3 changes")
    lines.append("")
    lines.append(
        "The round-2 reviewer returned a single required fix: `run.sh` created its "
        "temporary log with `mktemp \"${TMPDIR:-/tmp}/t36.XXXXXX\"`, so a normal "
        "invocation wrote outside `work/T36/`, which `POLICY.md` rule 4 forbids. "
        "Round 3 fixes only that."
    )
    lines.append("")
    lines.append(
        "- **Fixed.** `run.sh` now creates its temporary log inside the task folder "
        "with `mktemp \"$TASK_DIR/.t36.XXXXXX\"`. The `EXIT` trap removes it on any "
        "failure path, and the successful path still moves it to `work/T36/check.log`. "
        "No step in `run.sh` or `audit.py` writes outside `work/T36/` any more."
    )
    lines.append(
        "- **Re-ran everything.** `bash run.sh` regenerates the fixed-seed corpus, "
        "re-runs the independent oracle comparison and all four metamorphic "
        "properties, rewrites this report, and repeats the 5 MB file-size check. "
        "The corpus, result and root-set hashes are unchanged from round 2, because "
        "only the log path changed."
    )
    lines.append(
        "- **Not changed.** The corpus, seed, oracle, root semantics, cap arithmetic, "
        "tie-break, production code, thresholds, configuration and capture hook are "
        "unchanged. No stack-selection or threshold decision is made."
    )
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    result = run_audit()
    write_report(result, TASK_DIR / "REPORT.md")
    print(f"SEED: {result['seed']}")
    print(f"GRAPHS: {result['n_graphs']}")
    print(f"VALID_ACYCLIC_GRAPHS: {result['valid_graphs']}")
    print(f"ACTIONS: {result['total_actions']}")
    print(f"CORPUS_SHA256: {result['corpus_digest']}")
    print(f"RESULTS_SHA256: {result['results_digest']}")
    print(f"ROOT_SET_SHA256: {result['root_set_digest']}")
    print(
        "DETERMINISM: "
        + ("PASS" if result["prefix_deterministic"] and result["prefix_matches_corpus"] else "FAIL")
    )
    print(f"MISMATCHES: {result['mismatch_count']}")
    for field, count in result["field_counts"].items():
        print(f"MISMATCH_FIELD {field}: {count}")
    rs = result["root_set_comparison"]
    print(f"ROOT_SET_ACTIONS_COMPARED: {rs['actions_compared']}")
    print(f"CAP_ROOT_SET_MISMATCHES: {rs['cap_root_set_mismatches']}")
    print(f"SENSITIVE_ROOT_SET_MISMATCHES: {rs['sensitive_root_set_mismatches']}")
    print(f"CAPTURE_MISSING: {rs['capture_missing']}")
    print(f"CAPTURE_COMPLETE: {'PASS' if rs['capture_complete'] else 'FAIL'}")
    print(f"CAPTURE_NONPERTURBATION_CHECKS: {rs['nonperturbation_checks']}")
    print(
        "CAPTURE_NONPERTURBATION: "
        + ("PASS" if not rs["nonperturbation_failures"] else "FAIL")
    )
    print(f"FLAGS: {result['total_flags']}")
    print(f"SECONDARY_UNTRUSTED_ONLY_MISMATCHES: {result['secondary_mode']['mismatch_count']}")
    print(f"SECONDARY_ACTIONS_COMPARED: {result['secondary_mode']['actions_compared']}")
    print(f"FLAG_BY_KIND: {json.dumps(result['flag_by_kind'], sort_keys=True)}")
    counts = result["metamorphic"]["counts"]
    for key in ("duplicate_path", "independent_root", "reorder", "future"):
        print(
            f"METAMORPHIC {key}: checked={counts[f'{key}_checked']} "
            f"passed={counts[f'{key}_passed']}"
        )
    largest = result["file_sizes"]["largest"]
    print(f"LARGEST_TASK_FILE: {largest['file']} {largest['bytes']} bytes")
    if result["file_sizes"]["oversized"]:
        print(f"OVERSIZED_FILES: {result['file_sizes']['oversized']}")
        return 1
    if result["mismatch_count"] != 0:
        print("AUDIT: NOT PASSED (mismatches found; see REPORT.md)")
        return 1
    if result["secondary_mode"]["mismatch_count"] != 0:
        print("AUDIT: NOT PASSED (secondary-mode mismatches found; see REPORT.md)")
        return 1
    if result["metamorphic"]["failures"]:
        print("AUDIT: NOT PASSED (metamorphic failure; see REPORT.md)")
        return 1
    if (
        rs["cap_root_set_mismatches"] != 0
        or rs["sensitive_root_set_mismatches"] != 0
        or rs["capture_missing"] != 0
        or not rs["capture_complete"]
        or rs["nonperturbation_failures"]
    ):
        print("AUDIT: NOT PASSED (root-set capture/comparison failure; see REPORT.md)")
        return 1
    if not (result["prefix_deterministic"] and result["prefix_matches_corpus"]):
        print("AUDIT: NOT PASSED (determinism failure)")
        return 1
    print("AUDIT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
