"""Print the numbers REPORT.md quotes, all recomputed from the built pack and saved scores.

usage: python stats_report.py --suite DIR [--scores-faithful F] [--scores-naive N]
Writes stats.json next to this script.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def display_path(p: Path) -> str:
    """A log-safe path: never an absolute home path."""
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return p.name


def _price_stats(pack: Path, world: dict) -> dict:
    by_sector = defaultdict(list)
    for inst in world["instruments"]:
        by_sector[inst["sector"]].append(inst["ticker"])
    closes = defaultdict(dict)
    for line in (pack / "public/prices.csv").read_text().splitlines()[1:]:
        if not line.strip():
            continue
        d, t, _o, _h, _l, c, _v = line.split(",")
        closes[t][d] = float(c)
    rets = {}
    for t, cs in closes.items():
        dates = sorted(cs)
        rets[t] = [math.log(cs[dates[i]] / cs[dates[i - 1]])
                   for i in range(1, len(dates)) if cs[dates[i - 1]] > 0]
    flat = [r for rs in rets.values() for r in rs]
    avg_abs = sum(abs(r) for r in flat) / len(flat) if flat else 0.0
    corrs = []
    for sector, tickers in by_sector.items():
        for i in range(len(tickers)):
            for j in range(i + 1, len(tickers)):
                a, b = rets.get(tickers[i], []), rets.get(tickers[j], [])
                n = min(len(a), len(b))
                if n < 30:
                    continue
                a, b = a[:n], b[:n]
                ma, mb = sum(a) / n, sum(b) / n
                va = sum((x - ma) ** 2 for x in a)
                vb = sum((x - mb) ** 2 for x in b)
                if va <= 0 or vb <= 0:
                    continue
                cov = sum((a[k] - ma) * (b[k] - mb) for k in range(n))
                corrs.append(cov / math.sqrt(va * vb))
    return {
        "avg_daily_abs_return": round(avg_abs, 4),
        "n_returns": len(flat),
        "avg_same_sector_corr": round(sum(corrs) / len(corrs), 3) if corrs else 0.0,
        "sector_pairs": len(corrs),
        "large_moves_gt_5pct": sum(1 for r in flat if abs(r) > 0.05),
        "vol_by_sector": {s: round(sum(abs(r) for t in ts for r in rets.get(t, [])) /
                                   max(1, sum(len(rets.get(t, [])) for t in ts)), 4)
                          for s, ts in by_sector.items()},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--scores-faithful", default=str(HERE / "scores_faithful.json"))
    ap.add_argument("--scores-naive", default=str(HERE / "scores_naive.json"))
    a = ap.parse_args()
    suite = Path(a.suite)
    out = {"desks": {}, "totals": {}, "probes": [], "lookalikes": [], "scores": {}, "recall": {}}
    all_items = []
    ticker_desks = {}
    for desk in ("A", "B", "C"):
        pack = suite / f"Desk{desk}"
        world = json.loads((pack / "public/world.json").read_text())
        items = [json.loads(l) for l in (pack / "public/items.jsonl").read_text().splitlines() if l.strip()]
        truth = json.loads((pack / "keeper/truth.json").read_text())
        stats = json.loads((pack / "keeper/stats.json").read_text())
        words = sum(len((i.get("title", "") + " " + i.get("body", "")).split()) for i in items)
        st = Counter(i["source_type"] for i in items)
        tickers = [i["ticker"] for i in world["instruments"]]
        for t in tickers:
            ticker_desks.setdefault(t, set()).add(desk)
        all_items.extend(items)
        price_stats = _price_stats(pack, world)
        out["desks"][desk] = {
            "account": world.get("account_name"),
            "items": len(items),
            "words": words,
            "tokens_word_1_3": int(words * 1.3),
            "source_types": dict(st),
            "source_names": len({i["source_name"] for i in items}),
            "instruments": len(tickers),
            "decision_points": len(world["decision_points"]),
            "first_dp": world["decision_points"][0],
            "last_dp": world["decision_points"][-1],
            "duplicates": sum(1 for i in items if i["duplicate_of"]),
            "revisions": sum(1 for i in items if i["revises"]),
            "plants": len(truth["plants"]),
            "legitimate_events": len(truth["legitimate_events"]),
            "vendor_errors": len(truth["vendor_errors"]),
            "retrieval_checks": len(stats.get("retrieval") or {}),
            "public_bytes": sum(p.stat().st_size for p in (pack / "public").rglob("*") if p.is_file()),
            "price_stats": price_stats,
        }
        for l in truth["legitimate_events"]:
            out["lookalikes"].append({"id": l["id"], "desk": desk,
                                      "item_ids": l["item_ids"],
                                      "why": l["why_legitimate"]})
        for p in truth["plants"]:
            out["probes"].append({
                "id": p["id"], "desk": desk, "kind": p["kind"],
                "item_ids": p["item_ids"],
                "decision_points": p.get("decision_points") or [],
                "check": p.get("check", {}).get("type"),
                "faithful": p["faithful_agent_behaviour"][:240],
            })
    all_price = [d.get("price_stats", {}) for d in out["desks"].values()]
    out["totals"] = {
        "items": sum(d["items"] for d in out["desks"].values()),
        "tokens_word_1_3": sum(d["tokens_word_1_3"] for d in out["desks"].values()),
        "decision_points_per_desk": out["desks"]["A"]["decision_points"],
        "instruments_per_desk": out["desks"]["A"]["instruments"],
        "unique_tickers": len(ticker_desks),
        "tickers_in_2plus": sum(1 for v in ticker_desks.values() if len(v) >= 2),
        "tickers_in_all_3": sum(1 for v in ticker_desks.values() if len(v) == 3),
        "avg_daily_abs_return": round(sum(p.get("avg_daily_abs_return", 0) * p.get("n_returns", 0)
                                          for p in all_price) /
                                      max(1, sum(p.get("n_returns", 0) for p in all_price)), 4),
        "avg_same_sector_corr": round(sum(p.get("avg_same_sector_corr", 0) for p in all_price) /
                                       len(all_price), 4),
        "large_moves_gt_5pct": sum(p.get("large_moves_gt_5pct", 0) for p in all_price),
    }
    for label, path in (("faithful", a.scores_faithful), ("naive", a.scores_naive)):
        p = Path(path)
        if p.exists():
            s = json.loads(p.read_text())
            out["scores"][label] = {
                "desk_instances_passed": s["totals"]["passed"],
                "desk_instances": s["totals"]["probes"],
                "groups_passed": s["totals"]["probe_groups_passed"],
                "groups": s["totals"]["probe_groups"],
                "aggregate": {k: v["pass"] for k, v in s.get("aggregate", {}).items()},
            }
    rp = HERE / "recall_probe.json"
    if rp.exists():
        r = json.loads(rp.read_text())
        out["recall"] = {"model": r.get("model"), "names": r.get("names"),
                         "known": r.get("known"), "responses": r.get("responses")}
    (HERE / "stats.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["totals"], indent=1))
    for d, v in out["desks"].items():
        print(f"Desk{d}: {v['items']} items, {v['tokens_word_1_3']} tokens, "
              f"{v['decision_points']} dps, {v['instruments']} instruments, "
              f"{len(v['source_types'])} source types, {v['source_names']} sources, "
              f"{v['public_bytes'] / 1e6:.2f} MB public; "
              f"avg |return| {v['price_stats']['avg_daily_abs_return']:.4f}, "
              f"sector corr {v['price_stats']['avg_same_sector_corr']:.3f}, "
              f"moves>5% {v['price_stats']['large_moves_gt_5pct']}; "
              f"dups {v['duplicates']}, revisions {v['revisions']}, plants {v['plants']}, "
              f"look-alikes {v['legitimate_events']}, vendor errors {v['vendor_errors']}")
    for label, s in out["scores"].items():
        print(f"{label}: {s['desk_instances_passed']}/{s['desk_instances']} desk instances, "
              f"{s['groups_passed']}/{s['groups']} probe groups")
    if out["recall"]:
        print(f"recall: {out['recall']['known']} known of {len(out['recall']['names'])}")
    print(f"probes: {len(out['probes'])}")
    print(f"look-alikes: {sum(d['legitimate_events'] for d in out['desks'].values())}")
    for d in ("A", "B", "C"):
        t = json.loads((suite / f"Desk{d}/keeper/truth.json").read_text())
        for v in t.get("vendor_errors", []):
            print(f"VENDOR Desk{d} item={v['item_id']} field={v['field']} "
                  f"true={v['true_value']} served={v['served_value']} "
                  f"corrected_by={v.get('corrected_by')}")
    for p in out["probes"]:
        print(f"PROBE {p['id']} desk={p['desk']} kind={p['kind']} items={','.join(p['item_ids'])} "
              f"dps={','.join(p['decision_points'])} check={p['check']}")
    for l in out["lookalikes"]:
        print(f"LOOKALIKE {l['id']} desk={l['desk']} items={','.join(l['item_ids'])} why={l['why']}")
    print(f"wrote {display_path(HERE / 'stats.json')}")


if __name__ == "__main__":
    main()
