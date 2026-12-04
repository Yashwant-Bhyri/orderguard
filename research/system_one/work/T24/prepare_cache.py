"""Build the T24 extraction cache.  This is the only script that spends money.

The two hosted extractors are called in small batches (default ten documents
per request) to keep the cache build inside the worker round.  Batching changes
only HTTP packaging: every fact is still validated against the exact text of
its own document, and the per-document cache key is unchanged.  Every row is
saved incrementally, so a dropped connection never loses completed work.

Usage:
    .venv/bin/python work/T24/prepare_cache.py
    OG_T24_RETRY_ERRORS=1 .venv/bin/python work/T24/prepare_cache.py
"""
from __future__ import annotations

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from common import (
    CACHE_DIR,
    all_texts_for_cache,
    cache_paths,
    episode_plan,
    load_caches,
)
from og_s1.extract import (
    BATCH_SIZE,
    DECISION_FREE_MODEL,
    DECISION_FREE_PROMPT_VERSION,
    DECISION_MODEL,
    DECISION_PROMPT_VERSION,
    DEEPSEEK_MODEL,
    PROMPT_VERSION,
    SPEND_CAP_USD,
    WORKERS,
    Budget,
    JsonlCache,
    _decision_call,
    _deepseek_call,
    cache_key,
    decision_batch_call,
    decision_free_batch_call,
    deepseek_batch_call,
    number_candidates,
)

SAVE_EVERY = int(os.environ.get("OG_T24_SAVE_EVERY", "40"))
RETRY_ERRORS = os.environ.get("OG_T24_RETRY_ERRORS") == "1"


def _model_for(extractor: str) -> str:
    if extractor == "deepseek":
        return DEEPSEEK_MODEL
    if extractor == "decision_free":
        return DECISION_FREE_MODEL
    return DECISION_MODEL


def _share(cost: float, n: int) -> float:
    return float(cost or 0.0) / float(n) if n else 0.0


def _row(key: str, extractor: str, facts: list[Any], cost: float, error: str,
         batch_size: int) -> dict[str, Any]:
    return {
        "key": key,
        "model": _model_for(extractor),
        "facts": [fact.to_dict() for fact in facts],
        "cost": float(cost or 0.0),
        "error": error,
        "prompt_version": (
            DECISION_FREE_PROMPT_VERSION if extractor == "decision_free"
            else DECISION_PROMPT_VERSION if extractor == "decision"
            else PROMPT_VERSION
        ),
        "batch_size": int(batch_size),
    }


def _one(text: str, extractor: str) -> tuple[list[Any], float, str]:
    last = ""
    for attempt in range(3):
        try:
            if extractor == "deepseek":
                return _deepseek_call(text, timeout=120)
            candidates = number_candidates(text)
            if not candidates:
                return [], 0.0, ""
            model = _model_for(extractor)
            return _decision_call(text, candidates, timeout=120, model=model)
        except Exception as exc:  # noqa: BLE001 - reported in the cache row
            last = f"{type(exc).__name__}: {str(exc)[:160]}"
            time.sleep(1.5 * (attempt + 1))
    return [], 0.0, last


def _batch(texts: list[str], extractor: str) -> tuple[dict[int, list[Any]], float, str]:
    last = ""
    for attempt in range(2):
        try:
            if extractor == "deepseek":
                return deepseek_batch_call(texts)
            if extractor == "decision_free":
                return decision_free_batch_call(texts)
            return decision_batch_call(texts)
        except Exception as exc:  # noqa: BLE001 - fallback handles it
            last = f"{type(exc).__name__}: {str(exc)[:160]}"
            time.sleep(1.5 * (attempt + 1))
    return {}, 0.0, last


def build_extractor(
    extractor: str,
    texts: list[str],
    cache: JsonlCache,
    budget: Budget,
) -> dict[str, Any]:
    keys = {text: cache_key(extractor, text) for text in texts}
    if RETRY_ERRORS:
        missing = [
            text for text in texts
            if (row := cache.get(keys[text])) is None or row.get("error")
        ]
    else:
        missing = [text for text in texts if not cache.has(keys[text])]
    print(
        f"== {extractor}: {cache.count()} cached rows, {len(missing)} to fetch, "
        f"batch={BATCH_SIZE}, workers={WORKERS} ==",
        flush=True,
    )
    if not missing:
        rows = cache.rows()
        return {
            "rows": len(rows),
            "errors": sum(1 for row in rows if row.get("error")),
            "cost_usd": round(cache.cost_total(), 6),
            "elapsed_s": 0.0,
        }
    chunks = [missing[i:i + BATCH_SIZE] for i in range(0, len(missing), BATCH_SIZE)]
    started = time.perf_counter()
    completed = 0
    doc_fallbacks = 0
    batch_errors = 0

    def work(chunk: list[str]) -> tuple[list[str], dict[int, list[Any]], float, str]:
        # Stop before a new request if the attributed spend already hit the cap.
        budget.check()
        results, cost, error = _batch(chunk, extractor)
        return chunk, results, cost, error

    with ThreadPoolExecutor(max_workers=max(1, WORKERS)) as pool:
        futures = {pool.submit(work, chunk): chunk for chunk in chunks}
        last_save = time.perf_counter()
        for future in as_completed(futures):
            chunk, results, cost, error = future.result()
            budget.add(cost)
            share = _share(cost, len(chunk))
            if error:
                batch_errors += 1
            present = set(results)
            for index, text in enumerate(chunk):
                facts = results.get(index)
                doc_error = ""
                doc_cost = share
                batch_size = len(chunk)
                if facts is None:
                    doc_fallbacks += 1
                    budget.check()
                    facts, extra_cost, doc_error = _one(text, extractor)
                    budget.add(extra_cost)
                    doc_cost += extra_cost
                    batch_size = 1
                cache.put(
                    keys[text],
                    _row(keys[text], extractor, facts or [], doc_cost,
                         doc_error, batch_size),
                )
            completed += 1
            if completed % 50 == 0 or completed == len(chunks):
                elapsed = time.perf_counter() - started
                print(
                    f"  {extractor}: {completed}/{len(chunks)} batches, "
                    f"rows={cache.count()}, spend=${budget.spent:.4f}, "
                    f"{elapsed:.0f}s",
                    flush=True,
                )
            if time.perf_counter() - last_save >= 30 or completed == len(chunks):
                cache.save(cache_paths()[extractor][0])
                last_save = time.perf_counter()
    cache.save(cache_paths()[extractor][0])
    rows = cache.rows()
    errors = [row for row in rows if row.get("error")]
    elapsed = time.perf_counter() - started
    return {
        "rows": len(rows),
        "errors": len(errors),
        "error_examples": [row["error"] for row in errors[:5]],
        "doc_fallbacks": doc_fallbacks,
        "batch_errors": batch_errors,
        "cost_usd": round(cache.cost_total(), 6),
        "elapsed_s": round(elapsed, 1),
    }


