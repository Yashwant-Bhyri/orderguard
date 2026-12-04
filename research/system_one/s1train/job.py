"""One run_job.sh job that drives up to two lanes, one per selected card. The host allows one job at a time, and we use at most 2 cards.

    run_job.sh inputs/s1train/job.py --plan inputs/s1train/plan_X.json

A plan looks like {"lanes": [[cmd, cmd, ...], [cmd, ...]]}. Each cmd is a list of strings. "{T}" expands to the s1train input
dir, "{O}" to the output dir, and "{PY_TRAIN}" / "{PY_GEN}" to the two virtual environments. Each lane runs its commands in
order on its own card. A failed command stops its lane only. The job ends when every lane has finished.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

W = Path(os.environ["ORDERGUARD_WORKSPACE"])
T = W / "inputs" / "s1train"
O = W / "outputs" / "s1train"
SUBS = {"{T}": str(T), "{O}": str(O), "{PY_TRAIN}": str(W / "venv_g1/bin/python"), "{PY_GEN}": str(W / "venv_vllm/bin/python"),
        "{HUB}": str(W / "hf_home/hub")}


def expand(cmd):
    out = []
    for c in cmd:
        for k, v in SUBS.items():
            c = c.replace(k, v)
        out.append(c)
    return out


def lane(i, card, cmds, status):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=card, PYTHONPATH=str(T), VLLM_WORKER_MULTIPROC_METHOD="spawn", HF_HUB_OFFLINE="1",
               VLLM_RPC_BASE_PATH="/tmp/og_s1_rpc")   # zmq ipc paths must be < 108 chars; the workspace TMPDIR is too long
    for j, cmd in enumerate(cmds):
        cmd = expand(cmd)
        t0 = time.time()
        log = O / "logs" / f"lane{i}_{j:02d}.log"
        print(f"[lane {i} card {card}] start {j}: {' '.join(cmd)[:300]}", flush=True)
        with log.open("w") as f:
            rc = subprocess.run(cmd, cwd=T, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
        print(f"[lane {i} card {card}] done {j} rc={rc} in {(time.time() - t0) / 60:.1f} min (log {log.name})", flush=True)
        status.append((i, j, rc))
        if rc != 0:
            print(f"[lane {i}] stopping after failure; tail:\n" + "".join(log.read_text().splitlines(True)[-25:]), flush=True)
            return


def queue_lane(i, card, qdir, idle_min, status):
    """Pull task files from qdir/pending (oldest first) and run each task's cmds in order on this card.
    A task is {"name": ..., "cmds": [[...], ...]}. Files move to running/, then done/ or failed/. The lane exits after
    idle_min minutes with nothing pending, or when qdir/STOP exists, so idle cards are given back to other users."""
    pend, run, done, fail = (qdir / d for d in ("pending", "running", "done", "failed"))
    for d in (pend, run, done, fail):
        d.mkdir(parents=True, exist_ok=True)
    idle_since = time.time()
    while not (qdir / "STOP").exists():
        tasks = sorted(pend.glob("*.json"))
        claimed = None
        for t in tasks:
            dst = run / f"{t.stem}.lane{i}.json"
            try:
                t.rename(dst)                  # atomic: only one lane wins a task
                claimed = dst
                break
            except FileNotFoundError:
                continue
        if claimed is None:
            if time.time() - idle_since > idle_min * 60:
                print(f"[lane {i}] idle {idle_min} min; exiting", flush=True)
                return
            time.sleep(15)
            continue
        task = json.loads(claimed.read_text())
        sub = []
        lane(f"{i}-{task['name']}", card, task["cmds"], sub)
        status.extend(sub)
        ok = all(rc == 0 for _, _, rc in sub) and len(sub) == len(task["cmds"])
        claimed.rename((done if ok else fail) / claimed.name)
        idle_since = time.time()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan")
    ap.add_argument("--queue", help="queue dir: lanes pull tasks from <queue>/pending")
    ap.add_argument("--idle-min", type=float, default=20)
    a = ap.parse_args()
    if a.queue:
        cards = os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")
        (O / "logs").mkdir(parents=True, exist_ok=True)
        os.makedirs("/tmp/og_s1_rpc", exist_ok=True)
        status = []
        ths = [threading.Thread(target=queue_lane, args=(i, c, Path(a.queue), a.idle_min, status)) for i, c in enumerate(cards)]
        for t in ths:
            t.start()
        for t in ths:
            t.join()
        print("queue runner finished;", sum(1 for s in status if s[2] != 0), "failed commands", flush=True)
        return
    plan = json.loads(Path(a.plan).read_text())
    cards = os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")
    lanes = plan["lanes"]
    assert len(lanes) <= len(cards), f"{len(lanes)} lanes but {len(cards)} card(s)"
    (O / "logs").mkdir(parents=True, exist_ok=True)
    os.makedirs("/tmp/og_s1_rpc", exist_ok=True)
    status = []
    # One lane on several cards (a 27B split across two cards): give that lane every selected card.
    lane_cards = [",".join(cards)] if len(lanes) == 1 else cards
    ths = [threading.Thread(target=lane, args=(i, lane_cards[i], cmds, status)) for i, cmds in enumerate(lanes)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    bad = [s for s in status if s[2] != 0]
    print("job finished;", "failures: " + str(bad) if bad else "all commands ok", flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
