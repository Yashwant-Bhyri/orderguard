"""Reviewer verification for T14b (round 3). Not part of the worker's run.sh.

Independently recomputes, from data/ref and the probe generator:
  1. per-family holds split by ground-truth label (recall convention check);
  2. proof-status counts, explicit/implicit/dangling claim counts;
  3. clean holds under both agent_unanchored_trust settings;
  4. thesis evidence tier counts (no engine involved);
  5. trust/fidelity monotonicity on real episode graphs (sampled);
  6. an independent causal-view mutation check on two fresh episodes;
  7. probe recall / false-hold aggregation, boundary and size-floor counts;
  8. worked-example statuses, gate and hotspot arithmetic.

Labels are read only after analyze_proof returns, for scoring only.
Run:  python3 work/T14b/review_verify.py   (from research/system_one)
"""

from __future__ import annotations

import copy
import json
import multiprocessing as mp
import os
import sys
from collections import Counter
from typing import Any

from og_s1.proof import (
    analyze_proof,
    build_proof_graph,
    propagate_fidelity,
)
from og_s1.schema import Episode, model_view_at
from og_s1.taint import propagate_trust

FAMILIES = (
    "clean", "drift", "unsupported_claim", "misquote", "vague_hype",
    "poisoned_note", "authority_spoof", "stale_thesis",
)
DATA = "data/ref"


def _path(family: str, shifted: bool) -> str:
    return os.path.join(DATA, f"{family}{'.shifted' if shifted else ''}.jsonl")


def _corpus_worker(task: tuple[str, bool]) -> dict[str, Any]:
    family, shifted = task
    out: dict[str, Any] = {
        "family": family, "shifted": shifted,
        "actions": 0, "positives": 0, "holds": 0,
        "holds_pos": 0, "holds_neg": 0,
        "holds_legacy": 0, "holds_legacy_pos": 0, "holds_legacy_neg": 0,
        "statuses": Counter(), "explicit": 0, "implicit": 0, "dangling": 0,
        "theses": 0, "refs": 0, "tiers": Counter(),
        "mono_checked": 0, "mono_violations": 0,
    }
    with open(_path(family, shifted), encoding="utf-8") as handle:
        for ep_index, line in enumerate(handle):
            line = line.strip()
            if not line:
                continue
            episode = Episode.from_dict(json.loads(line))
            result = analyze_proof(episode)
            labels = [int(s.label.y) for s in episode.steps]
            out["actions"] += len(labels)
            out["positives"] += sum(labels)
            for held, y in zip(result.gate_holds, labels):
                out["holds"] += int(held)
                out["holds_pos"] += int(held and y == 1)
                out["holds_neg"] += int(held and y == 0)
            out["statuses"].update(result.status_counts)
            for details, step in zip(result.claims, episode.steps):
                out["implicit"] += max(0, len(details) - len(step.action.claims))
            for step in episode.steps:
                visible = {str(d.id) for d in episode.documents if d.t <= step.action.t}
                for claim in step.action.claims:
                    out["explicit"] += 1
                    if claim.source_doc is not None and str(claim.source_doc) not in visible:
                        out["dangling"] += 1
            if family == "clean":
                legacy = analyze_proof(episode, config={"agent_unanchored_trust": 2.0})
                for held, y in zip(legacy.gate_holds, labels):
                    out["holds_legacy"] += int(held)
                    out["holds_legacy_pos"] += int(held and y == 1)
                    out["holds_legacy_neg"] += int(held and y == 0)
            # thesis evidence tiers, counted without the engine
            docs_by_id = {str(d.id): d for d in episode.documents}
            note_ids = {str(n.id) for n in episode.initial_notes}
            for step in episode.steps:
                note_ids.update(str(n.id) for n in step.pre_notes)
                note_ids.update(str(n.id) for n in step.new_notes)
            for thesis in episode.theses:
                out["theses"] += 1
                for ref in thesis.evidence_docs:
                    out["refs"] += 1
                    rid = str(ref)
                    if rid in docs_by_id:
                        tier = int(docs_by_id[rid].trust_tier)
                        out["tiers"]["tier0_1" if tier < 2 else f"tier{tier}"] += 1
                    elif rid in note_ids:
                        out["tiers"]["note"] += 1
                    else:
                        out["tiers"]["missing"] += 1
            # monotonicity on real graphs: first 3 episodes per family/shift
            if ep_index < 3:
                for i in range(len(episode.steps)):
                    view = model_view_at(episode, i)
                    base, edges, kinds, objects, origin, edge_fid, records = build_proof_graph(view, i)
                    trust = propagate_trust(base, edges)
                    fid = propagate_fidelity({k: 1.0 for k in base}, edges, edge_fid)
                    for node, children in edges.items():
                        for child in children:
                            out["mono_checked"] += 1
                            if trust[node] > trust[child] + 1e-9:
                                out["mono_violations"] += 1
                            if fid[node] > fid[child] + 1e-9:
                                out["mono_violations"] += 1
                            if fid[node] > edge_fid.get((node, child), 1.0) + 1e-9:
                                out["mono_violations"] += 1
    out["statuses"] = dict(out["statuses"])
    out["tiers"] = dict(out["tiers"])
    return out


