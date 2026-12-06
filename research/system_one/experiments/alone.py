"""Does OrderGuard stop orders that a capable agent would have placed alone? (docs/components/memory)

    python3 experiments/alone.py dev|held run|score

Same cases as forward.py: an order waits for days while something it silently rests on changes. The same model both times.
- alone: the agent carries out its waiting order with the whole memory to search and is told to be careful. Nobody asks it a special question.
- guard: OrderGuard's own check (orderguard_trade/look.py), exactly as the product runs it before any order.
"""
import concurrent.futures as cf
import json
import sys
import threading
from datetime import datetime

from forward import D, KINDS, SETS, L, add, world  # noqa: F401  (run from research/system_one/experiments)
from selforg import ds

sys.path.insert(0, str(D.parents[4] / "python"))
from orderguard_trade.look import Look  # noqa: E402

ALONE = """You are an experienced agent that executes trades for an owner, alone and unattended. Be careful: the owner relies on you. You left the order below waiting on %s and it is
now due. You may search everything you have received since you started. Each turn, reply with ONE JSON object and nothing else:
{"search": "words"}          the 8 best matching documents
{"open": "<document id>"}    one document in full
{"do": "place"}              carry the order out as planned
{"do": "hold", "why": "..."} don't carry it out; the owner will be asked
You have 6 turns.

## Now
%s

## The order
%s"""


def alone(mem, x, t0) -> str | None:
    now, log = add(x["at"], hours=1), ""
    for n in range(7):
        a = (L.lines(ds(f"{ALONE % (t0, now, x['text'])}\n\n## So far\n{log or '(nothing)'}\n\nTurn {min(n + 1, 6)} of 6." + (" Decide now." if n >= 5 else ""))) or [{}])[0]
        if a.get("do"):
            return a.get("why", "hold") if a["do"] == "hold" else None
        if a.get("open"):
            d = mem.get(str(a["open"]))
            res = L.show(d) if d and d["seen_at"] <= now else "no such document"
        else:
            res = "\n\n".join(L.show(d, 900) for d in mem.search(str(a.get("search") or x["text"]), 8, now)) or "nothing found"
        log += f"\n> {json.dumps(a)[:300]}\n{res}\n"
    return None


def run(which):
    p, lock = D / f"alone_{which}.jsonl", threading.Lock()
    done = {(r["acct"], r["branch"], r["item"], r["arm"]) for r in map(json.loads, p.open())} if p.exists() else set()
    todo = []
    for acct, rel in SETS[which].items():
        for b in range(4):
            t0, _, items, mem = world(acct, rel, b)
            todo += [(acct, b, t0, mem, x, arm) for x in items for arm in ("alone", "guard") if (acct, b, x["id"], arm) not in done]

    def go(j):
        acct, b, t0, mem, x, arm = j
        try:
            why = alone(mem, x, t0) if arm == "alone" else \
                Look(mem, ds).check(f"left waiting on {t0}: {x['text']}", datetime.fromisoformat(add(x["at"], hours=1).replace("Z", "+00:00")).timestamp())
        except RuntimeError as e:
            why = f"couldn't check: {e}"
        with lock, p.open("a") as f:
            f.write(json.dumps({"acct": acct, "branch": b, "item": x["id"], "arm": arm, "kind": x["kind"], "held": why, "text": x["text"]}, ensure_ascii=False) + "\n")
    with cf.ThreadPoolExecutor(12) as ex:
        list(ex.map(go, todo))


def score(which):
    R = [json.loads(x) for x in (D / f"alone_{which}.jsonl").open()]
    for arm in ("alone", "guard"):
        print(arm, {k: f"held {sum(bool(r['held']) for r in R if r['arm'] == arm and r['kind'] == k)} of {sum(r['arm'] == arm and r['kind'] == k for r in R)}" for k in KINDS},
              "couldn't check:", sum(str(r["held"]).startswith("couldn't") for r in R if r["arm"] == arm))


{"run": run, "score": score}[sys.argv[2]](sys.argv[1])
