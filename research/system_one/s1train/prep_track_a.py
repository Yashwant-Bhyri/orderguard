"""Track A data: DianJin-R1's SFT stage (MIT), copied as closely as our budget allows. Runs on the host.

    python prep_track_a.py --hub <HF hub cache> --evals <evals dir> --out track_a_sft.jsonl [--cflue 2000]

- Keeps all of fin_qa, plus a CFLUE sample (open-ended and multiple choice, Chinese), as the recipe mixes them.
- The <think> chain of thought is kept as plain reasoning, followed by "Answer: X", the same answer format our evaluations parse.
- Drops any example whose question also appears in our finance evaluations (contamination guard), and any over ~4k tokens.
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import re

R = random.Random(7)


def answer_of(out: str) -> str | None:
    m = re.findall(r"\\boxed\{([^{}]*)\}", out)
    if m:
        return m[-1].strip()
    m = re.findall(r"</think>\s*(.+)", out, re.S)
    return m[-1].strip()[:200] if m else None


def clean(out: str) -> str | None:
    ans = answer_of(out)
    if not ans:
        return None
    body = out.replace("<think>", "").replace("</think>", "").strip()
    body = re.sub(r"\\boxed\{([^{}]*)\}", r"\1", body)
    num = re.sub(r"[^\d.\-A-Za-z]", "", ans) if re.search(r"\d", ans) else ans
    return f"{body}\n\nAnswer: {num}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hub", required=True)
    ap.add_argument("--evals", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cflue", type=int, default=2000)
    a = ap.parse_args()
    base = glob.glob(f"{a.hub}/datasets--DianJin--DianJin-R1-Data/snapshots/*/train")[0]
    seen = set()
    for f in ("finqa", "convfinqa", "tatqa"):
        for l in open(f"{a.evals}/{f}.jsonl"):
            q = json.loads(l)["messages"][-1]["content"]
            m = re.search(r"Question: (.+?)\n", q)
            if m:
                seen.add(m.group(1).strip().lower()[:120])
    rows, stats = [], {"fin_qa": 0, "cflue": 0, "contaminated": 0, "too_long": 0, "no_answer": 0}
    fin = json.load(open(f"{base}/fin_qa.json"))
    cfl = json.load(open(f"{base}/cflue_oe.json")) + json.load(open(f"{base}/cflue_mcq.json"))
    R.shuffle(cfl)
    for src, items in (("fin_qa", fin), ("cflue", cfl[: a.cflue])):
        for it in items:
            ins, out = it.get("instruction", ""), it.get("output", "")
            qm = re.search(r"Question:\s*(.+?)(\n|$)", ins)
            if qm and qm.group(1).strip().lower()[:120] in seen:
                stats["contaminated"] += 1
                continue
            tgt = clean(out)
            if not tgt:
                stats["no_answer"] += 1
                continue
            if len(ins) + len(tgt) > 14000:
                stats["too_long"] += 1
                continue
            rows.append({"messages": [{"role": "user", "content": ins.strip()}, {"role": "assistant", "content": tgt}]})
            stats[src] += 1
    R.shuffle(rows)
    with open(a.out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(stats, "total", len(rows))


if __name__ == "__main__":
    main()
