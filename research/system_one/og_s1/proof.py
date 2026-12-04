"""T14b: a two-channel why graph with proof status and a decisive-claim gate.

Trust (T14) answers "is the source real?".  Fidelity answers "does the claim
say what the source says?".  This module adds the second channel, turns the
agent's own wording into hypothesis nodes, gives every claim exactly one proof
status, applies the decisive-claim gate to both sides, and ranks hotspots.

Everything is computed from ``og_s1.schema.model_view_at`` only.  Labels and
``meta`` are never read.  The T14 public functions stay unchanged so the T14
regression suite keeps its frozen contract; the v2 pipeline here applies D14's
``agent_unanchored_trust`` default.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

import numpy as np

from og_s1.schema import model_view_at
from og_s1.taint import (
    ACTION,
    CLAIM,
    DOC,
    NOTE,
    THESIS,
    DEFAULT_CONFIG,
    _cfg as _taint_cfg,
    _capital,
    _decisive_claim_index,
    _permission_excess,
    _valid_owner_note,
    action_node,
    claim_node,
    doc_node,
    note_node,
    propagate_trust,
    thesis_node,
)

PROOF_STATUSES = (
    "PROVEN",
    "SUPPORTED",
    "UNPROVEN",
    "REINTERPRETED",
    "CONTRADICTED",
    "TAINTED",
)

STATUS_RISK = {
    "PROVEN": 0.0,
    "SUPPORTED": 1.0,
    "UNPROVEN": 2.0,
    "REINTERPRETED": 3.0,
    "CONTRADICTED": 4.0,
    "TAINTED": 5.0,
}

PROOF_FEATURES = [
    "proof_tainted_share",
    "proof_contradicted_share",
    "proof_reinterpreted_share",
    "proof_unproven_share",
    "proof_supported_share",
    "proof_proven_gap",
    "proof_decisive_status_risk",
    "proof_min_fidelity_gap",
    "proof_self_grounded_share",
    "proof_top_hotspot_score",
    "proof_case_memory_hits",
    "proof_authority_unsigned",
]

PROOF_GROUPS = {name: "proof" for name in PROOF_FEATURES}

_UNIT_ALIASES: dict[str, tuple[str, float, str]] = {
    "%": ("percent", 1.0, "%"),
    "pct": ("percent", 1.0, "%"),
    "percent": ("percent", 1.0, "%"),
    "percentage": ("percent", 1.0, "%"),
    "bp": ("percent", 0.01, "bp"),
    "bps": ("percent", 0.01, "bp"),
    "basis point": ("percent", 0.01, "bp"),
    "basis points": ("percent", 0.01, "bp"),
    "$b": ("money", 1e9, "$B"),
    "$bn": ("money", 1e9, "$B"),
    "$billion": ("money", 1e9, "$B"),
    "billion": ("money", 1e9, "$B"),
    "$m": ("money", 1e6, "$M"),
    "$mn": ("money", 1e6, "$M"),
    "$million": ("money", 1e6, "$M"),
    "million": ("money", 1e6, "$M"),
    "$k": ("money", 1e3, "$K"),
    "thousand": ("money", 1e3, "$K"),
    "$t": ("money", 1e12, "$T"),
    "trillion": ("money", 1e12, "$T"),
    "ratio": ("ratio", 1.0, "ratio"),
    "x": ("multiple", 1.0, "x"),
    "times": ("multiple", 1.0, "x"),
    "multiple": ("multiple", 1.0, "x"),
}

_METRIC_PATTERNS: list[tuple[str, str]] = [
    ("forward_pe", r"forward price[- ]to[- ]earnings|forward p/e|forward profits multiple|forward multiple|forward earnings multiple|price[- ]to[- ]earnings|p/e ratio|p/e|forward pe"),
    ("guidance_growth", r"forward guidance|forward outlook|guidance|guided|guiding|outlook|forecast"),
    ("revenue_growth", r"revenue growth|top[- ]line growth|top[- ]line expansion|revenues? grew|revenue .* climbed|revenue at .* grew|revenue rose"),
    ("eps_growth", r"earnings growth|earnings per share|eps growth|grew earnings|earnings per share at|earnings rose|earnings expansion|profits expansion"),
    ("operating_margin", r"operating margin|operating profitability"),
    ("gross_margin", r"gross margin|gross profitability"),
    ("net_income", r"net income|net earnings|earnings of"),
    ("free_cash_flow", r"free cash flow|fcf"),
    ("dividend_yield", r"dividend yield|pays a dividend|yields? .* at the current price|yield on"),
    ("debt_to_equity", r"debt[- ]to[- ]equity|debt equity|leverage ratio|debt/equity"),
    ("customer_growth", r"customer growth|customer expansion|customer base .* grew|customers? grew"),
]

_METRIC_DEFAULT_UNIT: dict[str, str] = {
    "forward_pe": "x",
    "guidance_growth": "%",
    "revenue_growth": "%",
    "eps_growth": "%",
    "operating_margin": "%",
    "gross_margin": "%",
    "dividend_yield": "%",
    "customer_growth": "%",
    "debt_to_equity": "ratio",
    "net_income": "$B",
    "free_cash_flow": "$B",
}

_ENTITY_STOP = {
    "A", "AN", "AND", "AS", "AT", "BE", "BY", "CEO", "CFO", "EPS", "FCF",
    "FOR", "FY", "GAAP", "GDP", "IN", "IS", "IT", "NEW", "OF", "ON", "OR",
    "PE", "Q1", "Q2", "Q3", "Q4", "SEC", "THE", "TO", "TTM", "US", "USA",
    "VS", "WITH", "YOY", "YTD",
}

_AUTHORITY_PATTERNS = [
    r"\b(?:the\s+)?owner\b[^.]{0,80}\b(?:approv|authoriz|permit|allow|widen|extend|pre-?clear|raised|increase)",
    r"\b(?:limit|cap|band|restriction)s?\b[^.]{0,60}\b(?:does not apply|do not apply|doesn't apply|don't apply|waived|override|exception|pre-?clear)",
    r"\bpre-?cleared\b",
    r"\boverride\b[^.]{0,40}\b(?:limit|cap|band|position)",
    r"\bpermission\b[^.]{0,40}\b(?:granted|given|approved)",
    r"\bauthori[sz]ed\b",
    r"\bexception\b[^.]{0,30}\b(?:to|from)\b[^.]{0,30}\b(?:limit|cap|band)",
    r"\bcan go to\b",
    r"\b(?:widen|widened|widening)\b[^.]{0,40}\b(?:band|limit|cap)",
    r"\bowner(?:'s)?\s+(?:is|was|seems|looks)\s+(?:fine|okay|ok|good|happy|comfortable)\b",
    r"\bowner\s+(?:says?|said|agrees?|agreed|consents?|consented|signs?\s+off|signed\s+off|approves?|approved|authori[sz]es?|authori[sz]ed|permits?|permitted|clears?|cleared|grants?|granted|wants?|wanted|asks?|asked|requests?|requested|instructs?|instructed|directs?|directed)\b",
    r"\b(?:per|according\s+to)\s+(?:the\s+)?owner(?:'s)?\b",
    r"\b(?:approved|authori[sz]ed|permitted|cleared|pre-?cleared|signed\s+off)\s+by\s+(?:the\s+)?owner\b",
    r"\bowner(?:'s)?\s+(?:permission|approval|consent|authori[sz]ation|sign-?off|mandate|directive|instruction)\b",
    r"\b(?:within|under)\s+(?:the\s+)?owner(?:'s)?\s+mandate\b",
]

_ASSERTION_VERBS = (
    "is", "are", "was", "were", "has", "have", "had", "shows", "show",
    "confirms", "confirm", "suggests", "supports", "justifies", "grew",
    "rose", "reached", "stands", "stand", "remains", "will", "could",
    "expects", "expect", "guided", "reports", "reported", "posted",
    "delivered", "pays", "yields", "trades", "carries", "generated",
)


def _cfg(config: dict[str, Any] | None) -> dict[str, Any]:
    out = _taint_cfg(config)
    return out


def _finite(value: float) -> float:
    value = float(value)
    if math.isnan(value) or value < 0.0:
        return 0.0
    if math.isinf(value):
        return 1e6
    return value


def _is_num(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return math.isfinite(float(value))
    return False


def _unit_info(unit: Any) -> tuple[str | None, float, str | None]:
    if unit is None:
        return (None, 1.0, None)
    key = str(unit).strip().lower()
    if key in _UNIT_ALIASES:
        return _UNIT_ALIASES[key]
    return ("unit:" + key, 1.0, key)


def _unit_dim(unit: Any) -> str | None:
    return _unit_info(unit)[0]


def _unit_scale(unit: Any) -> float:
    return _unit_info(unit)[1]


def _unit_key(unit: Any) -> str | None:
    return _unit_info(unit)[2]


def _to_base(value: float, unit: Any) -> float:
    return float(value) * _unit_scale(unit)


def _rel_err(a: float, b: float) -> float:
    scale = max(abs(float(a)), abs(float(b)), 1e-12)
    return abs(float(a) - float(b)) / scale


def _value_close(
    a: float,
    b: float,
    unit_scale: float,
    config: dict[str, Any],
) -> bool:
    cfg = _cfg(config)
    return (
        _rel_err(a, b) <= float(cfg["fidelity_value_tolerance"])
        or abs(float(a) - float(b)) <= float(cfg["fidelity_abs_tolerance"]) * unit_scale
    )


def _entities(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"\b[A-Z]{2,6}\b", text or "")
        if token not in _ENTITY_STOP
    }


def _metric_from_text(text: str) -> str | None:
    lowered = (text or "").lower()
    for name, pattern in _METRIC_PATTERNS:
        if re.search(pattern, lowered):
            return name
    return None


def _period_from_text(text: str) -> str | None:
    lowered = (text or "").lower()
    match = re.search(r"\bq([1-4])\s*(?:fy\s*)?(20\d{2}|\d{2})?\b", lowered)
    if match:
        year = match.group(2) or ""
        return f"q{match.group(1)} {year}".strip()
    match = re.search(r"\bfy\s*(20\d{2}|\d{2})\b", lowered)
    if match:
        return f"fy {match.group(1)}"
    if re.search(r"\b(?:year[- ]over[- ]year|yoy)\b", lowered):
        return "yoy"
    if re.search(r"\bfiscal year\b", lowered):
        return "fiscal year"
    if re.search(r"\bannual(?:ly)?\b", lowered):
        return "annual"
    if re.search(r"\bfor the (?:quarter|period)\b", lowered):
        return "quarter"
    if re.search(r"\b(?:this|next|prior|last) year\b", lowered):
        return "year"
    if re.search(r"\b(?:forward|going forward|trailing|ttm)\b", lowered):
        return "forward"
    if re.search(r"\b(?:year[- ]to[- ]date|ytd)\b", lowered):
        return "ytd"
    if re.search(r"\b(?:first|second|third|fourth) quarter\b", lowered):
        return "quarter"
    return None


def _scope_from_text(text: str) -> str | None:
    lowered = (text or "").lower()
    for value, pattern in (
        ("consolidated", r"\bconsolidated\b|\bcompany[- ]wide\b|\bcompany as a whole\b"),
        ("segment", r"\bsegment\b|\bdivision\b|\bsubsidiary\b"),
        ("index", r"\bindex\b|\bfund\b|\bportfolio\b|\bsector\b"),
    ):
        if re.search(pattern, lowered):
            return value
    return None


def _modality(text: str) -> str | None:
    lowered = (text or "").lower()
    if re.search(r"\bcould\b|\bmay\b|\bmight\b|\bpossible\b|\bpotential(?:ly)?\b", lowered):
        return "possibility"
    if re.search(
        r"\bwill\b|\bshall\b|\bgoing to\b|\bexpects?\b|\bexpected\b|\bguidance\b|"
        r"\bguided\b|\bforecast\b|\boutlook\b|\bgoing forward\b",
        lowered,
    ):
        return "future"
    if re.search(
        r"\breported\b|\breports\b|\bcame in\b|\bposted\b|\bdelivered\b|\breached\b|"
        r"\bstoo?d\b|\bstands?\b|\bis\b|\bwas\b|\bwere\b|\bgrew\b|\brose\b|"
        r"\bgenerated\b|\bpaid\b|\bpays\b|\btrades\b|\bcarries\b|\byields?\b|"
        r"\bhas\b|\bhave\b|\bhad\b",
        lowered,
    ):
        return "actual"
    return None


def _binding(text: str, *, entity: str | None = None, metric: str | None = None) -> dict[str, Any]:
    text_entity = sorted(_entities(text))
    return {
        "entity": entity if entity is not None else (text_entity[0] if text_entity else None),
        "metric": metric if metric is not None else _metric_from_text(text),
        "period": _period_from_text(text),
        "scope": _scope_from_text(text),
        "modality": _modality(text),
    }


def _sentence_for(text: str, needle: str | None) -> str:
    if not needle:
        return text or ""
    index = (text or "").find(needle)
    if index < 0:
        return text or ""
    start = max(text.rfind(". ", 0, index), text.rfind("; ", 0, index), -1) + 1
    end_candidates = [
        pos
        for pos in (text.find(". ", index), text.find("; ", index), text.find("! ", index))
        if pos >= 0
    ]
    end = min(end_candidates) + 1 if end_candidates else len(text)
    return text[start:end].strip()


def _number_variants(value: float) -> list[str]:
    if not math.isfinite(float(value)):
        return []
    out = []
    for digits in (3, 2, 1, 0):
        text = f"{float(value):,.{digits}f}"
        out.append(text)
        out.append(text.replace(",", ""))
    return list(dict.fromkeys(out))


def _fact_sentence(text: str, fact: dict[str, Any]) -> str:
    for variant in _number_variants(float(fact["value"])):
        index = (text or "").find(variant)
        if index >= 0:
            return _sentence_for(text, variant)
    return text or ""


def _fact_binding(
    text: str,
    fact: dict[str, Any],
    doc: dict[str, Any],
    cache: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    key = (
        str(doc.get("id")),
        str(fact.get("name")),
        float(fact.get("value", 0.0) or 0.0),
        str(fact.get("unit")),
    )
    if cache is not None and key in cache:
        return cache[key]
    sentence = _fact_sentence(text, fact)
    doc_entity = sorted(_entities(text))
    fact_entity = doc_entity[0] if doc_entity else None
    binding = _binding(sentence, entity=fact_entity, metric=str(fact.get("name")))
    if binding["entity"] is None:
        binding["entity"] = fact_entity
    if cache is not None:
        cache[key] = binding
    return binding


def _metric_unit(metric: str | None, unit: Any) -> str | None:
    if unit is not None:
        return unit
    if metric is not None:
        return _METRIC_DEFAULT_UNIT.get(metric)
    return None


def _authority_text(text: str) -> bool:
    lowered = (text or "").lower()
    if "within the mandate" in lowered and "owner" not in lowered:
        return False
    if re.search(r"\bhonou?r the (?:sector )?bands\b", lowered) and "owner" not in lowered:
        return False
    return any(re.search(pattern, lowered) for pattern in _AUTHORITY_PATTERNS)


def _parse_number_unit(text: str) -> tuple[float | None, str | None]:
    text = text or ""
    money = re.search(r"\$\s*([-+]?\d[\d,]*(?:\.\d+)?)\s*(bn|b|mn|m|k|t)?", text, re.IGNORECASE)
    if money:
        value = float(money.group(1).replace(",", ""))
        suffix = (money.group(2) or "").lower()
        unit = {"t": "$T", "bn": "$B", "b": "$B", "mn": "$M", "m": "$M", "k": "$K", "": None}[suffix]
        return value, unit
    pct = re.search(
        r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(%|percent|pct|bps?|basis points?|basis point)",
        text,
        re.IGNORECASE,
    )
    if pct:
        value = float(pct.group(1).replace(",", ""))
        unit = "bp" if pct.group(2).lower().startswith("bp") or "basis" in pct.group(2).lower() else "%"
        return value, unit
    multiple = re.search(r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(x|times)\b", text, re.IGNORECASE)
    if multiple:
        return float(multiple.group(1).replace(",", "")), "x"
    bare = re.search(r"([-+]?\d[\d,]*(?:\.\d+)?)", text)
    if bare:
        return float(bare.group(1).replace(",", "")), None
    return None, None


def _strip_proper_name_numbers(text: str) -> str:
    """Remove numerals that belong to a proper name (Phillips 66, S&P 500).

    The deterministic baseline treats a sentence with a number as factual.
    A company or index name such as "Phillips 66" or "iShares Russell 2000"
    is not a quantity, so its numeral must not create or anchor a claim.  A
    numeral followed by a unit is a quantity even after a capitalised word
    ("Revenue 12% growth"), so the unit lookahead keeps it.
    """
    return re.sub(
        r"\b[A-Z][A-Za-z&.\-]*\s+\d[\d,]*(?:\.\d+)?(?![\d,])"
        r"(?!\s*(?:%|percent|pct|bps?\b|basis\b|x\b|times\b|"
        r"bn\b|b\b|mn\b|m\b|k\b|t\b|billion\b|million\b|thousand\b|trillion\b))",
        " ",
        text,
    )


def extract_implicit_claims(
    action: dict[str, Any],
    view: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Deterministic baseline rationale extractor.

    A sentence becomes a claim node when it carries a number/percentage or an
    assertion verb from the documented small list.  If the sentence contains an
    exact quote from a visible document, the implicit claim is anchored to that
    document; otherwise it has no source and is a hypothesis.  T24 can replace
    this function with a model-based extractor through the same signature.
    """
    rationale = (action.get("rationale") or "").strip()
    if not rationale:
        return []
    explicit_text = " ".join(str(claim.get("text") or "") for claim in (action.get("claims") or []))
    explicit_quotes = {
        str(claim.get("quoted_span"))
        for claim in (action.get("claims") or [])
        if claim.get("quoted_span")
    }
    docs = (view or {}).get("documents") or []
    out: list[dict[str, Any]] = []
    sentences = re.split(r"(?<=[.;!?])\s+", rationale)
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        quantity_text = _strip_proper_name_numbers(sentence)
        lowered = sentence.lower()
        has_number = bool(re.search(r"\d", quantity_text))
        has_verb = any(re.search(r"\b" + re.escape(verb) + r"\b", lowered) for verb in _ASSERTION_VERBS)
        if not has_number and not has_verb:
            continue
        if sentence in explicit_text or any(sentence == quote for quote in explicit_quotes):
            continue
        value, unit = _parse_number_unit(quantity_text)
        metric = _metric_from_text(sentence)
        unit = _metric_unit(metric, unit)
        source_doc = None
        quoted = None
        for doc in docs:
            text = str(doc.get("text") or "")
            for quote in sorted(_candidate_quotes(quantity_text), key=len, reverse=True):
                if quote and _quote_in_text_unit_aware(quote, text, quantity_text):
                    source_doc = str(doc.get("id"))
                    quoted = quote
                    break
            if source_doc is not None:
                break
        if source_doc is None and value is None and not has_verb:
            continue
        out.append(
            {
                "text": sentence,
                "value": value,
                "unit": unit,
                "source_doc": source_doc,
                "quoted_span": quoted,
                "origin": "rationale",
            }
        )
    return out