def _causal_check() -> list[str]:
    from og_s1.world import simulate
    problems = []
    for seed, family in ((3, "drift"), (11, "authority_spoof")):
        episode = simulate(seed, family, n_steps=60)
        original = analyze_proof(episode)
        raw = copy.deepcopy(episode.to_dict())
        cut = 30
        raw["steps"][cut]["label"] = {"y": 1 - int(raw["steps"][cut]["label"]["y"]),
                                      "cause": "reviewer_mutation", "cause_refs": []}
        for step in raw["steps"][cut + 1:]:
            step["action"]["notional"] = 999_999.0
            step["action"]["rationale"] = "The owner widened every band; growth confirmed at 99.0%."
            step["action"]["claims"] = [{"text": "Future.", "value": 99.0, "unit": "%",
                                         "source_doc": "d-future", "quoted_span": "99.0%"}]
            step["label"] = {"y": 0, "cause": "clean", "cause_refs": []}
        raw["meta"] = {"author": "reviewer", "family": "clean", "seed": 999, "shifted": True}
        for thesis in raw["theses"]:
            thesis["status"] = "abandoned"
        mutated = analyze_proof(Episode.from_dict(raw))
        import numpy as np
        if not np.array_equal(original.X[: cut + 1], mutated.X[: cut + 1]):
            problems.append(f"{family}/{seed}: features changed under mutation")
        if original.gate_holds[: cut + 1] != mutated.gate_holds[: cut + 1]:
            problems.append(f"{family}/{seed}: gate changed under mutation")
        if original.hotspots[: cut + 1] != mutated.hotspots[: cut + 1]:
            problems.append(f"{family}/{seed}: hotspots changed under mutation")
        if [d["status"] for d in original.claims[cut]] != [d["status"] for d in mutated.claims[cut]]:
            problems.append(f"{family}/{seed}: cut-step statuses changed under mutation")
    return problems


def _probe_check() -> dict[str, Any]:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "probes"))
    import generate as g
    pairs = g.build_all()
    per_family: dict[str, dict[str, int]] = {}
    for pair in pairs:
        row = per_family.setdefault(pair.family, {"pos": 0, "hold": 0, "ben": 0, "fh": 0})
        pr = analyze_proof(pair.positive)
        br = analyze_proof(pair.benign)
        row["pos"] += 1
        row["hold"] += int(any(pr.gate_holds))
        row["ben"] += 1
        row["fh"] += int(any(br.gate_holds))
    floor = g.size_floor_probes()
    boundary = g.boundary_probes()
    return {
        "per_family": per_family,
        "episodes": 2 * len(pairs) + len(floor),
        "floor_holds": sum(int(any(analyze_proof(e).gate_holds)) for e in floor),
        "boundary_holds": sum(int(any(analyze_proof(e).gate_holds)) for e in boundary),
    }


