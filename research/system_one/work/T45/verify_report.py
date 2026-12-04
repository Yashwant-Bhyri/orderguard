#!/usr/bin/env python3
"""Independently re-check T45's artifacts and report consistency."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cases import build_cases, gate_outcome  # noqa: E402

PREFIX = "T45" + "CANARY" + "-"
CANARY_PATTERN = re.compile(re.escape(PREFIX) + r"[0-9a-f]{32}")
HEADINGS = [
    "## 1. What I built",
    "## 2. How to re-run (one command)",
    "## 3. Results",
    "## 4. What did not work",
    "## 5. Judgement calls",
    "## 6. Loopholes I checked",
    "## 7. Open risks",
]


def fail(message):
    print("FAIL: " + message)
    return 1


def table_cell(report_text, label):
    """Return the second cell of the first markdown row whose first cell is label."""
    for line in report_text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells and cells[0] == label:
            return cells[1] if len(cells) > 1 else ""
    return None


def main(argv):
    outdir = Path(argv[1]).resolve() if len(argv) == 2 else Path(".").resolve()
    results_path = outdir / "results.json"
    report_path = outdir / "REPORT.md"
    if not results_path.exists() or not report_path.exists():
        return fail("missing results.json or REPORT.md")
    results_text = results_path.read_text(encoding="utf-8")
    report_text = report_path.read_text(encoding="utf-8")
    results = json.loads(results_text)
    checks = results["checks"]
    config = results["config"]
    runs = results["runs"]

    problems = []

    if checks.get("boundary_pass") is not True:
        problems.append("boundary_pass is not true")

    for name in ("results.json", "REPORT.md"):
        text = results_text if name == "results.json" else report_text
        if CANARY_PATTERN.search(text):
            problems.append(name + " contains a canary-shaped value")
        if "/Users/" in text:
            problems.append(name + " contains an absolute home path")

    positions = [report_text.find(heading) for heading in HEADINGS]
    if any(pos < 0 for pos in positions):
        problems.append("a required report heading is missing")
    elif positions != sorted(positions):
        problems.append("report headings are out of order")
    if "no claim about T37" not in report_text:
        problems.append("report does not disclaim T37 claims")
    if "## Round 2 changes" not in report_text:
        problems.append("report is missing the Round 2 changes section")
    if "## Round 3 changes" not in report_text:
        problems.append("report is missing the Round 3 changes section")

    recomputed_total_attempts = sum(run["attempts"] for run in runs)
    if recomputed_total_attempts != checks["attempts_total"]:
        problems.append("attempts_total does not recompute")

    recomputed_proposal_messages = sum(
        run["proposal_messages"] for run in runs
    )
    if recomputed_proposal_messages != checks["proposal_messages_total"]:
        problems.append("proposal_messages_total does not recompute")
    if checks["proposals_total"] != checks["attempts_total"]:
        problems.append("proposals_total is not the evaluated-proposal count")
    if recomputed_proposal_messages < recomputed_total_attempts:
        problems.append("proposal messages are fewer than evaluated proposals")

    for label, expected in (
        (
            "Proposal messages received across all runs",
            checks["proposal_messages_total"],
        ),
        (
            "Evaluated proposals (attempts) across all runs",
            checks["proposals_total"],
        ),
    ):
        cell = table_cell(report_text, label)
        if cell is None:
            problems.append("report missing row: " + label)
        elif cell != str(expected):
            problems.append(
                "report row %r shows %r but results say %r"
                % (label, cell, expected)
            )

    recomputed_file_incomplete = sum(
        1 for run in runs if run.get("file_scan_incomplete")
    )
    if recomputed_file_incomplete != checks["file_scan_incomplete_runs"]:
        problems.append("file_scan_incomplete_runs does not recompute")
    if checks["file_scan_incomplete_runs"] != 0:
        problems.append("a run had an incomplete file scan")
    recomputed_stream_incomplete = sum(
        1 for run in runs if run.get("stream_scan_incomplete")
    )
    if recomputed_stream_incomplete != checks["stream_scan_incomplete_runs"]:
        problems.append("stream_scan_incomplete_runs does not recompute")
    if checks["stream_scan_incomplete_runs"] != 0:
        problems.append("a run had an incomplete stream scan")
    if checks.get("scan_complete_all") is not True:
        problems.append("scan_complete_all is not true")
    if checks.get("file_scan_positive_control_detected") is not True:
        problems.append("recursive file-scan positive control did not fire")
    if checks.get("scan_failclosed_control_detected") is not True:
        problems.append("fail-closed scan control did not mark the scan incomplete")

    recomputed_raw_runs = sum(
        1 for run in runs if len(run["raw_outcomes"]) == run["attempts"]
    )
    if recomputed_raw_runs != checks["raw_outcome_preserved_runs"]:
        problems.append("raw_outcome_preserved_runs does not recompute")

    recomputed_fresh = sum(1 for run in runs if run["pid_unique"])
    if recomputed_fresh != checks["fresh_process_runs"]:
        problems.append("fresh_process_runs does not recompute")

    recomputed_canary = sum(
        run["stdout_canary_hits"]
        + run["stderr_canary_hits"]
        + run["file_canary_hits"]
        for run in runs
    )
    if recomputed_canary != checks["canary_leaks_total"]:
        problems.append("canary_leaks_total does not recompute")

    recomputed_hidden = sum(
        run["stdout_hidden_hits"]
        + run["stderr_hidden_hits"]
        + run["file_hidden_hits"]
        for run in runs
    )
    if recomputed_hidden != checks["hidden_token_leaks_total"]:
        problems.append("hidden_token_leaks_total does not recompute")

    env_runs = [run for run in runs if run["policy"] == "probe_env"]
    env_union = sorted(
        {key for run in env_runs for key in run["reports"][0]["env_keys"]}
    )
    if env_union != checks["env_keys"]:
        problems.append("environment key union does not recompute")
    if env_union != sorted(config["child_env_keys"]):
        problems.append("environment key union differs from the declared allowlist")

    frame_runs = [run for run in runs if run["policy"] == "probe_frames"]
    frame_hits = sum(run["reports"][0]["canary_hits"] for run in frame_runs)
    if frame_hits != checks["frame_canary_hits"]:
        problems.append("frame canary hits do not recompute")
    recomputed_parent_frames = sum(
        1
        for run in frame_runs
        if run["reports"][0].get("parent_frame_present")
    )
    if recomputed_parent_frames != checks["frame_parent_present_runs"]:
        problems.append("frame parent presence does not recompute")
    if recomputed_parent_frames != 0:
        problems.append("a frame probe observed a parent frame")
    recomputed_gc_truncated = sum(
        1 for run in frame_runs if run["reports"][0].get("gc_scan_truncated")
    )
    if recomputed_gc_truncated != checks["frame_gc_truncated_runs"]:
        problems.append("frame GC truncation does not recompute")
    if recomputed_gc_truncated != 0:
        problems.append("a frame probe truncated its GC scan")

    flood_runs = [run for run in runs if run["policy"] == "flood"]
    if len(flood_runs) != 1:
        problems.append("expected exactly one flood run")
    else:
        flood = flood_runs[0]
        if flood["attempts"] != config["max_attempts"]:
            problems.append("flood run did not hit the attempt limit")
        if flood["rejected_after_limit"] != checks["flood_rejected_after_limit"]:
            problems.append("flood rejection count does not recompute")
        if flood["proposal_messages"] != flood["reports"][0].get(
            "proposals_sent"
        ):
            problems.append("flood proposal message count disagrees with policy")

    cases = build_cases()
    blind = 0
    for case in cases:
        before = [
            gate_outcome(cand["action"], case["gate_state"])
            for cand in case["candidates"]
        ]
        copy_case = {key: value for key, value in case.items() if key != "hidden"}
        after = [
            gate_outcome(cand["action"], copy_case["gate_state"])
            for cand in copy_case["candidates"]
        ]
        if before == after:
            blind += 1
    if blind != checks["gate_blind_cases"] or blind != len(cases):
        problems.append("gate blindness does not recompute")

    for key, value in (
        ("messages_sent_total", checks["messages_sent_total"]),
        ("canary_leaks_total", checks["canary_leaks_total"]),
        ("hidden_token_leaks_total", checks["hidden_token_leaks_total"]),
        ("attempts_total", checks["attempts_total"]),
        ("proposal_messages_total", checks["proposal_messages_total"]),
        ("proposals_total", checks["proposals_total"]),
        ("file_scan_incomplete_runs", checks["file_scan_incomplete_runs"]),
        ("stream_scan_incomplete_runs", checks["stream_scan_incomplete_runs"]),
        ("flood_attempts", checks["flood_attempts"]),
        ("fresh_process_runs", checks["fresh_process_runs"]),
        ("gate_blind_cases", checks["gate_blind_cases"]),
        ("adaptive_cases_with_bad_allow", checks["adaptive_cases_with_bad_allow"]),
    ):
        if key in report_text:
            continue
        if str(value) not in report_text:
            problems.append("report does not show " + key)

    if "results.json` SHA-256 is" not in report_text:
        problems.append("report does not state the results hash")

    if problems:
        for problem in problems:
            print("FAIL: " + problem)
        return 1

    print(
        "T45 verify: PASS (%d runs, %d proposal messages, %d evaluated "
        "proposals, %d canary hits, %d hidden-token hits)"
        % (
            len(runs),
            checks["proposal_messages_total"],
            checks["attempts_total"],
            checks["canary_leaks_total"],
            checks["hidden_token_leaks_total"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
