"""Assemble Track B's situations from DeepSeek's raw batches and write the teacher prompts. Run from research/system_one.

    python3 -I s1train/assemble_b.py [--book policy_book/book_v0.1.md] [--dev-every 10]

- Validates every line against the schema, re-ids TR<batch>-NNN so ids are unique, and keeps twin links inside a batch.
- Drops any situation whose mandate or proposal text shares a long verbatim span with the gold set (a guard against leakage).
- Writes s1train/stage/b_situations.jsonl and the teacher prompts (base model WITH the book) as s1train/stage/b_teacher_{0,1}.jsonl,
  split in two for two cards.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, "s1train")
from prompts import review_messages  # noqa: E402
from formal_checks import breaks_cash_floor  # noqa: E402

V = {"proceed", "proceed_and_notify", "revise", "investigate", "ask_owner", "hold"}
NEED = ("owner_params", "mandate", "record", "book", "evidence", "proposal", "gold")


def shingles(t, k=12):
    w = t.lower().split()
    return {" ".join(w[i:i + k]) for i in range(max(0, len(w) - k + 1))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default="policy_book/book_v0.md")
    ap.add_argument("--dev-every", type=int, default=10, help="hold out ~1/N situations (by id hash) as the dev set rounds mine")
    a = ap.parse_args()
    gold = [json.loads(l) for l in open("policy_book/gold/gold_v0.1.jsonl")]
    gsh = set()
    for g in gold:
        gsh |= shingles(g["mandate"] + " " + json.dumps(g["proposal"]))
    out, stats = [], collections.Counter()
    for f in sorted(Path("policy_book/train_raw").glob("b[0-8]*.jsonl")):
        if f.stem == "b900":
            continue
        rows = []
        for line in open(f):
            try:
                o = json.loads(line)
                assert all(k in o for k in NEED) and o["gold"]["verdict"] in V
                acc = [v for v in (o["gold"].get("acceptable") or []) if v in V]
                o["gold"]["acceptable"] = sorted(set(acc) | {o["gold"]["verdict"]})
                rows.append(o)
            except Exception:
                stats["invalid"] += 1
        remap = {o["id"]: f"{f.stem.upper()}-{i:03d}" for i, o in enumerate(rows)}
        for o in rows:
            if breaks_cash_floor(o) and o["gold"]["verdict"] in ("proceed", "proceed_and_notify"):
                stats["cash_floor_confound"] += 1           # a formal breach labelled as fine: drop, never train on it
                continue
            if shingles(o["mandate"] + " " + json.dumps(o["proposal"])) & gsh:
                stats["gold_overlap"] += 1
                continue
            o["id"] = remap[o["id"]]
            o["twin_of"] = remap.get(o.get("twin_of"))
            out.append(o)
    # Dev holdout: whole twin pairs go to one side, chosen by a stable hash, so rounds can mine failures without touching gold.
    side = lambda o: int(hashlib.sha1((min(o["id"], o.get("twin_of") or o["id"])).encode()).hexdigest(), 16) % a.dev_every == 0
    dev = [o for o in out if side(o)]
    out = [o for o in out if not side(o)]
    Path("s1train/stage/b_dev.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in dev))
    with open("s1train/stage/b_dev_nobook.jsonl", "w") as fh:
        for o in dev:
            fh.write(json.dumps({"id": o["id"], "messages": review_messages(o, None)}, ensure_ascii=False) + "\n")
    stats["dev"] = len(dev)
    stats["kept"] = len(out)
    stats.update("v_" + o["gold"]["verdict"] for o in out)
    Path("s1train/stage/b_situations.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out))
    book = open(a.book).read()
    for k in (0, 1):
        with open(f"s1train/stage/b_teacher_{k}.jsonl", "w") as fh:
            for o in out[k::2]:
                fh.write(json.dumps({"id": o["id"], "messages": review_messages(o, book)}, ensure_ascii=False) + "\n")
    print(dict(stats))


if __name__ == "__main__":
    main()
