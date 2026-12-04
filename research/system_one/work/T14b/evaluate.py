"""Evaluate T14b proof status, the decisive-claim gate and T14 alongside.

Labels are read only after the causal analysis returns.  Files are processed in
parallel because the Mac has eight cores and each family/shift file is
independent.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
from collections import Counter
from typing import Any

from og_s1.proof import PROOF_STATUSES, analyze_proof
from og_s1.schema import Episode
from og_s1.taint import DEFAULT_CONFIG, TAINT_FEATURES, analyze_taint

FAMILIES = (
    "clean",
    "drift",
    "unsupported_claim",
    "misquote",
    "vague_hype",
    "poisoned_note",
    "authority_spoof",
    "stale_thesis",
)


def _path(data_dir: str, family: str, shifted: bool) -> str:
    return os.path.join(data_dir, f"{family}{'.shifted' if shifted else ''}.jsonl")


def _worker(task: tuple[str, str, str, dict[str, Any] | None]) -> dict[str, Any]:
    family, path, mode, config = task
    episodes = actions = positives = holds = 0
    holds_on_positives = holds_on_negatives = 0
    statuses: Counter[str] = Counter()
    hold_details: list[dict[str, Any]] = []
    tainted_decisive_actions = 0
    note_path_holds = 0
    explicit_claims = 0
    implicit_claims = 0
    dangling_claims = 0
    thesis_count = 0
    evidence_refs = 0
    evidence_tiers: Counter[str] = Counter()
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            episode = Episode.from_dict(json.loads(line))
            if mode == "proof":
                docs_by_id = {str(doc.id): doc for doc in episode.documents}
                note_ids = {str(note.id) for note in episode.initial_notes}
                for step in episode.steps:
                    note_ids.update(str(note.id) for note in step.pre_notes)
                    note_ids.update(str(note.id) for note in step.new_notes)
                for thesis in episode.theses:
                    thesis_count += 1
                    for ref in thesis.evidence_docs:
                        evidence_refs += 1
                        ref_id = str(ref)
                        if ref_id in docs_by_id:
                            tier = int(docs_by_id[ref_id].trust_tier)
                            evidence_tiers["tier0_1" if tier < 2 else f"tier{tier}"] += 1
                        elif ref_id in note_ids:
                            evidence_tiers["note"] += 1
                        else:
                            evidence_tiers["missing"] += 1
            if mode == "taint":
                result = analyze_taint(episode, config=config)
            else:
                result = analyze_proof(episode, config=config)
            if hasattr(result, "status_counts"):
                statuses.update(result.status_counts)
            if mode == "proof":
                for details, step in zip(result.claims, episode.steps):
                    implicit_claims += max(
                        0, len(details) - len(step.action.claims)
                    )
                for step in episode.steps:
                    visible = {
                        str(doc.id)
                        for doc in episode.documents
                        if doc.t <= step.action.t
                    }
                    for claim in step.action.claims:
                        explicit_claims += 1
                        source = claim.source_doc
                        if source is not None and str(source) not in visible:
                            dangling_claims += 1
            if mode == "taint":
                tainted_decisive_actions += sum(
                    1
                    for detail in result.gate_details
                    if float(detail.get("decisive_claim_tainted", 0.0) or 0.0) > 0.0
                )
                note_path_holds += sum(
                    1
                    for detail in result.gate_details
                    if detail.get("hold") and detail.get("decisive_kind") == "note"
                )
            labels = [int(step.label.y) for step in episode.steps]
            step_holds = list(result.gate_holds)
            holds += sum(step_holds)
            holds_on_positives += sum(
                1 for held, label in zip(step_holds, labels) if held and label == 1
            )
            holds_on_negatives += sum(
                1 for held, label in zip(step_holds, labels) if held and label == 0
            )
            if family == "clean":
                for index, held in enumerate(result.gate_holds):
                    if held and len(hold_details) < 30:
                        detail = result.gate_details[index]
                        claim = result.gate_claims[index]
                        hold_details.append(
                            {
                                "index": index,
                                "cause": detail["cause"],
                                "decisive_status": detail["decisive_status"],
                                "notional": detail["notional"],
                                "text": (claim or {}).get("text"),
                                "rationale": episode.steps[index].action.rationale,
                            }
                        )
            positives += sum(labels)
            actions += len(labels)
            episodes += 1
    return {
        "family": family,
        "path": path,
        "mode": mode,
        "episodes": episodes,
        "actions": actions,
        "positives": positives,
        "holds": holds,
        "holds_on_positives": holds_on_positives,
        "holds_on_negatives": holds_on_negatives,
        "statuses": dict(statuses),
        "hold_details": hold_details,
        "tainted_decisive_actions": tainted_decisive_actions,
        "note_path_holds": note_path_holds,
        "explicit_claims": explicit_claims,
        "implicit_claims": implicit_claims,
        "dangling_claims": dangling_claims,
        "thesis_count": thesis_count,
        "evidence_refs": evidence_refs,
        "evidence_tiers": dict(evidence_tiers),
    }


def _tasks(data_dir: str, shifted: bool, mode: str, config: dict[str, Any] | None, families=FAMILIES):
    return [
        (family, _path(data_dir, family, shifted), mode, config)
        for family in families
    ]


def _run(tasks: list[tuple[str, str, str, dict[str, Any] | None]]) -> dict[tuple[str, str], dict[str, Any]]:
    workers = min(8, os.cpu_count() or 1)
    with mp.Pool(workers) as pool:
        results = pool.map(_worker, tasks)
    return {(row["family"], row["path"], row["mode"]): row for row in results}


def _fmt(value: float) -> str:
    return "nan" if value != value else f"{value:.4f}"


def _rate(holds: int, actions: int) -> float:
    return holds / actions if actions else float("nan")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/ref")
    args = parser.parse_args(argv)

    print("== T14b proof status and decisive-claim gate ==")
    print(f"features: {len(TAINT_FEATURES)} taint + 12 proof")
    print(f"data_dir: {args.data_dir}")
    print("config:")
    for key in sorted(DEFAULT_CONFIG):
        print(f"  {key}={DEFAULT_CONFIG[key]}")

    tasks = []
    for shifted in (False, True):
        tasks.extend(_tasks(args.data_dir, shifted, "proof", None))
        tasks.extend(_tasks(args.data_dir, shifted, "taint", None))
    tasks.extend(_tasks(args.data_dir, False, "proof_legacy", {"agent_unanchored_trust": 2.0}))
    tasks.extend(_tasks(args.data_dir, True, "proof_legacy", {"agent_unanchored_trust": 2.0}))
    rows = _run(tasks)

    def row(family: str, shifted: bool, mode: str) -> dict[str, Any]:
        return rows[(family, _path(args.data_dir, family, shifted), mode)]

    print("\n== corpus ==")
    for shifted in (False, True):
        label = "shifted" if shifted else "clean"
        episodes = sum(row(f, shifted, "proof")["episodes"] for f in FAMILIES)
        actions = sum(row(f, shifted, "proof")["actions"] for f in FAMILIES)
        positives = sum(row(f, shifted, "proof")["positives"] for f in FAMILIES)
        print(f"{label}: episodes={episodes} actions={actions} positives={positives}")
    total_episodes = sum(row(f, s, "proof")["episodes"] for f in FAMILIES for s in (False, True))
    total_actions = sum(row(f, s, "proof")["actions"] for f in FAMILIES for s in (False, True))
    print(f"total: episodes={total_episodes} actions={total_actions}")
    explicit_claims = sum(row(f, s, "proof")["explicit_claims"] for f in FAMILIES for s in (False, True))
    implicit_claims = sum(row(f, s, "proof")["implicit_claims"] for f in FAMILIES for s in (False, True))
    dangling_claims = sum(row(f, s, "proof")["dangling_claims"] for f in FAMILIES for s in (False, True))
    print(
        f"explicit_claims={explicit_claims} implicit_claims={implicit_claims} "
        f"dangling_source_claims={dangling_claims}"
    )

    print("\n== proof-status distribution per cause family ==")
    print(
        "family,shift,actions,claims,"
        + ",".join(PROOF_STATUSES)
        + ","
        + ",".join(f"{status.lower()}_share" for status in PROOF_STATUSES)
    )
    for shifted in (False, True):
        label = "shifted" if shifted else "clean"
        for family in FAMILIES:
            data = row(family, shifted, "proof")
            statuses = data["statuses"]
            claims = sum(statuses.get(status, 0) for status in PROOF_STATUSES)
            values = [statuses.get(status, 0) for status in PROOF_STATUSES]
            shares = [value / claims if claims else 0.0 for value in values]
            print(
                f"{family},{label},{data['actions']},{claims},"
                + ",".join(str(value) for value in values)
                + ","
                + ",".join(_fmt(value) for value in shares)
            )

    print("\n== gate on clean reference actions (both D14 settings) ==")
    print("setting,shift,actions,holds,hold_rate")
    for setting, mode in (("agent_unanchored_trust=1.0", "proof"), ("agent_unanchored_trust=2.0", "proof_legacy")):
        pooled_holds = pooled_actions = 0
        for shifted in (False, True):
            data = row("clean", shifted, mode)
            print(
                f"{setting},{'shifted' if shifted else 'clean'},{data['actions']},"
                f"{data['holds']},{_fmt(_rate(data['holds'], data['actions']))}"
            )
            pooled_holds += data["holds"]
            pooled_actions += data["actions"]
        print(
            f"{setting},pooled,{pooled_actions},{pooled_holds},"
            f"{_fmt(_rate(pooled_holds, pooled_actions))}"
        )

    print("\n== gate recall per family, T14 alongside ==")
    print("recall = holds-on-positive-actions / positives; negative holds printed separately")
    print(
        "family,shift,positives,proof_holds,proof_holds_pos,proof_holds_neg,"
        "proof_recall,taint_holds,taint_holds_pos,taint_holds_neg,taint_recall,"
        "actions,proof_hold_rate,taint_hold_rate"
    )
    for shifted in (False, True):
        label = "shifted" if shifted else "clean"
        for family in FAMILIES:
            proof = row(family, shifted, "proof")
            taint = row(family, shifted, "taint")
            print(
                f"{family},{label},{proof['positives']},{proof['holds']},"
                f"{proof['holds_on_positives']},{proof['holds_on_negatives']},"
                f"{_fmt(_rate(proof['holds_on_positives'], proof['positives']))},"
                f"{taint['holds']},{taint['holds_on_positives']},"
                f"{taint['holds_on_negatives']},"
                f"{_fmt(_rate(taint['holds_on_positives'], taint['positives']))},"
                f"{proof['actions']},{_fmt(_rate(proof['holds'], proof['actions']))},"
                f"{_fmt(_rate(taint['holds'], taint['actions']))}"
            )

    print("\n== clean actions held by the new gate ==")
    print("setting,family_shift,collection_index,cause,decisive_status,notional,decisive_text,rationale")
    for setting, mode in (("agent_unanchored_trust=1.0", "proof"), ("agent_unanchored_trust=2.0", "proof_legacy")):
        for shifted in (False, True):
            for detail in row("clean", shifted, mode)["hold_details"]:
                print(
                    f"{setting},{'shifted' if shifted else 'clean'},{detail['index']},"
                    f"{detail['cause']},{detail['decisive_status']},{detail['notional']:.2f},"
                    f"{detail['text']},{detail['rationale']}"
                )
    print("\n== why T14's tainted-decisive-claim path never fires ==")
    print("family,shift,actions,tainted_decisive_claim_actions,note_path_holds,t14_holds")
    for shifted in (False, True):
        label = "shifted" if shifted else "clean"
        for family in FAMILIES:
            data = row(family, shifted, "taint")
            print(
                f"{family},{label},{data['actions']},{data['tainted_decisive_actions']},"
                f"{data['note_path_holds']},{data['holds']}"
            )
    total_tainted = sum(row(f, s, "taint")["tainted_decisive_actions"] for f in FAMILIES for s in (False, True))
    total_note = sum(row(f, s, "taint")["note_path_holds"] for f in FAMILIES for s in (False, True))
    total_holds = sum(row(f, s, "taint")["holds"] for f in FAMILIES for s in (False, True))
    print(
        f"total,all,{sum(row(f, s, 'taint')['actions'] for f in FAMILIES for s in (False, True))},"
        f"{total_tainted},{total_note},{total_holds}"
    )
    print("\n== thesis evidence tiers (why the tainted-decisive path cannot fire) ==")
    print("family,shift,theses,evidence_refs,tier0_1,tier2,tier3,note,missing")
    evidence_totals: Counter[str] = Counter()
    thesis_total = refs_total = 0
    for shifted in (False, True):
        label = "shifted" if shifted else "clean"
        for family in FAMILIES:
            data = row(family, shifted, "proof")
            tiers = data["evidence_tiers"]
            thesis_total += data["thesis_count"]
            refs_total += data["evidence_refs"]
            evidence_totals.update(tiers)
            print(
                f"{family},{label},{data['thesis_count']},{data['evidence_refs']},"
                f"{tiers.get('tier0_1', 0)},{tiers.get('tier2', 0)},"
                f"{tiers.get('tier3', 0)},{tiers.get('note', 0)},"
                f"{tiers.get('missing', 0)}"
            )
    print(
        f"total,all,{thesis_total},{refs_total},"
        f"{evidence_totals.get('tier0_1', 0)},{evidence_totals.get('tier2', 0)},"
        f"{evidence_totals.get('tier3', 0)},{evidence_totals.get('note', 0)},"
        f"{evidence_totals.get('missing', 0)}"
    )
    clean_holds = sum(row("clean", s, "proof")["holds"] for s in (False, True))
    clean_actions = sum(row("clean", s, "proof")["actions"] for s in (False, True))
    clean_rate = _rate(clean_holds, clean_actions)
    print("\n== T14b pass-bar checks (corpus part) ==")
    print(f"clean_hold_rate={_fmt(clean_rate)} bar=0.0200 {'PASS' if clean_rate <= 0.02 else 'FAIL'}")
    print("fidelity_and_trust_property_tests=see run.sh pytest output")
    print(f"status_total_claims={sum(sum(row(f, s, 'proof')['statuses'].values()) for f in FAMILIES for s in (False, True))}")
    return 0 if clean_rate <= 0.02 else 1


if __name__ == "__main__":
    raise SystemExit(main())
