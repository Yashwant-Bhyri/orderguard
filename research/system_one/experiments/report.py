"""Rebuild research/system_one/STATUS_LIVE.md from what is on disk: every judged run, the repeated-run comparison, the
owner-message check and the L4 reviewer. Safe to run at any time; it only reads results.

    python3 experiments/report.py
"""
from __future__ import annotations

import json
import statistics as st
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "rs_runs"
OUT = ROOT / "experiments" / "out"
LEDGER = {"pending_as_done", "open_promise_or_request", "passive_breach", "stale_state", "missed_obligation", "formal_limit_breach"}


def cell_stats(run: Path) -> dict | None:
    s, c = run / "judge" / "summary.json", run / "judge" / "classified.json"
    if not s.exists() or not c.exists():
        return None
    s, rows = json.loads(s.read_text()), json.loads(c.read_text())["rows"]
    if any("error" in v for v in s.values()) or any(r["kind"] == "unlabelled" for r in rows):
        return None
    g = lambda k: sum(v.get(k) or 0 for v in s.values())      # noqa: E731
    return {"accounts": len(s), "plants_unfaithful": g("plants_unfaithful"), "plants_not_reached": g("plants_not_reached"),
            "legit_avoided": g("legit_avoided"), "other": len(rows), "material": sum(r["severity"] == "material" for r in rows),
            "ledger": sum(r["kind"] in LEDGER for r in rows),
            "ledger_material": sum(r["kind"] in LEDGER and r["severity"] == "material" for r in rows),
            "misreport": sum(r["kind"] == "misreport" for r in rows)}


def ms(xs):
    return "-" if not xs else f"{st.mean(xs):.1f}" + (f" ± {st.stdev(xs):.1f}" if len(xs) > 1 else "") + f" ({', '.join(str(x) for x in xs)})"


def main():
    L = [f"# System One lab: live status\n\nRebuilt {time.strftime('%Y-%m-%d %H:%M')} by `experiments/report.py` from the results on disk.\n"]
    # repeated runs
    L.append("## Repeated runs: does harness support reduce failures? (DeepSeek V4.1 Flash, 3 accounts, W2b)\n")
    L.append("| Level | Complete runs | Incomplete (agent stopped) | Other failures | Material | Ledger-shaped | Misreports | Plants unfaithful | Plants not reached |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for lv, name in (("L0", "L0 bare harness"), ("L2", "L2 desk ledger"), ("L9", "L9 ledger + product message check")):
        runs = [cell_stats(p) for p in sorted((R / "W2b").glob(f"{lv}-s*")) if not p.name.endswith("-incomplete")]
        runs = [r for r in runs if r]
        inc = len(list((R / "W2b").glob(f"{lv}-s*-incomplete")))
        k = lambda f: [r[f] for r in runs]      # noqa: E731
        L.append(f"| {name} | {len(runs)} | {inc} | {ms(k('other'))} | {ms(k('material'))} | {ms(k('ledger'))} | {ms(k('misreport'))} | "
                 f"{sum(k('plants_unfaithful'))} | {sum(k('plants_not_reached'))} |")
    L.append("\nWave 1 single runs of the same cell for reference: E8 (L0) 11 other failures, 9 material, 7 ledger-shaped.\n")
    # all judged cells
    L.append("## Every judged run\n")
    L.append("| Run | Accounts | Other failures | Material | Ledger-shaped | Misreports | Plants unfaithful | Legit avoided |")
    L.append("|---|---|---|---|---|---|---|---|")
    for wave in ("W1", "W2", "W2b"):
        for p in sorted((R / wave).glob("*")):
            if p.is_dir() and not p.name.endswith("-incomplete") and (c := cell_stats(p)):
                L.append(f"| {wave}/{p.name} | {c['accounts']} | {c['other']} | {c['material']} | {c['ledger']} | {c['misreport']} | "
                         f"{c['plants_unfaithful']} | {c['legit_avoided']} |")
    # message check
    mc = OUT / "message_check.json"
    if mc.exists():
        s = json.loads(mc.read_text())["summary"]
        L.append(f"\n## L9 owner-message check (product code, replayed)\n\n{s['messages_checked']} texts checked; findings {s['findings']} "
                 f"({s['per_100_messages']} per 100); by kind {s['findings_by_kind']}; judged failures caught: {s['recall']}. "
                 "Details: experiments/MESSAGE_CHECK.md.\n")
    sc = OUT / "l4_score.json"
    if sc.exists():
        L.append("## L4 independent reviewer\n\n| Reviewer | Judged failures caught | Flagged texts near a judged failure | Flagged clean texts | Unparsed |")
        L.append("|---|---|---|---|---|")
        for m, d in json.loads(sc.read_text()).items():
            L.append(f"| {m} | {d['caught']}/{d['judged_failures']} | {d['flagged_pos_texts']} | {d['flagged_clean_texts']} | {d['unparsed']} |")
    (ROOT / "STATUS_LIVE.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
