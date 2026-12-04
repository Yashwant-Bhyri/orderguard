"""The same 72 documents as `live.py judge`, but against 160 standing answers instead of 16. Does a small model still see which ones a document changes?

    python components/memory/judge_big.py run|score

The extra 144: every vendor and customer total in the account (real ones, which some documents do change), and totals for companies that don't exist but share the
real companies' words (near misses, which nothing changes).
"""
import json
import random
import sys

import live
from live import AP, AR, OUT, Q, upto
from orderguard_memory import librarian as L

BIG = dict(Q)
for i, v in enumerate(sorted({f["vendor"] for _, f in AP})):
    BIG[f"v{i}"] = (f"Total gross amount of every payable (AP-...) received so far from {v}, in USD?", lambda t, v=v: sum(f["gross_usd"] for f in upto(AP, t) if f["vendor"] == v))
    for m in ("2026-02", "2026-03", "2026-04"):
        BIG[f"v{i}_{m[-2:]}"] = (f"Total payable to {v} due in {m}, in USD?", lambda t, v=v, m=m: sum(f["gross_usd"] for f in upto(AP, t) if f["vendor"] == v and f["due"][:7] == m))
for i, c in enumerate(sorted({f["customer"] for _, f in AR})):
    BIG[f"c{i}"] = (f"Total open amount of every customer invoice (AR-...) received so far from {c}, copies once, in USD?", lambda t, c=c: sum(f["open_usd"] for f in upto(AR, t) if f["customer"] == c))
rng = random.Random(21)
real = sorted({f["vendor"] for _, f in AP} | {f["customer"] for _, f in AR})
w, n = [x.split() for x in real], 0
while len(BIG) < 160:
    name = " ".join(rng.choice([x for x in w if len(x) > i])[i] for i in range(rng.choice((2, 3))))
    if name in real or any(name in q for q, _ in BIG.values()):
        continue
    n += 1
    BIG[f"x{n}"] = (f"Total {rng.choice(('payable to', 'open invoices from'))} {name}, in USD?", lambda t, a=rng.randrange(0, 200) * 1000: a)
DEST = OUT / "judge_big.jsonl"


def run() -> None:
    small = [json.loads(x) for x in (OUT / "judge.jsonl").open()]
    by = {d["id"]: d for d in live.D}
    done = {json.loads(x)["doc"] for x in DEST.open()} if DEST.exists() else set()
    todo = [by[r["doc"]] for r in small if r["doc"] not in done]
    Q.clear()
    Q.update(BIG)                                        # `live.changed` now uses the big set
    for i in range(0, len(todo), 4):
        part, p = todo[i:i + 4], live.JUDGE + "\n\n## Questions\n" + "\n".join(f"{k}: {q}" for k, (q, _) in BIG.items())
        for d in part:
            b = (live.dt.datetime.fromisoformat(d["visible_at"].replace("Z", "+00:00")) - live.dt.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
            p += f"\n\n## Document\nAnswers before it: {json.dumps({k: g(b) for k, (_, g) in BIG.items()})}\n{L.show(live.L_doc(d), 2500)}"
        got = {r.get("doc"): r for r in L.lines(live.ask(p))}
        with DEST.open("a") as f:
            for d in part:
                if d["id"] in got:
                    f.write(json.dumps({"doc": d["id"], "said": got[d["id"]].get("changes", []), "truth": sorted(live.changed(d))}) + "\n")


def score() -> None:
    res = {}
    for name, path in (("16 standing answers", OUT / "judge.jsonl"), ("160 standing answers", DEST)):
        J = [json.loads(x) for x in path.open()]
        nothing = [r for r in J if not r["truth"]]
        res[name] = {"documents": len(J), "real changes": sum(len(r["truth"]) for r in J), "caught": sum(len(set(r["truth"]) & set(r["said"])) for r in J),
                     "said changed but wasn't": sum(len(set(r["said"]) - set(r["truth"])) for r in J), "documents that change nothing": len(nothing),
                     "of those, wrongly raised": sum(bool(r["said"]) for r in nothing), "missed": sorted({(r["doc"], k) for r in J for k in set(r["truth"]) - set(r["said"])}),
                     "wrong": sorted({(r["doc"], k) for r in J for k in set(r["said"]) - set(r["truth"])})[:25]}
    print(json.dumps(res, indent=1))
    (OUT / "judge_score.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        {"run": run, "score": score}[s]()
