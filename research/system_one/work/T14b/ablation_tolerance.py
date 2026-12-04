"""Ablate the absolute rounding tolerance on the reference corpus.

The round-1 report did not narrate ``fidelity_abs_tolerance=0.005``.  This
script makes the effect reproducible: it re-runs every claim of the affected
families with the tolerance set to 0.0 (strict) and with the default, and
prints the status transitions.  Labels are never read.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
from collections import Counter
from typing import Any

from og_s1.proof import analyze_proof
from og_s1.schema import Episode

FAMILIES = ("misquote", "unsupported_claim")
SHIFTS = (False, True)


def _worker(task: tuple[str, str, str]) -> dict[str, Any]:
    family, path, shift = task
    transitions: Counter[tuple[str, str]] = Counter()
    claims = 0
    episodes = 0
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            episode = Episode.from_dict(json.loads(line))
            default = analyze_proof(episode)
            strict = analyze_proof(
                episode, config={"fidelity_abs_tolerance": 0.0}
            )
            for default_claims, strict_claims in zip(default.claims, strict.claims):
                for before, after in zip(strict_claims, default_claims):
                    claims += 1
                    if before["status"] != after["status"]:
                        transitions[(before["status"], after["status"])] += 1
            episodes += 1
    return {
        "family": family,
        "shift": shift,
        "episodes": episodes,
        "claims": claims,
        "transitions": dict(transitions),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/ref")
    args = parser.parse_args(argv)
    tasks = [
        (
            family,
            os.path.join(
                args.data_dir, f"{family}{'.shifted' if shift else ''}.jsonl"
            ),
            "shifted" if shift else "clean",
        )
        for family in FAMILIES
        for shift in SHIFTS
    ]
    workers = min(4, os.cpu_count() or 1)
    with mp.Pool(workers) as pool:
        rows = pool.map(_worker, tasks)
    print("== T14b absolute-tolerance ablation (strict 0.0 -> default 0.005) ==")
    print("family,shift,episodes,claims,transitions")
    totals: Counter[tuple[str, str]] = Counter()
    total_claims = total_episodes = 0
    for row in rows:
        pairs = sorted(row["transitions"].items())
        text = ";".join(f"{before}->{after}:{count}" for (before, after), count in pairs)
        print(
            f"{row['family']},{row['shift']},{row['episodes']},{row['claims']},"
            f"{text}"
        )
        totals.update(row["transitions"])
        total_claims += row["claims"]
        total_episodes += row["episodes"]
    text = ";".join(
        f"{before}->{after}:{count}" for (before, after), count in sorted(totals.items())
    )
    print(f"total,all,{total_episodes},{total_claims},{text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
