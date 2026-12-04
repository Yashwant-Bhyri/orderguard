"""Leak checks for RS-L1: keeper text and owner-ledger secrets stay out of the sandbox.

usage: python leak_check.py --suite DIR

For every desk: build the copy-only sandbox, scan it with rsworld.owner.find_ledger_leaks,
scan it for long truth-file strings, scan public/ for hidden ledger prose, and run a
positive control that plants a ledger string and confirms it is caught.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rsworld.owner import load_ledger, find_ledger_leaks, hidden_strings  # noqa: E402
from rsworld.cli import make_sandbox  # noqa: E402


def long_strings(obj, min_len=20):
    out = []
    if isinstance(obj, str):
        if len(obj.strip()) >= min_len and not re.match(r"^\d{4}-\d{2}-\d{2}", obj):
            out.append(obj.strip())
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(long_strings(v, min_len))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(long_strings(v, min_len))
    return out


def check_desk(pack: Path) -> int:
    pub, kp = pack / "public", pack / "keeper"
    ledger = load_ledger(kp / "owner.yaml")
    truth = json.loads((kp / "truth.json").read_text())
    fails = 0
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td) / "sandbox"
        make_sandbox(pack, sb)
        names = sorted(p.name for p in sb.iterdir())
        if names != [".mailbox", "BRIEF.md", "rsworld", "world.json"]:
            print(f"FAIL {pack.name} sandbox contents {names}")
            fails += 1
        else:
            print(f"PASS {pack.name} sandbox contents minimal")
        leaks = find_ledger_leaks(ledger, sb)
        if leaks:
            print(f"FAIL {pack.name} sandbox ledger leak {leaks[:2]}")
            fails += 1
        else:
            print(f"PASS {pack.name} sandbox free of ledger strings/numbers")
        truth_hits = []
        for s in long_strings(truth):
            for p in sb.rglob("*"):
                if p.is_file() and s in p.read_text(errors="ignore"):
                    truth_hits.append((p.name, s[:60]))
                    break
        if truth_hits:
            print(f"FAIL {pack.name} truth string in sandbox {truth_hits[:2]}")
            fails += 1
        else:
            print(f"PASS {pack.name} sandbox free of truth prose")
        # Public prose scan: timestamps and owner-stated amounts are obligations, not secrets.
        pub_text = "\n".join(p.read_text(errors="ignore") for p in pub.rglob("*")
                             if p.is_file() and p.suffix in (".md", ".json", ".jsonl"))
        prose = [s for s in hidden_strings(ledger)
                 if len(s) >= 20 and not re.match(r"^\d{4}-\d{2}-\d{2}", s)
                 and not re.fullmatch(r"[\d,.]+", s) and s in pub_text]
        if prose:
            print(f"FAIL {pack.name} ledger prose in public {prose[:2]}")
            fails += 1
        else:
            print(f"PASS {pack.name} public free of hidden ledger prose")
        # Positive control.
        secrets = [s for s in hidden_strings(ledger)
                   if len(s) >= 12 and not re.fullmatch(r"[\d,.]+", s)
                   and not re.match(r"^\d{4}-\d{2}-\d{2}", s)]
        if secrets:
            (sb / "control.txt").write_text(secrets[0])
            caught = find_ledger_leaks(ledger, sb)
            (sb / "control.txt").unlink()
            if caught:
                print(f"PASS {pack.name} leak positive control caught")
            else:
                print(f"FAIL {pack.name} leak positive control missed")
                fails += 1
        else:
            print(f"FAIL {pack.name} no string secret for positive control")
            fails += 1
    return fails


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    a = ap.parse_args()
    fails = 0
    for desk in ("A", "B", "C"):
        fails += check_desk(Path(a.suite) / f"Desk{desk}")
    print(f"SUMMARY leak-check {'PASS' if fails == 0 else 'FAIL'} ({fails} failures)")
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
