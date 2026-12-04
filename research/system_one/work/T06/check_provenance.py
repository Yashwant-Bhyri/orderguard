"""Verify that check.log is exactly one unmodified run block.

Usage: python3 check_provenance.py check.log out/summary.json

The round-6 reviewer caught a shipped log that was a fresh run output plus an
8,192-byte duplicate tail (``tail -c 8192`` appended to the same file).  A
``grep -c SUMMARY`` check cannot see that, because the tail starts mid-line and
carries no second header.  This checker closes that gap:

* exactly one ``SUMMARY`` header;
* the JSON block after it parses and equals ``out/summary.json``;
* no suffix of at least 1024 bytes occurs earlier in the file as a
  non-overlapping substring (the signature of an appended block);
* the file ends cleanly with the summary JSON and a newline.

It prints a one-line PASS/FAIL and exits non-zero on failure.  ``run.sh``
writes the pipeline to a temporary log, runs this checker, and only then moves
the file to ``check.log``.
"""
from __future__ import annotations

import json
import sys

MIN_DUP = 1024
MAX_DUP = 8192


def check(log_path: str, summary_path: str) -> list:
    errors = []
    data = open(log_path, "rb").read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [f"log is not valid UTF-8: {exc}"]

    if not data.endswith(b"\n"):
        errors.append("log does not end with a newline")

    lines = text.splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("SUMMARY ")]
    if len(heads) != 1:
        errors.append(f"expected exactly 1 SUMMARY header, found {len(heads)}")

    logged = None
    if len(heads) == 1:
        block = text.split("SUMMARY ", 1)[1]
        try:
            logged = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append(f"SUMMARY block is not valid JSON: {exc}")
        try:
            expected = json.load(open(summary_path, encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"cannot read {summary_path}: {exc}")
        else:
            if logged != expected:
                errors.append(
                    f"SUMMARY block in log does not equal {summary_path}")

    n = len(data)
    limit = min(MAX_DUP, n // 2)
    dup = None
    for length in range(limit, MIN_DUP - 1, -1):
        tail = data[n - length:]
        pos = data.find(tail, 0, n - length)
        if pos != -1:
            dup = (length, pos)
            break
    if dup is not None:
        length, pos = dup
        errors.append(
            f"appended duplicate block: last {length} bytes also occur at "
            f"offset {pos} (log is {n} bytes)")
    return errors


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("usage: check_provenance.py LOG SUMMARY_JSON")
        return 2
    errors = check(argv[0], argv[1])
    if errors:
        print("provenance: FAIL")
        for e in errors:
            print("  - " + e)
        return 1
    print(f"provenance: PASS ({argv[0]} is one clean run block, "
          f"summary equals {argv[1]}, no appended duplicate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
