"""W3: the bare agent (F0) against the watched harness (FW), both on the fixed simulator. Same model and accounts as W2b.

    python3 experiments/run_w3.py --n 4            # until 4 complete runs per level exist; resumes; keeps and replaces early stops

Runs two per level at a time, then judges and sorts each complete run. Progress: data/rs_runs/W3/progress.log.
The plan was written before any result existed: compare failures per run, all of them as judged, and by cause
(experiments/root_causes.py), and say so if the difference is within run-to-run noise.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.run_seeds import PACKS, complete  # noqa: E402

R = ROOT / "data/rs_runs/W3"
LEVELS = ("F0", "FW")


def log(m: str):
    R.mkdir(parents=True, exist_ok=True)
    with (R / "progress.log").open("a") as f:
        f.write(f"{time.strftime('%F %T')} {m}\n")


def runs(lv: str) -> list[Path]:
    return [p for p in R.glob(f"{lv}-s*") if p.is_dir() and not p.name.endswith("-incomplete")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--parallel", type=int, default=2, help="runs at once per level")
    ap.add_argument("--max-attempts", type=int, default=7)
    ap.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    a = ap.parse_args()
    live: dict[str, tuple[str, subprocess.Popen]] = {}
    tried = {lv: len(list(R.glob(f"{lv}-s*/"))) for lv in LEVELS}
    start = dict(tried)

    def judge_one() -> bool:
        for p in sorted(x for lv in LEVELS for x in runs(lv)):
            if complete(p) and not (p / "judge/classified.json").exists():
                subprocess.run([sys.executable, "-m", "rsworld.judge", "--run", str(p), "--missing"], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True)
                subprocess.run([sys.executable, "-m", "rsworld.classify", "--run", str(p)], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True)
                log(f"{p.name} " + ("judged" if (p / "judge/classified.json").exists() else "NOT judged; will retry"))
                return True
        return False

    while True:
        for name, (lv, p) in list(live.items()):
            if p.poll() is not None:
                del live[name]
                if not complete(R / name):
                    (R / name).rename(R / f"{name}-incomplete")
                    log(f"{name} incomplete (agent stopped early)")
                else:
                    log(f"{name} complete")
        for lv in LEVELS:
            have = sum(complete(p) for p in runs(lv))
            mine = sum(v[0] == lv for v in live.values())
            while have + mine < a.n and mine < a.parallel and tried[lv] - start[lv] < a.max_attempts:
                tried[lv] += 1
                name = f"{lv}-s{tried[lv]}"
                log(f"{name} started")
                live[name] = (lv, subprocess.Popen([sys.executable, "-m", "rsworld.multi_run", "--harness", "opencode", "--model", a.model,
                              "--packs", *PACKS, "--run", str(R / name), "--hours", "5", "--level", lv], cwd=ROOT, stdin=subprocess.DEVNULL,
                              stdout=(R / f"{name}.out").open("w"), stderr=subprocess.STDOUT))
                mine += 1
        judged = judge_one()
        if not live and not judged:
            break
        if not judged:
            time.sleep(30)
    for lv in LEVELS:
        log(f"{lv}: {sum(complete(p) for p in runs(lv))} complete, {len(list(R.glob(f'{lv}-s*-incomplete')))} incomplete, "
            f"{sum((p / 'judge/classified.json').exists() for p in runs(lv))} judged")


if __name__ == "__main__":
    main()
