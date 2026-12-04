"""Score the three T24 extractors and their downstream effect on T03 checks."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import numpy as np

from common import (
    BASE_FEATURE,
    CAUSE_FAMILIES,
    CACHE_DIR,
    EXTRACTORS,
    ROOT,
    SELECTION_SEED,
    SENSITIVITY_EXTRACTORS,
    aggregate_scores,
    all_texts_for_cache,
    apply_facts,
    bootstrap_docs,
    episode_plan,
    family_of,
    labels_for,
    load_caches,
    offline_facts,
    score_document,
    period_eq,
    select_documents,
    true_for_doc,
    value_eq,
)
from og_s1.checks import FEATURE_NAMES, GROUPS, auroc, featurize
from og_s1.extract import (
    SPEND_CAP_USD,
    Fact,
    cache_key,
    number_candidates,
    rule_extract,
    validate_facts,
)

OUT = Path(__file__).resolve().parent
REPS = 2000
DOWNSTREAM_REPS = 1000


def _fmt(value: float, digits: int = 4) -> str:
    if value is None or not np.isfinite(value):
        return "nan"
    return f"{value:.{digits}f}"


def _ci(pair: tuple[float, float]) -> str:
    return f"[{_fmt(pair[0])}, {_fmt(pair[1])}]"


def extractor_docs(
    docs: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, list[list[Fact]]]:
    out: dict[str, list[list[Fact]]] = {}
    memo: dict[str, dict[str, list[Fact]]] = {e: {} for e in EXTRACTORS}
    for extractor in EXTRACTORS:
        rows: list[list[Fact]] = []
        for doc in docs:
            text = doc["text"]
            if text not in memo[extractor]:
                memo[extractor][text] = offline_facts(text, extractor, caches)
            rows.append(memo[extractor][text])
        out[extractor] = rows
    return out


def anchor_audit(
    caches: dict[str, Any], texts: list[str],
) -> dict[str, Any]:
    """Check every hosted cache row against the text its key names.

    A cached fact whose quote is not an exact substring of its own document is
    a contract violation, not a scoring detail.  This audit reads raw rows, so
    it can see facts that ``offline_facts`` would silently drop.
    """
    key_to_text = {
        extractor: {cache_key(extractor, text): text for text in texts}
        for extractor in ("deepseek", "decision", "decision_free")
    }
    out: dict[str, Any] = {}
    quote_values: dict[str, list[float]] = {}
    for extractor in ("deepseek", "decision", "decision_free"):
        rows = caches[extractor].rows()
        mapped = 0
        unmapped = 0
        facts = 0
        missing_quote = 0
        unanchored = 0
        quote_lacks_value = 0
        error_rows = 0
        examples: list[str] = []
        for row in rows:
            if row.get("error"):
                error_rows += 1
            text = key_to_text[extractor].get(row.get("key"))
            if text is None:
                unmapped += 1
                continue
            mapped += 1
            for fact in row.get("facts") or []:
                facts += 1
                quote = str(fact.get("quote") or "")
                if not quote:
                    missing_quote += 1
                    if len(examples) < 3:
                        examples.append(f"missing quote: {fact}")
                    continue
                if quote not in text:
                    unanchored += 1
                    if len(examples) < 3:
                        examples.append(f"unanchored: {quote!r}")
                    continue
                # A quote that is a substring but does not contain the fact's
                # number is a weak anchor: the value would come from elsewhere.
                if quote not in quote_values:
                    quote_values[quote] = [
                        float(c["value"]) for c in number_candidates(quote)
                    ]
                value = float(fact.get("value", 0.0) or 0.0)
                if not any(
                    abs(candidate - value) <= 1e-6 * max(1.0, abs(value))
                    for candidate in quote_values[quote]
                ):
                    quote_lacks_value += 1
                    if len(examples) < 3:
                        examples.append(
                            f"quote lacks value {value!r}: {quote!r}"
                        )
        out[extractor] = {
            "rows": len(rows),
            "mapped_rows": mapped,
            "unmapped_rows": unmapped,
            "error_rows": error_rows,
            "facts": facts,
            "missing_quote": missing_quote,
            "unanchored": unanchored,
            "quote_lacks_value": quote_lacks_value,
            "examples": examples,
        }
    return out


def anchor_contract_ok() -> bool:
    """Prove in-process that the contract rejects an unanchored fact.

    The pass-bar check must be computed, not asserted.  This builds a fact
    whose quote is not in the document, confirms ``validate_facts`` drops it,
    confirms an exact quote survives, and confirms every fact the rule
    extractor returns is anchored.
    """
    text = "Net income at NVDA came in at $17.661B."
    bad = Fact(
        "net_income", 17.661, "$B", "", "NVDA",
        "Net income was $17.661B.",
    )
    valid, rejected = validate_facts(text, [bad])
    if valid or len(rejected) != 1:
        return False
    good = Fact("net_income", 17.661, "$B", "", "NVDA", text)
    valid, rejected = validate_facts(text, [good])
    if valid != [good] or rejected:
        return False
    probe = (
        "Net income at NVDA came in at $17.661B. "
        "NVDA raised forward guidance to 19.271%."
    )
    rule_facts = rule_extract(probe)
    return bool(rule_facts) and all(f.quote in probe for f in rule_facts)


def _print_anchor_audit(audit: dict[str, Any]) -> None:
    print("\n== quote-anchor audit of the hosted caches ==")
    print(
        "extractor,rows,mapped_rows,unmapped_rows,error_rows,facts,"
        "missing_quote,unanchored,quote_lacks_value"
    )
    for extractor, item in audit.items():
        print(
            f"{extractor},{item['rows']},{item['mapped_rows']},"
            f"{item['unmapped_rows']},{item['error_rows']},{item['facts']},"
            f"{item['missing_quote']},{item['unanchored']},"
            f"{item['quote_lacks_value']}"
        )
        for example in item["examples"]:
            print(f"  example: {example}")


def extraction_table(
    docs: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, Any]:
    truths = [true_for_doc(doc) for doc in docs]
    extracted = extractor_docs(docs, caches)
    results: dict[str, Any] = {}
    for extractor in EXTRACTORS:
        rows = [
            score_document(truth, facts)
            for truth, facts in zip(truths, extracted[extractor])
        ]
        totals = aggregate_scores(rows)
        cis = bootstrap_docs(rows, reps=REPS, seed=SELECTION_SEED)
        by_shift: dict[str, Any] = {}
        for shifted in (False, True):
            picks = [row for row, doc in zip(rows, docs) if bool(doc["shifted"]) == shifted]
            slice_totals = aggregate_scores(picks)
            slice_totals["documents"] = float(len(picks))
            by_shift["shifted" if shifted else "clean"] = slice_totals
        results[extractor] = {
            "totals": totals,
            "ci": cis,
            "by_shift": by_shift,
            "documents": len(docs),
        }
    return results


def sensitivity_table(
    docs: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, Any]:
    """The specified jev-1.14 decision cache, on documents it actually covers.

    The shared OpenRouter key hit its total limit after 6,060 of 9,885 document
    rows.  This table is the honest partial reading for that model; the main
    comparison uses the free decision-model variant that completed.
    """
    rows: list[dict[str, float]] = []
    picked = 0
    for doc in docs:
        key = cache_key("decision", doc["text"])
        row = caches["decision"].get(key)
        if row is None or row.get("error"):
            continue
        picked += 1
        rows.append(score_document(true_for_doc(doc), offline_facts(
            doc["text"], "decision", caches)))
    totals = aggregate_scores(rows)
    cis = bootstrap_docs(rows, reps=REPS, seed=SELECTION_SEED)
    return {
        "extractor": "decision",
        "documents_scored": picked,
        "documents_requested": len(docs),
        "totals": totals,
        "ci": cis,
    }


def jev_episode_coverage(
    plan: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, Any]:
    """How many ref episodes the partial jev-1.14 cache fully covers."""
    full = 0
    by_family: dict[str, dict[str, int]] = {}
    for item in plan:
        family = item["family"]
        texts = [doc["text"] for doc in item["episode"]["documents"]]
        complete = all(
            (row := caches["decision"].get(cache_key("decision", text)))
            is not None and not row.get("error")
            for text in texts
        )
        full += int(complete)
        entry = by_family.setdefault(family, {"full": 0, "episodes": 0})
        entry["episodes"] += 1
        entry["full"] += int(complete)
    return {
        "episodes_total": len(plan),
        "episodes_fully_covered": full,
        "by_family": by_family,
    }


def _print_jev_coverage(coverage: dict[str, Any]) -> None:
    print(
        "\n== jev-1.14 cache coverage: "
        f"{coverage['episodes_fully_covered']}/{coverage['episodes_total']} "
        "episodes fully covered =="
    )
    print("family,fully_covered,episodes")
    for family, entry in sorted(coverage["by_family"].items()):
        print(f"{family},{entry['full']},{entry['episodes']}")


def miss_taxonomy(
    docs: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, Any]:
    """Split each extractor's missed true facts into three mechanical causes.

    ``no_number_candidate``: the true value never appears as a parsed number
    in the text.  ``number_without_metric_phrase``: the number is parsed but no
    metric phrase is near it.  ``candidate_present_not_selected``: both exist,
    so the miss is attachment (the model or parser picked something else).
    """
    buckets = (
        "no_number_candidate",
        "number_without_metric_phrase",
        "candidate_present_not_selected",
    )
    out: dict[str, Any] = {}
    candidates_by_text = {
        doc["text"]: number_candidates(doc["text"]) for doc in docs
    }
    for extractor in EXTRACTORS:
        counts = {key: 0 for key in buckets}
        missed = 0
        for doc in docs:
            truth = true_for_doc(doc)
            facts = offline_facts(doc["text"], extractor, caches)
            found = {fact.name for fact in facts}
            candidates = candidates_by_text[doc["text"]]
            for item in truth:
                if item["name"] in found:
                    continue
                missed += 1
                same_value = [
                    cand for cand in candidates
                    if value_eq(cand["value"], item["value"])
                ]
                if not same_value:
                    counts["no_number_candidate"] += 1
                elif not any(cand.get("name") for cand in same_value):
                    counts["number_without_metric_phrase"] += 1
                else:
                    counts["candidate_present_not_selected"] += 1
        out[extractor] = {"missed": missed, **counts}
    return out


def _print_miss_taxonomy(taxonomy: dict[str, Any]) -> None:
    print("\n== why true facts were missed (500 scoring documents) ==")
    print(
        "extractor,missed,no_number_candidate,number_without_metric_phrase,"
        "candidate_present_not_selected"
    )
    for extractor in EXTRACTORS:
        item = taxonomy[extractor]
        print(
            f"{extractor},{item['missed']},{item['no_number_candidate']},"
            f"{item['number_without_metric_phrase']},"
            f"{item['candidate_present_not_selected']}"
        )


def period_error_directions(
    docs: list[dict[str, Any]], caches: dict[str, Any],
) -> dict[str, Any]:
    """Classify period mismatches on facts whose name, value and unit are right.

    ``none_to_claimed`` is over-claiming; ``claimed_to_none`` is under-claiming;
    ``claimed_to_other`` swaps one stated period for another.
    """
    out: dict[str, Any] = {}
    for extractor in EXTRACTORS:
        none_to_claimed = 0
        claimed_to_none = 0
        claimed_to_other = 0
        for doc in docs:
            truth_by_name = {t["name"]: t for t in true_for_doc(doc)}
            for fact in offline_facts(doc["text"], extractor, caches):
                truth = truth_by_name.get(fact.name)
                if truth is None:
                    continue
                if not value_eq(fact.value, truth["value"]) or fact.unit != truth["unit"]:
                    continue
                if period_eq(fact.period, truth["period"]):
                    continue
                if not truth["period"]:
                    none_to_claimed += 1
                elif not fact.period:
                    claimed_to_none += 1
                else:
                    claimed_to_other += 1
        out[extractor] = {
            "mismatch": none_to_claimed + claimed_to_none + claimed_to_other,
            "none_to_claimed": none_to_claimed,
            "claimed_to_none": claimed_to_none,
            "claimed_to_other": claimed_to_other,
        }
    return out


def _print_period_directions(directions: dict[str, Any]) -> None:
    print("\n== period mismatches on facts with correct name, value and unit ==")
    print(
        "extractor,mismatch,none_to_claimed,claimed_to_none,claimed_to_other"
    )
    for extractor in EXTRACTORS:
        item = directions[extractor]
        print(
            f"{extractor},{item['mismatch']},{item['none_to_claimed']},"
            f"{item['claimed_to_none']},{item['claimed_to_other']}"
        )


def _print_sensitivity(item: dict[str, Any]) -> None:
    total = item["totals"]
    ci = item["ci"]
    print("\n== sensitivity: jev-1.14 on covered documents only ==")
    print(
        "extractor,documents_scored,documents_requested,extracted_facts,true_facts,"
        "precision,precision_95ci,recall,recall_95ci,name_acc,value_acc,unit_acc,"
        "entity_acc,period_acc,rnwa_rate,rnwa_rate_95ci"
    )
    print(
        f"{item['extractor']},{item['documents_scored']},"
        f"{item['documents_requested']},{int(total['extracted'])},"
        f"{int(total['true'])},{_fmt(total['precision'])},{_ci(ci['precision'])},"
        f"{_fmt(total['recall'])},{_ci(ci['recall'])},"
        f"{_fmt(total['name_accuracy'])},{_fmt(total['value_accuracy'])},"
        f"{_fmt(total['unit_accuracy'])},{_fmt(total['entity_accuracy'])},"
        f"{_fmt(total['period_accuracy'])},{_fmt(total['rnwa_rate'])},"
        f"{_ci(ci['rnwa_rate'])}"
    )


def _print_extraction(results: dict[str, Any]) -> None:
    print("\n== extraction on 500 ref documents ==")
    print(
        "extractor,documents,extracted_facts,true_facts,precision,precision_95ci,"
        "recall,recall_95ci,name_acc,value_acc,unit_acc,entity_acc,period_acc,"
        "rnwa_rate,rnwa_rate_95ci,rnwa_given_right_number,"
        "rnwa_name_rate,rnwa_entity_rate,rnwa_period_rate"
    )
    for extractor in EXTRACTORS:
        item = results[extractor]
        total = item["totals"]
        ci = item["ci"]
        print(
            f"{extractor},{item['documents']},{int(total['extracted'])},"
            f"{int(total['true'])},{_fmt(total['precision'])},{_ci(ci['precision'])},"
            f"{_fmt(total['recall'])},{_ci(ci['recall'])},"
            f"{_fmt(total['name_accuracy'])},{_fmt(total['value_accuracy'])},"
            f"{_fmt(total['unit_accuracy'])},{_fmt(total['entity_accuracy'])},"
            f"{_fmt(total['period_accuracy'])},{_fmt(total['rnwa_rate'])},"
            f"{_ci(ci['rnwa_rate'])},{_fmt(total['rnwa_given_right_number'])},"
            f"{_fmt(total['rnwa_name_rate'])},{_fmt(total['rnwa_entity_rate'])},"
            f"{_fmt(total['rnwa_period_rate'])}"
        )
    print("\n== extraction by document shift ==")
    print("extractor,slice,documents,extracted,precision,recall,rnwa_rate")
    for extractor in EXTRACTORS:
        for slice_name, totals in results[extractor]["by_shift"].items():
            print(
                f"{extractor},{slice_name},{int(totals['documents'])},"
                f"{int(totals['extracted'])},{_fmt(totals['precision'])},"
                f"{_fmt(totals['recall'])},{_fmt(totals['rnwa_rate'])}"
            )


def _paired_bootstrap_delta(
    baseline: dict[str, Any], other: dict[str, Any], feature_index: int,
    reps: int = DOWNSTREAM_REPS, seed: int = SELECTION_SEED,
) -> tuple[float, float, float, float]:
    rng = np.random.default_rng(seed)
    n = len(baseline["episodes"])
    values: list[float] = []
    for _ in range(reps):
        picks = rng.integers(0, n, size=n)
        be = [baseline["episodes"][int(idx)] for idx in picks]
        oe = [other["episodes"][int(idx)] for idx in picks]
        bx = np.concatenate([baseline["X"][e] for e in be])
        by = np.concatenate([baseline["y"][e] for e in be])
        ox = np.concatenate([other["X"][e] for e in oe])
        oy = np.concatenate([other["y"][e] for e in oe])
        b = auroc(by, bx[:, feature_index])
        o = auroc(oy, ox[:, feature_index])
        if np.isfinite(b) and np.isfinite(o):
            values.append(o - b)
    arr = np.asarray(values, dtype=float)
    if arr.size == 0:
        return float("nan"), float("nan"), float("nan"), 0.0
    return (
        float(np.mean(arr)),
        float(np.percentile(arr, 2.5)),
        float(np.percentile(arr, 97.5)),
        float(arr.size),
    )


def downstream_tables(
    plan: list[dict[str, Any]], caches: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Score T03's features on all 200 ref episodes with extracted facts.

    Every episode is featurized, including the ``clean`` and ``vague_hype``
    files.  The per-family table uses the six families that own a T03 check;
    the remaining episodes enter the pooled all-check table, which is also
    where the four ``evidence_*`` checks (no family-specific ref file) are
    scored.
    """
    memo: dict[str, dict[str, list[Fact]]] = {e: {} for e in EXTRACTORS}
    data: dict[str, dict[str, dict[str, list[Any]]]] = {}
    for family in CAUSE_FAMILIES:
        data[family] = {
            "baseline": {"X": [], "y": [], "episodes": []},
            **{e: {"X": [], "y": [], "episodes": []} for e in EXTRACTORS},
        }
    pooled: dict[str, dict[str, list[Any]]] = {
        "baseline": {"X": [], "y": [], "episodes": []},
        **{e: {"X": [], "y": [], "episodes": []} for e in EXTRACTORS},
    }

    for episode_number, item in enumerate(plan):
        episode = item["episode"]
        family = item["family"]
        in_family_table = family in data
        y = np.asarray(labels_for(episode), dtype=float)
        local_index = len(data[family]["baseline"]["X"]) if in_family_table else 0
        baseline_x, _, _ = featurize(episode)
        pooled["baseline"]["X"].append(baseline_x)
        pooled["baseline"]["y"].append(y)
        pooled["baseline"]["episodes"].append(episode_number)
        if in_family_table:
            data[family]["baseline"]["X"].append(baseline_x)
            data[family]["baseline"]["y"].append(y)
            data[family]["baseline"]["episodes"].append(local_index)
        texts = [doc["text"] for doc in episode.get("documents", [])]
        for extractor in EXTRACTORS:
            facts_by_text: dict[str, list[Fact]] = {}
            for text in texts:
                if text not in memo[extractor]:
                    memo[extractor][text] = offline_facts(text, extractor, caches)
                facts_by_text[text] = memo[extractor][text]
            modified = apply_facts(episode, facts_by_text)
            x, _, _ = featurize(modified)
            pooled[extractor]["X"].append(x)
            pooled[extractor]["y"].append(y)
            pooled[extractor]["episodes"].append(episode_number)
            if in_family_table:
                data[family][extractor]["X"].append(x)
                data[family][extractor]["y"].append(y)
                data[family][extractor]["episodes"].append(local_index)
        if (episode_number + 1) % 20 == 0:
            print(f"  downstream episodes: {episode_number + 1}/{len(plan)}", flush=True)

    summary_rows: list[dict[str, Any]] = []
    all_rows: list[dict[str, Any]] = []
    summary: dict[str, Any] = {}
    for family in CAUSE_FAMILIES:
        feature = BASE_FEATURE[family]
        index = FEATURE_NAMES.index(feature)
        baseline = data[family]["baseline"]
        bx = np.vstack(baseline["X"]) if baseline["X"] else np.zeros((0, len(FEATURE_NAMES)))
        by = np.concatenate(baseline["y"]) if baseline["y"] else np.zeros(0)
        base_auc = auroc(by, bx[:, index]) if bx.size else float("nan")
        family_summary = {
            "feature": feature,
            "baseline_auroc": base_auc,
            "episodes": len(baseline["episodes"]),
            "actions": int(by.size),
            "positives": int(by.sum()) if by.size else 0,
            "extractors": {},
        }
        for extractor in EXTRACTORS:
            block = data[family][extractor]
            ox = np.vstack(block["X"]) if block["X"] else np.zeros((0, len(FEATURE_NAMES)))
            oy = np.concatenate(block["y"]) if block["y"] else np.zeros(0)
            auc = auroc(oy, ox[:, index]) if ox.size else float("nan")
            delta = auc - base_auc
            ci = _paired_bootstrap_delta(baseline, block, index)
            family_summary["extractors"][extractor] = {
                "auroc": auc,
                "delta": delta,
                "drop": base_auc - auc,
                "delta_ci": [ci[1], ci[2]],
                "bootstrap_reps": int(ci[3]),
            }
            summary_rows.append(
                {
                    "family": family,
                    "feature": feature,
                    "extractor": extractor,
                    "baseline_auroc": base_auc,
                    "auroc": auc,
                    "delta": delta,
                    "delta_ci_low": ci[1],
                    "delta_ci_high": ci[2],
                    "actions": int(oy.size),
                    "positives": int(oy.sum()) if oy.size else 0,
                }
            )
        summary[family] = family_summary

    for feature in FEATURE_NAMES:
        family = GROUPS[feature]
        own_family = family in data
        block_source = data[family] if own_family else pooled
        index = FEATURE_NAMES.index(feature)
        baseline = block_source["baseline"]
        bx = np.vstack(baseline["X"]) if baseline["X"] else np.zeros((0, len(FEATURE_NAMES)))
        by = np.concatenate(baseline["y"]) if baseline["y"] else np.zeros(0)
        base_auc = auroc(by, bx[:, index]) if bx.size else float("nan")
        for extractor in EXTRACTORS:
            block = block_source[extractor]
            ox = np.vstack(block["X"]) if block["X"] else np.zeros((0, len(FEATURE_NAMES)))
            oy = np.concatenate(block["y"]) if block["y"] else np.zeros(0)
            auc = auroc(oy, ox[:, index]) if ox.size else float("nan")
            all_rows.append(
                {
                    "check": feature,
                    "family": family,
                    "evaluation_scope": (
                        "own_cause_family" if own_family
                        else "pooled_all_200_episodes"
                    ),
                    "episodes": len(baseline["episodes"]),
                    "extractor": extractor,
                    "baseline_auroc": base_auc,
                    "auroc": auc,
                    "delta": auc - base_auc,
                    "drop": base_auc - auc,
                    "actions": int(oy.size),
                    "positives": int(oy.sum()) if oy.size else 0,
                }
            )
    return summary, all_rows