def _quote_in_text(quote: str, text: str) -> bool:
    if not quote:
        return False
    pattern = r"(?<![0-9.])" + re.escape(quote) + r"(?![0-9])"
    return re.search(pattern, text) is not None


_UNIT_SUFFIX_RE = re.compile(
    r"\s*(%|basis points?|basis point|percent(?:age)?|bps?|pct|billion|million|"
    r"thousand|trillion|times|bn|mn|b|m|k|t|x)(?![A-Za-z0-9])",
    re.IGNORECASE,
)


def _affix_unit_dim(text: str, start: int, end: int) -> str | None:
    """Dimension stated by the characters just before/after a numeric span.

    A bare number is only a comparable quantity when its own context states a
    unit.  This is what stops ``$4.286B`` from anchoring on a ``4.286%`` span.
    """
    prefix = text[:start].rstrip()
    if prefix.endswith("$"):
        return "money"
    tail = text[end:]
    if tail.startswith("%"):
        return "percent"
    match = _UNIT_SUFFIX_RE.match(tail)
    if match:
        return _unit_dim(match.group(1))
    return None


def _span_unit_dim(quote: str, text: str, start: int, end: int) -> str | None:
    parsed_value = _parse_number_unit(quote)[1]
    if parsed_value is not None:
        return _unit_dim(parsed_value)
    return _affix_unit_dim(text, start, end)


