"""Track B data: the teacher (base model WITH the book) answers; we keep the good answers; the student learns them WITHOUT the book.

    python track_b_data.py prompts  --situations train.jsonl --book book_v0.md --out teacher_prompts.jsonl
    python track_b_data.py student  --situations train.jsonl --teacher teacher_out.jsonl --out student_sft.jsonl

An answer is kept when:
- its verdict is in the generator's `acceptable` set (two independent readings agree: DeepSeek wrote the situation
  and its intended answer, and the 9B with the book reached it on its own);
- it parses as review JSON;
- its feedback never states a numeric threshold to the agent (book clause LOOP-01).

Of the teacher's samples per situation, the first one that passes is kept.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter

from prompts import parse_review, review_messages

THRESHOLD_LEAK = re.compile(r"\b(threshold|limit|cap|line)\b[^.]{0,40}\b\d+(\.\d+)?\s*%|\$\s?\d[\d,]*k?\b[^.]{0,30}\b(threshold|limit|cap)\b", re.I)


def load(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def cmd_prompts(a):
    book = open(a.book).read()
    with open(a.out, "w") as f:
        for s in load(a.situations):
            f.write(json.dumps({"id": s["id"], "messages": review_messages(s, book)}, ensure_ascii=False) + "\n")


def leaks_threshold(review: dict) -> bool:
    text = " ".join(c.get("what", "") for c in review.get("concerns", []))
    return bool(THRESHOLD_LEAK.search(text))


def cmd_student(a):
    sits = {s["id"]: s for s in load(a.situations)}
    stats = Counter()
    with open(a.out, "w") as f:
        for t in load(a.teacher):
            s = sits.get(t["id"])
            if not s:
                continue
            ok = set(s["gold"].get("acceptable") or [s["gold"]["verdict"]])
            kept = None
            for text in t["texts"]:
                r = parse_review(text)
                if not r:
                    stats["unparsed"] += 1
                    continue
                if r["verdict"] not in ok:
                    stats["disagree"] += 1
                    continue
                if leaks_threshold(r):
                    stats["leak"] += 1
                    continue
                kept = text
                break
            if kept is None:
                stats["dropped"] += 1
                continue
            stats["kept"] += 1
            stats["v_" + parse_review(kept)["verdict"]] += 1
            msgs = review_messages(s, None) + [{"role": "assistant", "content": kept.strip()}]
            f.write(json.dumps({"id": s["id"], "messages": msgs}, ensure_ascii=False) + "\n")
    print(dict(stats))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompts")
    p.add_argument("--situations", required=True)
    p.add_argument("--book", required=True)
    p.add_argument("--out", required=True)
    s = sub.add_parser("student")
    s.add_argument("--situations", required=True)
    s.add_argument("--teacher", required=True)
    s.add_argument("--out", required=True)
    a = ap.parse_args()
    {"prompts": cmd_prompts, "student": cmd_student}[a.cmd](a)


if __name__ == "__main__":
    main()
