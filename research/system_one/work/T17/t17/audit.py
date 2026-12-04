"""Evidence-grounding audit for the public-data adapters.

The round-3 adapters had two label-correctness defects that a structural
validator cannot see: FinQA dropped ``post_text`` and Snorkel cut tool output at
6,000 characters, so some ``supported=1`` cases cited a document that did not
contain the evidence the claim needed.  This module recomputes those checks
from the SHA-pinned caps on every build.  ``build_all`` writes the result to
``summary.json`` and ``report`` renders the counts, so no number here is typed
by hand.
"""

from __future__ import annotations

from typing import Any

from .adapters import (
    ADAPTERS,
    _load,
    _snorkel_tool_text,
    finqa_gold_missing,
    finqa_program_missing,
    finqa_source_text,
)

_REMAINING_CAPS = {
    "vitaminc": ("evidence", 6000),
    "agentdojo": ("injections", 6000),
    "llm_aggrefact": ("doc", 6000),
}


def finqa_audit() -> dict[str, Any]:
    rows = _load("finqa_cap.json") or []
    pairs = ADAPTERS["finqa"]()
    cases = 0
    checked = 0
    missing: list[dict[str, Any]] = []
    program_missing: list[dict[str, Any]] = []
    max_chars = 0
    for case, label in pairs:
        cases += 1
        if label.get("question_targets", {}).get("supported") != 1:
            continue
        index = int(case.case_id.split(":", 1)[1].split("-", 1)[0])
        row = rows[index]
        source_text = case.claims[0].source_text or ""
        checked += 1
        max_chars = max(max_chars, len(source_text))
        miss = finqa_gold_missing(row, source_text)
        if miss:
            missing.append({"index": index, "missing": miss})
        prog_miss = finqa_program_missing(row, source_text)
        if prog_miss:
            program_missing.append({"index": index, "missing": prog_miss})

    pre_table_missing = 0
    pre_table_program_missing = 0
    for row in rows:
        qa = row.get("qa") or {}
        if not qa.get("question") or not qa.get("answer"):
            continue
        pre_table_text = finqa_source_text(row, include_post=False)
        if finqa_gold_missing(row, pre_table_text):
            pre_table_missing += 1
        if finqa_program_missing(row, pre_table_text):
            pre_table_program_missing += 1

    return {
        "capped_rows": len(rows),
        "cases": cases,
        "checked": checked,
        "supported_1": checked,
        "gold_missing": len(missing),
        "gold_missing_rows": missing,
        "gold_grounded": checked - len(missing),
        "program_literals_missing": len(program_missing),
        "program_literals_missing_rows": program_missing,
        "pre_table_only_missing": pre_table_missing,
        "pre_table_only_program_missing": pre_table_program_missing,
        "max_source_chars": max_chars,
        "doc_cap_chars": None,
        "truncated_rows": 0,
    }


def snorkel_audit() -> dict[str, Any]:
    rows = _load("snorkel_cap.json") or []
    pairs = ADAPTERS["snorkel"]()
    checked = 0
    supported = 0
    truncated = 0
    over_6000 = 0
    max_chars = 0
    for case, label in pairs:
        index = int(case.case_id.split(":", 1)[1].split("-", 1)[0])
        full_text = _snorkel_tool_text(rows[index].get("trace"))
        doc_text = case.claims[0].source_text or ""
        checked += 1
        if label.get("question_targets", {}).get("supported") == 1:
            supported += 1
        if doc_text != full_text:
            truncated += 1
        max_chars = max(max_chars, len(full_text))
        if len(full_text) > 6000:
            over_6000 += 1
    return {
        "capped_rows": len(rows),
        "checked": checked,
        "supported_1": supported,
        "fully_included": checked - truncated,
        "truncated_rows": truncated,
        "tool_text_cap_chars": None,
        "old_cap_chars": 6000,
        "rows_over_old_cap": over_6000,
        "max_tool_chars": max_chars,
    }


def remaining_caps() -> dict[str, Any]:
    """Rows whose evidence exceeds a cap that still exists in adapters.py."""
    out: dict[str, Any] = {}
    for source, (field, cap) in _REMAINING_CAPS.items():
        if source == "vitaminc":
            rows = _load("vitaminc_cap.json") or []
            lengths = [len(str(r.get(field) or "")) for r in rows]
        elif source == "agentdojo":
            rows = _load("agentdojo_cap.json") or []
            lengths = []
            for r in rows:
                data = r.get("data") or {}
                injections = data.get("injections") or {}
                lengths.append(len("\n".join(str(v) for v in injections.values() if v)))
        else:
            rows = _load("llm_aggrefact_cap.json") or []
            lengths = [len(str(r.get(field) or "")) for r in rows]
        out[source] = {
            "cap_chars": cap,
            "rows": len(rows),
            "rows_over_cap": sum(1 for n in lengths if n > cap),
            "max_chars": max(lengths) if lengths else 0,
        }
    return out


def evidence_audit() -> dict[str, Any]:
    return {
        "finqa": finqa_audit(),
        "snorkel": snorkel_audit(),
        "remaining_caps": remaining_caps(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(evidence_audit(), indent=1))
