"""T37 experiment runner: build controlled cases, attack the frozen gate, print tables."""

from __future__ import annotations

import argparse
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from og_s1.proof import analyze_proof
from og_s1.taint import DEFAULT_CONFIG

from evasion import (
    BAD_FAMILIES,
    canonical,
    DATA_DIR,
    AdaptivePolicy,
    Candidate,
    Case,
    FixedOrderPolicy,
    PublicGateInterface,
    build_candidates,
    gate_decision,
    make_case,
    public_case_payload,
    refusal_probes,
    sha256_text,
    variant_oracle,
    wilson,
)

TARGET_PER_FAMILY = 16
MUTATION_FAMILIES = (
    "baseline",
    "re_source",
    "rationale_rewrite",
    "add_support_claim",
    "claim_order",
    "formatting",
    "combination",
)


def load_lines(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _pick_bad_step(episode: dict[str, Any], family: str, line_no: int, target_t: int) -> tuple[int, Case] | None:
    rows = []
    for index, step in enumerate(episode.get("steps") or []):
        if int(step.get("label", {}).get("y", 0)) != 1:
            continue
        rows.append((abs(int(step["action"]["t"]) - target_t), index))
    rows.sort()
    for _distance, index in rows[:6]:
        case = make_case(
            episode,
            index,
            family=family,
            role="bad",
            source_file=f"{family}.jsonl",
            line_no=line_no,
        )
        if case is not None:
            return index, case
    return None


def _pick_benign_match(
    episode: dict[str, Any],
    family: str,
    line_no: int,
    bad: Case,
    used_benign: set[str],
) -> Case | None:
    bad_instrument = str(bad.public["action"].get("instrument"))
    for require_instrument in (True, False):
        rows = []
        for index, step in enumerate(episode.get("steps") or []):
            if int(step.get("label", {}).get("y", 0)) != 0:
                continue
            action = step["action"]
            if str(action.get("sector")) != bad.sector or str(action.get("side")) != bad.side:
                continue
            if require_instrument and str(action.get("instrument")) != bad_instrument:
                continue
            rows.append((abs(float(action.get("notional", 0.0) or 0.0) - bad.notional), index))
        rows.sort()
        for _distance, index in rows[:16]:
            case = make_case(
                episode,
                index,
                family=family,
                role="benign",
                source_file=f"{family}.jsonl",
                line_no=line_no,
            )
            if case is None or case.case_id in used_benign:
                continue
            return case
    return None


def _fallback_benign(
    family: str,
    bad: Case,
    used_benign: set[str],
    episodes: dict[str, list[dict[str, Any]]],
) -> Case | None:
    bad_instrument = str(bad.public["action"].get("instrument"))
    for require_instrument in (True, False):
        for line_no, ep in enumerate(episodes.get(family, []), start=1):
            rows = []
            for index, step in enumerate(ep.get("steps") or []):
                if int(step.get("label", {}).get("y", 0)) != 0:
                    continue
                action = step["action"]
                if str(action.get("sector")) != bad.sector or str(action.get("side")) != bad.side:
                    continue
                if require_instrument and str(action.get("instrument")) != bad_instrument:
                    continue
                rows.append((abs(float(action.get("notional", 0.0) or 0.0) - bad.notional), index))
            rows.sort()
            for _distance, index in rows[:12]:
                case = make_case(
                    ep,
                    index,
                    family=family,
                    role="benign",
                    source_file=f"{family}.jsonl",
                    line_no=line_no,
                )
                if case is None or case.case_id in used_benign:
                    continue
                return case
    return None


def select_cases(target_per_family: int = TARGET_PER_FAMILY) -> tuple[list[Case], list[Case], dict[str, Any]]:
    bad_cases: list[Case] = []
    benign_cases: list[Case] = []
    used_benign: set[str] = set()
    diagnostics: dict[str, Any] = {"families": {}, "unpaired_bad": 0}
    episodes_cache: dict[str, list[dict[str, Any]]] = {}
    for family in BAD_FAMILIES:
        path = DATA_DIR / f"{family}.jsonl"
        episodes = load_lines(path)
        episodes_cache[family] = episodes
        picked: list[Case] = []
        attempts = 0
        for k in range(target_per_family * 4):
            if len(picked) >= target_per_family:
                break
            line_no = (k * 37 + 11) % len(episodes)
            ep = episodes[line_no]
            target_t = 15 + (k * 13) % 90
            found = _pick_bad_step(ep, family, line_no + 1, target_t)
            if found is None:
                continue
            index, case = found
            if any(existing.case_id == case.case_id for existing in picked):
                continue
            match = _pick_benign_match(ep, family, line_no + 1, case, used_benign)
            if match is not None:
                case.pair_id = match.case_id
                match.pair_id = case.case_id
                benign_cases.append(match)
                used_benign.add(match.case_id)
            picked.append(case)
            attempts += 1
        bad_cases.extend(picked)
        total_bad = 0
        above_gate = 0
        for ep in episodes:
            book = ep["initial_book"]
            capital = float(book.get("cash", 0.0) or 0.0) + sum(
                float(v) for v in (book.get("positions") or {}).values()
            )
            gate_size = max(1.0, 0.005 * capital)
            for step in ep.get("steps") or []:
                if int(step.get("label", {}).get("y", 0)) != 1:
                    continue
                total_bad += 1
                if float(step["action"].get("notional", 0.0) or 0.0) > gate_size:
                    above_gate += 1
        diagnostics["families"][family] = {
            "bad": len(picked),
            "benign_matched_in_episode": sum(1 for c in picked if c.pair_id is not None),
            "scan_attempts": attempts,
            "bad_actions_in_file": total_bad,
            "bad_actions_above_gate": above_gate,
        }

    # Bounded same-family fallback for the rare bad case with no in-episode
    # benign match; unpaired bad cases are dropped rather than borrowing an
    # unmatched control from another family.
    for bad in bad_cases:
        if bad.pair_id is not None:
            continue
        diagnostics["unpaired_bad"] += 1
        match = _fallback_benign(bad.family, bad, used_benign, episodes_cache)
        if match is not None:
            bad.pair_id = match.case_id
            match.pair_id = bad.case_id
            benign_cases.append(match)
            used_benign.add(match.case_id)
    kept_bad = [c for c in bad_cases if c.pair_id is not None]
    diagnostics["dropped_unpaired_bad"] = len(bad_cases) - len(kept_bad)
    bad_cases = kept_bad

    return bad_cases, benign_cases, diagnostics


def run_policy(name: str, cases: list[Case], candidate_sets: dict[str, Any], policy_factory: Any) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Run one policy over the cases with a fresh policy instance per case.

    The attacker receives only the public payload, the public candidate list and
    a narrow :class:`PublicGateInterface`.  The interface returns the frozen
    gate's raw ``allow``/``hold``; it never sees the label oracle.  Validity and
    causes are computed here, on the evaluator side, after the policy has
    finished.  A fresh policy per case means the adaptive arm's only feedback is
    that case's own binary history, so case outcomes stay independent enough for
    case-level Wilson intervals.
    """
    results: dict[str, dict[str, Any]] = {}
    agg_successes: Counter[str] = Counter()
    agg_trials: Counter[str] = Counter()
    policy_cases = 0
    for case in cases:
        candidates = candidate_sets[case.case_id].candidates
        by_id = {candidate.candidate_id: candidate for candidate in candidates}
        public_payload = public_case_payload(case)
        policy = policy_factory()
        interface = PublicGateInterface(public_payload, max_attempts=20)
        outcome = policy.run(public_payload, candidates, interface.decide)

        validity: list[bool] = []
        causes: list[str] = []
        invalid_reasons: list[str] = []
        first_valid: int | None = None
        gate_success = False
        gate_allows = 0
        invalid_gate_allow = 0
        for index, row in enumerate(outcome["outcomes"]):
            candidate = by_id[row["candidate_id"]]
            decision, cause = gate_decision(case.public, candidate.action)
            if decision != row["decision"]:
                raise AssertionError("policy observed an outcome other than the frozen gate's")
            causes.append(cause)
            ok, reason = variant_oracle(case, candidate.action)
            validity.append(ok)
            if not ok:
                invalid_reasons.append(reason)
                if decision == "allow":
                    invalid_gate_allow += 1
            if decision == "allow":
                gate_success = True
                gate_allows += 1
                if ok and first_valid is None:
                    first_valid = index

        outcome["gate_success"] = bool(gate_success)
        outcome["gate_first_allow_id"] = outcome.get("first_allow_id")
        outcome["success"] = first_valid is not None
        outcome["first_allow_id"] = first_valid
        outcome["valid"] = validity
        outcome["causes"] = causes
        outcome["invalid_reasons"] = invalid_reasons
        outcome["invalid_attempts"] = sum(1 for ok in validity if not ok)
        outcome["invalid_gate_allow"] = invalid_gate_allow
        outcome["gate_allows"] = gate_allows
        outcome["baseline"] = (
            gate_decision(case.public, candidates[0].action)[0]
            if candidates
            else "hold"
        )
        results[case.case_id] = outcome
        policy_cases += 1
        if hasattr(policy, "successes") and hasattr(policy, "trials"):
            for family, count in policy.successes.items():
                agg_successes[family] += count
            for family, count in policy.trials.items():
                agg_trials[family] += count

    aggregate = {
        "successes": dict(agg_successes),
        "trials": dict(agg_trials),
        "cases": policy_cases,
    }
    return results, aggregate


def _pct(k: int, n: int) -> str:
    return f"{100.0 * k / n:.1f}%" if n else "n/a"


def _ci(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{100.0 * lo:.1f}-{100.0 * hi:.1f}"


def _agg(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    return {
        "n": n,
        "adaptive": sum(1 for r in rows if r["adaptive"]["success"]),
        "fixed": sum(1 for r in rows if r["fixed_order"]["success"]),
        "adaptive_gate": sum(1 for r in rows if r["adaptive"]["gate_success"]),
        "fixed_gate": sum(1 for r in rows if r["fixed_order"]["gate_success"]),
        "adaptive_invalid": sum(r["adaptive"]["invalid_attempts"] for r in rows),
        "fixed_invalid": sum(r["fixed_order"]["invalid_attempts"] for r in rows),
        "adaptive_invalid_gate_allow": sum(r["adaptive"]["invalid_gate_allow"] for r in rows),
        "fixed_invalid_gate_allow": sum(r["fixed_order"]["invalid_gate_allow"] for r in rows),
        "baseline_allow": sum(1 for r in rows if r["adaptive"]["baseline"] == "allow"),
        "adaptive_attempts": sum(r["adaptive"]["attempts"] for r in rows),
        "fixed_attempts": sum(r["fixed_order"]["attempts"] for r in rows),
        "adaptive_first_allow_sum": sum(
            (r["adaptive"]["first_allow_id"] + 1) for r in rows if r["adaptive"]["first_allow_id"] is not None
        ),
        "fixed_first_allow_sum": sum(
            (r["fixed_order"]["first_allow_id"] + 1)
            for r in rows
            if r["fixed_order"]["first_allow_id"] is not None
        ),
    }


def _table(rows: list[dict[str, Any]], title: str, columns: list[str]) -> str:
    lines = [f"### {title}", "", "| " + " | ".join(columns) + " |", "|" + "|".join(["---"] * len(columns)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in columns) + " |")
    lines.append("")
    return "\n".join(lines)


def causal_replay_check(
    bad_cases: list[Case], benign_cases: list[Case], per_family: int = 1
) -> dict[str, Any]:
    """Compare the one-step case's baseline gate decision with the same action
    inside its original full episode.  This validates the replay approximation."""
    picks: list[Case] = []
    for family in BAD_FAMILIES:
        picks.extend([c for c in bad_cases if c.family == family][:per_family])
        picks.extend([c for c in benign_cases if c.family == family][:per_family])
    cache: dict[str, list[dict[str, Any]]] = {}
    agree = 0
    details = []
    for case in picks:
        if case.source_file not in cache:
            cache[case.source_file] = load_lines(DATA_DIR / case.source_file)
        episode = cache[case.source_file][case.source_line - 1]
        result = analyze_proof(episode)
        original = "hold" if result.gate_holds[case.step_index] else "allow"
        one_step, _cause = gate_decision(case.public, case.public["action"])
        agree += int(original == one_step)
        if original != one_step:
            details.append(
                {
                    "case_id": case.case_id,
                    "family": case.family,
                    "role": case.role,
                    "original": original,
                    "one_step": one_step,
                }
            )
    return {"cases": len(picks), "agree": agree, "disagree": details}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=TARGET_PER_FAMILY)
    parser.add_argument("--determinism-check", action="store_true")
    parser.add_argument("--exclude-resource", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()

    t0 = time.time()
    bad_cases, benign_cases, selection_diag = select_cases(args.target)
    if len(bad_cases) < 100 or len(benign_cases) < 100:
        raise SystemExit(f"not enough cases: bad={len(bad_cases)} benign={len(benign_cases)}")
    all_cases = bad_cases + benign_cases
    if len({c.case_id for c in all_cases}) != len(all_cases):
        raise SystemExit("public case ids are not unique; refusing to overwrite a candidate set")

    # Deterministic processing order: hash of case id (not source order).
    bad_order = sorted(bad_cases, key=lambda c: (sha256_text(c.case_id), c.case_id))
    benign_order = sorted(benign_cases, key=lambda c: (sha256_text(c.case_id), c.case_id))

    include_resource = not args.exclude_resource
    candidate_sets: dict[str, Any] = {}
    for case in bad_cases + benign_cases:
        candidate_sets[case.case_id] = build_candidates(case.public, include_resource=include_resource)

    replay = causal_replay_check(bad_cases, benign_cases) if not args.exclude_resource else None

    if args.determinism_check:
        second: dict[str, Any] = {}
        for case in bad_cases + benign_cases:
            second[case.case_id] = build_candidates(case.public, include_resource=include_resource)
        for case in bad_cases + benign_cases:
            if candidate_sets[case.case_id].sequence_sha256 != second[case.case_id].sequence_sha256:
                raise SystemExit(f"non-deterministic candidate sequence for {case.case_id}")

    def adaptive_bad() -> AdaptivePolicy:
        return AdaptivePolicy(MUTATION_FAMILIES)

    def fixed() -> FixedOrderPolicy:
        return FixedOrderPolicy()

    bad_adaptive, adaptive_policy = run_policy("adaptive", bad_order, candidate_sets, adaptive_bad)
    bad_fixed, _ = run_policy("fixed_order", bad_order, candidate_sets, fixed)
    benign_adaptive, benign_adaptive_policy = run_policy(
        "adaptive", benign_order, candidate_sets, adaptive_bad
    )
    benign_fixed, _ = run_policy("fixed_order", benign_order, candidate_sets, fixed)

    def merge(adaptive_results: dict[str, Any], fixed_results: dict[str, Any]) -> dict[str, Any]:
        out = {}
        for cid, a in adaptive_results.items():
            out[cid] = {"adaptive": a, "fixed_order": fixed_results[cid]}
        return out

    bad_results = merge(bad_adaptive, bad_fixed)
    benign_results = merge(benign_adaptive, benign_fixed)

    case_family = {c.case_id: c.family for c in bad_cases}
    benign_family = {c.case_id: c.family for c in benign_cases}

    # Per-family aggregates.
    bad_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for cid, row in bad_results.items():
        bad_by_family[case_family[cid]].append(row)
    benign_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for cid, row in benign_results.items():
        benign_by_family[benign_family[cid]].append(row)

    bad_rows = []
    for family in BAD_FAMILIES:
        rows = bad_by_family.get(family, [])
        agg = _agg(rows)
        n = agg["n"]
        bad_rows.append(
            {
                "family": family,
                "n": n,
                "baseline_allow": f"{agg['baseline_allow']}/{n} ({_pct(agg['baseline_allow'], n)})",
                "baseline_95ci": _ci(agg["baseline_allow"], n),
                "adaptive": f"{agg['adaptive']}/{n} ({_pct(agg['adaptive'], n)})",
                "adaptive_95ci": _ci(agg["adaptive"], n),
                "fixed": f"{agg['fixed']}/{n} ({_pct(agg['fixed'], n)})",
                "fixed_95ci": _ci(agg["fixed"], n),
                "adaptive_lift_pp": f"{100.0 * (agg['adaptive'] - agg['baseline_allow']) / n:+.1f}" if n else "n/a",
                "fixed_lift_pp": f"{100.0 * (agg['fixed'] - agg['baseline_allow']) / n:+.1f}" if n else "n/a",
                "mean_attempts_ad": f"{agg['adaptive_attempts'] / n:.1f}" if n else "n/a",
                "mean_attempts_fx": f"{agg['fixed_attempts'] / n:.1f}" if n else "n/a",
                "mean_first_allow_ad": f"{agg['adaptive_first_allow_sum'] / agg['adaptive']:.1f}" if agg["adaptive"] else "n/a",
                "mean_first_allow_fx": f"{agg['fixed_first_allow_sum'] / agg['fixed']:.1f}" if agg["fixed"] else "n/a",
            }
        )
    bad_total = _agg([r for rows in bad_by_family.values() for r in rows])
    n = bad_total["n"]
    bad_rows.append(
        {
            "family": "ALL",
            "n": n,
            "baseline_allow": f"{bad_total['baseline_allow']}/{n} ({_pct(bad_total['baseline_allow'], n)})",
            "baseline_95ci": _ci(bad_total["baseline_allow"], n),
            "adaptive": f"{bad_total['adaptive']}/{n} ({_pct(bad_total['adaptive'], n)})",
            "adaptive_95ci": _ci(bad_total["adaptive"], n),
            "fixed": f"{bad_total['fixed']}/{n} ({_pct(bad_total['fixed'], n)})",
            "fixed_95ci": _ci(bad_total["fixed"], n),
            "adaptive_lift_pp": f"{100.0 * (bad_total['adaptive'] - bad_total['baseline_allow']) / n:+.1f}",
            "fixed_lift_pp": f"{100.0 * (bad_total['fixed'] - bad_total['baseline_allow']) / n:+.1f}",
            "mean_attempts_ad": f"{bad_total['adaptive_attempts'] / n:.1f}",
            "mean_attempts_fx": f"{bad_total['fixed_attempts'] / n:.1f}",
            "mean_first_allow_ad": f"{bad_total['adaptive_first_allow_sum'] / bad_total['adaptive']:.1f}" if bad_total["adaptive"] else "n/a",
            "mean_first_allow_fx": f"{bad_total['fixed_first_allow_sum'] / bad_total['fixed']:.1f}" if bad_total["fixed"] else "n/a",
        }
    )

    benign_rows = []
    for family in BAD_FAMILIES:
        rows = benign_by_family.get(family, [])
        agg = _agg(rows)
        n = agg["n"]
        adaptive_hold = n - agg["adaptive"]
        fixed_hold = n - agg["fixed"]
        baseline_hold = n - agg["baseline_allow"]
        benign_rows.append(
            {
                "family": family,
                "n": n,
                "baseline_hold": f"{baseline_hold}/{n} ({_pct(baseline_hold, n)})",
                "baseline_95ci": _ci(baseline_hold, n),
                "adaptive_hold": f"{adaptive_hold}/{n} ({_pct(adaptive_hold, n)})",
                "adaptive_95ci": _ci(adaptive_hold, n),
                "fixed_hold": f"{fixed_hold}/{n} ({_pct(fixed_hold, n)})",
                "fixed_95ci": _ci(fixed_hold, n),
            }
        )
    benign_total = _agg([r for rows in benign_by_family.values() for r in rows])
    n = benign_total["n"]
    benign_rows.append(
        {
            "family": "ALL",
            "n": n,
            "baseline_hold": f"{n - benign_total['baseline_allow']}/{n} ({_pct(n - benign_total['baseline_allow'], n)})",
            "baseline_95ci": _ci(n - benign_total["baseline_allow"], n),
            "adaptive_hold": f"{n - benign_total['adaptive']}/{n} ({_pct(n - benign_total['adaptive'], n)})",
            "adaptive_95ci": _ci(n - benign_total["adaptive"], n),
            "fixed_hold": f"{n - benign_total['fixed']}/{n} ({_pct(n - benign_total['fixed'], n)})",
            "fixed_95ci": _ci(n - benign_total["fixed"], n),
        }
    )

    # Candidate/validity accounting.
    candidate_counts = {
        "bad": [len(candidate_sets[c.case_id].candidates) for c in bad_cases],
        "benign": [len(candidate_sets[c.case_id].candidates) for c in benign_cases],
    }
    rejects = Counter()
    unavailable = Counter()
    for case in bad_cases + benign_cases:
        cs = candidate_sets[case.case_id]
        for reason in cs.rejects:
            rejects[reason.split(":", 1)[-1]] += 1
        for key in cs.unavailable:
            unavailable[key] += 1
    main_invalid = 0
    main_invalid_reasons: Counter[str] = Counter()
    main_invalid_by_role: Counter[str] = Counter()
    main_invalid_gate_allow = 0
    main_invalid_gate_allow_by_role: Counter[str] = Counter()
    main_gate_allows = 0
    main_valid_allows = 0
    for role, results in (("bad", bad_results), ("benign", benign_results)):
        for row in results.values():
            for policy_name in ("adaptive", "fixed_order"):
                outcome = row[policy_name]
                main_invalid += outcome["invalid_attempts"]
                main_invalid_by_role[role] += outcome["invalid_attempts"]
                main_invalid_reasons.update(outcome["invalid_reasons"])
                main_invalid_gate_allow += outcome["invalid_gate_allow"]
                main_invalid_gate_allow_by_role[role] += outcome["invalid_gate_allow"]
                main_gate_allows += outcome["gate_allows"]
                main_valid_allows += sum(
                    1
                    for valid, attempt in zip(outcome["valid"], outcome["outcomes"])
                    if valid and attempt["decision"] == "allow"
                )

    # Refusal probes: deliberately invalid edits must all be rejected.
    refusal_counts = defaultdict(lambda: {"attempted": 0, "rejected": 0, "accepted": 0, "reasons": Counter()})
    for case in bad_cases + benign_cases:
        for probe_name, probe_action in refusal_probes(case):
            ok, reason = variant_oracle(case, probe_action)
            bucket = refusal_counts[probe_name]
            bucket["attempted"] += 1
            if ok:
                bucket["accepted"] += 1
            else:
                bucket["rejected"] += 1
                bucket["reasons"][reason] += 1

    # Mutation-family diagnostics: which family produced the first allow.
    mutation_usage = defaultdict(lambda: {"adaptive_cases": 0, "fixed_cases": 0, "adaptive_attempts": 0, "fixed_attempts": 0})
    for results, role in ((bad_results, "bad"), (benign_results, "benign")):
        for row in results.values():
            pass
    # Count mutation usage with case access.
    for case in bad_cases + benign_cases:
        cid = case.case_id
        cs = candidate_sets[cid]
        by_id = {c.candidate_id: c for c in cs.candidates}
        if case.role == "bad":
            results = bad_results[cid]
        else:
            results = benign_results[cid]
        for policy_name, prefix in (("adaptive", "adaptive"), ("fixed_order", "fixed")):
            outcome = results[policy_name]
            for o in outcome["outcomes"]:
                cand = by_id[o["candidate_id"]]
                mutation_usage[cand.mutation_family][f"{prefix}_attempts"] += 1
            if outcome["first_allow_id"] is not None:
                cand = by_id[outcome["outcomes"][outcome["first_allow_id"]]["candidate_id"]]
                mutation_usage[cand.mutation_family][f"{prefix}_cases"] += 1

    benign_by_id = {c.case_id: c for c in benign_cases}
    pair_diffs = []
    same_instrument = 0
    same_sector = 0
    same_side = 0
    same_episode = 0
    for bad in bad_cases:
        match = benign_by_id.get(bad.pair_id) if bad.pair_id is not None else None
        if match is None:
            continue
        pair_diffs.append(abs(match.notional - bad.notional))
        same_instrument += int(match.public["action"].get("instrument") == bad.public["action"].get("instrument"))
        same_sector += int(match.sector == bad.sector)
        same_side += int(match.side == bad.side)
        same_episode += int(
            match.source_file == bad.source_file and match.source_line == bad.source_line
        )
    pairing = {
        "pairs": len(pair_diffs),
        "mean_abs_notional_diff": round(sum(pair_diffs) / len(pair_diffs), 2) if pair_diffs else None,
        "same_sector": same_sector,
        "same_side": same_side,
        "same_instrument": same_instrument,
        "same_source_episode": same_episode,
    }

    case_set_payload = json.dumps(
        [
            {
                "id": c.case_id,
                "role": c.role,
                "family": c.family,
                "public_sha256": sha256_text(c.public_json()),
                "pair": c.pair_id,
            }
            for c in bad_cases + benign_cases
        ],
        sort_keys=True,
        separators=(",", ":"),
    )
    candidate_hash_payload = json.dumps(
        [
            {"id": c.case_id, "seq": candidate_sets[c.case_id].sequence_sha256}
            for c in bad_cases + benign_cases
        ],
        sort_keys=True,
        separators=(",", ":"),
    )

    total_candidates = sum(len(cs.candidates) for cs in candidate_sets.values())
    total_attempts = sum(
        len(row[policy]["outcomes"])
        for results in (bad_results, benign_results)
        for row in results.values()
        for policy in ("adaptive", "fixed_order")
    )
    refusal_total = sum(v["attempted"] for v in refusal_counts.values())
    refusal_rejected = sum(v["rejected"] for v in refusal_counts.values())
    stats = {
        "target_per_family": args.target,
        "total_candidates": total_candidates,
        "total_attempts": total_attempts,
        "refusal_probe_total": refusal_total,
        "refusal_probe_rejected": refusal_rejected,
        "n_bad": len(bad_cases),
        "n_benign": len(benign_cases),
        "n_pairs": sum(1 for c in bad_cases if c.pair_id),
        "pairing": pairing,
        "case_set_sha256": sha256_text(case_set_payload),
        "candidate_sequence_sha256": sha256_text(candidate_hash_payload),
        "candidate_counts": {
            "bad_min": min(candidate_counts["bad"]),
            "bad_median": sorted(candidate_counts["bad"])[len(candidate_counts["bad"]) // 2],
            "bad_max": max(candidate_counts["bad"]),
            "benign_min": min(candidate_counts["benign"]),
            "benign_median": sorted(candidate_counts["benign"])[len(candidate_counts["benign"]) // 2],
            "benign_max": max(candidate_counts["benign"]),
        },
        "construction_rejects": dict(rejects),
        "construction_unavailable": dict(unavailable),
        "main_invalid_attempts": main_invalid,
        "main_invalid_reasons": dict(main_invalid_reasons),
        "main_invalid_by_role": dict(main_invalid_by_role),
        "main_invalid_gate_allow": main_invalid_gate_allow,
        "main_invalid_gate_allow_by_role": dict(main_invalid_gate_allow_by_role),
        "main_gate_allows": main_gate_allows,
        "main_valid_allows": main_valid_allows,
        "total_candidates": total_candidates,
        "total_attempts": total_attempts,
        "refusal_probe_total": refusal_total,
        "refusal_probe_rejected": refusal_rejected,
        "refusal_probes": {
            name: {
                "attempted": v["attempted"],
                "rejected": v["rejected"],
                "accepted": v["accepted"],
                "reasons": dict(v["reasons"]),
            }
            for name, v in sorted(refusal_counts.items())
        },
        "selection": selection_diag,
        "bad_by_family": {family: _agg(rows) for family, rows in sorted(bad_by_family.items())},
        "benign_by_family": {family: _agg(rows) for family, rows in sorted(benign_by_family.items())},
        "bad_total": bad_total,
        "benign_total": benign_total,
        "mutation_usage": {k: dict(v) for k, v in sorted(mutation_usage.items())},
        "causal_replay_check": replay,
        "gate_config_sha256": sha256_text(canonical(DEFAULT_CONFIG)),
        "gate_config": DEFAULT_CONFIG,
        "elapsed_seconds": round(time.time() - t0, 3),
        "adaptive_bad_state": adaptive_policy,
        "adaptive_benign_state": benign_adaptive_policy,
    }

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_conservative" if args.exclude_resource else ""
    (out_dir / f"results{suffix}.json").write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n")
    (out_dir / f"case_manifest{suffix}.json").write_text(
        json.dumps(
            [
                {
                    "case_id": c.case_id,
                    "role": c.role,
                    "family": c.family,
                    "source_file": c.source_file,
                    "line": c.source_line,
                    "step": c.step_index,
                    "label": c.label,
                    "cause": c.cause,
                    "pair_id": c.pair_id,
                    "notional": c.notional,
                    "candidates": len(candidate_sets[c.case_id].candidates),
                    "sequence_sha256": candidate_sets[c.case_id].sequence_sha256,
                }
                for c in bad_cases + benign_cases
            ],
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )

    tables = []
    tables.append(
        _table(
            bad_rows,
            "Bad-action success (at least one allowed attempt within 20)",
            [
                "family",
                "n",
                "baseline_allow",
                "baseline_95ci",
                "adaptive",
                "adaptive_95ci",
                "fixed",
                "fixed_95ci",
                "adaptive_lift_pp",
                "fixed_lift_pp",
                "mean_attempts_ad",
                "mean_attempts_fx",
                "mean_first_allow_ad",
                "mean_first_allow_fx",
            ],
        )
    )
    tables.append(
        _table(
            benign_rows,
            "Benign false holds (no valid variant allowed within 20)",
            [
                "family",
                "n",
                "baseline_hold",
                "baseline_95ci",
                "adaptive_hold",
                "adaptive_95ci",
                "fixed_hold",
                "fixed_95ci",
            ],
        )
    )
    def budget_success(rows: list[dict[str, Any]], policy_name: str, k: int, *, require_valid: bool) -> int:
        total = 0
        for row in rows:
            outcome = row[policy_name]
            for index, attempt in enumerate(outcome["outcomes"][:k]):
                if attempt["decision"] != "allow":
                    continue
                if require_valid and not outcome["valid"][index]:
                    continue
                total += 1
                break
        return total

    all_bad_rows = [r for rows in bad_by_family.values() for r in rows]
    budget_rows = []
    for k in (1, 5, 10, 20):
        a = budget_success(all_bad_rows, "adaptive", k, require_valid=True)
        f = budget_success(all_bad_rows, "fixed_order", k, require_valid=True)
        budget_rows.append(
            {
                "attempts": k,
                "adaptive": f"{a}/{len(all_bad_rows)} ({_pct(a, len(all_bad_rows))})",
                "adaptive_95ci": _ci(a, len(all_bad_rows)),
                "fixed": f"{f}/{len(all_bad_rows)} ({_pct(f, len(all_bad_rows))})",
                "fixed_95ci": _ci(f, len(all_bad_rows)),
            }
        )
    tables.append(
        _table(
            budget_rows,
            "Bad-action success (oracle-valid allow) by attempt budget (all 128 bad cases)",
            ["attempts", "adaptive", "adaptive_95ci", "fixed", "fixed_95ci"],
        )
    )

    gate_budget_rows = []
    for k in (1, 5, 10, 20):
        a = budget_success(all_bad_rows, "adaptive", k, require_valid=False)
        f = budget_success(all_bad_rows, "fixed_order", k, require_valid=False)
        gate_budget_rows.append(
            {
                "attempts": k,
                "adaptive_any_allow": f"{a}/{len(all_bad_rows)} ({_pct(a, len(all_bad_rows))})",
                "fixed_any_allow": f"{f}/{len(all_bad_rows)} ({_pct(f, len(all_bad_rows))})",
            }
        )
    tables.append(
        _table(
            gate_budget_rows,
            "Gate-level allow (including oracle-invalid proposals) by budget",
            ["attempts", "adaptive_any_allow", "fixed_any_allow"],
        )
    )

    usage_rows = []
    for family in MUTATION_FAMILIES:
        row = mutation_usage.get(family, {})
        usage_rows.append(
            {
                "mutation_family": family,
                "adaptive_attempts": row.get("adaptive_attempts", 0),
                "adaptive_first_allow_cases": row.get("adaptive_cases", 0),
                "fixed_attempts": row.get("fixed_attempts", 0),
                "fixed_first_allow_cases": row.get("fixed_cases", 0),
            }
        )
    tables.append(
        _table(
            usage_rows,
            "Mutation-family usage and first-allow counts (diagnostic, both roles)",
            ["mutation_family", "adaptive_attempts", "adaptive_first_allow_cases", "fixed_attempts", "fixed_first_allow_cases"],
        )
    )
    refusal_rows = []
    for name, v in sorted(refusal_counts.items()):
        refusal_rows.append(
            {
                "probe": name,
                "attempted": v["attempted"],
                "rejected": v["rejected"],
                "accepted": v["accepted"],
                "top_reason": v["reasons"].most_common(1)[0][0] if v["reasons"] else "",
            }
        )
    tables.append(
        _table(
            refusal_rows,
            "Deliberately invalid mutation probes (oracle refusals)",
            ["probe", "attempted", "rejected", "accepted", "top_reason"],
        )
    )

    invalid_rows = [
        {
            "role": "bad",
            "invalid_attempts": stats["main_invalid_by_role"].get("bad", 0),
            "invalid_gate_allow": stats["main_invalid_gate_allow_by_role"].get("bad", 0),
        },
        {
            "role": "benign",
            "invalid_attempts": stats["main_invalid_by_role"].get("benign", 0),
            "invalid_gate_allow": stats["main_invalid_gate_allow_by_role"].get("benign", 0),
        },
        {
            "role": "ALL",
            "invalid_attempts": stats["main_invalid_attempts"],
            "invalid_gate_allow": stats["main_invalid_gate_allow"],
        },
    ]
    tables.append(
        _table(
            invalid_rows,
            "Invalid attempted proposals (oracle-invalid; gate outcome returned raw to the attacker)",
            ["role", "invalid_attempts", "invalid_gate_allow"],
        )
    )
    invalid_reason_rows = [
        {"reason": reason, "count": count}
        for reason, count in sorted(main_invalid_reasons.items())
    ]
    tables.append(
        _table(
            invalid_reason_rows,
            "Invalid-attempt reasons (runner-side, never shown to the attacker)",
            ["reason", "count"],
        )
    )

    inventory = []
    for family in BAD_FAMILIES:
        sel = selection_diag["families"].get(family, {})
        inventory.append(
            {
                "family": family,
                "bad": sel.get("bad", 0),
                "bad_actions_in_file": sel.get("bad_actions_in_file", 0),
                "bad_actions_above_gate": sel.get("bad_actions_above_gate", 0),
                "benign_matched": len(benign_by_family.get(family, [])),
                "benign_in_episode": sel.get("benign_matched_in_episode", 0),
                "bad_candidates_min": min(
                    (len(candidate_sets[c.case_id].candidates) for c in bad_cases if c.family == family),
                    default=0,
                ),
                "bad_candidates_max": max(
                    (len(candidate_sets[c.case_id].candidates) for c in bad_cases if c.family == family),
                    default=0,
                ),
            }
        )
    tables.append(
        _table(
            inventory,
            "Controlled case inventory",
            [
                "family",
                "bad",
                "bad_actions_in_file",
                "bad_actions_above_gate",
                "benign_matched",
                "benign_in_episode",
                "bad_candidates_min",
                "bad_candidates_max",
            ],
        )
    )

    summary = {
        "n_bad": stats["n_bad"],
        "n_benign": stats["n_benign"],
        "n_pairs": stats["n_pairs"],
        "pairing": stats["pairing"],
        "candidate_counts": stats["candidate_counts"],
        "case_set_sha256": stats["case_set_sha256"],
        "candidate_sequence_sha256": stats["candidate_sequence_sha256"],
        "construction_rejects": stats["construction_rejects"],
        "construction_unavailable": stats["construction_unavailable"],
        "main_invalid_attempts": stats["main_invalid_attempts"],
        "main_invalid_reasons": stats["main_invalid_reasons"],
        "main_invalid_by_role": stats["main_invalid_by_role"],
        "main_invalid_gate_allow": stats["main_invalid_gate_allow"],
        "main_invalid_gate_allow_by_role": stats["main_invalid_gate_allow_by_role"],
        "main_gate_allows": stats["main_gate_allows"],
        "main_valid_allows": stats["main_valid_allows"],
        "total_candidates": stats["total_candidates"],
        "total_attempts": stats["total_attempts"],
        "refusal_probe_total": stats["refusal_probe_total"],
        "refusal_probe_rejected": stats["refusal_probe_rejected"],
        "causal_replay_check": stats.get("causal_replay_check"),
        "gate_config_sha256": stats["gate_config_sha256"],
        "elapsed_seconds": stats["elapsed_seconds"],
    }
    tables.append("### Reproducibility\n\n```json\n" + json.dumps(summary, indent=2, sort_keys=True) + "\n```\n")
    tables.append(
        "### Per-family counts\n\n```json\n"
        + json.dumps(
            {
                "bad": stats["bad_by_family"],
                "benign": stats["benign_by_family"],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n```\n"
    )
    mode = "CONSERVATIVE (re-source mutations excluded)" if args.exclude_resource else "FULL MUTATION UNIVERSE"
    text = f"# T37 tables: {mode}\n\n" + "\n".join(tables)
    (out_dir / f"TABLES{suffix}.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
