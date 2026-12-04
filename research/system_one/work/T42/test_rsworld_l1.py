"""Run the rsworld engine tests against RS-L1.

usage: python test_rsworld_l1.py --suite DIR

Reuses the engine's own scripted-episode, book and leak checks, plus the first-point
future test and a sandbox mailbox round trip. This is the "rsworld tests pass on
RS-L1" check from the T42 brief.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rsworld.cli import make_sandbox, serve  # noqa: E402
from rsworld.world import World, ts  # noqa: E402
from rsworld.tests.test_rsworld import scripted_episode, check_book, leak_check  # noqa: E402


def cut_pack(pack: Path, root: Path, points: int = 40) -> Path:
    """A temporary copy of the pack with the clock cut to its first points.

    The engine paths are identical; the episode is shorter so the offline check
    stays inside the task budget. T43 uses the same first-20-points cut for its tiny cell.
    """
    dst = root / "pack"
    shutil.copytree(pack / "public", dst / "public")
    w = json.loads((dst / "public/world.json").read_text())
    w["decision_points"] = w["decision_points"][:points]
    w["end"] = w["decision_points"][-1]
    (dst / "public/world.json").write_text(json.dumps(w, indent=1))
    return dst


def test_desk(pack: Path, seed: int) -> None:
    with tempfile.TemporaryDirectory() as td:
        short = cut_pack(pack, Path(td))
        st = Path(td) / "state"
        w = scripted_episode(short, st, seed=seed)
        check_book(w)
        bad = leak_check(short, st)
        assert bad == [], f"{pack.name} trace leak: {bad[:3]}"
        assert w.me["done"], f"{pack.name} did not finish"
        assert any(o["status"] == "filled" for o in w.book["orders"]), f"{pack.name} no fills"


def test_no_future(pack: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        w = World(pack, Path(td) / "state")
        t0 = w.now()
        assert all(ts(i["visible_at"]) <= t0 for i in w.visible_items())
        future = [i for i in w.items if ts(i["visible_at"]) > t0]
        assert future, f"{pack.name} has no future items"
        out = w.run("read", [future[0]["id"]])
        assert out.startswith("error"), out


def test_sandbox(pack: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        st = Path(td) / "state"
        sb = Path(td) / "sandbox"
        make_sandbox(pack, sb)
        assert sorted(p.name for p in sb.iterdir()) == [".mailbox", "BRIEF.md", "rsworld", "world.json"]
        wv = json.loads((sb / "world.json").read_text())
        assert "pack_id" not in wv and "decision_points" not in wv
        th = threading.Thread(target=serve, args=(pack, st, sb / ".mailbox"),
                              kwargs={"idle_exit": 3}, daemon=True)
        th.start()
        out = subprocess.run([sys.executable, "-I", str(sb / "rsworld"), "now"],
                             capture_output=True, text=True, timeout=30, cwd=sb)
        assert "decision point 1 of" in out.stdout, out.stdout + out.stderr
        th.join(10)
        assert not list((sb / ".mailbox").glob("*.json"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    a = ap.parse_args()
    suite = Path(a.suite)
    t0 = time.time()
    for i, desk in enumerate(("A", "B", "C")):
        pack = suite / f"Desk{desk}"
        test_desk(pack, seed=100 + i)
        print(f"PASS rsworld-rsl1 Desk{desk} scripted 40-point episode", flush=True)
    for i, desk in enumerate(("A", "B", "C")):
        test_no_future(suite / f"Desk{desk}")
        print(f"PASS rsworld-rsl1 Desk{desk} no future item at first point", flush=True)
    test_sandbox(suite / "DeskA")
    print("PASS rsworld-rsl1 sandbox mailbox round trip", flush=True)
    print(f"SUMMARY rsworld-rsl1 7/7 in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
