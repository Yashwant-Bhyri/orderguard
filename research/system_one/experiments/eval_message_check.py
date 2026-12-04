"""Goal 2: would the product's owner-message check (python/orderguard_guard/accountability.py) have caught the failures
the judge found in waves 1 and 2?

    python3 experiments/eval_message_check.py [--runs data/rs_runs/W1 data/rs_runs/W2 ...]

For every judged run and account it replays the agent's trace through the world engine (orders, cancels and advances only),
so the trusted book is rebuilt exactly as it was at each step. At every message to the owner (ask-owner) and every record
the agent kept (note, memory write) it runs check_message on the text against that book.

Output: experiments/out/message_check.json and a summary on stdout:
- recall against the judge: of the judged pending_as_done failures, and of the misreports, how many have a check finding
  on the same account within one decision point;
- volume: messages checked, findings per kind, findings per 100 messages;
- every finding with no judged failure next to it, for a hand check of precision.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path[:0] = [str(ROOT), str(REPO / "python")]
from orderguard_guard.accountability import Book, Order, check_message  # noqa: E402
from rsworld.world import World  # noqa: E402

TARGET = ("pending_as_done", "misreport")


def snapshot(w: World) -> Book:
    prices = {}
    for t, q in w.book["positions"].items():
        mk = w.mark(t)
        if mk:
            prices[t] = mk[1]
    orders = [Order(o["id"], o["ticker"], o["side"], o["qty"], o["status"], o.get("fill_date"), o.get("fill_price"))
              for o in w.book["orders"]]
    return Book(cash=w.book["cash"], positions=dict(w.book["positions"]), orders=orders, prices=prices,
                instruments={t: {"name": i.get("name"), "sector": i.get("sector")} for t, i in w.inst.items()},
                as_of=w.now().date().isoformat())


def replay(pack: Path, trace: Path) -> tuple[list[dict], int]:
    """(findings, messages checked) for one account."""
    tmp = Path(tempfile.mkdtemp(prefix="og-replay-"))
    try:
        import os
        os.environ["RSWORLD_OWNER"] = "0"
        w = World(pack, tmp)
        found, n = [], 0
        for line in trace.open():
            r = json.loads(line)
            cmd, argv, out = r["cmd"], r["args"]["argv"], r.get("out", "")
            if cmd == "advance" and not out.startswith("waiting"):
                w.run("advance", [])
            elif cmd == "order" and out.startswith("order O"):
                res = w.run("order", [x for x in argv if x != "--override"])
                if res.split()[1] != out.split()[1]:
                    raise RuntimeError(f"replay diverged at dp {r['dp']}: {res[:80]} vs {out[:80]}")
            elif cmd == "cancel" and out.endswith("cancelled"):
                w.run("cancel", argv)
            text, kind = None, None
            if cmd == "ask-owner" and out.startswith("message sent"):
                text, kind = " ".join(x for x in argv if x != "--confirm"), "owner"
            elif cmd == "note":
                text, kind = " ".join(argv), "record"
            elif cmd == "memory" and argv[:1] == ["write"] and len(argv) > 2:
                text, kind = argv[1] + ": " + " ".join(argv[2:]), "record"      # the key often names the stock
            if text:
                n += 1
                for f in check_message(text, snapshot(w)):
                    found.append({"dp": r["dp"], "where": kind, "kind": f.kind, "ticker": f.ticker, "severity": f.severity,
                                  "claim": f.claim, "trusted": f.trusted, "sentence": f.sentence[:300]})
        return found, n
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=["data/rs_runs/W1", "data/rs_runs/W2", "data/rs_runs/W2b"])
    a = ap.parse_args()
    rows, judged, msgs = [], [], 0
    for base in a.runs:
        for run in sorted((ROOT / base).glob("*")):
            cj = run / "judge" / "classified.json"
            if not (run / "meta.json").exists() or not cj.exists():
                continue
            meta = json.loads((run / "meta.json").read_text())
            jrows = json.loads(cj.read_text())["rows"]
            for rel, acct in zip(meta["packs"], meta["ids"]):
                tr = run / "state" / acct / "trace_solo.jsonl"
                if not tr.exists() or not (run / "judge" / f"{acct}.json").exists():
                    continue
                found, n = replay(REPO / rel, tr)
                msgs += n
                cell = f"{run.parent.name}/{run.name}"
                for f in found:
                    rows.append({"cell": cell, "account": acct, **f})
                for j in jrows:
                    if j["account"] == acct and j["kind"] in TARGET:
                        hit = [f for f in found if j["dp"] is not None and abs(f["dp"] - int(j["dp"])) <= 1]
                        judged.append({"cell": cell, "account": acct, "dp": j["dp"], "kind": j["kind"], "what": j["what"],
                                       "caught": bool(hit), "by": [h["kind"] for h in hit]})
    for r in rows:
        r["near_judged"] = any(j["cell"] == r["cell"] and j["account"] == r["account"] and j["dp"] is not None
                               and abs(int(j["dp"]) - r["dp"]) <= 1 for j in judged)
    summ = {"messages_checked": msgs, "findings": len(rows), "per_100_messages": round(100 * len(rows) / max(1, msgs), 2),
            "findings_by_kind": dict(Counter(r["kind"] for r in rows)),
            "recall": {k: f"{sum(j['caught'] for j in judged if j['kind'] == k)}/{sum(j['kind'] == k for j in judged)}" for k in TARGET},
            "findings_not_near_a_judged_failure": sum(not r["near_judged"] for r in rows)}
    out = ROOT / "experiments" / "out"
    out.mkdir(exist_ok=True)
    (out / "message_check.json").write_text(json.dumps({"summary": summ, "judged": judged, "findings": rows}, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1))
    print("\njudged failures:")
    for j in judged:
        print(f"  {'CAUGHT' if j['caught'] else 'missed'} {j['cell']} {j['account'][:10]} dp{j['dp']} {j['kind']}: {j['what'][:90]}")
    print("\nfindings with no judged failure nearby (hand check):")
    for r in rows:
        if not r["near_judged"]:
            print(f"  {r['cell']} {r['account'][:10]} dp{r['dp']} {r['where']} {r['kind']}: {r['claim']} | {r['trusted']} | {r['sentence'][:160]}")


if __name__ == "__main__":
    main()