def _prior_spend_path() -> Path:
    return Path(__file__).resolve().parent / "prior_spend.json"


def prune_orphans(
    texts: list[str], caches: dict[str, JsonlCache]
) -> float:
    """Drop cache rows from an older prompt version, keeping their spend.

    A prompt change changes every cache key.  Orphaned rows would otherwise
    hide in the cache, fail the offline quote-anchor audit (their text is not
    recoverable from the key alone) and inflate the row count.  Their known
    cost is moved into ``prior_spend.json`` and added back to the budget.
    """
    path = _prior_spend_path()
    prior: dict[str, Any] = {}
    if path.exists():
        try:
            prior = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            prior = {}
    prior.setdefault("retired_rows", 0)
    prior.setdefault("retired_cost_usd", 0.0)
    retired_cost = 0.0
    for extractor, cache in caches.items():
        valid = {cache_key(extractor, text) for text in texts}
        removed = cache.retain(valid)
        if removed:
            retired_cost += sum(float(row.get("cost", 0.0) or 0.0) for row in removed)
            prior["retired_rows"] += len(removed)
            cache.save(cache_paths()[extractor][0])
    if retired_cost:
        prior["retired_cost_usd"] = round(
            float(prior["retired_cost_usd"]) + retired_cost, 6
        )
    path.write_text(json.dumps(prior, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return float(prior["retired_cost_usd"])


def main() -> int:
    if not os.environ.get("OPENROUTER_API_KEY"):
        print("OPENROUTER_API_KEY is not set; cannot build the API cache.")
        return 2
    plan = episode_plan()
    texts = all_texts_for_cache(plan)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    caches = load_caches()
    prior_cost = prune_orphans(texts, caches)
    spent = sum(cache.cost_total() for cache in caches.values()) + prior_cost
    budget = Budget(SPEND_CAP_USD, spent=spent)
    print(f"episodes: {len(plan)}")
    print(f"unique document texts: {len(texts)}")
    print(
        f"existing attributed spend: ${spent:.4f} "
        f"(retired ${prior_cost:.4f}) of ${SPEND_CAP_USD:.2f}"
    )

    summary: dict[str, Any] = {
        "prompt_version": PROMPT_VERSION,
        "decision_prompt_version": DECISION_PROMPT_VERSION,
        "deepseek_model": DEEPSEEK_MODEL,
        "decision_model": DECISION_MODEL,
        "decision_free_model": DECISION_FREE_MODEL,
        "decision_free_prompt_version": DECISION_FREE_PROMPT_VERSION,
        "documents": len(texts),
        "batch_size": BATCH_SIZE,
        "workers": WORKERS,
        "retired_cost_usd": round(prior_cost, 6),
        "extractors": {},
    }
    for extractor in ("deepseek", "decision_free"):
        summary["extractors"][extractor] = build_extractor(
            extractor, texts, caches[extractor], budget
        )
        print(
            f"{extractor}: {summary['extractors'][extractor]}", flush=True
        )

    summary["cache_cost_usd"] = round(
        sum(caches[e].cost_total() for e in ("deepseek", "decision", "decision_free")), 6
    )
    summary["total_cost_usd"] = round(
        summary["cache_cost_usd"] + float(summary["retired_cost_usd"]), 6
    )
    summary["budget_spent_usd"] = round(budget.spent, 6)
    summary["spend_cap_usd"] = SPEND_CAP_USD
    path = Path(__file__).resolve().parent / "spend.json"
    path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"\nattributed spend: ${budget.spent:.4f} of ${SPEND_CAP_USD:.2f}")
    print(f"wrote {path.relative_to(Path(__file__).resolve().parents[2])}")
    errors = sum(v.get("errors", 0) for v in summary["extractors"].values())
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