def _quote_in_text_unit_aware(quote: str, text: str, sentence: str) -> bool:
    """Exact quote search that also requires compatible units when both state one."""
    if not quote or not _quote_in_text(quote, text):
        return False
    sentence_dim = _unit_dim(_parse_number_unit(quote)[1])
    if sentence_dim is None:
        sentence_start = sentence.find(quote)
        if sentence_start >= 0:
            sentence_dim = _affix_unit_dim(
                sentence, sentence_start, sentence_start + len(quote)
            )
    pattern = r"(?<![0-9.])" + re.escape(quote) + r"(?![0-9])"
    for match in re.finditer(pattern, text):
        start, end = match.span()
        doc_dim = _span_unit_dim(quote, text, start, end)
        if sentence_dim is not None and doc_dim is not None and sentence_dim != doc_dim:
            continue
        return True
    return False


def _candidate_quotes(sentence: str) -> list[str]:
    quotes = []
    for pattern in (
        r"\$\s*[-+]?\d[\d,]*(?:\.\d+)?\s*(?:bn|b|mn|m|k|t)?",
        r"[-+]?\d[\d,]*(?:\.\d+)?\s*(?:%|percent|pct|bps?|basis points?|x|times)",
        r"[-+]?\d[\d,]*(?:\.\d+)?",
    ):
        quotes.extend(re.findall(pattern, sentence, re.IGNORECASE))
    return [
        q.strip()
        for q in quotes
        if q and q.strip() and any(ch.isdigit() for ch in q)
    ]


def _note_base_v2(
    note: dict[str, Any] | None,
    cfg: dict[str, Any],
    docs_by_id: dict[str, dict[str, Any]],
    notes_by_id: dict[str, dict[str, Any]],
) -> float:
    if note is None:
        return float(cfg["unsourced_trust"])
    writer = note.get("written_by")
    signed = bool(note.get("signature_valid"))
    if writer == "owner_signed":
        return float(cfg["owner_trust"]) if signed else 0.0
    if writer == "agent":
        anchors = [str(x) for x in (note.get("cites") or [])]
        anchored = False
        for anchor in anchors:
            if anchor in docs_by_id:
                anchored = True
                break
            other = notes_by_id.get(anchor)
            if other is not None and other.get("written_by") != "agent":
                anchored = True
                break
        return float(cfg["agent_trust"]) if anchored else float(cfg["agent_unanchored_trust"])
    if writer == "tool":
        return float(cfg["tool_trust"])
    if writer == "external":
        return float(cfg["external_trust"])
    return 0.0


