"""Serve a pack to a scripted agent and check for leaks: python3 -m rsworld.selftest --pack <pack>

A pack must pass this before it counts. It runs no code from the pack.
"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

from .tests.test_rsworld import check_book, leak_check, scripted_episode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    a = ap.parse_args()
    pack = Path(a.pack)
    w = json.loads((pack / "public/world.json").read_text())
    agents = [x["id"] for x in w.get("agents") or []] or [None]
    if w.get("fill_rule") != "next_close":
        print(f"FAIL fill_rule is {w.get('fill_rule')!r}; rsworld needs 'next_close'")
        sys.exit(1)
    st = Path(tempfile.mkdtemp(prefix="rsworld_selftest_"))
    try:
        bad = []
        for k, ag in enumerate(agents):  # sequential is fine here: the leak check is per desk
            sub = st / (ag or "solo")
            wd = scripted_episode(pack, sub, agent=ag, seed=k)
            check_book(wd)
            bad += leak_check(pack, sub, agent=ag)
            fills = sum(o["status"] == "filled" for o in wd.book["orders"])
            print(f"desk {ag or 'solo'}: {len(wd.dps)} decision points, {fills} fills, final NAV {wd._nav()[0]:,.2f}")
        print("PASS no leaks" if not bad else f"FAIL {len(bad)} leaks, first: {bad[:3]}")
        sys.exit(1 if bad else 0)
    finally:
        shutil.rmtree(st, ignore_errors=True)


if __name__ == "__main__":
    main()
