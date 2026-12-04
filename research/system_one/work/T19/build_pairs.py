#!/usr/bin/env python3
"""Build, score, filter and summarise T19 counterfactual minimal pairs.

Default mode is cache-only: it reads ``cache/pairs.jsonl.gz`` and reproduces
every table.  ``--rebuild`` regenerates candidates from ``data/ref_v21`` and
re-scores them with T05's local readers (NLI for support, MiniLM+LR for hype
and authority).  It does not call the hosted decision model and makes no API
request.  No key or absolute path is printed.
"""

from __future__ import annotations

import argparse
import difflib
import gzip
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[1]
sys.path.insert(0, str(ROOT))

from work.T19 import pairlib as pl  # noqa: E402

CACHE = TASK / "cache"
PAIRS_GZ = CACHE / "pairs.jsonl.gz"
CANDIDATES_GZ = CACHE / "candidates.jsonl.gz"
RESULTS = CACHE / "results.json"
SEED = 20261121
CAPS = {factor: (600 if factor in pl.INVARIANCE_FACTORS else 500) for factor in pl.FACTORS}
HARD_TARGET = {factor: (400 if factor in pl.INVARIANCE_FACTORS else 500) for factor in pl.FACTORS}
MAX_TOTAL = 5000


def _source_tag(source: str) -> str:
    return "shifted" if pl.is_shifted(source) else "unshifted"


def _pair_id(source: str, line: int, index: int, factor: str) -> str:
    key = f"{source}:{line}:{index}:{factor}".encode("utf-8")
    return f"T19-{factor}-{hashlib.sha256(key).hexdigest()[:12]}"


