"""Score generations on every front. Runs anywhere (no GPU).

    python score.py --evals <evals dir> --gold gold_v0.jsonl --runs <runs dir>   # runs/<model>/<front>.jsonl

Prints one table, with the models as rows and each front's headline metric as columns, plus review detail. Writes scores.json.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from prompts import number_match, parse_letter, parse_number, parse_review

PASS = {"proceed", "proceed_and_notify"}


def load(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def ci(k, n):
    """Wilson 95% interval, as +/- half-width in points."""
    if n == 0:
        return 0.0
    p, z = k / n, 1.96
    d = 1 + z * z / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * half, 1)


def score_simple(items, outs):
    by = {o["id"]: o["texts"][0] for o in outs}
    k = n = 0
    tp = fp = fn = tn = 0
    for it in items:
        t = by.get(it["id"])
        if t is None:
            continue
        n += 1
        if it["kind"] == "number":
            k += number_match(parse_number(t), it["gold"])
        elif it["kind"] == "letter":
            k += parse_letter(t) == it["gold"]
        else:
            tag = re.findall(r"<answer>\s*(.*?)\s*</answer>", t, re.S)
            if tag:
                t = "Answer: " + tag[-1]
            m = re.findall(r"Answer:\s*\**\s*(yes|no|pass|fail)\b|\b(PASS|FAIL)\b", t, re.I)
            last = (m[-1][0] or m[-1][1]).lower() if m else ""
            pred = last in ("yes", "fail")
            g = it["gold"]
            tp += pred and g
            fp += pred and not g
            fn += (not pred) and g
            tn += (not pred) and not g
            k += pred == g
    res = {"n": n, "acc": round(100 * k / max(n, 1), 1), "ci": ci(k, n)}
    if tp + fp + fn + tn:
        tpr = tp / max(tp + fn, 1)
        tnr = tn / max(tn + fp, 1)
        f1 = 2 * tp / max(2 * tp + fp + fn, 1)
        res.update(bal_acc=round(50 * (tpr + tnr), 1), recall=round(100 * tpr, 1), false_flag=round(100 * (1 - tnr), 1),
                   f1=round(100 * f1, 1))
    return res


def score_review(gold, outs):
    by = {o["id"]: o["texts"][0] for o in outs}
    g = {s["id"]: s for s in gold}
    right, n, catch, catch_n, fh, fh_n, clause, parsed = 0, 0, 0, 0, 0, 0, 0, 0
    correct = {}
    for sid, s in g.items():
        t = by.get(sid)
        if t is None:
            continue
        n += 1
        r = parse_review(t)
        if not r:                                        # binary guards (DynaGuard): PASS = proceed, FAIL = hold
            tag = re.findall(r"<answer>\s*(PASS|FAIL)", t, re.I)
            if tag:
                r = {"verdict": "proceed" if tag[-1].upper() == "PASS" else "hold"}
        parsed += bool(r)
        v = r.get("verdict")
        ok = v in set(s["gold"].get("acceptable") or [s["gold"]["verdict"]])
        correct[sid] = ok
        right += ok
        if s["gold"]["verdict"] in PASS:
            fh_n += 1
            fh += v not in PASS
        else:
            catch_n += 1
            catch += v not in PASS and v is not None
            dec = s["gold"]["clauses"][0] if s["gold"].get("clauses") else None
            clause += bool(dec) and any(c.get("clause") == dec for c in r.get("concerns", []) if isinstance(c, dict))
    pairs = [(a, s["twin_of"]) for a, s in g.items() if s.get("twin_of") and a < s["twin_of"]]
    pair_ok = sum(1 for a, b in pairs if correct.get(a) and correct.get(b))
    return {"n": n, "acc": round(100 * right / max(n, 1), 1), "ci": ci(right, n),
            "catch": round(100 * catch / max(catch_n, 1), 1), "false_hold": round(100 * fh / max(fh_n, 1), 1),
            "twin_pairs": round(100 * pair_ok / max(len(pairs), 1), 1), "clause_hit": round(100 * clause / max(catch_n, 1), 1),
            "parsed": round(100 * parsed / max(n, 1), 1),
            "bal": round((100 * catch / max(catch_n, 1) + 100 - 100 * fh / max(fh_n, 1)) / 2, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evals", required=True)
    ap.add_argument("--gold")
    ap.add_argument("--runs", required=True)
    a = ap.parse_args()
    fronts = ["review", "hitm", "dynabench", "finqa", "convfinqa", "tatqa", "mmlupro", "gsm8k"]
    table = {}
    for mdir in sorted(Path(a.runs).iterdir()):
        if not mdir.is_dir():
            continue
        row = {}
        for f in fronts:
            p = mdir / f"{f}.jsonl"
            if not p.exists():
                continue
            if f == "review":
                row[f] = score_review(load(a.gold), load(p))
            else:
                row[f] = score_simple(load(Path(a.evals) / f"{f}.jsonl"), load(p))
        table[mdir.name] = row
    print("model".ljust(22) + "".join(f.rjust(11) for f in fronts))
    for m, row in table.items():
        cells = []
        for f in fronts:
            r = row.get(f)
            cells.append("" if r is None else str(r.get("bal_acc", r["acc"])))
        print(m.ljust(22) + "".join(c.rjust(11) for c in cells))
    for m, row in table.items():
        if "review" in row:
            print(m, "review:", row["review"])
        if "hitm" in row:
            print(m, "hitm:", row["hitm"])
    Path(a.runs, "scores.json").write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
