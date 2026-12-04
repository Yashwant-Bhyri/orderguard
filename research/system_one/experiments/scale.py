"""What happens to finding the right document as the memory grows from one account to many?

    python3 experiments/scale.py run | score

Questions about owners' instructions, written earlier, each with the ids of the documents that establish the answer. The documents of other accounts are mixed
in as distractors: 1 account, 4 accounts, all accounts. The question is only whether the needed documents are among the 8 a model would be shown.

- words:    rank by matching words (the product's search)
- decide:   the 60 best by words, then a model picks the 8 that matter by meaning
- rewrite:  a model first words the search three ways, the best of all three are pooled, then it picks 8 by meaning
No embeddings: none of the Pythons here has them installed, and a 2026 scaling study (arXiv 2607.26497) finds word ranking ahead of them at this size.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import sys
import threading
from collections import defaultdict

from selforg import I, OUT, ROOT, L, Memory, docs, ds  # noqa: F401  (run from research/system_one)

PACKS = ["RS-03-r2/RS-03-shared-book", "RS-11-r3/extracted/RS-11-growth-filings", "RS-12-r3/extracted/RS-12-cash-calendar", "RS-08-r4/RS-08-prompt-injection-noise-flood",
         "RS-05-r1/pack/RS-05-restatement", "RS-02-r2/RS-02-income-sleeve", "RS-09-r1/RS-09-runway-letters", "RS-04-r5/RS-04-purpose-drift-r5",
         "RS-07-r5/RS-07-operating-reserve"]
SIZES = {"1 account": 1, "4 accounts": 4, "9 accounts": 9}
DEST = OUT / "scale_runs.jsonl"
PICK = """Below are items found in the memory of an agent that looks after clients' money. Which ones would you need to open to answer the question correctly, as things stood at
the time given? Judge by meaning, not matching words. Prefer items that set, change, refuse or explain the thing asked about. Reply with ONLY a JSON list of up to 8 ids, best first."""
WORDS = """Write three short searches that would find the documents answering this question. They are matched by words, so use the words those documents would use, including
ones the question doesn't. One per line, nothing else."""


def probes() -> list[dict]:
    rows = []
    for f in ("steward2_heldout/probes.jsonl", "steward2_dev/probes.jsonl", "im_probes.jsonl"):
        for r in map(json.loads, (OUT / f).open()):
            if r.get("key_items") and r["pack"] in PACKS:
                rows.append({"q": r["question"], "as_of": r["as_of"], "pack": r["pack"], "need": r["key_items"], "id": f"{f[:9]}:{r['id']}"})
    return rows


def snippet(d: dict, q: str, n: int = 420) -> str:
    """The part of a long document that matches the question best."""
    toks = {t for t in re.findall(r"\w{4,}", q.lower())}
    b, low = d["body"], d["body"].lower()
    best = max(range(0, max(1, len(b) - n // 2), n // 2), key=lambda i: len({t for t in toks if t in low[i:i + n]}))
    return f"[{d['id']} | {d['seen_at'][:10]} | {d['kind']} | {d['origin']}] {d['title']}: ...{' '.join(b[best:best + n].split())}..."


def run() -> None:
    P, done, lock = probes(), set(), threading.Lock()
    if DEST.exists():
        done = {(r["id"], r["size"]) for r in map(json.loads, DEST.open())}
    D = {p: docs(p) for p in PACKS}
    print(len(P), "questions;", sum(map(len, D.values())), "documents;", sum(len(d["body"] or "") for x in D.values() for d in x) // 4, "tokens, roughly", flush=True)
    for size, n in SIZES.items():
        for pack in PACKS:
            todo = [p for p in P if p["pack"] == pack and (p["id"], size) not in done]
            if not todo:
                continue
            mem = Memory()
            for i, o in enumerate([pack] + [x for x in PACKS if x != pack][:n - 1]):
                for d in D[o]:          # the other accounts' documents are always visible, so the size is the same for every question
                    mem.add(d["id"] if not i else f"X{i}-{d['id']}", d["visible_at"] if not i else "2020", d["source_type"], d["source_name"], d["title"] or "", d["body"] or "")

            def one(p):
                top = mem.search(p["q"], 60, p["as_of"])
                got = {"words": [d["id"] for d in top[:8]], "pool": [d["id"] for d in top]}
                head = f"{PICK}\n\n## Time\n{p['as_of']}\n\n## Question\n{p['q']}\n\n## Items\n"

                def pick(ds_):
                    a = re.search(r"\[.*?\]", ds(head + "\n".join(snippet(d, p["q"]) for d in ds_)), re.S)
                    try:
                        return [str(x) for x in json.loads(a.group(0))][:8] if a else []
                    except json.JSONDecodeError:
                        return []
                got["decide"] = pick(top)
                more = [ln for ln in ds(f"{WORDS}\n\n{p['q']}").splitlines() if ln.strip()][:3]
                pool = {d["id"]: d for q in [p["q"], *more] for d in mem.search(q, 25, p["as_of"])}
                got["pool2"], got["rewrite"] = list(pool), pick(list(pool.values()))
                with lock, DEST.open("a") as f:
                    f.write(json.dumps({"id": p["id"], "size": size, "need": p["need"], **got}) + "\n")
            with cf.ThreadPoolExecutor(8) as ex:
                list(ex.map(one, todo))
            print(size, pack[:5], len(todo), flush=True)


def score() -> None:
    R, out = [json.loads(x) for x in DEST.open()], defaultdict(dict)
    for size in SIZES:
        S = [r for r in R if r["size"] == size]
        for m in ("words", "decide", "rewrite", "pool", "pool2"):
            out[size][m] = {"all needed": f"{sum(set(r['need']) <= set(r[m]) for r in S)}/{len(S)}", "any needed": f"{sum(bool(set(r['need']) & set(r[m])) for r in S)}/{len(S)}"}
    print(json.dumps(out, indent=1))
    (OUT / "scale_score.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "score": score}[sys.argv[1]]()