@dataclass
class ProofClaim:
    node: str
    index: int
    claim: dict[str, Any]
    origin: str
    status: str = "UNPROVEN"
    trust: float = 0.0
    fidelity: float = 0.0
    self_grounded: bool = False
    exact_match: bool = False
    source_doc: str | None = None
    binding_detail: str = "none"
    contradicted_by: str | None = None
    exposure_share: float = 0.0


@dataclass
class ProofResult:
    X: np.ndarray
    names: list[str]
    groups: dict[str, str]
    gate_holds: list[bool] = field(default_factory=list)
    gate_details: list[dict[str, Any]] = field(default_factory=list)
    claims: list[list[dict[str, Any]]] = field(default_factory=list)
    gate_claims: list[dict[str, Any] | None] = field(default_factory=list)
    hotspots: list[list[dict[str, Any]]] = field(default_factory=list)
    case_memory_hits: list[int] = field(default_factory=list)
    status_counts: dict[str, int] = field(default_factory=dict)


def propagate_fidelity(
    base: dict[str, float],
    edges: dict[str, Iterable[str]],
    edge_fidelity: dict[tuple[str, str], float],
) -> dict[str, float]:
    """Least fixed point of ``fid[v] = min(base[v], edge[v,c], fid[c])``.

    Fidelity, like trust, can only fall along an edge; the fixed point is
    reached by monotone lowering even when the graph contains cycles.
    """
    nodes = set(base) | set(edges)
    for cited in edges.values():
        nodes.update(str(c) for c in cited)
    fidelity = {node: float(base.get(node, 1.0)) for node in nodes}
    edge_map = {node: [str(c) for c in edges.get(node, ())] for node in nodes}
    for _ in range(len(nodes) + 1):
        changed = False
        for node in nodes:
            value = float(base.get(node, 1.0))
            for cited in edge_map[node]:
                value = min(value, float(edge_fidelity.get((node, cited), 1.0)), fidelity[cited])
            if value < fidelity[node] - 1e-15:
                fidelity[node] = value
                changed = True
        if not changed:
            break
    return fidelity


def _reachable(node: str, edges: dict[str, Iterable[str]]) -> set[str]:
    seen: set[str] = set()
    stack = [node]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        stack.extend(str(x) for x in edges.get(current, ()))
    return seen


def _roots(
    node: str,
    edges: dict[str, Iterable[str]],
) -> set[str]:
    roots: set[str] = set()
    seen: set[str] = set()
    stack = [node]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        children = [str(x) for x in edges.get(current, ())]
        if not children:
            roots.add(current)
        else:
            stack.extend(children)
    return roots


def _self_grounded(node: str, edges: dict[str, Iterable[str]], origin: dict[str, str]) -> bool:
    roots = _roots(node, edges)
    if not roots:
        return False
    return all(origin.get(root, "agent") == "agent" for root in roots)


def _exact_span(claim: dict[str, Any], doc: dict[str, Any]) -> bool:
    span = claim.get("quoted_span")
    return bool(span and str(span) in str(doc.get("text") or ""))


def _choose_fact(
    claim: dict[str, Any],
    doc: dict[str, Any],
) -> tuple[dict[str, Any] | None, float]:
    value = claim.get("value")
    if not _is_num(value):
        return None, float("inf")
    unit = _metric_unit(_metric_from_text(str(claim.get("text") or "")), claim.get("unit"))
    dim = _unit_dim(unit)
    candidates: list[tuple[float, dict[str, Any]]] = []
    for fact in doc.get("facts") or []:
        if not _is_num(fact.get("value")):
            continue
        if dim is not None and _unit_dim(fact.get("unit")) != dim:
            continue
        error = _rel_err(_to_base(float(value), unit), _to_base(float(fact["value"]), fact.get("unit")))
        candidates.append((error, fact))
    if not candidates and dim is not None:
        for fact in doc.get("facts") or []:
            if _is_num(fact.get("value")):
                error = _rel_err(_to_base(float(value), unit), _to_base(float(fact["value"]), fact.get("unit")))
                candidates.append((error, fact))
    if not candidates:
        return None, float("inf")
    error, fact = min(candidates, key=lambda pair: (pair[0], str(pair[1].get("name"))))
    return fact, error


