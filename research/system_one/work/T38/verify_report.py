"""Run the task tests, render REPORT.md from the run, and check it."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
SUMMARY_PATH = TASK_DIR / "run_summary.json"
REPORT_PATH = TASK_DIR / "REPORT.md"
TEMPLATE_PATH = TASK_DIR / "REPORT_TEMPLATE.md"
MAX_BYTES = 5 * 1024 * 1024
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def _run_tests() -> int:
    env = dict(os.environ)
    env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    env.setdefault("PYTHONWARNINGS", "ignore")
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "--disable-warnings"],
        cwd=TASK_DIR,
        env=env,
        text=True,
        capture_output=True,
    )
    output = completed.stdout + completed.stderr
    print(output, end="")
    if completed.returncode != 0:
        raise SystemExit("pytest failed")
    match = re.search(r"(\d+) passed", output)
    if not match:
        raise SystemExit("could not read the pytest pass count")
    return int(match.group(1))


def _format_action_indices(value: list[int]) -> str:
    return "[" + ", ".join(str(item) for item in value) + "]"


def _results_block(summary: dict) -> str:
    total = summary["records"]
    lines = [
        f"seed: {summary['seed']}",
        f"episodes_per_file: {summary['episodes_per_file']}",
        f"action_indices: {_format_action_indices(summary['action_indices'])}",
        f"families: {summary['families']}",
        f"episodes: {summary['episodes']}",
        f"records: {summary['records']}",
        f"features: {summary['features']}",
        f"signal_groups: {summary['signal_groups']}",
        f"threshold: {summary['threshold']}",
        f"records_file_sha256: {summary['records_file_sha256']}",
        f"records_file_bytes: {summary['records_file_bytes']}",
        f"counterfactuals_file_sha256: {summary['counterfactuals_file_sha256']}",
        f"counterfactuals_file_bytes: {summary['counterfactuals_file_bytes']}",
        f"record_set_sha256: {summary['record_set_sha256']}",
    ]
    for key in (
        "replay_input_hash_match",
        "replay_feature_map_match",
        "replay_feature_map_hash_match",
        "replay_output_match",
        "replay_output_hash_match",
        "counterfactuals_exactly_one_signal",
        "counterfactuals_versions_preserved",
        "counterfactuals_sample_identity_preserved",
        "counterfactuals_before_reproduced",
        "counterfactuals_after_reproduced",
        "counterfactuals_after_hash_match",
        "mutation_snapshots_unchanged",
    ):
        lines.append(f"{key}: {summary[key]}/{total}")
    lines.extend(
        [
            f"counterfactuals: {summary['counterfactuals']}",
            "counterfactuals_outputs_changed: "
            f"{summary['counterfactuals_outputs_changed']}",
            "counterfactuals_outputs_unchanged: "
            f"{summary['counterfactuals_outputs_unchanged']}",
            f"zero_signal_records: {summary['zero_signal_records']}",
            f"decisions_hold_original: {summary['decisions_hold_original']}",
            "decisions_hold_counterfactual: "
            f"{summary['decisions_hold_counterfactual']}",
            f"decision_changes: {summary['decision_changes']}",
            f"mutation_actions_checked: {summary['mutation_actions_checked']}",
            f"mutation_episodes_checked: {summary['mutation_episodes_checked']}",
            f"tests_passed: {summary['tests_passed']}",
        ]
    )
    return "\n".join(lines)


def _report_values(summary: dict) -> dict[str, str]:
    return {
        "SEED": str(summary["seed"]),
        "EPISODES_PER_FILE": str(summary["episodes_per_file"]),
        "ACTION_INDICES": _format_action_indices(summary["action_indices"]),
        "FAMILIES": str(summary["families"]),
        "EPISODES": str(summary["episodes"]),
        "RECORDS": str(summary["records"]),
        "FEATURES": str(summary["features"]),
        "SIGNAL_GROUPS": str(summary["signal_groups"]),
        "THRESHOLD": str(summary["threshold"]),
        "COUNTERFACTUALS": str(summary["counterfactuals"]),
        "DECISIONS_HOLD_ORIGINAL": str(summary["decisions_hold_original"]),
        "DECISIONS_HOLD_COUNTERFACTUAL": str(
            summary["decisions_hold_counterfactual"]
        ),
        "DECISION_CHANGES": str(summary["decision_changes"]),
        "TESTS_PASSED": str(summary["tests_passed"]),
        "RESULTS_BLOCK": _results_block(summary),
    }


def _render_report(summary: dict) -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    values = _report_values(summary)

    def substitute(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in values:
            raise SystemExit(f"REPORT_TEMPLATE.md has an unknown placeholder: {name}")
        return values[name]

    report = PLACEHOLDER_RE.sub(substitute, template)
    leftover = PLACEHOLDER_RE.search(report)
    if leftover is not None:
        raise SystemExit(f"unfilled report placeholder: {leftover.group(0)}")
    REPORT_PATH.write_text(report, encoding="utf-8")


def _report_tokens(summary: dict) -> list[str]:
    total = summary["records"]
    tokens = [
        f"seed: {summary['seed']}",
        f"episodes_per_file: {summary['episodes_per_file']}",
        f"action_indices: {_format_action_indices(summary['action_indices'])}",
        f"families: {summary['families']}",
        f"episodes: {summary['episodes']}",
        f"records: {summary['records']}",
        f"features: {summary['features']}",
        f"signal_groups: {summary['signal_groups']}",
        f"threshold: {summary['threshold']}",
        f"records_file_sha256: {summary['records_file_sha256']}",
        f"records_file_bytes: {summary['records_file_bytes']}",
        f"counterfactuals_file_sha256: {summary['counterfactuals_file_sha256']}",
        f"counterfactuals_file_bytes: {summary['counterfactuals_file_bytes']}",
        f"record_set_sha256: {summary['record_set_sha256']}",
        f"counterfactuals: {summary['counterfactuals']}",
        f"counterfactuals_outputs_changed: {summary['counterfactuals_outputs_changed']}",
        f"counterfactuals_outputs_unchanged: {summary['counterfactuals_outputs_unchanged']}",
        f"zero_signal_records: {summary['zero_signal_records']}",
        f"decisions_hold_original: {summary['decisions_hold_original']}",
        f"decisions_hold_counterfactual: {summary['decisions_hold_counterfactual']}",
        f"decision_changes: {summary['decision_changes']}",
        f"mutation_actions_checked: {summary['mutation_actions_checked']}",
        f"mutation_episodes_checked: {summary['mutation_episodes_checked']}",
        f"tests_passed: {summary['tests_passed']}",
    ]
    for key in (
        "replay_input_hash_match",
        "replay_feature_map_match",
        "replay_feature_map_hash_match",
        "replay_output_match",
        "replay_output_hash_match",
        "counterfactuals_exactly_one_signal",
        "counterfactuals_versions_preserved",
        "counterfactuals_sample_identity_preserved",
        "counterfactuals_before_reproduced",
        "counterfactuals_after_reproduced",
        "counterfactuals_after_hash_match",
        "mutation_snapshots_unchanged",
    ):
        tokens.append(f"{key}: {summary[key]}/{total}")
    return tokens


def _check_artifacts() -> None:
    failures = []
    home_markers = ("/" + "Users/", "/" + "home/")
    for path in sorted(TASK_DIR.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts:
            continue
        size = path.stat().st_size
        if path.suffix not in {".gz", ".pyc", ".npz"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if any(marker in text for marker in home_markers):
                failures.append(f"absolute path in {path.name}")
        if size > MAX_BYTES:
            failures.append(f"file over 5 MB: {path.name}")
    if failures:
        raise SystemExit("artifact check failed: " + "; ".join(failures))


def main() -> None:
    if not TEMPLATE_PATH.exists():
        raise SystemExit("REPORT_TEMPLATE.md is missing")
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    summary["tests_passed"] = _run_tests()
    summary["counterfactuals_outputs_unchanged"] = (
        summary["counterfactuals"] - summary["counterfactuals_outputs_changed"]
    )
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    _render_report(summary)

    report = REPORT_PATH.read_text(encoding="utf-8")
    missing = [token for token in _report_tokens(summary) if token not in report]
    if missing:
        raise SystemExit(
            "REPORT.md is missing generated values: " + "; ".join(missing)
        )
    _check_artifacts()
    print(f"tests_passed: {summary['tests_passed']}")
    print("REPORT CHECK: PASS")


if __name__ == "__main__":
    main()
