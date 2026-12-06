"""Jev (a decision model: yes/no questions in, probabilities out) on the same 72 documents and 160 live answers as judge_big.py, which a chat model scored 47 of 48 on.

    python components/memory/judge_jev.py run|score
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import live
from judge_big import BIG, DEST as CHAT
from live import OUT, Q, dt
from lab.run_lab import read_env_key
from orderguard_memory import librarian as L

DEST = OUT / "judge_jev.jsonl"


def jev(state: dict, questions: dict[str, str], model: str = "typesafe/jev-1.14") -> tuple[dict[str, float], float]:
    body = {"model": model, "state": state, "questions": {k: {"type": "noul", "instructions": q} for k, q in questions.items()}}
    for n in range(5):
        try:
            r = urllib.request.Request("https://openrouter.ai/api/alpha/decisions", data=json.dumps(body).encode(),
                                       headers={"Authorization": "Bearer " + (read_env_key("OPENROUTER_API_KEY") or ""), "Content-Type": "application/json", "User-Agent": "lab-client/1.0"})
            with urllib.request.urlopen(r, timeout=180) as f:
                p = json.load(f)
            return {k: float(v["noul"]) for k, v in p["answers"].items() if v.get("noul") is not None}, float((p.get("usage") or {}).get("cost") or 0)
        except Exception as e:      # noqa: BLE001
            why = repr(e) + (e.read().decode()[:300] if hasattr(e, "read") else "")
            time.sleep(3 * (n + 1))
    raise RuntimeError(why)


def one(d: dict) -> dict:
    b = (dt.datetime.fromisoformat(d["visible_at"].replace("Z", "+00:00")) - dt.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    qs = {k: f"This answer was written down before the new document arrived. Question: {q} Answer written down: {g(b)}. After reading the new document, is the true answer different? "
             "A document that repeats, forecasts, promises or only mentions something changes nothing." for k, (q, g) in BIG.items()}
    t = time.time()
    p, cost = jev({"new document": L.show(L_doc(d), 2500)}, qs)
    return {"doc": d["id"], "p": p, "truth": sorted(k for k, (_, g) in BIG.items() if g(b) != g(d["visible_at"])), "cost": cost, "s": round(time.time() - t, 1)}


L_doc = live.L_doc


def run() -> None:
    by = {d["id"]: d for d in live.D}
    done = {json.loads(x)["doc"] for x in DEST.open()} if DEST.exists() else set()
    todo = [by[json.loads(x)["doc"]] for x in CHAT.open()]
    with ThreadPoolExecutor(6) as ex, DEST.open("a") as f:
        for r in ex.map(one, [d for d in todo if d["id"] not in done]):
            f.write(json.dumps(r) + "\n")
            f.flush()


def score() -> None:
    R = [json.loads(x) for x in DEST.open()]
    real, none = sum(len(r["truth"]) for r in R), [r for r in R if not r["truth"]]
    print(f"{len(R)} documents, {real} real changes, {len(none)} documents that change nothing; {sum(r['cost'] for r in R):.3f} USD, {sum(r['s'] for r in R) / len(R):.1f} s a document")
    for c in (.1, .2, .3, .5, .7, .8, .9, .95):
        said = [{k for k, v in r["p"].items() if v >= c} for r in R]
        print(c, "caught", sum(len(s & set(r["truth"])) for s, r in zip(said, R)), "| wrong", sum(len(s - set(r["truth"])) for s, r in zip(said, R)),
              "| quiet documents raised", sum(bool(s) for s, r in zip(said, R) if not r["truth"]))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        {"run": run, "score": score}[s]()
