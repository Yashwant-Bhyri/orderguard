from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 5 * 1024 * 1024
bad: list[str] = []
count = 0
largest = 0
total = 0
for path in sorted(ROOT.rglob("*")):
    if not path.is_file():
        continue
    count += 1
    size = path.stat().st_size
    largest = max(largest, size)
    total += size
    if size > LIMIT:
        bad.append(f"oversized {path.relative_to(ROOT)} ({size} bytes)")
    data = path.read_bytes()
    for token in (b"/" + b"Users/", b"/" + b"home/"):
        if token in data:
            bad.append(f"absolute home path in {path.relative_to(ROOT)}")

print(f"artifact_check files={count} largest_bytes={largest} total_bytes={total} problems={len(bad)}")
for item in bad:
    print(f"  {item}")
raise SystemExit(1 if bad else 0)
