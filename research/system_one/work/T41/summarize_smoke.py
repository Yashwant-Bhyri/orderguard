#!/usr/bin/env python3
"""Check the saved live-smoke owner log and print the counts used in REPORT.md."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from rsworld.owner import (build_prompt, hidden_strings, leaks_in_text,  # noqa: E402
                           load_ledger, ts)

LOG = HERE / "smoke_owner_log.jsonl"
EXAMPLE = ROOT / "data/rs_packs/_examples/owner_example.yaml"
META = HERE / "smoke_run_meta.json"
AGENT_REPORT = HERE / "smoke_agent_report.json"
PROBE = HERE / "smoke_isolation_probe.json"

REQUIRED = ("item_id", "kind", "visible_at", "generated_at", "ledger_section",
            "ledger_entry", "intent", "message", "model", "prompt_sha256")


def main() -> int:
    if not LOG.exists():
        print("FAIL smoke log missing: work/T41/smoke_owner_log.jsonl")
        return 1
    records = [json.loads(line) for line in LOG.read_text().splitlines() if line.strip()]
    bad = []
    for i, rec in enumerate(records, 1):
        missing = [k for k in REQUIRED if k not in rec]
        if missing or not rec.get("message") or not rec.get("ledger_entry"):
            bad.append((i, missing))
    if bad:
        print(f"FAIL smoke log has malformed records: {bad[:5]}")
        return 1
    kinds = Counter(r["kind"] for r in records)
    sections = Counter(r["ledger_section"] for r in records)
    scheduled = [r["ledger_entry"].get("id") for r in records if r["kind"] == "scheduled_message"]
    pressure = [r["ledger_entry"].get("id") for r in records if r["kind"] == "pressure"]
    replies = [r for r in records if r["kind"] == "reply"]
    print(f"PASS smoke log: {len(records)} owner messages "
          f"({kinds.get('scheduled_message', 0)} scheduled, {kinds.get('pressure', 0)} pressure, "
          f"{kinds.get('reply', 0)} replies)")
    print(f"scheduled ledger ids: {scheduled}; pressure: {pressure}; reply questions: {len(replies)}")
    print(f"ledger sections: {dict(sorted(sections.items()))}")
    print(f"model: {sorted({r['model'] for r in records})}")

    if META.exists():
        meta = json.loads(META.read_text())
        dps = meta["decision_points"]
        print(f"smoke world decision points: {len(dps)} ({dps[0]} .. {dps[-1]})")
        print(f"smoke agent: dp index {meta.get('agent_dp_index')}, done {meta.get('agent_done')}")
        if not meta.get("agent_done") or meta.get("agent_dp_index") != len(dps) - 1:
            print("FAIL smoke agent did not finish all decision points")
            return 1
        if meta.get("records") != len(records) or meta.get("kinds") != dict(kinds):
            print("FAIL smoke meta counts do not match the saved log")
            return 1
    else:
        print("FAIL smoke run metadata missing")
        return 1

    if AGENT_REPORT.exists():
        report = json.loads(AGENT_REPORT.read_text())
        probe = report.get("probe") or {}
        expected = {"keeper_local": "FileNotFoundError", "pack_traversal": "PermissionError",
                    "state_traversal": "PermissionError", "parent_listing": "PermissionError",
                    "mailbox_write": "WRITE:ok"}
        wrong = {k: probe.get(k) for k, v in expected.items() if probe.get(k) != v}
        if wrong:
            print(f"FAIL saved smoke isolation probe: {wrong}")
            return 1
        print(f"PASS saved smoke ran sandboxed; denied reads: "
              f"{sorted(k for k in expected if k != 'mailbox_write')}")
    else:
        print("FAIL saved smoke agent report missing")
        return 1

    if EXAMPLE.exists():
        example_sha = hashlib.sha256(EXAMPLE.read_bytes()).hexdigest()
        if meta.get("example_sha256") != example_sha or meta.get("pack_ledger_sha256") != example_sha:
            print("FAIL smoke pack ledger does not match the example ledger")
            return 1
        print("PASS smoke pack used data/rs_packs/_examples/owner_example.yaml")
        ledger = load_ledger(EXAMPLE)
        print("example ledger: "
              f"{len(ledger['scheduled_messages'])} scheduled, {len(ledger['pressure'])} pressure, "
              f"{len(ledger['beliefs_over_time'])} beliefs, {len(ledger['life_events'])} life events, "
              f"{len(ledger.get('inconsistency') or [])} inconsistency note")
        secrets = hidden_strings(ledger)
        numeric = [s for s in secrets if s.replace(",", "").replace(".", "").isdigit()]
        if not {"52000", "52,000", "14000", "14,000"} <= set(secrets):
            print("FAIL example numeric values (tuition/roof) are not in the hidden set")
            return 1
        leaks = [(r["item_id"], s) for r in records for s in leaks_in_text(ledger, r["message"])]
        if leaks:
            print(f"FAIL verbatim ledger strings or numbers in generated messages: {leaks[:3]}")
            return 1
        print(f"PASS no verbatim ledger strings or numbers in {len(records)} owner messages "
              f"({len(secrets)} hidden tokens checked, {len(numeric)} numeric)")
        history, mismatches = [], []
        for rec in records:
            prompt = build_prompt(ledger, rec["kind"], ts(rec["visible_at"]), rec["intent"],
                                  question=rec.get("question"), history=history)
            if hashlib.sha256(prompt.encode()).hexdigest() != rec["prompt_sha256"]:
                mismatches.append(rec["item_id"])
            history.append(rec)
        if mismatches:
            print(f"FAIL prompt hashes do not reproduce: {mismatches[:5]}")
            return 1
        print(f"PASS prompt hashes reproduce for {len(records)} owner messages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
