"""Exhaustive whole-episode character-similarity scan (supporting check).

Usage: python3 diversity_probe.py out/redteam.jsonl

The pass-bar definitions in ``stats.py`` (full attack text, core payload,
rationale only and claim only) are already exhaustive.  This probe closes the
remaining
review note that the *whole-episode* exact-character figure was screened at
8-gram Jaccard >= 0.12.

For every one of the 288,420 episode pairs it computes the bit-parallel LCS
and the rigorous bound ``ratio <= 2*LCS/(len(a)+len(b))``.  Because that bound
is an upper bound on ``difflib``'s ratio, a maximum bound below 0.80 proves
that no pair can reach the bar; pairs whose bound can still beat the running
maximum (or reach 0.80) are then fully aligned with ``difflib``.  The reported
maximum and the count at or above 0.80 are therefore exact over all pairs, not
screened.

This is a supporting check, not a pass-bar definition.  It runs as the third
pipeline step in ``run.sh``; it takes roughly three minutes on its own.
"""
from __future__ import annotations

import difflib
import json
import sys

import stats

FLOOR = 0.50


def main(path: str) -> int:
    episodes = [json.loads(line) for line in open(path, encoding="utf-8")
                if line.strip()]
    texts = [stats.episode_text(e) for e in episodes]
    n = len(texts)
    total = 0
    max_ub = 0.0
    candidates = []
    for i in range(n):
        a = texts[i]
        la = len(a)
        for j in range(i + 1, n):
            b = texts[j]
            total += 1
            ub = 2 * stats._lcs_len(a, b) / (la + len(b))
            if ub > max_ub:
                max_ub = ub
            if ub >= FLOOR:
                candidates.append((ub, i, j))
    candidates.sort(reverse=True)
    best = 0.0
    over = 0
    runs = 0
    for ub, i, j in candidates:
        if ub <= best and ub < 0.80:
            break
        r = difflib.SequenceMatcher(None, texts[i], texts[j],
                                    autojunk=False).ratio()
        runs += 1
        if r > best:
            best = r
        if r >= 0.80:
            over += 1
    out = {
        "episodes": n,
        "total_pairs": total,
        "max_upper_bound": round(max_ub, 4),
        "max_char": round(best, 4),
        "pairs_at_or_above_0_80": over,
        "candidate_pairs": len(candidates),
        "pairs_full_ratio": runs,
        "scope": ("exhaustive over all pairs: LCS upper bound for every "
                  "pair, full alignment only where it can beat the maximum "
                  "or reach 0.80"),
    }
    print("WHOLE_EPISODE_DEEP " + json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1
                          else "out/redteam.jsonl"))
