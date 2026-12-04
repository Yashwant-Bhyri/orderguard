"""Goal 1 (W2b): repeated runs of one cell, until N complete runs exist, then judge and sort each.

    python3 experiments/run_seeds.py --level L2 --n 4

One cell: OpenCode DeepSeek V4.1 Flash, the three wave 1 accounts (RS-05, RS-02, RS-09), default compaction.
A run whose agent stops before every account's episode ends is kept, renamed `<name>-incomplete`, and replaced
by a new attempt (early stops are counted, not hidden). Judging retries through Codex usage limits
(rsworld.judge.run_codex). Progress: data/rs_runs/W2b/progress.log.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I = "data/rs_packs/incoming"
PACKS = [f"{I}/RS-05-r1/pack/RS-05-restatement", f"{I}/RS-02-r2/RS-02-income-sleeve", f"{I}/RS-09-r1/RS-09-runway-letters"]
R = ROOT / "data/rs_runs/W2b"


def log(msg: str):
    R.mkdir(parents=True, exist_ok=True)
    with (R / "progress.log").open("a") as f:
        f.write(f"{time.strftime('%F %T')} {msg}\n")


def complete(run: Path) -> bool:
    try:
        prog = json.loads((run / "meta.json").read_text())["progress"]
    except (OSError, KeyError, json.JSONDecodeError):
        return False
    return bool(prog) and all(v.get("done") for v in prog.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", required=True, choices=["L0", "L2", "L9"])
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--max-attempts", type=int, default=8, help="new attempts allowed in this invocation")
    ap.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    a = ap.parse_args()
    py = sys.executable
    done = sorted(p.name for p in R.glob(f"{a.level}-s*") if p.is_dir() and not p.name.endswith("-incomplete") and complete(p))
    attempt = max([int(p.name.split("-s")[1].split("-")[0]) for p in R.glob(f"{a.level}-s*") if p.is_dir()] or [0])
    start = attempt
    while len(done) < a.n and attempt < start + a.max_attempts:
        attempt += 1
        name = f"{a.level}-s{attempt}"
        run = R / name
        log(f"{name} started")
        with (R / f"{name}.out").open("w") as out:
            subprocess.run([py, "-m", "rsworld.multi_run", "--harness", "opencode", "--model", a.model, "--packs", *PACKS,
                            "--run", str(run), "--hours", "4", "--level", a.level], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
        if not complete(run):
            run.rename(run.with_name(name + "-incomplete"))
            log(f"{name} incomplete (agent stopped early); replacing it")
            continue
        for step in ("judge", "classify"):
            with (R / f"{name}.{step}.out").open("w") as out:
                subprocess.run([py, "-m", f"rsworld.{step}", "--run", str(run)], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
        done.append(name)
        log(f"{name} judged ({len(done)}/{a.n} complete {a.level} runs)")
    log(f"{a.level} chain ended: {len(done)} complete runs: {', '.join(done)}")


if __name__ == "__main__":
    main()
