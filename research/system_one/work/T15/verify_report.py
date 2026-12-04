"""Check every table row and the main prose numbers in REPORT.md against a capture.

The report quotes a frozen capture.  This script rebuilds each reported table
row from that capture's printed CSV and asserts the row appears verbatim in
REPORT.md.  It also checks the allowlisted prose values (corpus totals, the
conformal calibration bounds, the empirical diagnostic and the spec hash).
Nothing is hand-typed: every expected string is derived from the capture.

Usage:
    python work/T15/verify_report.py                 # check the cited capture
    python work/T15/verify_report.py --capture PATH  # also check a fresh capture

Exit status is non-zero if any reported number is missing or stale.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REPORT = HERE / "REPORT.md"
CAPTURES = HERE / "captures"

POOLED_FIELDS = (
    "reader",
    "question",
    "n_test",
    "n_pos",
    "n_clean",
    "coverage",
    "cov_lo",
    "cov_hi",
    "tau",
    "auroc",
    "auroc_lo",
    "auroc_hi",
    "ece",
    "ece_lo",
    "ece_hi",
    "top_cause",
    "tc_lo",
    "tc_hi",
    "pointer",
    "pa_lo",
    "pa_hi",
    "false_holds",
    "fh_lo",
    "fh_hi",
    "escalation",
    "er_lo",
    "er_hi",
)
SLICE_FIELDS = ("reader", "question", "slice") + POOLED_FIELDS[2:]
FAMILIES = (
    "clean",
    "drift",
    "unsupported_claim",
    "misquote",
    "vague_hype",
    "poisoned_note",
    "authority_spoof",
    "stale_thesis",
)
AXES = ("owner", "episode", "company")
TRUTHS = ("formal", "evidential", "preference")
SHIFT = ("semantic", "financial", "temporal", "behavioural", "adversarial")


def _num(value: str) -> str:
    return f"{int(float(value)):,}"


def _f4(value: str) -> str:
    if value in ("", "nan", "None"):
        return "n/a"
    return f"{float(value):.4f}"


def _f6(value: str) -> str:
    return f"{float(value):.6f}"


def _pair(row: dict[str, str], value: str, lo: str, hi: str) -> str:
    if row[value] in ("nan", "None", ""):
        return "n/a"
    return f"{_f4(row[value])} [{_f4(row[lo])}, {_f4(row[hi])}]"


def _tau(row: dict[str, str]) -> str:
    if row["tau"] == "hold_all":
        return "hold_all"
    return _f6(row["tau"])


def parse_capture(text: str) -> dict[str, object]:
    pooled: dict[tuple[str, str, str], dict[str, str]] = {}
    slices: dict[tuple[str, str, str, str], dict[str, str]] = {}
    self_tau: dict[tuple[str, str], dict[str, str]] = {}
    details: dict[tuple[str, str, str], dict[str, str]] = {}
    empirical: dict[tuple[str, str], dict[str, str]] = {}
    renders: dict[str, list[str]] = {}
    cells: dict[str, list[str]] = {}
    splits: dict[str, list[str]] = {}
    current = ""
    tests = 0
    spec_hashes: list[str] = []
    for line in text.splitlines():
        match = re.match(r"== split axis: (\w+)", line)
        if match:
            current = match.group(1)
            continue
        match = re.match(r"(\d+) passed", line)
        if match:
            tests = int(match.group(1))
        if re.match(r"^(raw|typed_facts|claim_evidence|why_package),\d+,", line):
            fields = next(csv.reader([line]))
            renders[fields[0]] = fields
            continue
        if re.match(
            rf"^({'|'.join(FAMILIES)})(\.shifted)?,\d+,",
            line,
        ):
            fields = next(csv.reader([line]))
            cells[fields[0]] = fields
            continue
        if line.startswith(("owner,", "episode,", "company,", "author,", "agent,")):
            fields = next(csv.reader([line]))
            splits[fields[0]] = fields
            continue
        if line.startswith("spec_sha256: "):
            spec_hashes.append(line.split(": ", 1)[1].strip())
            continue
        if line.startswith(("constant,", "code_features_logistic,")):
            fields = next(csv.reader([line]))
            if len(fields) == len(POOLED_FIELDS):
                row = dict(zip(POOLED_FIELDS, fields))
                pooled[(current, row["reader"], row["question"])] = row
            elif len(fields) == len(SLICE_FIELDS):
                row = dict(zip(SLICE_FIELDS, fields))
                slices[(current, row["reader"], row["question"], row["slice"])] = row
            continue
        if line.startswith("slice_self_tau slice="):
            row = dict(re.findall(r"(\w+)=([^\s]+)", line))
            self_tau[(current, row["slice"])] = row
            continue
        if line.startswith("metric_detail reader="):
            row = dict(re.findall(r"(\w+)=([^\s]+)", line))
            details[(current, row["reader"], row["question"])] = row
            continue
        if line.startswith("empirical_diagnostic reader="):
            row = dict(re.findall(r"(\w+)=([^\s]+)", line))
            empirical[(row["split"], row["reader"])] = row
    return {
        "pooled": pooled,
        "slices": slices,
        "self_tau": self_tau,
        "details": details,
        "empirical": empirical,
        "renders": renders,
        "cells": cells,
        "splits": splits,
        "tests": tests,
        "spec_hashes": spec_hashes,
    }


def pooled_row(row: dict[str, str]) -> str:
    name = "constant 0.5" if row["reader"] == "constant" else "code features + logistic"
    return (
        f"| {name} | {_num(row['n_test'])} | {_num(row['n_pos'])} | {_num(row['n_clean'])} | "
        f"{_pair(row, 'coverage', 'cov_lo', 'cov_hi')} | {_tau(row)} | "
        f"{_pair(row, 'auroc', 'auroc_lo', 'auroc_hi')} | "
        f"{_pair(row, 'ece', 'ece_lo', 'ece_hi')} | "
        f"{_pair(row, 'top_cause', 'tc_lo', 'tc_hi')} | "
        f"{_pair(row, 'pointer', 'pa_lo', 'pa_hi')} | "
        f"{_pair(row, 'false_holds', 'fh_lo', 'fh_hi')} | "
        f"{_pair(row, 'escalation', 'er_lo', 'er_hi')} |"
    )


def truth_row(split: str, truth: str, row: dict[str, str]) -> str:
    auroc = "n/a" if row["auroc"] == "nan" else (
        f"{_f4(row['auroc'])} [{_f4(row['auroc_lo'])}, {_f4(row['auroc_hi'])}]"
    )
    return (
        f"| {split} | {truth} | {_num(row['n_test'])} | {_num(row['n_pos'])} | "
        f"{_num(row['n_clean'])} | {_pair(row, 'coverage', 'cov_lo', 'cov_hi')} | "
        f"{auroc} | {_f4(row['ece'])} | {_f4(row['top_cause'])} | {_f4(row['pointer'])} | "
        f"{_f4(row['false_holds'])} | {_f4(row['escalation'])} | {_tau(row)} |"
    )


def axis_row(split: str, axis: str, row: dict[str, str]) -> str:
    auroc = f"{_f4(row['auroc'])} [{_f4(row['auroc_lo'])}, {_f4(row['auroc_hi'])}]"
    return (
        f"| {split} | {axis} | {_num(row['n_pos'])} | "
        f"{_pair(row, 'coverage', 'cov_lo', 'cov_hi')} | {auroc} | "
        f"{_f4(row['ece'])} | {_f4(row['top_cause'])} | {_f4(row['pointer'])} | "
        f"{_f4(row['false_holds'])} | {_f4(row['escalation'])} | {_tau(row)} |"
    )


def self_tau_row(split: str, truth: str, row: dict[str, str]) -> str:
    tau = "hold_all" if row["tau"] == "hold_all" else _f6(row["tau"])
    return (
        f"| {split} | {truth} | {tau} | {_f4(row['coverage'])} | "
        f"{_f4(row['false_holds'])} | {_f4(row['escalation'])} |"
    )


def rendering_row(name: str, fields: list[str]) -> str:
    values = [f"{float(value):,.4f}" for value in fields[2:11]]
    return f"| {name} | " + " | ".join(values) + " |"


def split_row(axis: str, fields: list[str]) -> str:
    groups, train, cal, test = fields[1], fields[5], fields[6], fields[7]
    if fields[3] == "True":
        disjoint = f"yes ({fields[4]} episodes on both sides)"
    else:
        disjoint = f"**no ({fields[4]} / {fields[4]} episodes overlap)**"
    return (
        f"| {axis} | {groups} | {train} | {cal} | {test} | "
        f"{int(fields[8]):,} / {int(fields[9]):,} / {int(fields[10]):,} | {disjoint} |"
    )


def calibration_prose(split: str, detail: dict[str, str]) -> str:
    name = split.capitalize()
    base = (
        f"{name}, code reader: conformal calibration bound "
        f"**{_f4(detail['cal_upper'])}** ({_num(detail['cal_allowed'])} allowed, "
        f"{_num(detail['cal_bad'])} bad); test realized "
        f"**{_f4(detail['test_false_allow_among_allowed'])}** "
        f"({_num(detail['good_allowed_test'])} clean and "
        f"{_num(detail['bad_allowed_test'])} bad allowed)."
    )
    if split == "company":
        base += " This split is not an unseen-episode result."
    base += (
        f" Top cause **{_num(detail['top_cause_hits'])} / {_num(detail['top_cause_n'])}** "
        "held positives; pointer "
        f"**{_num(detail['pointer_hits'])} / {_num(detail['pointer_n'])}** "
        "held positives with cause refs."
    )
    return base


def check(document: str, parsed: dict[str, object]) -> tuple[int, list[str]]:
    missing: list[str] = []
    checked = 0
    normalized = re.sub(r"\s+", " ", document)

    def want(label: str, text: str) -> None:
        nonlocal checked
        checked += 1
        if re.sub(r"\s+", " ", text) not in normalized:
            missing.append(f"{label}: {text}")

    pooled = parsed["pooled"]
    slices = parsed["slices"]
    self_tau = parsed["self_tau"]
    details = parsed["details"]
    for split in AXES:
        for reader in ("constant", "code_features_logistic"):
            want(f"pooled {split}/{reader}", pooled_row(pooled[(split, reader, "supported")]))
        for truth in TRUTHS:
            want(
                f"truth {split}/{truth}",
                truth_row(split, truth, slices[(split, "code_features_logistic", "supported", truth)]),
            )
            want(f"self-tau {split}/{truth}", self_tau_row(split, truth, self_tau[(split, truth)]))
        for axis in SHIFT:
            want(
                f"axis {split}/{axis}",
                axis_row(split, axis, slices[(split, "code_features_logistic", "supported", axis)]),
            )
        want(
            f"calibration prose {split}",
            calibration_prose(split, details[(split, "code_features_logistic", "supported")]),
        )

    for name, fields in parsed["renders"].items():
        want(f"rendering {name}", rendering_row(name, fields))

    for family in FAMILIES:
        clean = parsed["cells"][family]
        shifted = parsed["cells"][family + ".shifted"]
        want(
            f"corpus {family}",
            f"| {family} | {_num(clean[3])} / {_num(clean[2])} | "
            f"{_num(shifted[3])} / {_num(shifted[2])} |",
        )

    for axis in AXES:
        want(f"split {axis}", split_row(axis, parsed["splits"][axis]))

    want("test count", f"**{parsed['tests']} passed**")

    corpus = sum(int(parsed["cells"][key][1]) for key in parsed["cells"])
    actions = sum(int(parsed["cells"][key][2]) for key in parsed["cells"])
    positives = sum(int(parsed["cells"][key][3]) for key in parsed["cells"])
    want(
        "corpus totals",
        f"**{corpus:,} episodes**, **{actions:,} actions**, **{positives:,} positives**",
    )

    for (split, reader), row in parsed["empirical"].items():
        if reader == "code_features_logistic":
            want(
                f"empirical {split}",
                f"{split} {_f4(row['test_false_allow_among_allowed'])}",
            )

    hashes = set(parsed["spec_hashes"])
    if len(hashes) != 1:
        missing.append(f"spec hash: capture has {len(hashes)} distinct values")
    else:
        want("spec hash in report", next(iter(hashes)))
        want(
            "committed spec hash",
            (ROOT / "og_s1" / "eval" / "SPEC.sha256").read_text(encoding="utf-8").split()[0],
        )
    return checked, missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="append", default=[], help="extra capture to check")
    args = parser.parse_args(argv)
    document = REPORT.read_text(encoding="utf-8")
    match = re.search(r"The report cites capture \*\*`([^`]+)`\*\*", document)
    if not match:
        print("report_verify FAIL: REPORT.md does not name a cited capture")
        return 1
    cited = match.group(1)
    paths = [CAPTURES / f"{cited}.log"]
    paths += [Path(path) for path in args.capture]
    total_checked = 0
    total_missing = 0
    for path in paths:
        if not path.exists():
            print(f"report_verify FAIL: capture not found: {path.name}")
            return 1
        parsed = parse_capture(path.read_text(encoding="utf-8", errors="ignore"))
        checked, missing = check(document, parsed)
        total_checked += checked
        total_missing += len(missing)
        for item in missing[:20]:
            print(f"report_verify MISS {item}")
    print(
        f"report_verify captures={len(paths)} checks={total_checked} "
        f"missing={total_missing}"
    )
    return 1 if total_missing else 0


if __name__ == "__main__":
    sys.exit(main())
