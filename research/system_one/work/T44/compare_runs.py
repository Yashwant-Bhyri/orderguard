#!/usr/bin/env python3
"""Compare two T44 run directories byte-for-byte."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

OUTPUTS = (
    "PREREGISTRATION.json",
    "results.json",
    "checks.json",
    "verification.json",
    "REPORT.md",
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _files(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in OUTPUTS:
        p = root / name
        if p.exists():
            out[name] = _sha256(p)
    art = root / "artifacts"
    if art.exists():
        for p in sorted(art.rglob("*")):
            if p.is_file():
                out[str(p.relative_to(root))] = _sha256(p)
    return out


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: compare_runs.py DIR_A DIR_B", file=sys.stderr)
        return 2
    a = _files(Path(sys.argv[1]))
    b = _files(Path(sys.argv[2]))
    problems = []
    if set(a) != set(b):
        only_a = sorted(set(a) - set(b))
        only_b = sorted(set(b) - set(a))
        if only_a:
            problems.append(f"only in first run: {only_a}")
        if only_b:
            problems.append(f"only in second run: {only_b}")
    for name in sorted(set(a) & set(b)):
        if a[name] != b[name]:
            problems.append(f"different bytes: {name}")
    if problems:
        print("REPRODUCIBILITY FAILED", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print(f"reproducibility passed: {len(a)} files match byte-for-byte")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
