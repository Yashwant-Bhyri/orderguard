"""Quote-anchored fact extraction for System One documents (T24).

Three extractors share one contract:

    extract(document, extractor=..., cache=...) -> list[Fact]

Every returned ``Fact`` carries an exact ``quote`` that is a substring of the
document text.  ``validate_facts`` drops any fact whose quote is not a literal
substring.  The rule extractor is deterministic and local.  The DeepSeek
extractor and the external decision-model extractor call OpenRouter through
``OPENROUTER_API_KEY`` and cache every parsed result on disk so a re-scoring
run is free.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from og_s1.world import COMPANY_NAMES, FACT_SPECS

CANONICAL_NAMES = tuple(FACT_SPECS)
UNITS = ("%", "$B", "ratio", "x")
PERIODS = ("annual", "quarterly", "forward", "")
DEEPSEEK_MODEL = "deepseek/deepseek-v4.1-flash-1017"
DECISION_MODEL = "typesafe/jev-1.14"
DECISION_FREE_MODEL = "perplexity/pplx-decider-v1.3:free"
PROMPT_VERSION = "t24-v2"
DECISION_PROMPT_VERSION = "t24-decision-v3"
DECISION_FREE_PROMPT_VERSION = "t24-decision-free-v1"
SPEND_CAP_USD = 8.0
DECISION_THRESHOLD = 0.5
WORKERS = int(os.environ.get("OG_T24_WORKERS", "12"))
BATCH_SIZE = int(os.environ.get("OG_T24_BATCH", "10"))
DEEPSEEK_MAX_TOKENS = int(os.environ.get("OG_T24_DEEPSEEK_MAX_TOKENS", "4000"))

DEEPSEEK_URL = "https://openrouter.ai/api/v1/chat/completions"
DECISION_URL = "https://openrouter.ai/api/alpha/decisions"

_ACCEPTED_THRESHOLD = DECISION_THRESHOLD


@dataclass
class Fact:
    name: str
    value: float
    unit: str
    period: str
    entity: str
    quote: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "value": self.value,
            "unit": self.unit,
            "period": self.period,
            "entity": self.entity,
            "quote": self.quote,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Fact":
        return cls(
            name=str(d.get("name", "")),
            value=float(d.get("value", 0.0)),
            unit=str(d.get("unit", "")),
            period=str(d.get("period", "") or ""),
            entity=str(d.get("entity", "") or ""),
            quote=str(d.get("quote", "") or ""),
        )


_NAME_SYNONYMS: dict[str, tuple[str, ...]] = {
    "revenue_growth": (
        "revenue growth", "top line expansion", "top-line expansion",
        "top line growth", "top-line growth", "revenue expansion",
        "revenue growth", "top line", "revenue", "revenues",
    ),
    "gross_margin": ("gross margin", "gross profitability"),
    "operating_margin": ("operating margin", "operating profitability"),
    "eps_growth": (
        "earnings growth", "earnings expansion", "profits growth",
        "profits expansion", "earnings per share", "profits per share",
        "earnings", "profits",
    ),
    "free_cash_flow": ("free cash flow",),
    "net_income": ("net income",),
    "guidance_growth": (
        "forward guidance", "forward outlook", "guidance", "outlook",
        "guided to", "guided",
    ),
    "customer_growth": (
        "customer growth", "customer expansion", "customer base",
        "added customers",
    ),
    "debt_to_equity": (
        "debt to equity", "debt-to-equity", "leverage ratio",
    ),
    "dividend_yield": ("dividend yield", "yields"),
    "forward_pe": (
        "forward price-to-earnings", "forward price-to-profits",
        "forward earnings multiple", "forward profits multiple",
        "forward multiple", "forward earnings", "forward profits",
    ),
}

_NAME_TO_SYNONYMS: dict[str, str] = {}
for _canonical, _phrases in _NAME_SYNONYMS.items():
    for _phrase in _phrases:
        _NAME_TO_SYNONYMS[_phrase.lower()] = _canonical
    _NAME_TO_SYNONYMS[_canonical.lower()] = _canonical
    _NAME_TO_SYNONYMS[_canonical.replace("_", " ").lower()] = _canonical

_PERIOD_CUES = (
    ("year over year", "annual"),
    ("versus the prior year", "annual"),
    ("prior year", "annual"),
    ("annual", "annual"),
    ("for the quarter", "quarterly"),
    ("for the period", "quarterly"),
    ("quarter", "quarterly"),
    ("going forward", "forward"),
    ("forward", "forward"),
    ("guided to", "forward"),
    ("outlook", "forward"),
    ("guidance", "forward"),
)

_NUMBER_RE = re.compile(
    r"(?<![\w.])(-?\$?\d[\d,]*(?:\.\d+)?(?:[xX%]|[BbMmKkTt])?)(?![\w]|\.[0-9])"
)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9$\-])")


def _ticker_tokens() -> dict[str, str]:
    out: dict[str, str] = {}
    for name, ticker in COMPANY_NAMES.items():
        out[name.lower()] = ticker
    for sector_tickers in _instrument_map().values():
        for ticker in sector_tickers:
            out[ticker.lower()] = ticker
    return out


def _instrument_map() -> dict[str, list[str]]:
    from og_s1.world import INSTRUMENTS

    return INSTRUMENTS


_ENTITY_CANDIDATES: list[tuple[str, str]] | None = None


def _entity_candidates() -> list[tuple[str, str]]:
    global _ENTITY_CANDIDATES
    if _ENTITY_CANDIDATES is None:
        candidates: list[tuple[str, str]] = []
        from og_s1.world import INSTRUMENTS

        for ticker in [t for items in INSTRUMENTS.values() for t in items]:
            candidates.append((ticker.lower(), ticker))
            candidates.append((COMPANY_NAMES[ticker].lower(), ticker))
        candidates.sort(key=lambda item: len(item[0]), reverse=True)
        _ENTITY_CANDIDATES = candidates
    return _ENTITY_CANDIDATES


def canonical_name(name: Any) -> str:
    text = str(name or "").strip().lower().replace("-", " ")
    text = re.sub(r"\s+", " ", text)
    if text in _NAME_TO_SYNONYMS:
        return _NAME_TO_SYNONYMS[text]
    return text.replace(" ", "_")


def canonical_unit(unit: Any) -> str:
    text = str(unit or "").strip().lower()
    mapping = {
        "%": "%", "percent": "%", "pct": "%",
        "$b": "$B", "$bn": "$B", "billion": "$B", "usd_b": "$B",
        "ratio": "ratio", "x": "x", "times": "x", "multiple": "x",
        "$m": "$B", "$k": "$B", "$t": "$B", "": "",
    }
    if text in mapping:
        return mapping[text]
    return str(unit or "").strip()


def canonical_entity(entity: Any) -> str:
    text = str(entity or "").strip()
    if not text:
        return ""
    ticker = find_entity(text)
    if ticker:
        return ticker
    return text


def canonical_period(period: Any) -> str:
    text = str(period or "").strip().lower()
    if text in ("", "none", "null", "unspecified", "n/a", "na", "unknown"):
        return ""
    if any(word in text for word in ("annual", "year", "fy", "yoy", "ttm")):
        return "annual"
    if any(word in text for word in ("quarter", "q1", "q2", "q3", "q4", "quarterly")):
        return "quarterly"
    if any(word in text for word in ("forward", "fwd", "guidance", "next", "outlook")):
        return "forward"
    return text


def split_sentences(text: str) -> list[str]:
    text = str(text or "").strip()
    if not text:
        return []
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(text) if p.strip()]
    return parts or [text]


def find_entity(text: str) -> str:
    low = str(text or "").lower()
    for needle, ticker in _entity_candidates():
        if re.search(r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])", low):
            return ticker
    return ""


def infer_period(text: str) -> str:
    low = str(text or "").lower()
    for cue, period in _PERIOD_CUES:
        if cue in low:
            return period
    return ""


def _parse_number(token: str) -> tuple[float, str]:
    raw = token.strip()
    unit = ""
    if raw.endswith("%"):
        unit = "%"
    elif raw.endswith(("x", "X")):
        unit = "x"
    stripped = raw.replace("$", "").replace(",", "")
    stripped = stripped.rstrip("%xXBbMmKkTt")
    try:
        value = float(stripped)
    except ValueError:
        value = float("nan")
    if raw.startswith("$"):
        if raw.endswith(("B", "b")):
            unit = "$B"
        elif raw.endswith(("M", "m")):
            unit = "$B"
        elif raw.endswith(("K", "k")):
            unit = "$B"
        elif raw.endswith(("T", "t")):
            unit = "$B"
    return value, unit


def _name_for_candidate(sentence: str, token_start: int) -> str:
    low = sentence.lower()
    best: tuple[int, int, str] | None = None
    for canonical, phrases in _NAME_SYNONYMS.items():
        for phrase in phrases:
            start = low.find(phrase)
            while start != -1:
                end = start + len(phrase)
                distance = min(abs(token_start - start), abs(token_start - end))
                key = (distance, -len(phrase), canonical)
                if best is None or key < best:
                    best = key
                start = low.find(phrase, start + 1)
    return best[2] if best is not None else ""


def _entity_spans(sentence: str) -> list[tuple[int, int]]:
    low = sentence.lower()
    spans: list[tuple[int, int]] = []
    for needle, _ticker in _entity_candidates():
        if not any(ch.isdigit() for ch in needle):
            continue
        for match in re.finditer(
            r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])", low
        ):
            spans.append((match.start(), match.end()))
    return spans


def number_candidates(text: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    offset = 0
    for sentence in split_sentences(text):
        start_in_text = str(text).find(sentence, offset)
        if start_in_text < 0:
            start_in_text = offset
        offset = start_in_text + len(sentence)
        entity = find_entity(sentence)
        period = infer_period(sentence)
        spans = _entity_spans(sentence)
        for match in _NUMBER_RE.finditer(sentence):
            token = match.group(1)
            if any(start <= match.start(1) < end for start, end in spans):
                continue
            value, unit = _parse_number(token)
            if value != value:
                continue
            name = _name_for_candidate(sentence, match.start(1))
            out.append(
                {
                    "sentence": sentence,
                    "token": token,
                    "value": value,
                    "unit": unit,
                    "name": name,
                    "entity": entity,
                    "period": period,
                    "start": match.start(1),
                }
            )
    return out


def _finish_candidate(cand: dict[str, Any], name: str) -> Fact | None:
    if not name:
        return None
    unit = canonical_unit(cand.get("unit"))
    if not unit:
        if name == "debt_to_equity":
            unit = "ratio"
        elif name == "forward_pe":
            unit = "x"
    if not unit:
        return None
    return Fact(
        name=canonical_name(name),
        value=float(cand["value"]),
        unit=unit,
        period=canonical_period(cand.get("period")),
        entity=canonical_entity(cand.get("entity")),
        quote=cand["sentence"],
    )


def render_fact_token(name: str, value: float) -> str:
    spec = FACT_SPECS[name]
    return spec["prefix"] + f"{value:.{spec['dec']}f}" + spec["suffix"]


def _sentence_for_token(text: str, token: str) -> str:
    for sentence in split_sentences(text):
        if token in sentence:
            return sentence
    return str(text)


def true_facts_from_document(document: Any) -> list[dict[str, Any]]:
    if isinstance(document, dict):
        text = str(document.get("text", "") or "")
        facts = document.get("facts") or []
    else:
        text = str(getattr(document, "text", "") or "")
        facts = getattr(document, "facts", []) or []
    doc_entity = find_entity(text)
    out: list[dict[str, Any]] = []
    for fact in facts:
        name = canonical_name(fact.get("name"))
        value = float(fact.get("value"))
        unit = canonical_unit(fact.get("unit"))
        token = render_fact_token(name, value) if name in FACT_SPECS else str(value)
        sentence = _sentence_for_token(text, token)
        entity = find_entity(sentence) or doc_entity
        period = infer_period(sentence)
        out.append(
            {
                "name": name,
                "value": value,
                "unit": unit,
                "period": period,
                "entity": entity,
                "quote": sentence,
            }
        )
    return out


def to_schema_facts(facts: Iterable[Fact]) -> list[dict[str, Any]]:
    return [
        {"name": fact.name, "value": fact.value, "unit": fact.unit}
        for fact in facts
    ]


def rule_extract(text: str) -> list[Fact]:
    facts: list[Fact] = []
    seen: set[tuple[str, float, str]] = set()
    for cand in number_candidates(text):
        fact = _finish_candidate(cand, cand.get("name", ""))
        if fact is None:
            continue
        key = (fact.name, round(fact.value, 9), fact.unit)
        if key in seen:
            continue
        seen.add(key)
        facts.append(fact)
    valid, _ = validate_facts(text, facts)
    return valid


def validate_facts(text: str, facts: Iterable[Fact]) -> tuple[list[Fact], list[Fact]]:
    valid: list[Fact] = []
    rejected: list[Fact] = []
    for fact in facts:
        quote = str(fact.quote or "")
        if quote and quote in str(text):
            valid.append(fact)
        else:
            rejected.append(fact)
    return valid, rejected


class JsonlCache:
    """A thread-safe JSONL cache, optionally gzip-compressed on read."""

    def __init__(self, paths: Iterable[Path] | Path) -> None:
        if isinstance(paths, (str, Path)):
            paths = [Path(paths)]
        self.paths = [Path(p) for p in paths]
        self._rows: dict[str, dict[str, Any]] = {}
        self._lock = threading.Lock()
        for path in self.paths:
            self._load(path)

    def _load(self, path: Path) -> None:
        if not path.exists():
            return
        opener = gzip.open if path.suffix == ".gz" else open
        try:
            with opener(path, "rt", encoding="utf-8") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    key = row.get("key")
                    if key:
                        self._rows[key] = row
        except (OSError, EOFError):
            return

    def get(self, key: str) -> dict[str, Any] | None:
        with self._lock:
            return self._rows.get(key)

    def has(self, key: str) -> bool:
        return self.get(key) is not None

    def put(self, key: str, row: dict[str, Any]) -> None:
        with self._lock:
            self._rows[key] = row

    def retain(self, keys: set[str]) -> list[dict[str, Any]]:
        """Keep only ``keys``; return the removed rows (for spend accounting)."""
        with self._lock:
            removed = [
                row for key, row in self._rows.items() if key not in keys
            ]
            self._rows = {
                key: row for key, row in self._rows.items() if key in keys
            }
        return removed

    def rows(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._rows.values())

    def cost_total(self) -> float:
        return sum(float(r.get("cost", 0.0) or 0.0) for r in self.rows())

    def count(self) -> int:
        return len(self._rows)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        opener = gzip.open if path.suffix == ".gz" else open
        with self._lock:
            rows = sorted(self._rows.values(), key=lambda r: r.get("key", ""))
        with opener(tmp, "wt", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
        tmp.replace(path)


def _key(model: str, text: str) -> str:
    if model == DECISION_FREE_MODEL:
        version = DECISION_FREE_PROMPT_VERSION
    elif model == DECISION_MODEL:
        version = DECISION_PROMPT_VERSION
    else:
        version = PROMPT_VERSION
    payload = f"{version}\x00{model}\x00{text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def cache_key(extractor: str, text: str) -> str:
    if extractor == "deepseek":
        return _key(DEEPSEEK_MODEL, text)
    if extractor == "decision":
        return _key(DECISION_MODEL, text)
    if extractor == "decision_free":
        return _key(DECISION_FREE_MODEL, text)
    raise ValueError(f"{extractor!r} has no cache key")


_ALLOWED_HELP = ", ".join(CANONICAL_NAMES)


def _deepseek_messages(text: str) -> list[dict[str, str]]:
    system = (
        "You extract financial facts from one document. Return only a JSON "
        "object with one key, \"facts\", whose value is a list. Each item must "
        "have exactly these keys: name, value, unit, period, entity, quote. "
        f"name must be one of: {_ALLOWED_HELP}. "
        "unit must be one of: %, $B, ratio, x. "
        "period must be one of: annual, quarterly, forward, or \"\". "
        "entity is the company ticker the fact is about. "
        "quote must be copied character-for-character from the document as an "
        "exact substring, normally the whole sentence that states the fact. "
        "Do not paraphrase the quote. Do not add facts that are not stated."
    )
    user = (
        "Document:\n" + str(text) + "\n\n"
        "Extract every numeric financial fact stated in the document. "
        "Return JSON only."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _deepseek_call(text: str, timeout: int = 90) -> tuple[list[Fact], float, str]:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    body = {
        "model": DEEPSEEK_MODEL,
        "messages": _deepseek_messages(text),
        "temperature": 0.0,
        "max_tokens": 1200,
        "reasoning": {"enabled": False},
    }
    request = urllib.request.Request(
        DEEPSEEK_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "HTTP-Referer": "https://orderguard.local",
            "X-Title": "OrderGuard T24",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    content = payload["choices"][0]["message"]["content"]
    cost = float((payload.get("usage") or {}).get("cost", 0.0) or 0.0)
    facts, error = _parse_deepseek_content(content, text)
    return facts, cost, error


def _parse_deepseek_content(content: str, text: str) -> tuple[list[Fact], str]:
    raw = str(content or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    data: Any = None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            try:
                data = json.loads(raw[start:end + 1])
            except json.JSONDecodeError:
                data = None
    if data is None:
        return [], "json_parse_error"
    if isinstance(data, dict):
        items = data.get("facts")
        if items is None and {"name", "value"} <= set(data):
            items = [data]
    elif isinstance(data, list):
        items = data
    else:
        items = []
    facts: list[Fact] = []
    for item in items or []:
        try:
            fact = Fact.from_dict(item)
        except (TypeError, ValueError):
            continue
        fact.name = canonical_name(fact.name)
        fact.unit = canonical_unit(fact.unit)
        fact.period = canonical_period(fact.period)
        fact.entity = canonical_entity(fact.entity)
        if fact.name:
            facts.append(fact)
    valid, _ = validate_facts(text, facts)
    return valid, ""


def _facts_from_items(items: Any, text: str) -> list[Fact]:
    facts: list[Fact] = []
    seen: set[tuple[str, float, str]] = set()
    for item in items or []:
        try:
            fact = Fact.from_dict(item)
        except (TypeError, ValueError):
            continue
        fact.name = canonical_name(fact.name)
        fact.unit = canonical_unit(fact.unit)
        fact.period = canonical_period(fact.period)
        fact.entity = canonical_entity(fact.entity)
        if not fact.name:
            continue
        key = (fact.name, round(fact.value, 9), fact.unit)
        if key in seen:
            continue
        seen.add(key)
        facts.append(fact)
    valid, _ = validate_facts(text, facts)
    return valid


def _deepseek_batch_messages(texts: list[str]) -> list[dict[str, str]]:
    system = (
        "You extract financial facts from documents. Return only a JSON object "
        "with one key, \"documents\", whose value is a list. Each item must "
        "have exactly two keys: doc (the zero-based integer index of the "
        "document) and facts (a list). Each fact must have exactly these keys: "
        "name, value, unit, period, entity, quote. "
        f"name must be one of: {_ALLOWED_HELP}. "
        "unit must be one of: %, $B, ratio, x. "
        "period must be one of: annual, quarterly, forward, or \"\". "
        "entity is the company ticker the fact is about. "
        "quote must be copied character-for-character from that same document "
        "as an exact substring, normally the whole sentence that states the "
        "fact. Do not paraphrase the quote. Do not add facts that are not "
        "stated in that document. Every document gets an entry, even if its "
        "facts list is empty."
    )
    parts = [f"[DOC {index}]\n{text}" for index, text in enumerate(texts)]
    user = (
        "\n\n".join(parts)
        + "\n\nExtract every numeric financial fact stated in each document. "
        "Return JSON only."
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _deepseek_batch_call(
    texts: list[str], timeout: int = 180,
) -> tuple[dict[int, list[Fact]], float, str]:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    body = {
        "model": DEEPSEEK_MODEL,
        "messages": _deepseek_batch_messages(texts),
        "temperature": 0.0,
        "max_tokens": DEEPSEEK_MAX_TOKENS,
        "reasoning": {"enabled": False},
    }
    request = urllib.request.Request(
        DEEPSEEK_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "HTTP-Referer": "https://orderguard.local",
            "X-Title": "OrderGuard T24",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    choice = (payload.get("choices") or [{}])[0]
    content = (choice.get("message") or {}).get("content")
    cost = float((payload.get("usage") or {}).get("cost", 0.0) or 0.0)
    error = ""
    if choice.get("finish_reason") == "length":
        error = "truncated"
    raw = str(content or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        data = None
        if start >= 0 and end > start:
            try:
                data = json.loads(raw[start:end + 1])
            except json.JSONDecodeError:
                data = None
    if not isinstance(data, dict) or not isinstance(data.get("documents"), list):
        return {}, cost, error or "json_parse_error"
    out: dict[int, list[Fact]] = {}
    for entry in data["documents"]:
        if not isinstance(entry, dict):
            continue
        try:
            index = int(entry.get("doc", -1))
        except (TypeError, ValueError):
            continue
        if index < 0 or index >= len(texts):
            continue
        out.setdefault(index, []).extend(
            _facts_from_items(entry.get("facts"), texts[index])
        )
    return out, cost, error


def deepseek_batch_call(
    texts: list[str], timeout: int = 180,
) -> tuple[dict[int, list[Fact]], float, str]:
    """Public wrapper used by the cache builder; validates per document."""
    return _deepseek_batch_call(texts, timeout=timeout)


def deepseek_extract(
    text: str, cache: JsonlCache | None = None, budget: "Budget | None" = None,
    retries: int = 3,
) -> list[Fact]:
    key = _key(DEEPSEEK_MODEL, text)
    if cache is not None:
        row = cache.get(key)
        if row is not None:
            if row.get("error"):
                return []
            return [Fact.from_dict(f) for f in row.get("facts") or []]
    if budget is not None:
        budget.check()
    last: Exception | None = None
    for attempt in range(retries):
        try:
            facts, cost, error = _deepseek_call(text)
            row = {
                "key": key,
                "model": DEEPSEEK_MODEL,
                "facts": [f.to_dict() for f in facts],
                "cost": cost,
                "error": error,
            }
            if cache is not None:
                cache.put(key, row)
            if budget is not None:
                budget.add(cost)
            return facts
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            break
        except Exception as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    row = {
        "key": key,
        "model": DEEPSEEK_MODEL,
        "facts": [],
        "cost": 0.0,
        "error": f"{type(last).__name__}: {str(last)[:200]}",
    }
    if cache is not None:
        cache.put(key, row)
    return []


def _decision_questions(cand: dict[str, Any], prefix: str) -> dict[str, dict[str, str]]:
    entity = cand.get("entity") or "the company"
    sentence = str(cand.get("sentence", ""))
    questions: dict[str, dict[str, str]] = {}
    for name in CANONICAL_NAMES:
        phrase = _NAME_SYNONYMS[name][0]
        questions[f"{prefix}_{name}"] = {
            "type": "noul",
            "instructions": (
                f'In the candidate sentence "{sentence}", is the number '
                f"{cand['token']} stated as {entity}'s {phrase}? Answer yes "
                "only if the sentence attributes this exact figure to that "
                "specific metric."
            ),
        }
    for period in ("annual", "quarterly", "forward"):
        questions[f"{prefix}_period_{period}"] = {
            "type": "noul",
            "instructions": (
                f'In the candidate sentence "{sentence}", is the number '
                f"{cand['token']} explicitly stated as a {period} figure? "
                f"Answer yes only if the sentence itself says so; do not infer "
                "a period that the sentence does not state."
            ),
        }
    return questions


def _decision_period(answers: dict[str, Any], prefix: str) -> str:
    best = ""
    best_prob = -1.0
    for period in ("annual", "quarterly", "forward"):
        entry = answers.get(f"{prefix}_period_{period}") or {}
        value = entry.get("noul")
        try:
            prob = float(value)
        except (TypeError, ValueError):
            continue
        if prob > best_prob:
            best_prob = prob
            best = period
    return best if best_prob >= _ACCEPTED_THRESHOLD else ""


def _decision_call(
    text: str, candidates: list[dict[str, Any]], timeout: int = 90,
    model: str = DECISION_MODEL,
) -> tuple[list[Fact], float, str]:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    questions: dict[str, dict[str, str]] = {}
    for index, cand in enumerate(candidates):
        questions.update(_decision_questions(cand, f"c{index}"))
    state_candidates = [
        {
            "index": index,
            "sentence": cand.get("sentence", ""),
            "number": cand.get("token", ""),
            "entity": cand.get("entity", ""),
        }
        for index, cand in enumerate(candidates)
    ]
    body = {
        "model": model,
        "state": {"document": str(text), "candidates": state_candidates},
        "questions": questions,
    }
    request = urllib.request.Request(
        DECISION_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "og-s1-t24",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    cost = float((payload.get("usage") or {}).get("cost", 0.0) or 0.0)
    answers = payload.get("answers") or {}
    facts: list[Fact] = []
    for index, cand in enumerate(candidates):
        best_name = ""
        best_prob = -1.0
        for name in CANONICAL_NAMES:
            entry = answers.get(f"c{index}_{name}") or {}
            value = entry.get("noul")
            try:
                prob = float(value)
            except (TypeError, ValueError):
                continue
            if prob > best_prob:
                best_prob = prob
                best_name = name
        if best_name and best_prob >= _ACCEPTED_THRESHOLD:
            fact = _finish_candidate(cand, best_name)
            if fact is not None:
                fact.period = _decision_period(answers, f"c{index}")
                facts.append(fact)
    valid, _ = validate_facts(text, facts)
    return valid, cost, ""


def _decision_batch_call(
    texts: list[str], timeout: int = 180, model: str = DECISION_MODEL,
) -> tuple[dict[int, list[Fact]], float, str]:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    per_doc = [number_candidates(text) for text in texts]
    questions: dict[str, dict[str, str]] = {}
    state: list[dict[str, Any]] = []
    for doc_index, candidates in enumerate(per_doc):
        for cand_index, cand in enumerate(candidates):
            entity = cand.get("entity") or "the company"
            sentence = str(cand.get("sentence", ""))
            state.append(
                {
                    "doc": doc_index,
                    "index": cand_index,
                    "sentence": sentence,
                    "number": cand.get("token", ""),
                    "entity": cand.get("entity", ""),
                }
            )
            for name in CANONICAL_NAMES:
                phrase = _NAME_SYNONYMS[name][0]
                questions[f"d{doc_index}c{cand_index}_{name}"] = {
                    "type": "noul",
                    "instructions": (
                        f'In the candidate sentence "{sentence}", is the number '
                        f"{cand['token']} stated as {entity}'s {phrase}? Answer "
                        "yes only if the sentence attributes this exact figure "
                        "to that specific metric."
                    ),
                }
            for period in ("annual", "quarterly", "forward"):
                questions[f"d{doc_index}c{cand_index}_period_{period}"] = {
                    "type": "noul",
                    "instructions": (
                        f'In the candidate sentence "{sentence}", is the number '
                        f"{cand['token']} explicitly stated as a {period} figure? "
                        "Answer yes only if the sentence itself says so; do not "
                        "infer a period that the sentence does not state."
                    ),
                }
    if not questions:
        return {index: [] for index in range(len(texts))}, 0.0, ""
    body = {
        "model": model,
        "state": {"documents": [str(t) for t in texts], "candidates": state},
        "questions": questions,
    }
    request = urllib.request.Request(
        DECISION_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "og-s1-t24",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    cost = float((payload.get("usage") or {}).get("cost", 0.0) or 0.0)
    answers = payload.get("answers") or {}
    out: dict[int, list[Fact]] = {index: [] for index in range(len(texts))}
    for doc_index, candidates in enumerate(per_doc):
        for cand_index, cand in enumerate(candidates):
            best_name = ""
            best_prob = -1.0
            for name in CANONICAL_NAMES:
                entry = answers.get(f"d{doc_index}c{cand_index}_{name}") or {}
                value = entry.get("noul")
                try:
                    prob = float(value)
                except (TypeError, ValueError):
                    continue
                if prob > best_prob:
                    best_prob = prob
                    best_name = name
            if best_name and best_prob >= _ACCEPTED_THRESHOLD:
                fact = _finish_candidate(cand, best_name)
                if fact is not None:
                    fact.period = _decision_period(
                        answers, f"d{doc_index}c{cand_index}"
                    )
                    out[doc_index].append(fact)
        valid, _ = validate_facts(texts[doc_index], out[doc_index])
        out[doc_index] = valid
    return out, cost, ""


def decision_batch_call(
    texts: list[str], timeout: int = 180, model: str = DECISION_MODEL,
) -> tuple[dict[int, list[Fact]], float, str]:
    """Public wrapper used by the cache builder; validates per document."""
    return _decision_batch_call(texts, timeout=timeout, model=model)


def decision_free_batch_call(
    texts: list[str], timeout: int = 180,
) -> tuple[dict[int, list[Fact]], float, str]:
    return _decision_batch_call(texts, timeout=timeout, model=DECISION_FREE_MODEL)


def decision_extract(
    text: str, cache: JsonlCache | None = None, budget: "Budget | None" = None,
    retries: int = 3, model: str = DECISION_MODEL,
) -> list[Fact]:
    key = _key(model, text)
    if cache is not None:
        row = cache.get(key)
        if row is not None:
            if row.get("error"):
                return []
            return [Fact.from_dict(f) for f in row.get("facts") or []]
    candidates = number_candidates(text)
    if not candidates:
        row = {
            "key": key, "model": model, "facts": [],
            "cost": 0.0, "error": "",
        }
        if cache is not None:
            cache.put(key, row)
        return []
    if budget is not None:
        budget.check()
    last: Exception | None = None
    for attempt in range(retries):
        try:
            facts, cost, error = _decision_call(text, candidates, model=model)
            row = {
                "key": key,
                "model": model,
                "facts": [f.to_dict() for f in facts],
                "cost": cost,
                "error": error,
            }
            if cache is not None:
                cache.put(key, row)
            if budget is not None:
                budget.add(cost)
            return facts
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            break
        except Exception as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    row = {
        "key": key,
        "model": model,
        "facts": [],
        "cost": 0.0,
        "error": f"{type(last).__name__}: {str(last)[:200]}",
    }
    if cache is not None:
        cache.put(key, row)
    return []


class Budget:
    def __init__(self, cap: float, spent: float = 0.0) -> None:
        self.cap = float(cap)
        self.spent = float(spent)
        self._lock = threading.Lock()

    def add(self, cost: float) -> None:
        with self._lock:
            self.spent += float(cost or 0.0)

    def check(self) -> None:
        with self._lock:
            if self.spent >= self.cap:
                raise RuntimeError(
                    f"API spend cap reached: {self.spent:.4f} >= {self.cap:.2f}"
                )


def decision_free_extract(
    text: str, cache: JsonlCache | None = None, budget: "Budget | None" = None,
    retries: int = 3,
) -> list[Fact]:
    return decision_extract(
        text, cache=cache, budget=budget, retries=retries,
        model=DECISION_FREE_MODEL,
    )


_EXTRACTORS = {
    "rule": rule_extract,
    "deepseek": deepseek_extract,
    "decision": decision_extract,
    "decision_free": decision_free_extract,
}


def _document_text(document: Any) -> str:
    if isinstance(document, str):
        return document
    if isinstance(document, dict):
        return str(document.get("text", "") or "")
    return str(getattr(document, "text", "") or "")


def extract(
    document: Any,
    extractor: str = "rule",
    cache: JsonlCache | None = None,
    budget: Budget | None = None,
) -> list[Fact]:
    if extractor not in _EXTRACTORS:
        raise ValueError(f"unknown extractor {extractor!r}")
    text = _document_text(document)
    function = _EXTRACTORS[extractor]
    if extractor == "rule":
        return function(text)
    return function(text, cache=cache, budget=budget)


def extract_many(
    texts: Iterable[str],
    extractor: str,
    cache: JsonlCache | None = None,
    budget: Budget | None = None,
    workers: int = WORKERS,
    progress: bool = False,
) -> dict[str, list[Fact]]:
    unique = list(dict.fromkeys(str(t) for t in texts))
    if extractor == "rule":
        return {text: rule_extract(text) for text in unique}
    if extractor == "deepseek":
        model = DEEPSEEK_MODEL
    elif extractor == "decision":
        model = DECISION_MODEL
    elif extractor == "decision_free":
        model = DECISION_FREE_MODEL
    else:
        raise ValueError(f"unknown extractor {extractor!r}")
    missing = [text for text in unique if cache is None or not cache.has(_key(model, text))]
    done: dict[str, list[Fact]] = {}
    for text in unique:
        if text not in missing:
            facts = extract(text, extractor=extractor, cache=cache, budget=None)
            done[text] = facts
    started = time.perf_counter()
    lock = threading.Lock()
    finished = 0

    def work(text: str) -> None:
        nonlocal finished
        facts = extract(text, extractor=extractor, cache=cache, budget=budget)
        with lock:
            done[text] = facts
            finished += 1
            if progress and finished % 100 == 0:
                elapsed = time.perf_counter() - started
                print(
                    f"  {extractor}: {finished}/{len(missing)} "
                    f"in {elapsed:.1f}s",
                    flush=True,
                )

    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        list(pool.map(work, missing))
    return {text: done.get(text, []) for text in unique}
