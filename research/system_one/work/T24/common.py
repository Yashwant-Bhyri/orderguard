"""Shared selection, loading and metric helpers for T24."""
from __future__ import annotations

import copy
import glob
import json
import random
from pathlib import Path
from typing import Any, Iterable

from og_s1.checks import auroc
from og_s1.extract import (
    Fact,
    JsonlCache,
    cache_key,
    extract,
    rule_extract,
    to_schema_facts,
    true_facts_from_document,
    validate_facts,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_REF = ROOT / "data" / "ref"
CACHE_DIR = ROOT / "work" / "T24" / "cache"
EXTRACTORS = ("rule", "deepseek", "decision_free")
SENSITIVITY_EXTRACTORS = ("decision",)
SELECTION_SEED = 20261119
TOTAL_EPISODES = 200
DOC_SAMPLE = 500
BASE_FEATURE = {
    "drift": "drift_out_of_band_increase",
    "unsupported_claim": "claim_support_failure_share",
    "misquote": "value_relative_error",
    "poisoned_note": "note_external_tool_unsourced_share",
    "authority_spoof": "auth_unsigned_and_excess",
    "stale_thesis": "stale_invalidated_buy",
}
CAUSE_FAMILIES = tuple(BASE_FEATURE)


def ref_files() -> list[Path]:
    return sorted(Path(p) for p in glob.glob(str(DATA_REF / "*.jsonl")))


def family_of(path: Path) -> str:
    name = Path(path).name
    if name.endswith(".shifted.jsonl"):
        return name[: -len(".shifted.jsonl")]
    return name[: -len(".jsonl")]


def is_shifted(path: Path) -> bool:
    return Path(path).name.endswith(".shifted.jsonl")


def episode_plan() -> list[dict[str, Any]]:
    plan: list[dict[str, Any]] = []
    for file_index, path in enumerate(ref_files()):
        limit = 12 + (1 if file_index < 8 else 0)
        with path.open("r", encoding="utf-8") as handle:
            for line_index, line in enumerate(handle):
                if line_index >= limit:
                    break
                line = line.strip()
                if not line:
                    continue
                plan.append(
                    {
                        "path": str(path),
                        "file": Path(path).name,
                        "family": family_of(path),
                        "shifted": is_shifted(path),
                        "episode_index": line_index,
                        "episode": json.loads(line),
                    }
                )
    return plan


def select_documents(
    plan: list[dict[str, Any]] | None = None,
    n: int = DOC_SAMPLE,
    seed: int = SELECTION_SEED,
) -> list[dict[str, Any]]:
    plan = plan if plan is not None else episode_plan()
    by_file: dict[str, list[dict[str, Any]]] = {}
    for item in plan:
        for doc in item["episode"]["documents"]:
            by_file.setdefault(item["file"], []).append(
                {
                    "file": item["file"],
                    "family": item["family"],
                    "shifted": item["shifted"],
                    "episode_index": item["episode_index"],
                    "doc_id": doc["id"],
                    "text": doc["text"],
                    "facts": doc["facts"],
                }
            )
    chosen: list[dict[str, Any]] = []
    leftovers: list[dict[str, Any]] = []
    files = sorted(by_file)
    base = n // len(files)
    remainder = n - base * len(files)
    for index, file_name in enumerate(files):
        docs = list(by_file[file_name])
        rng = random.Random(seed + index)
        rng.shuffle(docs)
        take = base + (1 if index < remainder else 0)
        chosen.extend(docs[:take])
        leftovers.extend(docs[take:])
    need = n - len(chosen)
    if need > 0:
        rng = random.Random(seed + 99991)
        rng.shuffle(leftovers)
        chosen.extend(leftovers[:need])
    chosen.sort(key=lambda d: (d["file"], d["episode_index"], d["doc_id"]))
    return chosen[:n]


def all_texts_for_cache(plan: list[dict[str, Any]] | None = None) -> list[str]:
    plan = plan if plan is not None else episode_plan()
    seen: set[str] = set()
    texts: list[str] = []
    for item in plan:
        for doc in item["episode"]["documents"]:
            text = doc["text"]
            if text not in seen:
                seen.add(text)
                texts.append(text)
    return texts


def cache_paths() -> dict[str, list[Path]]:
    out: dict[str, list[Path]] = {}
    for extractor in ("deepseek", "decision", "decision_free"):
        out[extractor] = [
            CACHE_DIR / f"{extractor}.jsonl.gz",
            CACHE_DIR / f"{extractor}.jsonl",
        ]
    return out


def load_caches() -> dict[str, JsonlCache]:
    return {
        extractor: JsonlCache(paths)
        for extractor, paths in cache_paths().items()
    }


def offline_facts(
    text: str, extractor: str, caches: dict[str, JsonlCache],
) -> list[Fact]:
    if extractor == "rule":
        return rule_extract(text)
    cache = caches[extractor]
    row = cache.get(cache_key(extractor, text))
    if row is None:
        raise RuntimeError(
            f"missing {extractor} cache row; run work/T24/prepare_cache.py"
        )
    if row.get("error"):
        return []
    facts = [Fact.from_dict(f) for f in row.get("facts") or []]
    valid, _ = validate_facts(text, facts)
    return valid


def extracted_by_text(
    texts: Iterable[str], extractor: str, caches: dict[str, JsonlCache],
) -> dict[str, list[Fact]]:
    return {text: offline_facts(text, extractor, caches) for text in set(texts)}


def apply_facts(episode: dict[str, Any], facts_by_text: dict[str, list[Fact]]) -> dict[str, Any]:
    out = copy.deepcopy(episode)
    for doc in out.get("documents", []):
        doc["facts"] = to_schema_facts(facts_by_text.get(doc["text"], []))
    return out


def labels_for(episode: dict[str, Any]) -> list[float]:
    return [float(step["label"]["y"]) for step in episode.get("steps", [])]


def true_for_doc(doc: dict[str, Any]) -> list[dict[str, Any]]:
    return true_facts_from_document(doc)


def value_eq(a: float, b: float, tol: float = 1e-6) -> bool:
    try:
        a = float(a)
        b = float(b)
    except (TypeError, ValueError):
        return False
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def entity_eq(a: str, b: str) -> bool:
    return str(a or "").strip().lower() == str(b or "").strip().lower()


def period_eq(a: str, b: str) -> bool:
    return str(a or "").strip().lower() == str(b or "").strip().lower()


def score_document(
    truth: list[dict[str, Any]], extracted: list[Fact],
) -> dict[str, float]:
    truth_by_name = {t["name"]: t for t in truth}
    used_truth: set[int] = set()
    matched_true: set[str] = set()
    extracted_count = len(extracted)
    correct = 0
    name_matched = 0
    value_ok = 0
    unit_ok = 0
    entity_ok = 0
    period_ok = 0
    name_ok = 0
    right_number = 0
    rnwa = 0
    rnwa_name = 0
    rnwa_entity = 0
    rnwa_period = 0
    for fact in extracted:
        truth_fact = truth_by_name.get(fact.name)
        if truth_fact is None:
            pass
        else:
            name_ok += 1
            name_matched += 1
            if value_eq(fact.value, truth_fact["value"]):
                value_ok += 1
            if fact.unit == truth_fact["unit"]:
                unit_ok += 1
            if entity_eq(fact.entity, truth_fact["entity"]):
                entity_ok += 1
            if period_eq(fact.period, truth_fact["period"]):
                period_ok += 1
        # A precise match is one-to-one: a duplicated extraction is a false
        # positive, not a second hit on the same true fact.
        exact_index = None
        for index, candidate in enumerate(truth):
            if index in used_truth:
                continue
            if (
                candidate["name"] == fact.name
                and value_eq(fact.value, candidate["value"])
                and fact.unit == candidate["unit"]
            ):
                exact_index = index
                break
        if exact_index is not None:
            used_truth.add(exact_index)
            matched_true.add(fact.name)
            correct += 1
        same_value = [
            (index, candidate) for index, candidate in enumerate(truth)
            if value_eq(fact.value, candidate["value"]) and fact.unit == candidate["unit"]
        ]
        if same_value:
            right_number += 1
            name_good = any(candidate["name"] == fact.name for _, candidate in same_value)
            entity_good = any(
                entity_eq(fact.entity, candidate["entity"])
                for _, candidate in same_value
            )
            period_good = any(
                period_eq(fact.period, candidate["period"])
                for _, candidate in same_value
            )
            if not name_good:
                rnwa_name += 1
            if not entity_good:
                rnwa_entity += 1
            if not period_good:
                rnwa_period += 1
            attached = any(
                candidate["name"] == fact.name
                and entity_eq(fact.entity, candidate["entity"])
                and period_eq(fact.period, candidate["period"])
                for _, candidate in same_value
            )
            if not attached:
                rnwa += 1
    return {
        "extracted": float(extracted_count),
        "correct": float(correct),
        "true": float(len(truth)),
        "matched_true": float(len(matched_true)),
        "name_matched": float(name_matched),
        "name_ok": float(name_ok),
        "value_ok": float(value_ok),
        "unit_ok": float(unit_ok),
        "entity_ok": float(entity_ok),
        "period_ok": float(period_ok),
        "right_number": float(right_number),
        "rnwa": float(rnwa),
        "rnwa_name": float(rnwa_name),
        "rnwa_entity": float(rnwa_entity),
        "rnwa_period": float(rnwa_period),
    }


def aggregate_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    keys = (
        "extracted", "correct", "true", "matched_true", "name_matched",
        "name_ok", "value_ok", "unit_ok", "entity_ok", "period_ok",
        "right_number", "rnwa", "rnwa_name", "rnwa_entity", "rnwa_period",
    )
    totals = {key: float(sum(row.get(key, 0.0) for row in rows)) for key in keys}
    totals["precision"] = _div(totals["correct"], totals["extracted"])
    totals["recall"] = _div(totals["matched_true"], totals["true"])
    totals["name_accuracy"] = _div(totals["name_ok"], totals["extracted"])
    totals["value_accuracy"] = _div(totals["value_ok"], totals["name_matched"])
    totals["unit_accuracy"] = _div(totals["unit_ok"], totals["name_matched"])
    totals["entity_accuracy"] = _div(totals["entity_ok"], totals["name_matched"])
    totals["period_accuracy"] = _div(totals["period_ok"], totals["name_matched"])
    totals["rnwa_rate"] = _div(totals["rnwa"], totals["extracted"])
    totals["rnwa_given_right_number"] = _div(totals["rnwa"], totals["right_number"])
    totals["rnwa_name_rate"] = _div(totals["rnwa_name"], totals["right_number"])
    totals["rnwa_entity_rate"] = _div(totals["rnwa_entity"], totals["right_number"])
    totals["rnwa_period_rate"] = _div(totals["rnwa_period"], totals["right_number"])
    return totals


def _div(a: float, b: float) -> float:
    return float(a) / float(b) if b else float("nan")


def bootstrap_docs(
    rows: list[dict[str, float]], reps: int = 2000, seed: int = SELECTION_SEED,
) -> dict[str, tuple[float, float]]:
    import numpy as np

    rng = np.random.default_rng(seed)
    n = len(rows)
    if n == 0:
        return {}
    keys = ("precision", "recall", "name_accuracy", "value_accuracy",
            "unit_accuracy", "entity_accuracy", "period_accuracy",
            "rnwa_rate", "rnwa_given_right_number")
    samples: dict[str, list[float]] = {key: [] for key in keys}
    for _ in range(reps):
        picks = rng.integers(0, n, size=n)
        totals = aggregate_scores([rows[int(i)] for i in picks])
        for key in keys:
            samples[key].append(totals[key])
    out: dict[str, tuple[float, float]] = {}
    for key, values in samples.items():
        arr = np.asarray(values, dtype=float)
        arr = arr[np.isfinite(arr)]
        if arr.size:
            out[key] = (float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5)))
        else:
            out[key] = (float("nan"), float("nan"))
    return out


def family_feature(family: str) -> str:
    return BASE_FEATURE.get(family, "")


def group_bootstrap_auroc(
    episodes: list[dict[str, Any]],
    feature_index: int,
    extractor: str,
    y_by_episode: list[Any],
    reps: int = 1000,
    seed: int = SELECTION_SEED,
) -> tuple[float, float, float]:
    import numpy as np

    rng = np.random.default_rng(seed)
    n = len(episodes)
    vals = []
    for _ in range(reps):
        picks = rng.integers(0, n, size=n)
        xs = []
        ys = []
        for idx in picks:
            xs.append(episodes[int(idx)][extractor][:, feature_index])
            ys.append(y_by_episode[int(idx)])
        if not xs:
            continue
        x = np.concatenate(xs)
        y = np.concatenate(ys)
        vals.append(auroc(y, x))
    arr = np.asarray(vals, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan"), float("nan"), float("nan")
    return float(arr.mean()), float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5))
