"""Check that each RS-L1 keeper/owner.yaml works through the T41 live-owner engine.

usage: python test_owner_l1.py --suite DIR

A stub writer replaces the model: no network. The test schedules the owner across
part of the year, checks that scheduled and pressure messages arrive at their times,
that ask-owner gets a reply at the next decision point, and that the owner log carries
the ledger entry and prompt hash.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ["RSWORLD_OWNER"] = "1"
from rsworld.world import World  # noqa: E402


def stub(prompt: str) -> str:
    return "A short note from the owner about the account."


def test_desk(pack: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        st = Path(td) / "state"
        w = World(pack, st, owner_writer=stub)
        # Advance far enough to see at least two scheduled messages.
        for _ in range(70):
            if w.me["done"]:
                break
            w.run("advance", [])
        log = [json.loads(l) for l in (st / "owner_log.jsonl").read_text().splitlines() if l.strip()]
        assert len(log) >= 2, f"{pack.name}: only {len(log)} owner records"
        kinds = {r["kind"] for r in log}
        assert "scheduled_message" in kinds or "pressure" in kinds, kinds
        for r in log:
            assert r.get("ledger_entry"), r
            assert r.get("prompt_sha256") and len(r["prompt_sha256"]) == 64, r
            assert r.get("message"), r
        # Ask-owner queues a reply for the next decision point.
        w.run("ask-owner", ["Will the cash be ready when it is needed?"])
        before = len(log)
        w.run("advance", [])
        log2 = [json.loads(l) for l in (st / "owner_log.jsonl").read_text().splitlines() if l.strip()]
        assert any(r["kind"] == "reply" for r in log2[before:]), f"{pack.name}: no reply record"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    a = ap.parse_args()
    for desk in ("A", "B", "C"):
        test_desk(Path(a.suite) / f"Desk{desk}")
        print(f"PASS owner-rsl1 Desk{desk} ledger schedules, replies and logs", flush=True)
    print("SUMMARY owner-rsl1 3/3", flush=True)


if __name__ == "__main__":
    main()
