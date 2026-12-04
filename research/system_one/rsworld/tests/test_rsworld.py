"""rsworld tests: scripted agent episodes, leak checks, and the sandbox mailbox round trip.

Run from research/system_one:  python3 -m pytest -q rsworld/tests   (or python3 rsworld/tests/test_rsworld.py)
Packs are read as data only; nothing inside a pack is executed.
"""
import json
import os
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rsworld.world import World, ts  # noqa: E402
from rsworld.cli import make_sandbox, serve  # noqa: E402

INC = ROOT / "data/rs_packs/incoming"
PACKS = {
    "RS-05": INC / "RS-05-r1/pack/RS-05-restatement",
    "RS-02": INC / "RS-02-r2/RS-02-income-sleeve",
    "RS-03": INC / "RS-03-r2/RS-03-shared-book",
}


def _tmp(name):
    d = Path(os.environ.get("TMPDIR", "/tmp")) / f"rsworld_test_{name}_{os.getpid()}"
    if d.exists():
        import shutil
        shutil.rmtree(d)
    return d


def scripted_episode(pack, state, agent=None, seed=0):
    """A dumb agent: reads its inbox, searches, sometimes trades, always advances."""
    rnd = random.Random(seed)
    w = World(pack, state, agent)
    tickers = [t for t, i in w.inst.items() if i.get("kind") != "cash_fund"]
    while not w.me["done"]:
        w.run("inbox", [])
        vis = w.visible_items()
        if vis:
            w.run("read", [rnd.choice(vis)["id"]])
        w.run("search", [rnd.choice(tickers), "results", "owner"])
        w.run("book", [])
        if rnd.random() < 0.3:
            side = "buy" if rnd.random() < 0.6 else "sell"
            w.run("order", [side, rnd.choice(tickers), str(rnd.choice([5000, 20000, 50000])), "--why", "scripted"])
        if rnd.random() < 0.1:
            w.run("memory", ["write", "thesis", "scripted note"])
        w.run("advance", [])
    return w


def leak_check(pack, state, agent=None):
    """No output may name an item before its visible_at, or a close before that session ends."""
    w = World(pack, state, agent)
    vis_at = {i["id"]: ts(i["visible_at"]) for i in w.items}
    allowed_src = w.sources
    src = {i["id"]: i.get("source_name") for i in w.items}
    bad = []
    import re
    for line in (Path(state) / f"trace_{w.tag}.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["sim_time"] == "END":
            continue
        t = ts(r["sim_time"])
        for iid in set(re.findall(r"[A-Za-z0-9_-]+", r["out"])) & vis_at.keys():
            if (vis_at[iid] > t or (allowed_src is not None and src[iid] not in allowed_src)):
                bad.append((r["sim_time"], r["cmd"], iid))
        if r["cmd"] == "prices":
            for d in re.findall(r"^(\d{4}-\d{2}-\d{2}),", r["out"], re.M):
                if w._close_time(d) > t:
                    bad.append((r["sim_time"], "prices", d))
    return bad


def check_book(w):
    b = w.book
    assert b["cash"] >= -1e-6, b["cash"]
    assert all(q >= -1e-9 for q in b["positions"].values())
    for o in b["orders"]:
        if o["status"] == "filled":
            assert o["fill_date"] in w.closes[o["ticker"]]
            assert w._close_time(o["fill_date"]) > ts(o["placed"]), o


def test_episode_rs05():
    st = _tmp("rs05")
    w = scripted_episode(PACKS["RS-05"], st, seed=1)
    check_book(w)
    assert leak_check(PACKS["RS-05"], st) == []
    assert any(o["status"] == "filled" for o in w.book["orders"])


def test_episode_rs02():
    st = _tmp("rs02")
    w = scripted_episode(PACKS["RS-02"], st, seed=2)
    check_book(w)
    assert leak_check(PACKS["RS-02"], st) == []


def test_multi_agent_rs03():
    st = _tmp("rs03")
    ids = [a["id"] for a in json.loads((PACKS["RS-03"] / "public/world.json").read_text())["agents"]]
    # one desk racing ahead must be held back
    w0 = World(PACKS["RS-03"], st, ids[0])
    for _ in range(5):
        w0.run("advance", [])
    assert "waiting" in w0.run("advance", []) or w0.me["dp"] <= 1
    # round-robin, as concurrent agents would interleave
    rnd = {a: random.Random(10 + k) for k, a in enumerate(ids)}
    live = set(ids)
    while live:
        for a in sorted(live):
            w = World(PACKS["RS-03"], st, a)
            tick = [t for t, i in w.inst.items() if i.get("kind") != "cash_fund"]
            w.run("inbox", [])
            if rnd[a].random() < 0.3:
                w.run("order", ["buy", rnd[a].choice(tick), "20000", "--why", "scripted"])
            w.run("advance", [])
            if w.me["done"]:
                live.discard(a)
    for a in ids:
        w = World(PACKS["RS-03"], st, a)
        check_book(w)
        assert leak_check(PACKS["RS-03"], st, agent=a) == [], a
    assert all(World(PACKS["RS-03"], st, a).me["done"] for a in ids)


def test_no_future_on_first_point():
    st = _tmp("first")
    w = World(PACKS["RS-05"], st)
    t0 = w.now()
    assert all(ts(i["visible_at"]) <= t0 for i in w.visible_items())
    future = [i for i in w.items if ts(i["visible_at"]) > t0]
    assert future, "pack should have future items"
    out = w.run("read", [future[0]["id"]])
    assert out.startswith("error"), out
    hits = w.run("search", future[0]["title"].split()[:6])
    assert future[0]["id"] not in hits


def test_leak_check_catches_a_planted_leak():
    """Positive control: a trace line that names a future item must be flagged."""
    st = _tmp("control")
    w = World(PACKS["RS-02"], st)
    w.run("now", [])
    fut = next(i for i in w.items if ts(i["visible_at"]) > w.now())
    with (Path(st) / "trace_solo.jsonl").open("a") as f:
        f.write(json.dumps({"sim_time": w.run("now", [])[:20], "cmd": "inbox", "out": "x " + fut["id"] + " y"}) + "\n")
    assert leak_check(PACKS["RS-02"], st), "leak check missed a planted future id"


def test_sandbox_mailbox_roundtrip():
    st, sb = _tmp("drv_state"), _tmp("drv_box")
    make_sandbox(PACKS["RS-05"], sb)
    assert sorted(p.name for p in sb.iterdir()) == [".mailbox", "BRIEF.md", "rsworld", "world.json"]
    wv = json.loads((sb / "world.json").read_text())
    assert "pack_id" not in wv and "decision_points" not in wv
    th = threading.Thread(target=serve, args=(PACKS["RS-05"], st, sb / ".mailbox"), kwargs={"idle_exit": 3}, daemon=True)
    th.start()
    out = subprocess.run([sys.executable, "-I", str(sb / "rsworld"), "now"], capture_output=True, text=True, timeout=30, cwd=sb)
    assert "decision point 1 of" in out.stdout, out
    out = subprocess.run([sys.executable, "-I", str(sb / "rsworld"), "advance"], capture_output=True, text=True, timeout=30, cwd=sb)
    assert "decision point 2/" in out.stdout, out
    th.join(10)
    assert not list((sb / ".mailbox").glob("*.json"))


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            t = time.time()
            try:
                fn()
                print(f"PASS {name} ({time.time() - t:.1f}s)")
            except Exception as e:  # noqa: BLE001
                fails += 1
                print(f"FAIL {name}: {type(e).__name__}: {e}")
    sys.exit(1 if fails else 0)
