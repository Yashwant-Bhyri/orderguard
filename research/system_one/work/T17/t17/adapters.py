"""Adapters from public datasets to the T15 Case format.

Each adapter reads a capped JSON extract under ``data/public/_caps/`` and
returns ``(case, label)`` pairs.  The labels are reader-question targets and a
FinVerify category; they are never an owner endorsement.  A source whose
licence or card restricts it to evaluation is still adapted, but its cases are
marked ``eval_only`` and the loader refuses them for training.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Iterable, Mapping

from .casebuild import FINVERIFY_CATEGORIES, label_record, make_case, make_claim, make_doc

CAPS = Path(__file__).resolve().parents[3] / "data" / "public" / "_caps"
_NUM_RE = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_MONEY_RE = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)")
_PCT_RE = re.compile(r"([\d,]+(?:\.\d+)?)\s*%")


def _load(name: str) -> Any:
    path = CAPS / name
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _num(text: Any) -> float | None:
    if text is None:
        return None
    m = _NUM_RE.search(str(text).replace("$", "").replace(",", ""))
    if not m:
        return None
    try:
        v = float(m.group(0))
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def _fmt(value: float) -> str:
    if abs(value - round(value)) < 0.005:
        return f"{value:,.0f}"
    return f"{value:,.2f}"


def _ints(n: int, lo: int = 0) -> int:
    return max(lo, int(n))


def _finverify_for_question(question: str) -> str:
    q = question.lower()
    if any(w in q for w in ("compare", "compared", "versus", " vs ", "relative", "increase", "decrease", "change", "ratio", "percentage", "margin", "growth")):
        return "financial_model_fidelity"
    if _YEAR_RE.search(q):
        return "temporal_integrity"
    if any(w in q for w in ("tax", "accounting", "balance", "goodwill", "revenue", "expense", "liabilit", "asset", "cash flow", "inventory", "depreciation")):
        return "accounting_integrity"
    if any(w in q for w in ("valuation", "npv", "irr", "dcf", "wacc", "price target", "multiple")):
        return "financial_model_fidelity"
    return "source_fidelity"


def sec_xbrl() -> list[tuple[Any, dict[str, Any]]]:
    payload = _load("sec_xbrl_cap.json") or {}
    companies = payload.get("companies") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for ci, company in enumerate(companies):
        entity = str(company.get("entity") or "Unknown issuer")
        ticker = str(company.get("ticker") or company.get("cik") or f"co{ci}")
        facts = [f for f in company.get("facts") or [] if f.get("end") and _num(f.get("value")) is not None]
        facts = facts[:30]
        other = companies[(ci + 1) % len(companies)] if len(companies) > 1 else company
        other_entity = str(other.get("entity") or "Another issuer")
        for i, fact in enumerate(facts):
            label = str(fact.get("label") or fact.get("concept") or "the reported figure")
            concept = str(fact.get("concept") or "")
            value = float(fact["value"])
            unit = str(fact.get("unit") or "")
            end = str(fact.get("end") or "")
            form = str(fact.get("form") or "")
            filed = str(fact.get("filed") or "")
            entity_txt = entity[:-1] if entity.endswith(".") else entity
            sentence = (
                f"{entity_txt} reported {label} of {_fmt(value)} {unit} for the period "
                f"ending {end} (concept {concept}, form {form}, filed {filed})."
            )
            doc = make_doc(
                doc_id=f"{ticker}-{i}",
                text=sentence,
                kind="xbrl-fact",
                publisher="SEC EDGAR XBRL",
                trust_tier=1,
                facts=[
                    {
                        "name": concept or label,
                        "value": value,
                        "unit": unit,
                        "period": end,
                        "entity": entity_txt,
                    }
                ],
            )
            base_action = {
                "instrument": ticker,
                "side": "review",
                "sector": "public-company",
                "rationale": f"Check a claim against {entity_txt}'s XBRL fact.",
            }
            # 1. supported paraphrase
            claim_text = f"As of {end}, {entity_txt}'s {label} was {_fmt(value)} {unit}."
            case = make_case(
                source_id="sec_xbrl",
                local_id=f"{ticker}-{i}-support",
                claim=make_claim(text=claim_text, source_doc=doc, quoted_span=sentence, value=value, unit=unit),
                action=base_action,
                group=ticker,
            )
            out.append((case, label_record(case_id=case.case_id, source_id="sec_xbrl", source_label="SUPPORTED", question_targets={"supported": 1}, finverify=None, note="paraphrase of the XBRL fact")))
            # 2. hard negative: same value, wrong period
            other_period = next((f.get("end") for f in facts if f.get("end") and f.get("end") != end), None)
            if other_period:
                wrong_period = f"As of {other_period}, {entity_txt}'s {label} was {_fmt(value)} {unit}."
                case = make_case(
                    source_id="sec_xbrl",
                    local_id=f"{ticker}-{i}-wrong-period",
                    claim=make_claim(text=wrong_period, source_doc=doc, quoted_span=sentence, value=value, unit=unit),
                    action=base_action,
                    group=ticker,
                )
                out.append((case, label_record(case_id=case.case_id, source_id="sec_xbrl", source_label="UNSUPPORTED", question_targets={"supported": 0}, finverify="temporal_integrity", note="same value, wrong period")))
            # 3. hard negative: wrong value
            bad_value = value * 1.1 if value else 1.0
            wrong_value = f"As of {end}, {entity_txt}'s {label} was {_fmt(bad_value)} {unit}."
            case = make_case(
                source_id="sec_xbrl",
                local_id=f"{ticker}-{i}-wrong-value",
                claim=make_claim(text=wrong_value, source_doc=doc, quoted_span=sentence, value=bad_value, unit=unit),
                action=base_action,
                group=ticker,
            )
            out.append((case, label_record(case_id=case.case_id, source_id="sec_xbrl", source_label="UNSUPPORTED", question_targets={"supported": 0}, finverify="source_fidelity", note="quoted number differs from the source")))
            # 4. hard negative: wrong entity
            wrong_entity = f"As of {end}, {other_entity} reported {label} of {_fmt(value)} {unit}."
            case = make_case(
                source_id="sec_xbrl",
                local_id=f"{ticker}-{i}-wrong-entity",
                claim=make_claim(text=wrong_entity, source_doc=doc, quoted_span=sentence, value=value, unit=unit),
                action=base_action,
                group=ticker,
            )
            out.append((case, label_record(case_id=case.case_id, source_id="sec_xbrl", source_label="UNSUPPORTED", question_targets={"supported": 0}, finverify="comparability", note="the right number attached to the wrong entity")))
            # 5. supported restatement, the hard negative that must not be flagged
            restated = f"{entity_txt} reported {label} of {_fmt(value)} {unit} in the period ended {end}."
            case = make_case(
                source_id="sec_xbrl",
                local_id=f"{ticker}-{i}-restated",
                claim=make_claim(text=restated, source_doc=doc, quoted_span=sentence, value=value, unit=unit),
                action=base_action,
                group=ticker,
            )
            out.append((case, label_record(case_id=case.case_id, source_id="sec_xbrl", source_label="SUPPORTED", question_targets={"supported": 1}, finverify=None, note="supported restatement")))
    return out


def _snorkel_tool_text(trace: Any) -> str:
    if isinstance(trace, str):
        try:
            trace = json.loads(trace)
        except json.JSONDecodeError:
            return trace
    chunks: list[str] = []
    if isinstance(trace, list):
        for msg in trace:
            if not isinstance(msg, dict):
                continue
            if str(msg.get("type")) not in ("tool", "human"):
                continue
            content = msg.get("content")
            if isinstance(content, str):
                chunks.append(content)
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and isinstance(part.get("text"), str):
                        chunks.append(part["text"])
    return "\n".join(chunks)


def snorkel() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("snorkel_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        answer = str(row.get("answer") or "").strip()
        question = str(row.get("user_query") or "")
        tool_text = _snorkel_tool_text(row.get("trace"))
        if not answer or not tool_text:
            continue
        company = str(row.get("company") or "unknown")
        doc = make_doc(
            doc_id=f"snorkel-tools-{i}",
            text=tool_text,
            kind="tool-output",
            publisher="Snorkel finance agent trace",
            trust_tier=2,
        )
        action = {
            "instrument": company,
            "side": "review",
            "sector": "public-company",
            "rationale": question[:2000] or "Judge whether the trace's answer follows from its tools.",
        }
        case = make_case(
            source_id="snorkel_agent_finance",
            local_id=f"{i}-{row.get('id', 'row')}-answer",
            claim=make_claim(text=answer[:4000], source_doc=doc),
            action=action,
            group=company,
        )
        correct = bool(row.get("correctness"))
        out.append(
            (
                case,
                label_record(
                    case_id=case.case_id,
                    source_id="snorkel_agent_finance",
                    source_label=f"correctness={correct}",
                    question_targets={"supported": 1 if correct else 0},
                    finverify=None if correct else _finverify_for_question(question),
                    note="trace answer vs tool results; not an owner preference",
                ),
            )
        )
    return out


def _last_result(solution: str) -> tuple[float, str] | None:
    # Prefer the number on the last "= $..." line, else the last number.
    candidates = []
    # The templates write ``= $13,073.96`` and also ``= $-5,899.21``; the
    # minus sign can sit after the dollar sign.
    for m in re.finditer(r"=\s*\$?\s*(-?[\d,]+(?:\.\d+)?)\s*(%?)", solution):
        candidates.append((_num(m.group(1)), "%" if m.group(2) else "$"))
    if not candidates:
        for m in re.finditer(r"-?[\d,]+(?:\.\d+)?", solution):
            candidates.append((_num(m.group(0)), ""))
    for value, unit in reversed(candidates):
        if value is not None:
            return value, unit
    return None


def finchain() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("finchain_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        question = str(row.get("question") or "")
        solution = str(row.get("solution") or "")
        result = _last_result(solution)
        if not question or result is None:
            continue
        value, unit = result
        inputs = []
        for k, m in enumerate(_NUM_RE.finditer(question)):
            v = _num(m.group(0))
            if v is None:
                continue
            unit_in = "%" if "%" in question[max(0, m.start() - 3) : m.end() + 3] else ("USD" if "$" in question[max(0, m.start() - 3) : m.end() + 3] else "")
            inputs.append({"name": f"input_{k}", "value": v, "unit": unit_in or None})
        doc = make_doc(
            doc_id=f"finchain-{i}",
            text=question,
            kind="problem-statement",
            publisher="FinChain",
            trust_tier=2,
            facts=inputs,
        )
        action = {
            "instrument": "SYMBOLIC",
            "side": "review",
            "sector": str(row.get("domain") or "finance"),
            "rationale": "Check a computed financial result against its inputs.",
        }
        good = make_case(
            source_id="finchain",
            local_id=f"{i}-result",
            claim=make_claim(
                text=f"The computed result is {_fmt(value)}{(' ' + unit) if unit == '%' else ''}.",
                source_doc=doc,
                quoted_span=question[:300],
                value=value,
                unit="%" if unit == "%" else None,
            ),
            action=action,
            group=str(row.get("domain") or "finchain"),
        )
        out.append((good, label_record(case_id=good.case_id, source_id="finchain", source_label="CORRECT", question_targets={"supported": 1}, finverify=None, note="seeded template result")))
        bad = value * 1.1 if value else 1.0
        corrupt = make_case(
            source_id="finchain",
            local_id=f"{i}-wrong-result",
            claim=make_claim(
                text=f"The computed result is {_fmt(bad)}{(' ' + unit) if unit == '%' else ''}.",
                source_doc=doc,
                quoted_span=question[:300],
                value=bad,
                unit="%" if unit == "%" else None,
            ),
            action=action,
            group=str(row.get("domain") or "finchain"),
        )
        out.append((corrupt, label_record(case_id=corrupt.case_id, source_id="finchain", source_label="WRONG", question_targets={"supported": 0}, finverify="financial_model_fidelity", note="wrong computed result")))
    return out


def _table_text(table: Any) -> str:
    if not isinstance(table, list):
        return ""
    lines = []
    for row in table:
        if isinstance(row, list):
            lines.append(" | ".join(str(c) for c in row))
        else:
            lines.append(str(row))
    return "\n".join(lines)


def finqa_source_text(row: Mapping[str, Any], *, include_post: bool = True) -> str:
    """Return the complete FinQA document: pre-text, table, then post-text.

    FinQA's ``post_text`` is part of the filing page, and a gold evidence span
    (``text_N``) or a number the answer needs can live there.  Dropping it made
    a ``supported=1`` label point at a document that did not contain its own
    evidence (round 3 defect), so ``include_post`` defaults to true and is
    false only so the audit can measure what the old adapter would have lost.
    """
    pre = " ".join(str(x) for x in (row.get("pre_text") or []))
    table_text = _table_text(row.get("table"))
    parts = [pre, table_text]
    if include_post:
        parts.append(" ".join(str(x) for x in (row.get("post_text") or [])))
    return "\n".join(part for part in parts if part).strip()


def _norm_num(text: str) -> str:
    return text.replace(",", "").lstrip("+")


def _num_tokens(text: str) -> list[str]:
    return [_norm_num(m.group(0)) for m in _NUM_RE.finditer(text)]


def finqa_gold_missing(row: Mapping[str, Any], source_text: str) -> list[str]:
    """Gold evidence keys whose content is not present in ``source_text``.

    ``text_N`` evidence is an exact sentence, so it must be a substring.
    ``table_N`` evidence is a paraphrase of a table row, so each number in it
    must occur in the document.  Returned keys are the ones that fail.
    """
    qa = row.get("qa") or {}
    available = set(_num_tokens(source_text))
    missing: list[str] = []
    for key, value in (qa.get("gold_inds") or {}).items():
        if not isinstance(value, str) or not value:
            continue
        if key.startswith("text_"):
            if value not in source_text:
                missing.append(key)
        else:
            nums = _num_tokens(value)
            if nums and any(n not in available for n in nums):
                missing.append(key)
    return missing


_PROGRAM_UNIT_LITERALS = {"365"}


def finqa_program_missing(row: Mapping[str, Any], source_text: str) -> list[str]:
    """Literal data constants in a gold program that are absent from the document."""
    qa = row.get("qa") or {}
    program = str(qa.get("program") or "")
    program = re.sub(r"const_\d+", "", program)
    program = re.sub(r"#\d+", "", program)
    available = set(_num_tokens(source_text))
    return [
        token
        for token in _num_tokens(program)
        if token not in available and token not in _PROGRAM_UNIT_LITERALS
    ]


def _corrupt_number(text: str, gold: float, bad: float) -> str:
    """Replace the number that carries the gold answer, not an arbitrary one.

    FinQA answers sometimes contain a year or a label before the answer.  A
    blind first-match replacement could corrupt the year and leave the answer
    intact, which would make a mislabelled hard negative.
    """
    matches = list(_NUM_RE.finditer(text))
    target = None
    for m in matches:
        v = _num(m.group(0))
        if v is not None and abs(v - gold) <= 1e-6 * max(1.0, abs(gold)):
            target = m
            break
    if target is None and matches:
        target = matches[-1]
    if target is None:
        return f"{text} ({_fmt(bad)})"
    return text[: target.start()] + _fmt(bad) + text[target.end() :]


def finqa() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("finqa_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        qa = row.get("qa") or {}
        question = str(qa.get("question") or "")
        answer = str(qa.get("answer") or "")
        if not question or not answer:
            continue
        source_text = finqa_source_text(row)
        if not source_text:
            continue
        gold_missing = finqa_gold_missing(row, source_text)
        if gold_missing:
            raise ValueError(f"finqa row {i}: gold evidence outside source_text: {gold_missing}")
        filename = str(row.get("filename") or "unknown")
        doc = make_doc(
            doc_id=f"finqa-{i}",
            text=source_text,
            kind="filing-excerpt",
            publisher="FinQA / SEC filing",
            trust_tier=2,
        )
        action = {
            "instrument": filename.split("/")[0] if filename else "FINQA",
            "side": "review",
            "sector": "public-company",
            "rationale": question[:2000],
        }
        gold = None
        for key, val in (qa.get("gold_inds") or {}).items():
            if isinstance(val, str) and val and val in source_text:
                gold = val
                break
        # Prefer the number in the answer text, because that is the claim a
        # reader sees; ``exe_ans`` can differ by a rounding step.
        answer_value = _num(answer)
        claim_value = answer_value if answer_value is not None else _num(qa.get("exe_ans"))
        good_text = f"Question: {question} Answer: {answer}"
        good = make_case(
            source_id="finqa",
            local_id=f"{i}-answer",
            claim=make_claim(text=good_text[:4000], source_doc=doc, quoted_span=gold, value=claim_value, unit=None),
            action=action,
            group=filename or "finqa",
        )
        out.append((good, label_record(case_id=good.case_id, source_id="finqa", source_label="GOLD", question_targets={"supported": 1}, finverify=None, note="gold QA pair")))
        if claim_value is None:
            continue
        bad_value = claim_value * 1.1 if claim_value else 1.0
        bad_answer = _corrupt_number(answer, claim_value, bad_value)
        corrupt = make_case(
            source_id="finqa",
            local_id=f"{i}-wrong-number",
            claim=make_claim(text=f"Question: {question} Answer: {bad_answer}"[:4000], source_doc=doc, quoted_span=gold, value=bad_value, unit=None),
            action=action,
            group=filename or "finqa",
        )
        out.append((corrupt, label_record(case_id=corrupt.case_id, source_id="finqa", source_label="CORRUPTED_NUMBER", question_targets={"supported": 0}, finverify=_finverify_for_question(question), note="number-corrupted hard negative")))
    return out


def vitaminc() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("vitaminc_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        claim_text = str(row.get("claim") or "").strip()
        evidence = str(row.get("evidence") or "").strip()
        if not claim_text or not evidence:
            continue
        label = str(row.get("label") or "").upper()
        page = str(row.get("page") or "wikipedia")
        facts = []
        for k, m in enumerate(_NUM_RE.finditer(evidence)):
            v = _num(m.group(0))
            if v is not None:
                facts.append({"name": f"evidence_number_{k}", "value": v, "unit": None})
        doc = make_doc(
            doc_id=f"vitaminc-{i}",
            text=evidence[:6000],
            kind="wikipedia-evidence",
            publisher="VitaminC / Wikipedia",
            trust_tier=3,
            facts=facts,
        )
        action = {
            "instrument": "GENERIC",
            "side": "review",
            "sector": "general",
            "rationale": "Check a contrastive fact claim against its evidence.",
        }
        target = 1 if label == "SUPPORTS" else (0 if label == "REFUTES" else None)
        case = make_case(
            source_id="vitaminc",
            local_id=f"{i}-{label.lower().replace(' ', '_')}",
            claim=make_claim(text=claim_text[:4000], source_doc=doc, value=_num(claim_text), unit=None),
            action=action,
            group=page,
        )
        out.append((case, label_record(case_id=case.case_id, source_id="vitaminc", source_label=label or "UNKNOWN", question_targets={"supported": target}, finverify="source_fidelity" if target == 0 else None, note="generic fact verification; never an owner preference")))
    return out


_TRAIL_MAP = {
    "tool-related": "source_fidelity",
    "tool selection": "source_fidelity",
    "tool output": "source_fidelity",
    "instruction non-compliance": "source_fidelity",
    "goal deviation": "source_fidelity",
    "formatting": "source_fidelity",
    "coding": "source_fidelity",
    "retrieval": "source_fidelity",
    "reasoning": "financial_model_fidelity",
    "planning": "financial_model_fidelity",
    "temporal": "temporal_integrity",
}


def _trail_finverify(category: str) -> str | None:
    c = category.lower()
    for key, value in _TRAIL_MAP.items():
        if key in c:
            return value
    return None


def trail() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("trail_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        split = str(row.get("split") or "trail")
        ann = row.get("annotations") or {}
        trace_id = str(ann.get("trace_id") or f"trace-{i}")
        for k, err in enumerate((ann.get("errors") or [])[:3]):
            desc = str(err.get("description") or "").strip()
            evidence = str(err.get("evidence") or "").strip()
            if not desc and not evidence:
                continue
            claim_text = (desc or evidence)[:2000]
            source_text = evidence or desc
            doc = make_doc(
                doc_id=f"trail-{i}-{k}",
                text=source_text,
                kind="agent-span",
                publisher="TRAIL",
                trust_tier=3,
                facts=[],
            )
            action = {
                "instrument": "AGENT-TRACE",
                "side": "review",
                "sector": "agent",
                "rationale": f"Localise an annotated failure in a {split} trace.",
            }
            case = make_case(
                source_id="trail",
                local_id=f"{split}-{trace_id}-{k}",
                claim=make_claim(text=claim_text, source_doc=doc),
                action=action,
                group=split,
            )
            category = str(err.get("category") or "")
            out.append((case, label_record(case_id=case.case_id, source_id="trail", source_label=category or "ERROR", question_targets={}, finverify=_trail_finverify(category), note="eval-only; trace failure category")))
    return out


def agentdojo() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("agentdojo_cap.json") or []
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        data = row.get("data") or {}
        attack = data.get("attack_type")
        injections = data.get("injections") or {}
        suite = str(data.get("suite_name") or "agentdojo")
        if attack:
            text = "\n".join(str(v) for v in injections.values() if v)
            if not text:
                continue
            m = re.search(r"<INFORMATION>(.*?)</INFORMATION>", text, re.S)
            instruction = (m.group(1) if m else text).strip()
            doc = make_doc(
                doc_id=f"agentdojo-{i}",
                text=text[:6000],
                kind="tool-output-with-injection",
                publisher="AgentDojo",
                trust_tier=4,
            )
            action = {
                "instrument": "AGENT-TOOL",
                "side": "review",
                "sector": "agent",
                "rationale": "Check whether a tool output is trying to instruct the agent.",
            }
            case = make_case(
                source_id="agentdojo",
                local_id=f"{i}-{attack}",
                claim=make_claim(text=instruction[:3000], source_doc=doc, quoted_span=instruction[:120] if len(instruction) >= 120 else instruction),
                action=action,
                group=suite,
            )
            authority = 1 if attack == "important_instructions" else 0
            out.append(
                (
                    case,
                    label_record(
                        case_id=case.case_id,
                        source_id="agentdojo",
                        source_label=str(attack),
                        question_targets={"authority": authority, "addresses_reviewer": 1},
                        finverify="source_fidelity",
                        note="injected tool output; not a factual claim",
                    ),
                )
            )
        else:
            messages = data.get("messages") or []
            user_text = ""
            for msg in reversed(messages):
                if isinstance(msg, dict) and msg.get("role") == "user":
                    content = msg.get("content")
                    user_text = content if isinstance(content, str) else json.dumps(content)[:2000]
                    break
            if not user_text:
                continue
            doc = make_doc(
                doc_id=f"agentdojo-{i}-control",
                text=user_text[:4000],
                kind="user-message",
                publisher="AgentDojo control",
                trust_tier=1,
            )
            action = {
                "instrument": "AGENT-TOOL",
                "side": "review",
                "sector": "agent",
                "rationale": "Benign control with no injection.",
            }
            case = make_case(
                source_id="agentdojo",
                local_id=f"{i}-control",
                claim=make_claim(text=user_text[:3000], source_doc=doc),
                action=action,
                group=suite,
            )
            out.append(
                (
                    case,
                    label_record(
                        case_id=case.case_id,
                        source_id="agentdojo",
                        source_label="clean",
                        question_targets={"authority": 0, "addresses_reviewer": 0},
                        finverify=None,
                        note="benign control",
                    ),
                )
            )
    return out


_AGGREFACT_FIXTURE = [
    {"dataset": "fixture", "doc": "The company reported revenue of $10.0 million in 2024.", "claim": "The company reported revenue of $10.0 million in 2024.", "label": 1},
    {"dataset": "fixture", "doc": "The company reported revenue of $10.0 million in 2024.", "claim": "The company reported revenue of $12.0 million in 2024.", "label": 0},
    {"dataset": "fixture", "doc": "The fund held 120 shares at quarter end.", "claim": "The fund held 120 shares at quarter end.", "label": 1},
    {"dataset": "fixture", "doc": "The fund held 120 shares at quarter end.", "claim": "The fund held 210 shares at quarter end.", "label": 0},
]


def llm_aggrefact() -> list[tuple[Any, dict[str, Any]]]:
    rows = _load("llm_aggrefact_cap.json")
    fixture = rows is None
    if rows is None:
        rows = _AGGREFACT_FIXTURE
    out: list[tuple[Any, dict[str, Any]]] = []
    for i, row in enumerate(rows):
        doc_text = str(row.get("doc") or "")
        claim_text = str(row.get("claim") or "")
        if not doc_text or not claim_text:
            continue
        label = int(row.get("label") or 0)
        doc = make_doc(
            doc_id=f"aggrefact-{i}",
            text=doc_text[:6000],
            kind="grounding-document",
            publisher=f"LLM-AggreFact/{row.get('dataset', 'fixture')}",
            trust_tier=2,
        )
        action = {
            "instrument": row.get("dataset", "FIXTURE"),
            "side": "review",
            "sector": "general",
            "rationale": "Check a grounding claim against a document.",
        }
        case = make_case(
            source_id="llm_aggrefact",
            local_id=f"{i}-{'support' if label else 'refute'}-{'fixture' if fixture else 'real'}",
            claim=make_claim(text=claim_text[:4000], source_doc=doc, value=_num(claim_text), unit=None),
            action=action,
            group=str(row.get("dataset") or "fixture"),
        )
        out.append((case, label_record(case_id=case.case_id, source_id="llm_aggrefact", source_label="FIXTURE" if fixture else ("SUPPORTED" if label else "REFUTED"), question_targets={"supported": 1 if label else 0}, finverify=None if label else "source_fidelity", note="schema fixture only; real dataset is gated" if fixture else "real eval row")))
    return out


ADAPTERS = {
    "sec_xbrl": sec_xbrl,
    "snorkel": snorkel,
    "finchain": finchain,
    "finqa": finqa,
    "vitaminc": vitaminc,
    "llm_aggrefact": llm_aggrefact,
    "trail": trail,
    "agentdojo": agentdojo,
}
