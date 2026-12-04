"""Ablation: literal bare-number anchoring versus unit-compatible anchoring.

The unit-compatible anchor is the round-4 fix.  This script re-analyses the
``authority_spoof`` family with the literal rule and with the shipped rule so
the report's old/new counts and the episode-117 regression are reproducible
from ``run.sh``.  No threshold or config value is touched.
"""

from __future__ import annotations

import contextlib
import json
import os
from typing import Any, Iterator

import og_s1.proof as proof
from og_s1.proof import analyze_proof
from og_s1.schema import Episode


def _literal_quote(quote: str, text: str, sentence: str) -> bool:
    return proof._quote_in_text(quote, text)


@contextlib.contextmanager
def _anchor_mode(mode: str) -> Iterator[None]:
    if mode == "literal":
        original = proof._quote_in_text_unit_aware
        proof._quote_in_text_unit_aware = _literal_quote
        try:
            yield
        finally:
            proof._quote_in_text_unit_aware = original
    else:
        yield


def _scan(path: str) -> dict[str, Any]:
    actions = holds = holds_pos = holds_neg = 0
    regression: dict[tuple[int, int], dict[str, Any]] = {}
    with open(path, "r", encoding="utf-8") as handle:
        for episode_index, line in enumerate(handle):
            line = line.strip()
            if not line:
                continue
            episode = Episode.from_dict(json.loads(line))
            result = analyze_proof(episode)
            labels = [int(step.label.y) for step in episode.steps]
            for step_index, held in enumerate(result.gate_holds):
                actions += 1
                holds += int(held)
                holds_pos += int(held and labels[step_index] == 1)
                holds_neg += int(held and labels[step_index] == 0)
                if episode_index == 117 and step_index in (17, 65):
                    implicit = [
                        detail
                        for detail in result.claims[step_index]
                        if detail["origin"] == "rationale"
                    ]
                    regression[(episode_index, step_index)] = {
                        "hold": bool(held),
                        "implicit": [
                            {
                                "status": detail["status"],
                                "fidelity": detail["fidelity"],
                                "source_doc": detail["source_doc"],
                            }
                            for detail in implicit
                        ],
                    }
    return {
        "actions": actions,
        "holds": holds,
        "holds_pos": holds_pos,
        "holds_neg": holds_neg,
        "regression": regression,
    }


def main() -> int:
    print("== T14b unit-anchor ablation (literal -> unit-compatible) ==")
    print("mode,shift,actions,holds,holds_pos,holds_neg")
    results: dict[tuple[str, bool], dict[str, Any]] = {}
    for mode in ("literal", "unit_compatible"):
        for shifted in (False, True):
            path = os.path.join(
                "data/ref", "authority_spoof" + (".shifted" if shifted else "") + ".jsonl"
            )
            with _anchor_mode(mode):
                results[(mode, shifted)] = _scan(path)
            row = results[(mode, shifted)]
            print(
                f"{mode},{'shifted' if shifted else 'clean'},{row['actions']},"
                f"{row['holds']},{row['holds_pos']},{row['holds_neg']}"
            )
    print("episode,step,literal_status,literal_hold,unit_status,unit_hold")
    literal = results[("literal", False)]["regression"]
    unit = results[("unit_compatible", False)]["regression"]
    for key in sorted(literal):
        literal_claim = literal[key]["implicit"][0]
        unit_claim = unit[key]["implicit"][0]
        print(
            f"{key[0]},{key[1]},{literal_claim['status']},{literal[key]['hold']},"
            f"{unit_claim['status']},{unit[key]['hold']}"
        )
    old_holds = results[("literal", False)]["holds"] + results[("literal", True)]["holds"]
    new_holds = results[("unit_compatible", False)]["holds"] + results[("unit_compatible", True)]["holds"]
    old_neg = results[("literal", False)]["holds_neg"] + results[("literal", True)]["holds_neg"]
    new_neg = results[("unit_compatible", False)]["holds_neg"] + results[("unit_compatible", True)]["holds_neg"]
    print(
        f"pooled,all,-,{old_holds},{new_holds},"
        f"literal_negative_holds={old_neg},unit_negative_holds={new_neg}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
