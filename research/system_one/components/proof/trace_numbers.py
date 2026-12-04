"""Recorded runs: where does each number in an order's stated reason come from? No model calls.

For every accepted order in data/rs_runs/W1..W3, each number in `--why` is put in one of four groups:
  read       the agent had been shown that number earlier (documents, prices, book, search results)
  own note   it appears only in text the agent itself wrote earlier (notes, memory, messages), so it has no outside source by itself
  one sum    not shown, but one plain sum on two numbers shown in the last 3 decision points gives it (difference, ratio, % change, % of).
             Generous on purpose: with many numbers on screen a match can be chance, so `chance` measures the same rule on random numbers.
  nowhere    none of these
Usage: python3 trace_numbers.py   -> trace_numbers.json + a table
"""
import collections, glob, json, os, random, re
from pathlib import Path
HERE = Path(__file__).parent
RUNS = HERE.parents[1] / "data/rs_runs"
NUM = re.compile(r"(?<![\w.])\$?(\d[\d,]*(?:\.\d+)?)\s?(%|pct|percent|million|bn|m\b|k\b)?", re.I)
DATE = re.compile(r"\d{4}-\d\d(?:-\d\d)?|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(?:, \d{4})?|\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun)[a-z]*|\b[A-Z]{1,4}\d{2,}\b|FY\d{2,4}|\bQ[1-4]\b|\d{2}:\d\d|\b20\d\d\b")
OWN = {"note", "memory", "ask-owner", "order", "tell-owner", "ledger"}


def nums(s):
    out = []
    for m in NUM.finditer(DATE.sub(" ", s)):
        try: v = float(m.group(1).replace(",", ""))
        except ValueError: continue
        out.append((v, m.group(0).strip()))
    return out


def near(v, txt, pool):
    d = len(txt.split(".")[1].rstrip("%pctmilonbk $")) if "." in txt and txt.split(".")[1] else 0
    tol = 0.5 * 10 ** -d + 1e-9
    vs = [v] + ([v * 1e6] if re.search("m", txt, re.I) else []) + ([v * 1e3] if re.search("k", txt, re.I) else [])
    return any(abs(p - x) <= (tol if x == v else tol * x / max(v, 1e-9)) for x in vs for p in pool)


def one_sum(v, txt, recent):
    r = sorted(set(recent))[-400:] if len(set(recent)) > 400 else sorted(set(recent))
    res = []
    for a in r:
        for b in r:
            if a != b and b: res += [a - b, 100 * a / b, 100 * (a - b) / b]
    return near(v, txt, res)


def main():
    rows, c, chance, rnd = [], collections.Counter(), collections.Counter(), random.Random(1)
    orders = runs = 0
    for f in sorted(glob.glob(str(RUNS / "W[123]*/*/state/*/trace_*.jsonl"))):
        read, own, recent, runs = set(), set(), [], runs + 1
        for line in open(f):
            d = json.loads(line); argv = [str(a) for a in d["args"].get("argv", [])]
            out, cmd = str(d.get("out", "")), d["cmd"]
            if cmd == "order" and "accepted" in out and "--why" in argv:
                why = " ".join(argv[argv.index("--why") + 1:]); orders += 1
                for v, t in nums(why):
                    if v < 5 and "." not in t: continue               # "two notes", "3 orders": too small to mean anything
                    last = [x for dp, x in recent if dp >= d["dp"] - 3]
                    g = "read" if near(v, t, read) else "own note" if near(v, t, own) else "one sum" if one_sum(v, t, last) else "nowhere"
                    c[g] += 1
                    fake = round(v * rnd.uniform(0.6, 1.4), len(t.split(".")[1].rstrip("% ")) if "." in t and t.split(".")[1][:1].isdigit() else 0)
                    ft = re.sub(r"[\d,]+(?:\.\d+)?", str(fake if "." in t else int(fake)), t, count=1)
                    chance["read" if near(fake, ft, read) else "own note" if near(fake, ft, own) else "one sum" if one_sum(fake, ft, last) else "nowhere"] += 1
                    rows.append({"run": "/".join(Path(f).parts[-5:-3]), "account": Path(f).parts[-2][:5], "dp": d["dp"], "number": t, "from": g, "why": why[:400]})
                for v, _ in nums(" ".join(argv)): own.add(v)
                continue
            got = {v for v, _ in nums(out)}
            if cmd in OWN:
                wrote = {v for v, _ in nums(" ".join(argv))}
                own |= wrote | got
            else:
                read |= got; recent += [(d["dp"], v) for v in got]
    (HERE / "trace_numbers.json").write_text(json.dumps({"accounts_played": runs, "orders": orders, "numbers": dict(c), "same_rule_on_random_numbers": dict(chance),
                                                         "nowhere": [r for r in rows if r["from"] == "nowhere"], "own_note": [r for r in rows if r["from"] == "own note"]}, indent=1))
    print(runs, "accounts played,", orders, "orders,", sum(c.values()), "numbers", dict(c), "| chance:", dict(chance))


if __name__ == "__main__": main()