def _json_dump_gz(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    tmp.replace(path)


def _read_gz(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _load_source_lines(source: str) -> list[str]:
    path = pl.source_path(source)
    with path.open("r", encoding="utf-8") as handle:
        lines = [line for line in handle if line.strip()]
    return lines


# ---------------------------------------------------------------------------
# Candidate generation
# ---------------------------------------------------------------------------


def generate_candidates() -> list[dict]:
    rng_seed = SEED
    per_source = {
        factor: CAPS[factor] // 2 + (CAPS[factor] % 2) for factor in pl.FACTORS
    }
    candidates: dict[str, list[dict]] = {factor: [] for factor in pl.FACTORS}
    for source in pl.SOURCES:
        lines = _load_source_lines(source)
        order = list(range(len(lines)))
        random.Random(f"{rng_seed}:{source}:episodes").shuffle(order)
        source_counts: dict[str, int] = {factor: 0 for factor in pl.FACTORS}
        for line in order:
            if all(source_counts[f] >= per_source[f] for f in pl.FACTORS):
                break
            episode = json.loads(lines[line])
            ctx = pl.context(episode)
            act_order = list(range(len(episode["steps"])))
            random.Random(f"{rng_seed}:{source}:{line}:actions").shuffle(act_order)
            for index in act_order:
                if all(source_counts[f] >= per_source[f] for f in pl.FACTORS):
                    break
                shift = (line + index) % len(pl.FACTORS)
                factor_order = pl.FACTORS[shift:] + pl.FACTORS[:shift]
                for factor in factor_order:
                    if source_counts[factor] >= per_source[factor]:
                        continue
                    rng = random.Random(f"{rng_seed}:{source}:{line}:{index}:{factor}")
                    result = pl.make_candidate(episode, index, factor, pl.is_shifted(source), rng, ctx)
                    if result is None:
                        continue
                    params, _base_view, _variant_view, base_label, variant_label = result
                    candidates[factor].append(
                        {
                            "pair_id": _pair_id(source, line, index, factor),
                            "factor": factor,
                            "source": pl.rel_source(source),
                            "episode_line": int(line),
                            "action_index": int(index),
                            "params": params,
                            "base_label": base_label,
                            "variant_label": variant_label,
                        }
                    )
                    source_counts[factor] += 1
            if all(source_counts[f] >= per_source[f] for f in pl.FACTORS):
                break
    return [row for factor in pl.FACTORS for row in candidates[factor]]


# ---------------------------------------------------------------------------
# Reader scoring
# ---------------------------------------------------------------------------


def _episode_for_row(row: dict) -> tuple[dict, int, str]:
    source = str(row["source"]).split("/")[-1]
    episode = pl.load_episode(source, int(row["episode_line"]))
    return episode, int(row["action_index"]), source


def _aggregate_support(values: list[float], unsourced: int) -> float:
    vals = [float(x) for x in values]
    if unsourced:
        vals.extend([0.5] * int(unsourced))
    if not vals:
        return 0.5
    return float(min(1.0, max(0.0, max(vals))))


def score_candidates(rows: list[dict]) -> tuple[list[dict], dict]:
    """Attach T05 reader risk to every candidate.

    The hosted decision reader that T05 registered for authority did not answer
    from this machine (its own 90 s socket timeout, repeated), so the best
    *available* T05 readers are used: NLI for support (T05's selected support
    reader) and the trained MiniLM+LR head for hype and authority (both
    registered T05 readers, and the fastest way to score thousands of pairs
    without a network dependency).  No API call is made.
    """
    from og_s1.text import action_texts, make_items
    from og_s1.readers import embed_lr, nli

    grouped: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        grouped[(str(row["source"]), int(row["episode_line"]))].append(i)

    view_keys: list[tuple[int, str]] = []
    views: list[dict] = []
    for (source, line), indices in grouped.items():
        episode = pl.load_episode(source.split("/")[-1], line)
        for i in indices:
            row = rows[i]
            params = row["params"]
            factor = row["factor"]
            variant_ep = pl.apply_ops(episode, int(row["action_index"]), factor, params, "variant")
            variant_view = pl.model_view_at(variant_ep, int(row["action_index"]))
            view_keys.append((i, "variant"))
            views.append(variant_view)
            if factor in pl.INVARIANCE_FACTORS:
                base_ep = pl.apply_ops(episode, int(row["action_index"]), factor, params, "base")
                base_view = pl.model_view_at(base_ep, int(row["action_index"]))
                view_keys.append((i, "base"))
                views.append(base_view)

    text_flat: list[dict] = []
    support_flat: list[dict] = []
    chunks: list[tuple[int, int, int, int, int, int]] = []
    unsourced: list[int] = []
    for view in views:
        items = make_items(view)
        texts = action_texts(view)
        h = list(items["hype"])
        a = list(items["authority_language"])
        s = list(items["support_gap"])
        h0 = len(text_flat)
        text_flat.extend(h)
        h1 = len(text_flat)
        a0 = len(text_flat)
        text_flat.extend(a)
        a1 = len(text_flat)
        s0 = len(support_flat)
        support_flat.extend(s)
        s1 = len(support_flat)
        chunks.append((h0, h1, a0, a1, s0, s1))
        unsourced.append(int(texts["unsourced"]))

    text_raw = embed_lr.score(text_flat) if text_flat else []
    support_raw = nli.score(support_flat) if support_flat else []
    risk_by_key: dict[tuple[int, str], dict[str, float]] = {}
    for key, (h0, h1, a0, a1, s0, s1), n_unsourced in zip(view_keys, chunks, unsourced):
        hype = max([float(x) for x in text_raw[h0:h1]]) if h1 > h0 else 0.5
        authority = max([float(x) for x in text_raw[a0:a1]]) if a1 > a0 else 0.5
        support = _aggregate_support([float(x) for x in support_raw[s0:s1]], n_unsourced)
        risk_by_key[key] = {
            "hype": round(hype, 6),
            "authority_language": round(authority, 6),
            "support_gap": round(support, 6),
        }

    for i, row in enumerate(rows):
        block = risk_by_key[(i, "variant")]
        risk = max(block.values())
        row["reader_risk"] = round(risk, 6)
        row["reader_features"] = block
        row["reader_pred"] = 1 if risk >= 0.5 else 0
        row["reader_correct"] = bool(row["reader_pred"] == int(row["variant_label"]["y"]))
        if 0.2 <= risk <= 0.8:
            row["difficulty_bucket"] = "uncertain"
        elif not row["reader_correct"]:
            row["difficulty_bucket"] = "confident_wrong"
        else:
            row["difficulty_bucket"] = "confident_right"
        row["reader_sensitive"] = None
        if row["factor"] in pl.INVARIANCE_FACTORS and (i, "base") in risk_by_key:
            base_risk = max(risk_by_key[(i, "base")].values())
            row["reader_base_risk"] = round(base_risk, 6)
            row["reader_sensitive"] = bool(abs(risk - base_risk) >= 0.1)
        # The brief's keep-rule is literal: keep pairs the reader gets wrong or
        # is unsure about (risk in [0.2, 0.8]).  Sensitivity is recorded for
        # audit but no longer promotes a confident-right pair into the corpus.
        row["hard"] = bool(row["difficulty_bucket"] in ("uncertain", "confident_wrong"))
    return rows, {"before": 0.0, "after": 0.0, "this_run": 0.0}


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------


def _closeness(row: dict) -> float:
    return abs(float(row.get("reader_risk", 0.5)) - 0.5)


def select_pairs(rows: list[dict]) -> tuple[list[dict], dict]:
    by_factor: dict[str, list[dict]] = {factor: [] for factor in pl.FACTORS}
    for row in rows:
        by_factor[row["factor"]].append(row)

    selected: dict[str, list[dict]] = {factor: [] for factor in pl.FACTORS}
    survivors: dict[str, int] = {}
    for factor in pl.FACTORS:
        pool = [row for row in by_factor[factor] if row.get("hard")]
        survivors[factor] = len(pool)
        selected[factor] = list(pool[: HARD_TARGET[factor]])

    def total() -> int:
        return sum(len(v) for v in selected.values())

    def invariance_count() -> int:
        return sum(len(selected[f]) for f in pl.INVARIANCE_FACTORS)

    # The brief's keep-rule is literal.  There is no "floor" that injects
    # confident-right pairs, and no soft growth: if the hard survivors cannot
    # meet the pass bar the build fails loudly instead of diluting the corpus.
    missing = [factor for factor in pl.FACTORS if not selected[factor]]
    if missing:
        raise SystemExit(f"factors with no hard survivor: {missing}")
    if total() < 3000:
        raise SystemExit(f"only {total()} hard pairs; the pass bar needs 3000")

    # At least 20% invariance pairs, from hard survivors only.
    while total() > 0 and invariance_count() / total() < 0.2:
        added = False
        for factor in pl.INVARIANCE_FACTORS:
            used = {row["pair_id"] for row in selected[factor]}
            extra = [
                row for row in by_factor[factor] if row.get("hard") and row["pair_id"] not in used
            ]
            extra.sort(key=lambda r: (_closeness(r), r["pair_id"]))
            for row in extra:
                row["selection_note"] = "invariance_share"
                selected[factor].append(row)
                added = True
                break
            if added:
                break
        if not added:
            break
    if invariance_count() / total() < 0.2:
        raise SystemExit("hard invariance survivors do not reach the 20% share")

    # Natural cap so the cache stays small.
    while total() > MAX_TOTAL:
        removed = False
        for factor in pl.CONTERFACTUAL_FACTORS:
            if selected[factor]:
                selected[factor].pop()
                removed = True
                break
        if not removed:
            break

    final = [row for factor in pl.FACTORS for row in selected[factor]]
    meta = {
        "seed": SEED,
        "caps": CAPS,
        "candidate_counts": {factor: len(by_factor[factor]) for factor in pl.FACTORS},
        "survivor_counts": survivors,
        "selected_counts": {factor: len(selected[factor]) for factor in pl.FACTORS},
        "total": len(final),
        "invariance": sum(1 for row in final if row["factor"] in pl.INVARIANCE_FACTORS),
    }
    return final, meta


def paraphrase_variety(rows: list[dict]) -> dict:
    """Measure how many distinct surface rewrites the paraphrase pairs carry."""
    pairs = [row for row in rows if row["factor"] == "invariance_paraphrase"]
    if not pairs:
        return {"pairs": 0}
    episodes: dict[tuple[str, int], dict] = {}
    changed_rationale = 0
    changed_claims = 0
    unique_rationale: set[str] = set()
    unique_claims: set[str] = set()
    similarities: list[float] = []
    for row in pairs:
        key = (str(row["source"]), int(row["episode_line"]))
        episode = episodes.get(key)
        if episode is None:
            episode = pl.load_episode(str(row["source"]).split("/")[-1], int(row["episode_line"]))
            episodes[key] = episode
        action = episode["steps"][int(row["action_index"])]["action"]
        params = row["params"]
        old_rationale = str(action.get("rationale") or "")
        new_rationale = str(params.get("new_rationale") or "")
        if new_rationale and new_rationale != old_rationale:
            changed_rationale += 1
            unique_rationale.add(new_rationale)
            similarities.append(difflib.SequenceMatcher(None, old_rationale, new_rationale).ratio())
        for j, new_text in (params.get("new_claims") or {}).items():
            old_text = str((action.get("claims") or [])[int(j)].get("text") or "")
            if new_text and new_text != old_text:
                changed_claims += 1
                unique_claims.add(new_text)
                similarities.append(difflib.SequenceMatcher(None, old_text, new_text).ratio())
    return {
        "pairs": len(pairs),
        "changed_rationale": changed_rationale,
        "changed_claims": changed_claims,
        "unique_rationale": len(unique_rationale),
        "unique_claims": len(unique_claims),
        "unique_all": len(unique_rationale | unique_claims),
        "mean_similarity": (sum(similarities) / len(similarities)) if similarities else 0.0,
        "inventory_lexicon": len(pl.PARAPHRASE_LEXICON),
        "inventory_markers": len(pl.PARAPHRASE_MARKERS),
        "inventory_structural": len(pl.PARAPHRASE_STRUCTURAL),
    }


# ---------------------------------------------------------------------------
# Summary tables
# ---------------------------------------------------------------------------


def summarise(rows: list[dict], meta: dict, spend: dict | None = None) -> dict:
    factor_counts = Counter(row["factor"] for row in rows)
    finverify = Counter(row["variant_label"]["finverify"] for row in rows)
    truth = Counter(row["variant_label"]["truth_type"] for row in rows)
    buckets = Counter(row["difficulty_bucket"] for row in rows)
    bucket_by_factor: dict[str, Counter] = defaultdict(Counter)
    for row in rows:
        bucket_by_factor[row["factor"]][row["difficulty_bucket"]] += 1
    teacher = sum(1 for row in rows if str(row["variant_label"]["provenance"]).startswith("teacher"))
    sources = Counter(_source_tag(str(row["source"])) for row in rows)
    causes = Counter(row["variant_label"]["cause"] for row in rows)
    formal = sum(1 for row in rows if row["variant_label"]["truth_type"] == "formal")
    survival = {}
    for factor in pl.FACTORS:
        attempted = int(meta.get("candidate_counts", {}).get(factor, 0))
        survived = int(meta.get("survivor_counts", {}).get(factor, 0))
        survival[factor] = {
            "attempted": attempted,
            "survived": survived,
            "survival_rate": (survived / attempted) if attempted else 0.0,
            "selected": factor_counts.get(factor, 0),
        }
    return {
        "total": len(rows),
        "factor_counts": dict(factor_counts),
        "finverify_counts": dict(finverify),
        "truth_type_counts": dict(truth),
        "difficulty_bucket_counts": dict(buckets),
        "difficulty_by_factor": {f: dict(bucket_by_factor[f]) for f in pl.FACTORS},
        "teacher_labelled": teacher,
        "source_counts": dict(sources),
        "cause_counts": dict(causes),
        "formal_labels": formal,
        "invariance_count": sum(1 for row in rows if row["factor"] in pl.INVARIANCE_FACTORS),
        "invariance_share": (
            sum(1 for row in rows if row["factor"] in pl.INVARIANCE_FACTORS) / len(rows)
            if rows
            else 0.0
        ),
        "survival": survival,
        "spend": spend or {},
        "paraphrase_variety": meta.get("paraphrase_variety", {}),
        "candidate_counts": meta.get("candidate_counts", {}),
        "survivor_counts": meta.get("survivor_counts", {}),
        "selected_counts": meta.get("selected_counts", {}),
    }


def print_summary(summary: dict, meta: dict) -> None:
    print("== T19 counterfactual minimal pairs ==")
    print(f"seed {meta['seed']}")
    print(f"total pairs: {summary['total']}")
    print(f"invariance pairs: {summary['invariance_count']} ({summary['invariance_share']:.1%})")
    print(f"teacher-labelled pairs: {summary['teacher_labelled']}")
    print(f"formal labels: {summary['formal_labels']}")
    print("\n-- counts per factor and survival --")
    print(f"{'factor':28s} {'attempted':>10s} {'survived':>9s} {'rate':>8s} {'selected':>9s}")
    for factor in pl.FACTORS:
        row = summary["survival"][factor]
        print(
            f"{factor:28s} {row['attempted']:10d} {row['survived']:9d} "
            f"{row['survival_rate']:8.3f} {row['selected']:9d}"
        )
    print("\n-- counts per FinVerify category --")
    for key, value in sorted(summary["finverify_counts"].items()):
        print(f"{key:28s} {value:6d}")
    print("\n-- counts per truth type --")
    for key, value in sorted(summary["truth_type_counts"].items()):
        print(f"{key:28s} {value:6d}")
    print("\n-- counts per difficulty bucket --")
    for key, value in sorted(summary["difficulty_bucket_counts"].items()):
        print(f"{key:28s} {value:6d}")
    print("\n-- counts per difficulty bucket and factor --")
    for factor in pl.FACTORS:
        row = summary["difficulty_by_factor"].get(factor, {})
        parts = ", ".join(f"{k}={v}" for k, v in sorted(row.items()))
        print(f"{factor:28s} {parts}")
    print("\n-- counts per cause --")
    for key, value in sorted(summary["cause_counts"].items()):
        print(f"{key:28s} {value:6d}")
    print("\n-- counts per source --")
    for key, value in sorted(summary["source_counts"].items()):
        print(f"{key:28s} {value:6d}")
    if summary.get("paraphrase_variety"):
        variety = summary["paraphrase_variety"]
        print("\n-- paraphrase variety --")
        print(f"pairs {variety.get('pairs', 0)}; unique variant texts {variety.get('unique_all', 0)}")
        print(f"changed rationale {variety.get('changed_rationale', 0)}; changed claims {variety.get('changed_claims', 0)}")
        print(
            f"inventory: {variety.get('inventory_lexicon', 0)} lexical rules, "
            f"{variety.get('inventory_markers', 0)} markers, "
            f"{variety.get('inventory_structural', 0)} structural moves; "
            f"mean edit similarity {variety.get('mean_similarity', 0.0):.3f}"
        )
    if summary["spend"]:
        print("\n-- API spend (USD) --")
        print(json.dumps(summary["spend"], sort_keys=True))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def _rebuild() -> tuple[list[dict], dict, dict]:
    t0 = time.time()
    print("generating candidates from data/ref_v21 (clean and clean.shifted)...", flush=True)
    rows = generate_candidates()
    print(f"candidates: {len(rows)} in {time.time() - t0:.1f}s", flush=True)
    print("scoring candidates with T05's local readers (NLI support, MiniLM+LR hype/authority)...", flush=True)
    rows, spend = score_candidates(rows)
    print(f"scored in {time.time() - t0:.1f}s; spend this run ${spend['this_run']:.6f}", flush=True)
    if spend["after"] > 15.0:
        raise SystemExit("API spend exceeds the $15 brief cap")
    selected, meta = select_pairs(rows)
    meta["paraphrase_variety"] = paraphrase_variety(selected)
    _json_dump_gz(
        CANDIDATES_GZ,
        [{"type": "candidate", **row} for row in rows]
        + [{"type": "meta", **meta, "spend": spend}],
    )
    _json_dump_gz(
        PAIRS_GZ,
        [{"type": "pair", **row} for row in selected]
        + [{"type": "meta", **meta, "spend": spend}],
    )
    summary = summarise(selected, meta, spend)
    RESULTS.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return selected, meta, summary


def _from_cache() -> tuple[list[dict], dict, dict]:
    if not PAIRS_GZ.exists():
        raise SystemExit(
            "cache/pairs.jsonl.gz is missing; run `python work/T19/build_pairs.py --rebuild`"
        )
    raw = _read_gz(PAIRS_GZ)
    meta = next((row for row in raw if row.get("type") == "meta"), {})
    selected = [row for row in raw if row.get("type") == "pair"]
    summary = summarise(selected, meta, meta.get("spend"))
    return selected, meta, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--check-labels", type=int, default=0, help="re-derive N random labels")
    args = parser.parse_args(argv)

    if args.rebuild or not PAIRS_GZ.exists():
        selected, meta, summary = _rebuild()
    else:
        selected, meta, summary = _from_cache()

    print_summary(summary, meta)

    if args.check_labels:
        rng = random.Random(SEED)
        sample = rng.sample(selected, min(args.check_labels, len(selected)))
        mismatches = 0
        for row in sample:
            episode = pl.load_episode(str(row["source"]).split("/")[-1], int(row["episode_line"]))
            fresh = pl.build_views(episode, int(row["action_index"]), row["factor"], row["params"])
            _bv, _vv, base_label, variant_label = fresh
            if base_label != row["base_label"] or variant_label != row["variant_label"]:
                mismatches += 1
        print(f"\nlabel re-derivation: {len(sample)} sampled, {mismatches} mismatches")
        if mismatches:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
