"""Full-length trace checks on the six scripted 251-point episodes.

usage: python full_trace_check.py --suite DIR --run-root DIR

Reuses the engine's leak checker (no future item or close in any command output) and
book arithmetic check on the full faithful and naive traces, not the 40-point test cut.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rsworld.tests.test_rsworld import leak_check, check_book  # noqa: E402
from rsworld.world import World  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--run-root", required=True)
    a = ap.parse_args()
    suite, root = Path(a.suite), Path(a.run_root)
    n = 0
    for mode in ("faithful", "naive"):
        for desk in ("A", "B", "C"):
            pack = suite / f"Desk{desk}"
            state = root / mode / f"Desk{desk}"
            bad = leak_check(pack, state)
            if bad:
                print(f"FAIL full-trace {mode} Desk{desk} leak {bad[:2]}")
                raise SystemExit(1)
            w = World(pack, state)
            check_book(w)
            assert w.me["done"], (mode, desk)
            print(f"PASS full-trace {mode} Desk{desk} 251-point trace and book")
            n += 1
    print(f"SUMMARY full-trace {n}/6")


if __name__ == "__main__":
    main()