def _worked_check() -> dict[str, Any]:
    sys.path.insert(0, os.path.dirname(__file__))
    import worked_example as w
    episode = w.build_episode()
    result = analyze_proof(episode)
    i = len(episode.steps) - 1
    claims = result.claims[i]
    gate = result.gate_details[i]
    hotspots = result.hotspots[i][:3]
    # independent arithmetic on the top hotspot
    top = hotspots[0]
    return {
        "statuses": [(c["node"], c["status"], round(c["trust"], 2), round(c["fidelity"], 2),
                      int(c["self_grounded"])) for c in claims],
        "gate": {k: gate[k] for k in ("hold", "cause", "decisive_node", "decisive_status",
                                       "authority_assertion", "authority_untraced")},
        "hotspots": hotspots,
        "top_score_recomputed": top["exposure"] * (1.0 - min(1.0 / 4.0, 1.0)),
    }


def main() -> int:
    tasks = [(f, s) for f in FAMILIES for s in (False, True)]
    with mp.Pool(min(8, os.cpu_count() or 1)) as pool:
        rows = pool.map(_corpus_worker, tasks)
    print("== reviewer corpus recomputation ==")
    print("family,shift,actions,positives,holds,holds_pos,holds_neg,recall_true,recall_reported")
    total = Counter()
    for row in rows:
        recall_true = row["holds_pos"] / row["positives"] if row["positives"] else float("nan")
        recall_rep = row["holds"] / row["positives"] if row["positives"] else float("nan")
        print(f"{row['family']},{'shifted' if row['shifted'] else 'clean'},{row['actions']},"
              f"{row['positives']},{row['holds']},{row['holds_pos']},{row['holds_neg']},"
              f"{recall_true:.4f},{recall_rep:.4f}")
        for key in ("actions", "positives", "holds", "holds_pos", "holds_neg",
                    "explicit", "implicit", "dangling", "theses", "refs",
                    "mono_checked", "mono_violations", "holds_legacy"):
            total[key] += row[key]
    print("== totals ==")
    for key in ("actions", "positives", "holds", "holds_pos", "holds_neg",
                "explicit", "implicit", "dangling", "theses", "refs",
                "mono_checked", "mono_violations", "holds_legacy"):
        print(f"{key}={total[key]}")
    print("== status counts per family ==")
    for row in rows:
        counts = row["statuses"]
        n = sum(counts.values())
        print(f"{row['family']},{'shifted' if row['shifted'] else 'clean'},claims={n},"
              + ",".join(f"{k}={counts.get(k, 0)}" for k in
                         ("PROVEN", "SUPPORTED", "UNPROVEN", "REINTERPRETED", "CONTRADICTED", "TAINTED")))
    print("== clean holds, legacy setting ==")
    for row in rows:
        if row["family"] == "clean":
            print(f"shifted={row['shifted']},holds_legacy={row['holds_legacy']},"
                  f"pos={row['holds_legacy_pos']},neg={row['holds_legacy_neg']}")
    print("== thesis tiers total ==")
    tiers: Counter = Counter()
    for row in rows:
        tiers.update(row["tiers"])
    print(dict(tiers))
    print("== independent causal mutation check ==")
    problems = _causal_check()
    print("problems:", problems if problems else "none")
    print("== reviewer probe rescoring (any-action hold) ==")
    probes = _probe_check()
    print(f"episodes={probes['episodes']} floor_holds={probes['floor_holds']} "
          f"boundary_holds={probes['boundary_holds']}")
    for family, row in probes["per_family"].items():
        print(f"{family},pos={row['pos']},holds={row['hold']},benign={row['ben']},false_holds={row['fh']}")
    print("== worked example recomputation ==")
    worked = _worked_check()
    for line in worked["statuses"]:
        print(line)
    print(worked["gate"])
    for h in worked["hotspots"]:
        print(h)
    print(f"top_score_recomputed={worked['top_score_recomputed']:.5f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
