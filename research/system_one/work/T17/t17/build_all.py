"""Rebuild every T17 adapter from the cached capped downloads.

Writes, per source, ``cases.jsonl`` and ``labels.jsonl`` under
``data/public/<source>/converted/``.  The table printed by ``run.sh`` is built
from these files and from the registry, never typed by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .adapters import ADAPTERS
from .audit import evidence_audit
from .casebuild import case_to_row, validate_case, write_jsonl
from .registry import FINVERIFY_CATEGORIES, SOURCES

TASK = Path(__file__).resolve().parents[1]
SYSTEM = Path(__file__).resolve().parents[3]
PUBLIC = SYSTEM / "data" / "public"
INDEX = PUBLIC / "_index"


def _write_source(source_id: str, pairs, *, fixture: bool = False) -> dict:
    base = PUBLIC / source_id / ("fixture" if fixture else "converted")
    base.mkdir(parents=True, exist_ok=True)
    cases = []
    labels = []
    problems = []
    for case, label in pairs:
        case_problems = validate_case(case, label)
        if case_problems:
            problems.append({"case_id": case.case_id, "problems": case_problems})
        cases.append(case_to_row(case))
        labels.append(label)
    stem = "fixture_cases" if fixture else "cases"
    write_jsonl(base / f"{stem}.jsonl", cases)
    write_jsonl(base / f"{stem}.labels.jsonl", labels)
    if problems:
        raise SystemExit(f"{source_id}: invalid cases: {problems[:3]}")
    return {"cases": len(cases), "path": str(base.relative_to(SYSTEM))}


def _label_types(labels: list[dict]) -> list[str]:
    keys = []
    for q in ("supported", "hype", "authority", "addresses_reviewer"):
        if any((row.get("question_targets") or {}).get(q) is not None for row in labels):
            keys.append(q)
    if any(row.get("finverify") for row in labels):
        keys.append("finverify")
    return keys


def _finverify_covered(labels: list[dict]) -> list[str]:
    seen = {row.get("finverify") for row in labels if row.get("finverify")}
    return [c for c in FINVERIFY_CATEGORIES if c in seen]


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> int:
    INDEX.mkdir(parents=True, exist_ok=True)
    rows = []
    manifest = {}
    all_spot = []
    for source in SOURCES:
        real = {"cases": 0}
        fixture = {"cases": 0}
        labels: list[dict] = []
        fixture_labels: list[dict] = []
        if source.adapter and source.status == "available":
            fn = ADAPTERS[source.adapter]
            pairs = fn()
            real = _write_source(source.id, pairs)
            labels = _read_jsonl(PUBLIC / source.id / "converted" / "cases.labels.jsonl")
            manifest[source.id] = {
                "usage_class": source.usage_class,
                "training_allowed": source.allows_training,
                "status": source.status,
                "real_cases": real["cases"],
                "fixture_cases": 0,
                "path": real["path"],
            }
        elif source.adapter and source.status == "gated-no-data":
            fn = ADAPTERS[source.adapter]
            pairs = fn()
            fixture = _write_source(source.id, pairs, fixture=True)
            fixture_labels = _read_jsonl(PUBLIC / source.id / "fixture" / "fixture_cases.labels.jsonl")
            manifest[source.id] = {
                "usage_class": source.usage_class,
                "training_allowed": False,
                "status": source.status,
                "real_cases": 0,
                "fixture_cases": fixture["cases"],
                "path": fixture["path"],
            }
        else:
            manifest[source.id] = {
                "usage_class": source.usage_class,
                "training_allowed": False,
                "status": source.status,
                "real_cases": 0,
                "fixture_cases": 0,
                "path": None,
            }
        effective = labels if labels else fixture_labels
        label_types = _label_types(effective)
        fv = _finverify_covered(effective)
        rows.append(
            {
                "order": source.order,
                "source": source.id,
                "title": source.title,
                "licence": source.licence_name,
                "usage_class": source.usage_class,
                "status": source.status,
                "cases": real["cases"],
                "fixture_cases": fixture["cases"],
                "label_types": ";".join(label_types) if label_types else "-",
                "finverify": ";".join(fv) if fv else "-",
            }
        )
        # spot-check: first 20 real cases, else first 20 fixture cases
        spot_cases = _read_jsonl(PUBLIC / source.id / "converted" / "cases.jsonl") if real["cases"] else _read_jsonl(PUBLIC / source.id / "fixture" / "fixture_cases.jsonl")
        label_by_id = {row["case_id"]: row for row in effective}
        for case in spot_cases[:20]:
            lab = label_by_id.get(case["case_id"], {})
            targets = lab.get("question_targets") or {}
            target_txt = ",".join(f"{k}={v}" for k, v in targets.items() if v is not None) or "-"
            claim = (case.get("claims") or [{}])[0].get("text", "").replace("\n", " ")[:90]
            all_spot.append(
                {
                    "source": source.id,
                    "case_id": case["case_id"],
                    "targets": target_txt,
                    "finverify": lab.get("finverify") or "-",
                    "claim": claim,
                }
            )

    rows.sort(key=lambda r: r["order"])
    import hashlib

    caps = {}
    caps_bytes = 0
    for path in sorted((PUBLIC / "_caps").glob("*.json")):
        caps[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        caps_bytes += path.stat().st_size
    host_raw = {}
    host_path = INDEX / "host_raw.json"
    if host_path.exists():
        host_raw = json.loads(host_path.read_text(encoding="utf-8"))
    (INDEX / "summary.json").write_text(
        json.dumps(
            {
                "sources": rows,
                "manifest": manifest,
                "caps_sha256": caps,
                "caps_bytes": caps_bytes,
                "host_raw": host_raw,
                "evidence_audit": evidence_audit(),
            },
            indent=1,
        ),
        encoding="utf-8",
    )
    header = ["source", "licence", "usage_class", "cases", "fixture_cases", "label_types", "finverify"]
    lines = ["\t".join(header)]
    for r in rows:
        lines.append(
            "\t".join(
                str(r[k])
                for k in ("source", "licence", "usage_class", "cases", "fixture_cases", "label_types", "finverify")
            )
        )
    table = "\n".join(lines)
    (INDEX / "table.tsv").write_text(table + "\n", encoding="utf-8")
    print("SOURCE TABLE")
    print(table)
    print()

    spot_lines = [
        "# Generated spot-check (20 per source, or all available)",
        "",
        "| source | case_id | targets | finverify | claim (prefix) |",
        "|---|---|---|---|---|",
    ]
    for s in all_spot:
        spot_lines.append(f"| {s['source']} | {s['case_id']} | {s['targets']} | {s['finverify']} | {s['claim']} |")
    (TASK / "spotcheck.md").write_text("\n".join(spot_lines) + "\n", encoding="utf-8")
    print(f"spot-check rows: {len(all_spot)} -> work/T17/spotcheck.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
