#!/usr/bin/env python3
"""Generate every numeric table in REPORT.md from the frozen pair cache."""

from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[1]
sys.path.insert(0, str(ROOT))
from work.T19 import pairlib as pl  # noqa: E402

PAIRS_GZ = TASK / "cache" / "pairs.jsonl.gz"
REPORT = TASK / "REPORT.md"
NUMBERS = TASK / "numbers.md"
BEGIN = "<!-- BEGIN GENERATED NUMBERS -->"
END = "<!-- END GENERATED NUMBERS -->"


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def load() -> tuple[list[dict], dict]:
    with gzip.open(PAIRS_GZ, "rt", encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    meta = next((row for row in rows if row.get("type") == "meta"), {})
    pairs = [row for row in rows if row.get("type") == "pair"]
    return pairs, meta


def build() -> str:
    pairs, meta = load()
    n = len(pairs)
    factor_counts = Counter(row["factor"] for row in pairs)
    invariance = sum(factor_counts[f] for f in pl.INVARIANCE_FACTORS)
    teacher = sum(
        1 for row in pairs if str(row["variant_label"]["provenance"]).startswith("teacher")
    )
    formal = [row for row in pairs if row["variant_label"]["truth_type"] == "formal"]
    formal_code = sum(
        1 for row in formal if str(row["variant_label"]["provenance"]).startswith("code:")
    )
    checks = [
        ("pairs", n, ">= 3000", n >= 3000),
        ("factors present", len([f for f in pl.FACTORS if factor_counts[f] > 0]), f"= {len(pl.FACTORS)}", all(factor_counts[f] > 0 for f in pl.FACTORS)),
        ("invariance share", f"{invariance / n:.3f}", ">= 0.200", invariance / n >= 0.20),
        ("teacher-labelled share", f"{teacher / n:.3f}", "<= 0.250", teacher / n <= 0.25),
        ("formal labels", len(formal), "all code-derived", formal_code == len(formal)),
    ]
    lines = ["### Pass bar", "", "| check | value | requirement | met |", "|---|---:|---|:---:|"]
    for name, value, requirement, ok in checks:
        lines.append(f"| {name} | {value} | {requirement} | {'yes' if ok else 'NO'} |")

    lines += [
        "",
        "### Pairs per factor, difficulty survival and Wilson 95% CI",
        "",
        "A pair survives the difficulty filter when the reader gets the variant wrong or is unsure "
        "(reader risk in [0.2, 0.8]). That is the brief's whole keep-rule: confident-right pairs are "
        "not selected, and reader sensitivity is recorded for audit but does not admit a pair. "
        "Survival is over generated candidates.",
        "",
        "| factor | attempted | survived | survival | 95% CI | selected |",
        "|---|---:|---:|---:|---|---:|",
    ]
    att = meta.get("candidate_counts", {})
    sur = meta.get("survivor_counts", {})
    for factor in pl.FACTORS:
        a = int(att.get(factor, 0))
        s = int(sur.get(factor, 0))
        lo, hi = wilson(s, a)
        rate = s / a if a else 0.0
        lines.append(
            f"| {factor} | {a} | {s} | {rate:.3f} | [{lo:.3f}, {hi:.3f}] | {factor_counts[factor]} |"
        )

    finverify = Counter(row["variant_label"]["finverify"] for row in pairs)
    lines += ["", "### Pairs per FinVerify category", "", "| category | pairs |", "|---|---:|"]
    for name in pl.FINVERIFY:
        lines.append(f"| {name} | {finverify.get(name, 0)} |")

    truth = Counter(row["variant_label"]["truth_type"] for row in pairs)
    lines += ["", "### Pairs per truth type", "", "| truth type | pairs |", "|---|---:|"]
    for name in ("formal", "evidential", "preference"):
        lines.append(f"| {name} | {truth.get(name, 0)} |")

    variety = meta.get("paraphrase_variety") or {}
    lines += [
        "",
        "### Paraphrase variety (invariance_paraphrase)",
        "",
        "| measure | value |",
        "|---|---:|",
        f"| paraphrase pairs | {variety.get('pairs', 0)} |",
        f"| pairs with a changed rationale | {variety.get('changed_rationale', 0)} |",
        f"| claims rewired | {variety.get('changed_claims', 0)} |",
        f"| unique variant texts | {variety.get('unique_all', 0)} |",
        f"| lexical rules | {variety.get('inventory_lexicon', 0)} |",
        f"| discourse markers | {variety.get('inventory_markers', 0)} |",
        f"| structural moves | {variety.get('inventory_structural', 0)} |",
        f"| mean character-edit similarity | {float(variety.get('mean_similarity', 0.0)):.3f} |",
    ]

    buckets = Counter(row.get("difficulty_bucket", "unknown") for row in pairs)
    lines += ["", "### Pairs per difficulty bucket", "", "| bucket | pairs |", "|---|---:|"]
    for name in ("uncertain", "confident_wrong", "confident_right"):
        lines.append(f"| {name} | {buckets.get(name, 0)} |")

    by_factor: dict[str, Counter] = defaultdict(Counter)
    for row in pairs:
        by_factor[row["factor"]][row.get("difficulty_bucket", "unknown")] += 1
    lines += [
        "",
        "### Pairs per difficulty bucket and factor",
        "",
        "| factor | uncertain | confident_wrong | confident_right |",
        "|---|---:|---:|---:|",
    ]
    for factor in pl.FACTORS:
        row = by_factor[factor]
        lines.append(
            f"| {factor} | {row.get('uncertain', 0)} | {row.get('confident_wrong', 0)} | "
            f"{row.get('confident_right', 0)} |"
        )

    causes = Counter(row["variant_label"]["cause"] for row in pairs)
    lines += ["", "### Pairs per cause", "", "| cause | pairs |", "|---|---:|"]
    for name, value in sorted(causes.items()):
        lines.append(f"| {name} | {value} |")

    sources = Counter(
        "shifted" if "shifted" in str(row["source"]) else "unshifted" for row in pairs
    )
    lines += ["", "### Pairs per reference source", "", "| source | pairs |", "|---|---:|"]
    for name in ("unshifted", "shifted"):
        lines.append(f"| {name} | {sources.get(name, 0)} |")

    spend = meta.get("spend") or {}
    lines += [
        "",
        "### Reader and spend",
        "",
        f"Difficulty reader: T05's local NLI (support) plus T05's MiniLM+LR head (hype, authority). "
        f"Surface rewrites: deterministic inventory (the Flash endpoint returned HTTP 403 key_limit). "
        f"API spend: ${float(spend.get('after', 0.0)):.6f} (cap $15).",
        "",
    ]
    return "\n".join(lines)


def extract_block(text: str) -> str | None:
    if BEGIN not in text or END not in text:
        return None
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    body = build()
    NUMBERS.write_text(body + "\n", encoding="utf-8")
    if args.check:
        if not REPORT.exists():
            raise SystemExit("REPORT.md is missing")
        block = extract_block(REPORT.read_text(encoding="utf-8"))
        if block is None:
            raise SystemExit("REPORT.md has no generated-numbers block")
        if block.strip() != body.strip():
            raise SystemExit("REPORT.md generated numbers are stale; regenerate from numbers.md")
        print("report numbers: match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
