#!/usr/bin/env python3
"""Compare two T45 run directories byte-for-byte."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

FILES = ("results.json", "REPORT.md")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    if len(argv) != 3:
        print("usage: compare_runs.py DIR_A DIR_B", file=sys.stderr)
        return 2
    first = Path(argv[1]).resolve()
    second = Path(argv[2]).resolve()
    problems = []
    for name in FILES:
        a = first / name
        b = second / name
        if not a.exists() or not b.exists():
            problems.append("missing " + name)
            continue
        ha = sha256(a)
        hb = sha256(b)
        print(f"{name}: {ha}")
        if ha != hb:
            problems.append("different bytes: " + name)
    if problems:
        print("REPRODUCIBILITY FAILED", file=sys.stderr)
        for problem in problems:
            print("  - " + problem, file=sys.stderr)
        return 1
    print(f"reproducibility passed: {len(FILES)} files match byte-for-byte")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