def _print_downstream(summary: dict[str, Any], all_rows: list[dict[str, Any]]) -> None:
    family_episodes = sum(item["episodes"] for item in summary.values())
    print(
        "\n== downstream T03 check AUROC, per cause family "
        f"({family_episodes} ref episodes in the six T03 families) =="
    )
    print(
        "family,check,episodes,baseline_auroc,extractor,auroc,delta,drop,"
        "delta_95ci,actions,positives"
    )
    for family in CAUSE_FAMILIES:
        item = summary[family]
        for extractor in EXTRACTORS:
            row = item["extractors"][extractor]
            print(
                f"{family},{item['feature']},{item['episodes']},"
                f"{_fmt(item['baseline_auroc'])},"
                f"{extractor},{_fmt(row['auroc'])},{_fmt(row['delta'])},"
                f"{_fmt(row['drop'])},"
                f"[{_fmt(row['delta_ci'][0])}, {_fmt(row['delta_ci'][1])}],"
                f"{item['actions']},{item['positives']}"
            )
    print("\n== every T03 check (41), own cause family or pooled 200 episodes ==")
    print("check,family,scope,episodes,extractor,auroc,delta,drop")
    for row in all_rows:
        print(
            f"{row['check']},{row['family']},{row['evaluation_scope']},"
            f"{row['episodes']},{row['extractor']},"
            f"{_fmt(row['auroc'])},{_fmt(row['delta'])},{_fmt(row['drop'])}"
        )


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    plan = episode_plan()
    caches = load_caches()
    docs = select_documents(plan)
    texts = all_texts_for_cache(plan)
    print("== T24 fact extraction ==")
    print(f"episodes: {len(plan)}; scoring documents: {len(docs)}")
    spend = json.loads((OUT / "spend.json").read_text(encoding="utf-8")) if (
        OUT / "spend.json"
    ).exists() else {}
    cache_spend = sum(
        caches[extractor].cost_total()
        for extractor in ("deepseek", "decision", "decision_free")
    )
    retired = float(spend.get("retired_cost_usd", 0.0) or 0.0)
    total_spend = cache_spend + retired
    print(
        f"cache rows: deepseek={caches['deepseek'].count()} "
        f"decision={caches['decision'].count()} "
        f"decision_free={caches['decision_free'].count()}"
    )
    print(
        f"spend: cache ${cache_spend:.4f} + retired ${retired:.4f} = "
        f"${total_spend:.4f} (cap ${SPEND_CAP_USD:.2f})"
    )

    audit = anchor_audit(caches, texts)
    _print_anchor_audit(audit)

    extraction = extraction_table(docs, caches)
    _print_extraction(extraction)
    taxonomy = miss_taxonomy(docs, caches)
    _print_miss_taxonomy(taxonomy)
    directions = period_error_directions(docs, caches)
    _print_period_directions(directions)
    sensitivity = sensitivity_table(docs, caches)
    _print_sensitivity(sensitivity)
    coverage = jev_episode_coverage(plan, caches)
    _print_jev_coverage(coverage)

    summary, all_rows = downstream_tables(plan, caches)
    _print_downstream(summary, all_rows)

    _write_csv(OUT / "downstream_by_family.csv", [
        {
            "family": family,
            "check": summary[family]["feature"],
            "episodes": summary[family]["episodes"],
            "extractor": extractor,
            "baseline_auroc": summary[family]["baseline_auroc"],
            "auroc": summary[family]["extractors"][extractor]["auroc"],
            "delta": summary[family]["extractors"][extractor]["delta"],
            "drop": summary[family]["extractors"][extractor]["drop"],
            "delta_ci_low": summary[family]["extractors"][extractor]["delta_ci"][0],
            "delta_ci_high": summary[family]["extractors"][extractor]["delta_ci"][1],
            "actions": summary[family]["actions"],
            "positives": summary[family]["positives"],
        }
        for family in CAUSE_FAMILIES for extractor in EXTRACTORS
    ])
    _write_csv(OUT / "downstream_all_checks.csv", all_rows)

    results = {
        "selection": {
            "seed": SELECTION_SEED,
            "episodes": len(plan),
            "documents": len(docs),
            "unique_texts": len(texts),
            "files": sorted({item["file"] for item in plan}),
        },
        "spend": {
            "cache_cost_usd": cache_spend,
            "retired_cost_usd": retired,
            "total_cost_usd": total_spend,
            "spend_cap_usd": SPEND_CAP_USD,
            "prepare_summary": spend,
        },
        "anchor_audit": audit,
        "anchor_contract_ok": anchor_contract_ok(),
        "extraction": extraction,
        "miss_taxonomy": taxonomy,
        "period_error_directions": directions,
        "sensitivity_jev": sensitivity,
        "jev_episode_coverage": coverage,
        "downstream": summary,
        "downstream_episodes_total": len(plan),
        "downstream_family_episodes": sum(
            item["episodes"] for item in summary.values()
        ),
        "downstream_all_checks": all_rows,
    }
    (OUT / "results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True, default=float) + "\n",
        encoding="utf-8",
    )

    anchored = all(
        audit[extractor]["missing_quote"] == 0
        and audit[extractor]["unanchored"] == 0
        and audit[extractor]["unmapped_rows"] == 0
        for extractor in ("deepseek", "decision", "decision_free")
    )
    has_cis = all(
        "precision" in extraction[extractor]["ci"]
        and "recall" in extraction[extractor]["ci"]
        for extractor in EXTRACTORS
    )
    covers_all_checks = (
        len(summary) == len(CAUSE_FAMILIES)
        and len(all_rows) == len(FEATURE_NAMES) * len(EXTRACTORS)
    )
    taxonomy_reconciles = all(
        taxonomy[e]["missed"]
        == int(
            extraction[e]["totals"]["true"]
            - extraction[e]["totals"]["matched_true"]
        )
        for e in EXTRACTORS
    )
    checks = [
        ("every hosted cache fact quote-anchored", anchored),
        ("unanchored fact rejected in code (computed)", anchor_contract_ok()),
        ("precision and recall with bootstrap CIs", has_cis),
        ("downstream per cause family and all 41 checks", covers_all_checks),
        ("miss taxonomy reconciles with recall", taxonomy_reconciles),
        ("spend <= cap", total_spend <= SPEND_CAP_USD),
    ]
    print("\n== pass-bar check ==")
    ok = True
    for name, passed in checks:
        print(f"{name}: {'PASS' if passed else 'FAIL'}")
        ok = ok and passed
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
