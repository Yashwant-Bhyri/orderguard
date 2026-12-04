"""Finish W2b: the last two runs (L2-s11, L9-s12), then judge and sort every complete run that has no verdicts yet.
Skips runs listed on the command line (another job is judging those)."""
import json, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "data/rs_runs/W2b"; skip = set(sys.argv[1:]); py = sys.executable
sys.path.insert(0, str(ROOT))
from experiments.run_seeds import PACKS, complete, log
new = []
for name in ("L2-s11", "L9-s12"):
    if not (R / name).exists():
        log(f"{name} started")
        new.append(subprocess.Popen([py, "-m", "rsworld.multi_run", "--harness", "opencode", "--model", "opencode-go/deepseek-v4.1-flash",
                   "--packs", *PACKS, "--run", str(R / name), "--hours", "4", "--level", name[:2]], cwd=ROOT,
                   stdout=(R / f"{name}.out").open("w"), stderr=subprocess.STDOUT))
def pending():
    return [r for r in sorted(R.iterdir()) if r.is_dir() and r.name not in skip and complete(r) and not (r / "judge/classified.json").exists()]
while pending() or any(p.poll() is None for p in new):
    todo = pending()
    if not todo:
        time.sleep(30); continue
    r = todo[0]
    subprocess.run([py, "-m", "rsworld.judge", "--run", str(r), "--missing"], cwd=ROOT, capture_output=True)
    subprocess.run([py, "-m", "rsworld.classify", "--run", str(r)], cwd=ROOT, capture_output=True)
    log(f"{r.name} judged")
for n in ("L2-s11", "L9-s12"):
    print(n, "complete" if complete(R / n) else "INCOMPLETE")