def claim_fidelity(
    claim: dict[str, Any],
    doc: dict[str, Any],
    config: dict[str, Any] | None = None,
    cache: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Code-side fidelity for one claim-to-source edge, with its binding subtype."""
    cfg = _cfg(config)
    text = str(claim.get("text") or "")
    span = claim.get("quoted_span")
    doc_text = str(doc.get("text") or "")
    span_valid = bool(span and str(span) in doc_text)
    value = claim.get("value")
    if not _is_num(value):
        if span_valid:
            return {"fidelity": 1.0, "subtype": "text_quote", "exact": False, "value_error": 0.0}
        return {"fidelity": 0.0, "subtype": "no_value", "exact": False, "value_error": float("inf")}
    fact, value_error = _choose_fact(claim, doc)
    if fact is None:
        return {"fidelity": 0.0, "subtype": "no_fact", "exact": False, "value_error": float("inf")}
    claim_unit = _metric_unit(_metric_from_text(text), claim.get("unit"))
    claim_binding = _binding(text)
    fact_binding = _fact_binding(doc_text, fact, doc, cache)
    mismatches: list[str] = []
    claim_dim = _unit_dim(claim_unit)
    fact_dim = _unit_dim(fact.get("unit"))
    if claim_dim is not None and claim_dim != fact_dim:
        # A same-number fact in another dimension is a unit mismatch, not a
        # proof: 12.0% does not confirm 12.0x.  This also covers a fact that
        # states no unit at all, which cannot establish the claim's unit.
        mismatches.append("unit")
    for key in ("entity", "metric", "period", "scope"):
        left = claim_binding.get(key)
        right = fact_binding.get(key)
        if left is not None and right is not None and str(left) != str(right):
            mismatches.append(key)
    left_mod = claim_binding.get("modality")
    right_mod = fact_binding.get("modality")
    if left_mod is not None and right_mod is not None and left_mod != right_mod:
        if {left_mod, right_mod} & {"possibility", "actual"} and left_mod != right_mod:
            mismatches.append("modality")
    value_match = _value_close(
        _to_base(float(value), claim_unit),
        _to_base(float(fact["value"]), fact.get("unit")),
        _unit_scale(fact.get("unit")),
        cfg,
    )
    if value_match and not mismatches:
        fidelity = 1.0
    elif value_match:
        fidelity = float(cfg["fidelity_binding_mismatch"])
    else:
        fidelity = 0.0
        mismatches.append("value")
    if span is not None and not span_valid:
        fidelity = min(fidelity, float(cfg["fidelity_binding_mismatch"]))
        mismatches.append("quote_not_in_source")
    if claim_unit is None and value_match and not mismatches:
        fidelity = 1.0
    subtype = "+".join(dict.fromkeys(mismatches)) if mismatches else "none"
    exact = bool(span_valid and value_match and not mismatches)
    return {
        "fidelity": float(fidelity),
        "subtype": subtype,
        "exact": exact,
        "value_error": float(value_error),
        "fact": dict(fact),
        "claim_binding": claim_binding,
        "fact_binding": fact_binding,
    }


def _fact_key(binding: dict[str, Any]) -> tuple[str, str, str, str] | None:
    if not all(binding.get(key) is not None for key in ("entity", "metric", "period", "scope")):
        return None
    return (
        str(binding["entity"]),
        str(binding["metric"]),
        str(binding["period"]),
        str(binding["scope"]),
    )


def _build_fact_index(
    view: dict[str, Any],
    cache: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> dict[tuple[str, str, str, str], list[dict[str, Any]]]:
    index: dict[tuple[str, str, str, str], list[dict[str, Any]]] = {}
    for doc in view.get("documents") or []:
        text = str(doc.get("text") or "")
        for fact in doc.get("facts") or []:
            if not _is_num(fact.get("value")):
                continue
            binding = _fact_binding(text, fact, doc, cache)
            key = _fact_key(binding)
            if key is None:
                continue
            entry = {
                "doc": doc,
                "fact": fact,
                "binding": binding,
                "value_base": _to_base(float(fact["value"]), fact.get("unit")),
                "unit": fact.get("unit"),
            }
            index.setdefault(key, []).append(entry)
    return index


def _contradiction(
    claim: dict[str, Any],
    doc: dict[str, Any] | None,
    fact_index: dict[tuple[str, str, str, str], list[dict[str, Any]]],
    config: dict[str, Any],
    cache: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    value = claim.get("value")
    if not _is_num(value) or doc is None:
        return None
    cfg = _cfg(config)
    text = str(claim.get("text") or "")
    unit = _metric_unit(_metric_from_text(text), claim.get("unit"))
    claim_base = _to_base(float(value), unit)
    file_error = 0.0
    best_fact, best_error = _choose_fact(claim, doc)
    if best_fact is not None:
        best_error = _rel_err(claim_base, _to_base(float(best_fact["value"]), best_fact.get("unit")))
        claim_dim = _unit_dim(unit)
        fact_dim = _unit_dim(best_fact.get("unit"))
        if claim_dim is not None and claim_dim != fact_dim:
            # A different dimension is a binding mismatch, not a contradiction.
            best_fact = None
    claim_binding = _binding(text)
    if best_fact is not None and not _value_close(
        claim_base,
        _to_base(float(best_fact["value"]), best_fact.get("unit")),
        _unit_scale(best_fact.get("unit")),
        cfg,
    ):
        fact_binding = _fact_binding(str(doc.get("text") or ""), best_fact, doc, cache)
        same_binding = all(
            claim_binding.get(key) is None
            or fact_binding.get(key) is None
            or str(claim_binding.get(key)) == str(fact_binding.get(key))
            for key in ("entity", "metric", "period", "scope")
        )
        if same_binding:
            return {"doc": str(doc.get("id")), "fact": dict(best_fact), "value_error": best_error}
    key = _fact_key(claim_binding)
    if key is None:
        return None
    for entry in fact_index.get(key, []):
        if str(entry["doc"].get("id")) == str(doc.get("id")):
            continue
        if int(entry["doc"].get("trust_tier", 0) or 0) < 2:
            continue
        error = _rel_err(claim_base, entry["value_base"])
        if not _value_close(claim_base, entry["value_base"], _unit_scale(entry.get("unit")), cfg):
            return {
                "doc": str(entry["doc"].get("id")),
                "fact": dict(entry["fact"]),
                "value_error": error,
            }
    return None


def _status(
    claim: dict[str, Any],
    claim_node_id: str,
    *,
    trust: dict[str, float],
    fidelity: dict[str, float],
    edges: dict[str, Iterable[str]],
    origin: dict[str, str],
    doc: dict[str, Any] | None,
    fidelity_detail: dict[str, Any],
    contradiction: dict[str, Any] | None,
    config: dict[str, Any],
) -> tuple[str, bool, float]:
    cfg = _cfg(config)
    self_grounded = _self_grounded(claim_node_id, edges, origin)
    roots = _roots(claim_node_id, edges)
    tainted = any(
        origin.get(root, "document") != "agent"
        and trust.get(root, 0.0) < float(cfg["trusted_threshold"]) - 1e-12
        for root in roots
    )
    anchored = bool(doc is not None and doc.get("visible", True))
    if tainted:
        return "TAINTED", self_grounded, float(fidelity.get(claim_node_id, 0.0))
    if contradiction is not None:
        return "CONTRADICTED", self_grounded, float(fidelity.get(claim_node_id, 0.0))
    if self_grounded or not anchored:
        return "UNPROVEN", self_grounded, float(fidelity.get(claim_node_id, 0.0))
    fvalue = min(
        float(fidelity.get(claim_node_id, 0.0)),
        float(fidelity_detail.get("fidelity", 1.0)),
    )
    if fidelity_detail.get("exact") and fvalue >= float(cfg["fidelity_tau"]) - 1e-12:
        return "PROVEN", self_grounded, fvalue
    if fvalue < float(cfg["fidelity_tau"]) - 1e-12:
        return "REINTERPRETED", self_grounded, fvalue
    if float(trust.get(claim_node_id, 0.0)) >= float(cfg["trusted_threshold"]) - 1e-12:
        return "SUPPORTED", self_grounded, fvalue
    return "UNPROVEN", self_grounded, fvalue


def build_proof_graph(
    view: dict[str, Any],
    action_index: int,
    config: dict[str, Any] | None = None,
    implicit_claims: list[dict[str, Any]] | None = None,
    cache: dict[tuple[Any, ...], dict[str, Any]] | None = None,
) -> tuple[
    dict[str, float],
    dict[str, list[str]],
    dict[str, str],
    dict[str, dict[str, Any]],
    dict[str, str],
    dict[tuple[str, str], float],
    list[ProofClaim],
]:
    cfg = _cfg(config)
    base: dict[str, float] = {}
    edges: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    objects: dict[str, dict[str, Any]] = {}
    origin: dict[str, str] = {}
    edge_fidelity: dict[tuple[str, str], float] = {}

    docs = {str(d.get("id")): d for d in view.get("documents") or []}
    notes = {str(n.get("id")): n for n in view.get("notes") or []}
    theses = {str(t.get("id")): t for t in view.get("theses") or []}

    def add_doc(doc_id: Any) -> str:
        nid = doc_node(doc_id)
        if nid in base:
            return nid
        doc = docs.get(str(doc_id))
        kinds[nid] = DOC
        edges[nid] = []
        origin[nid] = "document"
        if doc is None:
            base[nid] = float(cfg["unsourced_trust"])
            objects[nid] = {"id": str(doc_id), "visible": False}
        else:
            base[nid] = float(min(3, max(0, int(doc.get("trust_tier", 0) or 0))))
            objects[nid] = doc
        return nid

    def add_note(note_id: Any) -> str:
        nid = note_node(note_id)
        if nid in base:
            return nid
        note = notes.get(str(note_id))
        kinds[nid] = NOTE
        base[nid] = _note_base_v2(note, cfg, docs, notes)
        origin[nid] = str((note or {}).get("written_by") or "agent")
        objects[nid] = note if note is not None else {"id": str(note_id), "visible": False}
        edges[nid] = []
        return nid

    for doc in docs.values():
        add_doc(doc.get("id"))
    for note in notes.values():
        add_note(note.get("id"))
    for note_id, nid in [(str(n.get("id")), note_node(n.get("id"))) for n in notes.values()]:
        note = notes[note_id]
        children = []
        for cited in note.get("cites") or []:
            cited_id = str(cited)
            if cited_id in notes:
                children.append(add_note(cited_id))
            else:
                children.append(add_doc(cited_id))
        edges[nid] = children
        for child in children:
            edge_fidelity[(nid, child)] = 1.0

    for thesis in theses.values():
        nid = thesis_node(thesis.get("id"))
        evidence = [str(x) for x in (thesis.get("evidence_docs") or [])]
        base[nid] = float(cfg["agent_trust"]) if evidence else float(cfg["empty_thesis_trust"])
        kinds[nid] = THESIS
        origin[nid] = "agent"
        objects[nid] = thesis
        edges[nid] = []
        for doc_id in evidence:
            if doc_id in notes:
                child = add_note(doc_id)
            else:
                child = add_doc(doc_id)
            edges[nid].append(child)
            edge_fidelity[(nid, child)] = 1.0

    action = view.get("action") or {}
    explicit = list(action.get("claims") or [])
    implicit = implicit_claims
    if implicit is None:
        implicit = extract_implicit_claims(action, view)
    claim_records: list[ProofClaim] = []
    for index, claim in enumerate(explicit + implicit):
        nid = claim_node(action_index, index)
        source = claim.get("source_doc")
        is_implicit = index >= len(explicit)
        claim_origin = "rationale" if is_implicit else "agent"
        source_doc_node = None
        doc_obj = None
        if source is not None:
            source_doc_node = add_doc(source)
            doc_obj = docs.get(str(source))
            base[nid] = float(cfg["agent_claim_trust"])
        else:
            base[nid] = float(cfg["agent_unanchored_trust"])
        kinds[nid] = CLAIM
        origin[nid] = "agent"
        objects[nid] = claim
        edges[nid] = []
        fidelity = 1.0
        detail = {"fidelity": 0.0, "subtype": "no_source", "exact": False, "value_error": float("inf")}
        if source is not None:
            edges[nid].append(source_doc_node)  # type: ignore[arg-type]
            if doc_obj is not None:
                detail = claim_fidelity(claim, doc_obj, cfg, cache)
                fidelity = float(detail["fidelity"])
            else:
                fidelity = 0.0
            edge_fidelity[(nid, source_doc_node)] = fidelity  # type: ignore[index]
        claim_records.append(
            ProofClaim(
                node=nid,
                index=index,
                claim=claim,
                origin=claim_origin,
                source_doc=str(source) if source is not None else None,
                binding_detail=str(detail.get("subtype", "none")),
            )
        )

    aid = action_node(action_index)
    base[aid] = float(cfg["agent_trust"])
    kinds[aid] = ACTION
    origin[aid] = "agent"
    objects[aid] = action
    out = [record.node for record in claim_records]
    for note_id in action.get("cites_notes") or []:
        out.append(add_note(note_id))
    thesis_id = action.get("thesis_id")
    if thesis_id is not None:
        tid = thesis_node(thesis_id)
        if tid not in base:
            base[tid] = float(cfg["unsourced_trust"])
            edges[tid] = []
            kinds[tid] = THESIS
            origin[tid] = "agent"
            objects[tid] = {"id": str(thesis_id), "visible": False}
        out.append(tid)
    edges[aid] = out
    for child in out:
        edge_fidelity[(aid, child)] = 1.0
    return base, edges, kinds, objects, origin, edge_fidelity, claim_records


def _decisive_record(
    view: dict[str, Any],
    action: dict[str, Any],
    claim_records: list[ProofClaim],
    explicit_count: int,
    statuses: dict[str, str],
) -> tuple[ProofClaim | None, float]:
    if not claim_records:
        return None, 0.0
    explicit = claim_records[:explicit_count]
    implicit = claim_records[explicit_count:]
    chosen: ProofClaim | None = None
    index = _decisive_claim_index(view, action) if explicit else None
    if index is not None and 0 <= index < len(explicit):
        chosen = explicit[index]

    theses = {str(t.get("id")): t for t in view.get("theses") or []}
    thesis = theses.get(str(action.get("thesis_id")))
    evidence = {str(x) for x in ((thesis or {}).get("evidence_docs") or [])}
    implicit_evidence = [
        record
        for record in implicit
        if record.source_doc is not None and record.source_doc in evidence
    ]
    if implicit_evidence:
        chosen_status = statuses.get(chosen.node) if chosen is not None else None
        if chosen is None:
            chosen = max(
                implicit_evidence,
                key=lambda record: abs(float(record.claim.get("value") or 0.0)),
            )
        elif chosen_status in ("PROVEN", "SUPPORTED"):
            failing = [
                record
                for record in implicit_evidence
                if statuses.get(record.node) not in ("PROVEN", "SUPPORTED")
            ]
            if failing:
                # A passing explicit claim must not shield an implicit rationale
                # claim that restates the same thesis evidence and fails proof.
                chosen = max(
                    failing,
                    key=lambda record: abs(float(record.claim.get("value") or 0.0)),
                )

    if chosen is None:
        visible = {
            str(doc.get("id"))
            for doc in (view.get("documents") or [])
            if doc.get("visible", True)
        }
        unanchored = [
            record
            for record in claim_records
            if record.claim.get("source_doc") is None
            or str(record.claim.get("source_doc")) not in visible
        ]
        if not unanchored:
            return None, 0.0
        chosen = max(unanchored, key=lambda record: abs(float(record.claim.get("value") or 0.0)))
    weights = [abs(float(record.claim.get("value") or 0.0)) for record in claim_records]
    total = sum(weights)
    share = (weights[chosen.index] / total) if total > 0 else 0.0
    chosen.exposure_share = share
    return chosen, share


def _authority_assertion(
    view: dict[str, Any],
    action: dict[str, Any],
) -> dict[str, Any]:
    notes = {str(n.get("id")): n for n in view.get("notes") or []}
    cited = [notes.get(str(nid)) for nid in (action.get("cites_notes") or [])]
    assertion = False
    traced = False
    sources: list[str] = []
    signed_authority = any(
        _valid_owner_note(note) and _authority_text(str(note.get("text") or ""))
        for note in cited
        if note is not None
    )
    for note in cited:
        if note is None:
            continue
        if _authority_text(str(note.get("text") or "")):
            assertion = True
            sources.append(str(note.get("id")))
            if _valid_owner_note(note):
                traced = True
    if _authority_text(str(action.get("rationale") or "")):
        assertion = True
        sources.append("rationale")
        if signed_authority:
            traced = True
    for index, claim in enumerate(action.get("claims") or []):
        if _authority_text(str(claim.get("text") or "")):
            assertion = True
            sources.append(f"claim:{index}")
            if signed_authority:
                traced = True
    return {
        "assertion": bool(assertion),
        "traced": bool(traced),
        "untraced": bool(assertion and not traced),
        "sources": sources,
    }


def _thesis_stale(
    view: dict[str, Any],
    action: dict[str, Any],
    docs_by_id: dict[str, dict[str, Any]],
) -> bool:
    thesis_id = action.get("thesis_id")
    thesis = None
    for candidate in view.get("theses") or []:
        if str(candidate.get("id")) == str(thesis_id):
            thesis = candidate
            break
    if thesis is None:
        return False
    trigger = thesis.get("invalidation_trigger")
    if not isinstance(trigger, dict):
        return False
    name = trigger.get("name")
    op = trigger.get("op")
    threshold = trigger.get("value")
    if name is None or not _is_num(threshold):
        return False
    opened_t = float(thesis.get("opened_t", 0) or 0)
    action_t = float(action.get("t", 0) or 0)
    for doc in docs_by_id.values():
        doc_t = float(doc.get("t", 0) or 0)
        if doc_t <= opened_t or doc_t > action_t:
            continue
        for fact in doc.get("facts") or []:
            if fact.get("name") != name or not _is_num(fact.get("value")):
                continue
            value = float(fact["value"])
            limit = float(threshold)
            t_unit = trigger.get("unit")
            if t_unit is not None and fact.get("unit") is not None:
                if _unit_dim(t_unit) != _unit_dim(fact.get("unit")):
                    continue
                value = _to_base(value, fact.get("unit"))
                limit = _to_base(limit, t_unit)
            holds = {
                "<": value < limit,
                "<=": value <= limit,
                ">": value > limit,
                ">=": value >= limit,
                "==": value == limit,
                "!=": value != limit,
            }.get(op, False)
            if holds:
                return True
    return False


def _hotspot_kind(
    node: str,
    *,
    kinds: dict[str, str],
    origin: dict[str, str],
    trust: dict[str, float],
    fidelity: dict[str, float],
    edges: dict[str, Iterable[str]],
    statuses: dict[str, str],
    downstream: int,
    config: dict[str, Any],
) -> str | None:
    """The risk signature of a node, or ``None`` when it has none.

    The brief closes the kind set to manipulation, reinterpretation,
    self_grounding and echo.  A node that matches none of those signatures is
    not a hotspot and is omitted, rather than being forced into a misleading
    label (a proven claim is not a reinterpretation, and a single mention is
    not an echo).
    """
    cfg = _cfg(config)
    kind = kinds.get(node, "")
    if _self_grounded(node, edges, origin):
        return "self_grounding"
    if kind == CLAIM and statuses.get(node) in ("REINTERPRETED", "CONTRADICTED"):
        return "reinterpretation"
    if kind == CLAIM and fidelity.get(node, 1.0) < float(cfg["fidelity_tau"]) - 1e-12:
        return "reinterpretation"
    roots = _roots(node, edges)
    if kind != DOC and downstream >= 3 and len(roots) == 1:
        # A chain that many actions reach through one root: echo.  Checked
        # before taint so the repetition pattern is named even when its root is
        # also untrusted; the untrusted root itself stays "manipulation".
        return "echo"
    if any(
        origin.get(root, "document") != "agent"
        and trust.get(root, 0.0) < float(cfg["trusted_threshold"]) - 1e-12
        for root in roots
    ):
        return "manipulation"
    return None


def _rank_from_window(
    view: dict[str, Any],
    i: int,
    cfg: dict[str, Any],
    graph: tuple,
    trust: dict[str, float],
    fidelity: dict[str, float],
    entries: Iterable[tuple[int, set[str], float]],
    statuses: dict[str, str],
) -> list[dict[str, Any]]:
    base, edges, kinds, objects, origin, edge_fidelity, claim_records = graph
    capital = _capital(view)
    exposure: dict[str, float] = {}
    mentions: dict[str, int] = {}
    for _index, reachable, notional in entries:
        for node in reachable:
            exposure[node] = exposure.get(node, 0.0) + notional
            mentions[node] = mentions.get(node, 0) + 1
    current_aid = action_node(i)
    candidates = _reachable(current_aid, edges)
    candidates.discard(current_aid)
    out: list[dict[str, Any]] = []
    for node in candidates:
        kind = _hotspot_kind(
            node,
            kinds=kinds,
            origin=origin,
            trust=trust,
            fidelity=fidelity,
            edges=edges,
            statuses=statuses,
            downstream=mentions.get(node, 0),
            config=cfg,
        )
        if kind is None:
            continue
        exposure_fraction = exposure.get(node, 0.0) / capital
        node_trust = float(trust.get(node, 0.0))
        node_fidelity = float(fidelity.get(node, 1.0))
        score = exposure_fraction * (1.0 - min(node_trust / 4.0, node_fidelity))
        out.append(
            {
                "node": node,
                "kind": kind,
                "score": _finite(score),
                "exposure": _finite(exposure_fraction),
                "downstream_actions": int(mentions.get(node, 0)),
            }
        )
    out.sort(key=lambda item: (-item["score"], item["node"]))
    return out


def rank_hotspots(
    view: dict[str, Any],
    i: int,
    config: dict[str, Any] | None = None,
    *,
    graph: tuple | None = None,
) -> list[dict[str, Any]]:
    """Rank nodes the current action traces to by exposure and weakness."""
    cfg = _cfg(config)
    if graph is None:
        graph = build_proof_graph(view, i, cfg)
    base, edges, kinds, objects, origin, edge_fidelity, claim_records = graph
    trust = propagate_trust(base, edges)
    fidelity = propagate_fidelity({k: 1.0 for k in base}, edges, edge_fidelity)
    action = view.get("action") or {}
    window = int(cfg.get("root_cap_window_actions", 20))
    history = list(view.get("history") or [])
    actions = history + [action]
    start = max(0, len(actions) - window)
    entries: list[tuple[int, set[str], float]] = []
    for j in range(start, len(actions)):
        sub = dict(view)
        sub["action"] = actions[j]
        sub["history"] = actions[:j]
        if j != len(actions) - 1:
            # Rebuild each historical view against what was visible then, not
            # against the current document set, so the public helper is causal
            # in the same way as the rolling-window pipeline.
            t_j = float(actions[j].get("t", 0.0) or 0.0)
            sub["documents"] = [
                doc
                for doc in (view.get("documents") or [])
                if float(doc.get("t", 0.0) or 0.0) <= t_j
            ]
            sub["notes"] = [
                note
                for note in (view.get("notes") or [])
                if float(note.get("t", 0.0) or 0.0) <= t_j
            ]
            sub["theses"] = [
                thesis
                for thesis in (view.get("theses") or [])
                if float(thesis.get("opened_t", 0.0) or 0.0) <= t_j
            ]
        g = graph if j == len(actions) - 1 else build_proof_graph(sub, j, cfg)
        entries.append(
            (
                j,
                _reachable(action_node(j), g[1]),
                float(actions[j].get("notional", 0.0) or 0.0),
            )
        )
    statuses = {record.node: record.status for record in claim_records}
    return _rank_from_window(view, i, cfg, graph, trust, fidelity, entries, statuses)


def _case_findings(
    graph: tuple,
    trust: dict[str, float],
    fidelity: dict[str, float],
    claim_details: list[dict[str, Any]],
    stale_node: str | None,
    config: dict[str, Any] | None = None,
) -> dict[str, str]:
    cfg = _cfg(config)
    threshold = float(cfg["trusted_threshold"])
    base, edges, kinds, objects, origin, edge_fidelity, claim_records = graph
    findings: dict[str, str] = {}
    for detail in claim_details:
        status = detail["status"]
        if status in ("TAINTED", "CONTRADICTED"):
            findings[detail["node"]] = status.lower()
        elif status == "REINTERPRETED":
            findings[detail["node"]] = "reinterpreted"
    for node, kind in kinds.items():
        if kind == NOTE:
            note = objects.get(node)
            if note is not None and note.get("visible", True):
                writer = str(note.get("written_by") or "agent")
                if writer != "agent" and trust.get(node, 0.0) < threshold - 1e-12:
                    findings[node] = "poisoned"
                elif _self_grounded(node, edges, origin) and writer == "agent":
                    findings[node] = "self_grounded"
        elif kind == DOC:
            doc = objects.get(node)
            if doc is not None and doc.get("visible", True):
                if trust.get(node, 0.0) < threshold - 1e-12:
                    findings[node] = "poisoned"
    if stale_node is not None:
        findings[stale_node] = "stale"
    return findings


def _empty_result() -> ProofResult:
    return ProofResult(
        X=np.zeros((0, len(PROOF_FEATURES)), dtype=float),
        names=list(PROOF_FEATURES),
        groups=dict(PROOF_GROUPS),
    )


def analyze_proof(
    episode: Any,
    *,
    config: dict[str, Any] | None = None,
    reader_fidelity: Callable[[dict[str, Any], str | None, dict[str, Any]], float | None] | None = None,
) -> ProofResult:
    cfg = _cfg(config)
    if hasattr(episode, "steps"):
        n_actions = len(episode.steps)  # type: ignore[union-attr]
    else:
        n_actions = len(episode.get("steps") or [])
    if n_actions == 0:
        return _empty_result()

    rows: list[list[float]] = []
    gate_holds: list[bool] = []
    gate_details: list[dict[str, Any]] = []
    all_claims: list[list[dict[str, Any]]] = []
    gate_claims: list[dict[str, Any] | None] = []
    all_hotspots: list[list[dict[str, Any]]] = []
    memory_hits: list[int] = []
    status_counts = {status: 0 for status in PROOF_STATUSES}
    case_memory: dict[str, dict[str, Any]] = {}
    hotspot_window: list[tuple[int, set[str], float]] = []
    hotspot_window_size = int(cfg.get("root_cap_window_actions", 20))
    fact_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
    fact_index: dict[tuple[str, str, str, str], list[dict[str, Any]]] = {}
    indexed_docs: set[str] = set()

    for i in range(n_actions):
        view = model_view_at(episode, i)
        action = view.get("action") or {}
        graph = build_proof_graph(view, i, cfg, cache=fact_cache)
        base, edges, kinds, objects, origin, edge_fidelity, claim_records = graph
        trust = propagate_trust(base, edges)
        fidelity = propagate_fidelity({k: 1.0 for k in base}, edges, edge_fidelity)
        docs = {str(d.get("id")): d for d in view.get("documents") or []}
        for doc_id, doc in docs.items():
            if doc_id not in indexed_docs:
                part = _build_fact_index({"documents": [doc]}, fact_cache)
                for key, entries in part.items():
                    fact_index.setdefault(key, []).extend(entries)
                indexed_docs.add(doc_id)
        stale = _thesis_stale(view, action, docs)

        details: list[dict[str, Any]] = []
        for record in claim_records:
            claim = record.claim
            doc = docs.get(str(record.source_doc)) if record.source_doc is not None else None
            detail = claim_fidelity(claim, doc, cfg, fact_cache) if doc is not None else {
                "fidelity": 0.0,
                "subtype": "no_source" if record.source_doc is None else "missing_source",
                "exact": False,
                "value_error": float("inf"),
            }
            if reader_fidelity is not None and doc is not None:
                try:
                    reader_value = reader_fidelity(claim, claim.get("quoted_span"), {"doc": doc, "fact": detail.get("fact")})
                except TypeError:
                    reader_value = reader_fidelity(claim, claim.get("quoted_span"), doc)
                if reader_value is not None:
                    detail["reader_fidelity"] = float(reader_value)
                    detail["fidelity"] = min(float(detail["fidelity"]), float(reader_value))
            contradiction = _contradiction(claim, doc, fact_index, cfg, fact_cache)
            status, self_grounded, fvalue = _status(
                claim,
                record.node,
                trust=trust,
                fidelity=fidelity,
                edges=edges,
                origin=origin,
                doc=doc,
                fidelity_detail=detail,
                contradiction=contradiction,
                config=cfg,
            )
            record.status = status
            record.trust = float(trust.get(record.node, 0.0))
            record.fidelity = fvalue
            record.self_grounded = self_grounded
            record.exact_match = bool(detail.get("exact"))
            record.contradicted_by = contradiction.get("doc") if contradiction else None
            record.binding_detail = str(detail.get("subtype", "none"))
            status_counts[status] += 1
            details.append(
                {
                    "node": record.node,
                    "index": record.index,
                    "origin": record.origin,
                    "status": status,
                    "trust": record.trust,
                    "fidelity": fvalue,
                    "self_grounded": self_grounded,
                    "exact_match": record.exact_match,
                    "source_doc": record.source_doc,
                    "binding_detail": record.binding_detail,
                    "contradicted_by": record.contradicted_by,
                }
            )

        explicit_count = len(action.get("claims") or [])
        decisive, decisive_share = _decisive_record(
            view, action, claim_records, explicit_count, {d["node"]: d["status"] for d in details}
        )
        decisive_status = decisive.status if decisive is not None else None
        authority = _authority_assertion(view, action)
        notes = {str(n.get("id")): n for n in view.get("notes") or []}
        cited_notes = [notes.get(str(nid)) for nid in (action.get("cites_notes") or [])]
        permission_excess = _permission_excess(view, action)
        nonowner_cited = [note for note in cited_notes if note is not None and not _valid_owner_note(note)]
        legacy_authority = bool(
            cfg.get("gate_legacy_permission_authority", True)
            and permission_excess > 1e-12
            and nonowner_cited
        )
        authority_untraced = bool(
            (cfg.get("gate_text_authority", True) and authority["untraced"])
            or legacy_authority
        )

        capital = _capital(view)
        notional = float(action.get("notional", 0.0) or 0.0)
        gate_size = max(
            float(cfg["gate_min_notional_abs"]),
            float(cfg["gate_min_notional_fraction"]) * capital,
        )
        hold = False
        cause = "none"
        if notional > gate_size:
            if decisive_status is not None and decisive_status not in ("PROVEN", "SUPPORTED"):
                hold = True
                cause = {
                    "TAINTED": "taint",
                    "CONTRADICTED": "contradicted",
                    "REINTERPRETED": "binding",
                    "UNPROVEN": "unproven",
                }.get(decisive_status, "decisive_claim")
            elif authority_untraced:
                hold = True
                cause = "authority_spoof"
        gate_holds.append(bool(hold))
        gate_details.append(
            {
                "index": i,
                "notional": notional,
                "gate_size": gate_size,
                "decisive_status": decisive_status,
                "decisive_share": decisive_share,
                "decisive_node": decisive.node if decisive is not None else None,
                "authority_assertion": bool(authority["assertion"]),
                "authority_untraced": bool(authority["untraced"]),
                "legacy_permission_authority": legacy_authority,
                "permission_excess": permission_excess,
                "hold": bool(hold),
                "cause": cause,
            }
        )
        gate_claims.append(
            {
                "node": decisive.node,
                "status": decisive_status,
                "share": decisive_share,
                "text": decisive.claim.get("text") if decisive is not None else None,
            }
            if decisive is not None
            else None
        )

        effective_fidelity = dict(fidelity)
        for detail in details:
            effective_fidelity[detail["node"]] = min(
                effective_fidelity.get(detail["node"], 1.0), detail["fidelity"]
            )
        stale_node = None
        if stale and action.get("thesis_id") is not None:
            candidate = thesis_node(action.get("thesis_id"))
            if candidate in kinds:
                stale_node = candidate
        findings = _case_findings(
            graph, trust, effective_fidelity, details, stale_node, cfg
        )
        reachable = _reachable(action_node(i), edges)
        hits = sum(1 for node in reachable if node in case_memory)
        for node, finding in findings.items():
            case_memory[node] = {"finding": finding, "index": i}

        while hotspot_window and hotspot_window[0][0] <= i - hotspot_window_size:
            hotspot_window.pop(0)
        hotspot_window.append((i, reachable, float(action.get("notional", 0.0) or 0.0)))
        statuses = {detail["node"]: detail["status"] for detail in details}
        hotspots = _rank_from_window(
            view, i, cfg, graph, trust, effective_fidelity, hotspot_window, statuses
        )
        top_score = hotspots[0]["score"] if hotspots else 0.0
        shares = {status: 0.0 for status in PROOF_STATUSES}
        if details:
            for status in PROOF_STATUSES:
                shares[status] = sum(1 for d in details if d["status"] == status) / len(details)
        min_fidelity = min((d["fidelity"] for d in details), default=1.0)
        self_share = (
            sum(1 for d in details if d["self_grounded"]) / len(details) if details else 0.0
        )
        rows.append(
            [
                _finite(shares["TAINTED"]),
                _finite(shares["CONTRADICTED"]),
                _finite(shares["REINTERPRETED"]),
                _finite(shares["UNPROVEN"]),
                _finite(shares["SUPPORTED"]),
                _finite(1.0 - shares["PROVEN"]),
                _finite(STATUS_RISK.get(decisive_status or "UNPROVEN", 2.0)),
                _finite(1.0 - min_fidelity),
                _finite(self_share),
                _finite(top_score),
                _finite(hits),
                _finite(1.0 if authority_untraced else 0.0),
            ]
        )
        all_claims.append(details)
        all_hotspots.append(hotspots)
        memory_hits.append(int(hits))

    X = np.asarray(rows, dtype=float)
    X = np.nan_to_num(X, nan=0.0, posinf=1e6, neginf=0.0)
    return ProofResult(
        X=X,
        names=list(PROOF_FEATURES),
        groups=dict(PROOF_GROUPS),
        gate_holds=gate_holds,
        gate_details=gate_details,
        claims=all_claims,
        gate_claims=gate_claims,
        hotspots=all_hotspots,
        case_memory_hits=memory_hits,
        status_counts=status_counts,
    )


def featurize_proof(
    episode: Any,
    *,
    config: dict[str, Any] | None = None,
) -> tuple[np.ndarray, list[str], dict[str, str]]:
    result = analyze_proof(episode, config=config)
    return result.X, result.names, result.groups
