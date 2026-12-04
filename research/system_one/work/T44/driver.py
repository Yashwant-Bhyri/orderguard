#!/usr/bin/env python3
"""Run the full T44 pipeline once into a target directory, in order."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = (
    "preregister.py",
    "streamgen.py",
    "checks.py",
    "score.py",
    "make_report.py",
    "verify_report.py",
)
OUTPUTS = (
    "PREREGISTRATION.json",
    "results.json",
    "checks.json",
    "verification.json",
    "REPORT.md",
)


def _clean(outdir: Path) -> None:
    for name in OUTPUTS:
        p = outdir / name
        if p.exists():
            p.unlink()
    art = outdir / "artifacts"
    if art.exists():
        shutil.rmtree(art)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: driver.py OUTPUT_DIR", file=sys.stderr)
        return 2
    outdir = Path(sys.argv[1]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    _clean(outdir)
    for step in STEPS:
        print(f"== {step} ==", flush=True)
        subprocess.run(
            [sys.executable, str(HERE / step), str(outdir)],
            cwd=str(outdir),
            check=True,
        )
    print(f"pipeline complete in {outdir.name}/", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
