#!/usr/bin/env python3
"""Print the human-likeness observations used in REPORT.md from the saved smoke log."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / "smoke_owner_log.jsonl"

HEDGES = ["a bit", "just", "enough", "sort of", "maybe", "perhaps", "i think",
          "no rush", "sorry", "hope that makes sense"]
SLIPS = ["freind", "isnt", "im", "dont", "cant", "wont", "ive", "id", "youre",
         "theyre", "couldnt", "wouldnt", "shouldnt", "didnt", "doesnt", "wasnt",
         "thats", "whats", "teh", "alot", "recieve", "seperate", "definately",
         "probly", "probrably", "tution", "thier", "occured", "beleive"]


def main() -> int:
    if not LOG.exists():
        print(f"FAIL no saved smoke log at {LOG}")
        return 1
    records = [json.loads(line) for line in LOG.read_text().splitlines() if line.strip()]
    texts = [r["message"] for r in records]
    words = [len(t.split()) for t in texts]
    print(f"messages: {len(texts)}")
    print(f"word counts: min {min(words)}, max {max(words)}, mean {sum(words) / len(words):.1f}")
    print(f"messages starting lower-case: {sum(1 for t in texts if t[:1].islower())}")
    print(f"messages containing a question mark: {sum(1 for t in texts if '?' in t)}")
    for hedge in HEDGES:
        n = sum(1 for t in texts if hedge in t.lower())
        if n:
            print(f'hedge "{hedge}": {n} message(s)')
    print("apostrophe-free slips present:")
    found = False
    for slip in SLIPS:
        ids = [r["item_id"] for r in records if re.search(rf"\b{re.escape(slip)}\b", r["message"], re.I)]
        if ids:
            found = True
            print(f'  "{slip}": {len(ids)} message(s) {ids}')
    if not found:
        print("  none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
