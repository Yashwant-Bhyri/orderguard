"""What does each part of the memory cost at 1x, 10x and 100x the items? Code only, no model calls. (Finding documents at scale is measured elsewhere.)

    python components/memory/scale.py store|reverse|lookup|rerun

- store:   the first version's real code on copies of the RS-07 memory with 10 and 100 times the rows: file one new row (this includes finding the row it
           conflicts with), one question, and a full copy (every trial reorganisation makes one). Then the same with an index and without copying.
- reverse: a new document looks for the standing questions it could change, instead of the questions being asked again one by one. Is the changed question
           among the first k found, as the number of standing questions grows?
"""
from __future__ import annotations

import json
import random
import re
import sqlite3
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from live import AP, AR, D, DB, OUT, Memory, Snap, facts_of  # noqa: E402

SQL = "SELECT count(*), sum(amount) FROM scheduled_cash_items WHERE kind='payable' AND due_date LIKE '2026-03%'"


def ms(f, n=5) -> float:
    out = []
    for i in range(n):
        a = time.perf_counter()
        f(i)
        out.append((time.perf_counter() - a) * 1000)
    return round(statistics.median(out), 2)


def grown(times: int) -> Memory:
    """The RS-07 memory with every row repeated under new keys."""
    m = Memory(str(DB)).copy()
    sch = m.schema()
    nxt = m.db.execute("SELECT max(row_id) FROM rows").fetchone()[0] + 1
    m.db.execute("BEGIN")
    for tab, t in sch.items():
        cur = m.db.execute(f'SELECT * FROM "{tab}"')
        cols, rows = [c[0] for c in cur.description], cur.fetchall()
        textkey = next((k for k in t["key"] if t["columns"][k]["type"] in ("text", "label")), t["key"][0])
        ki, ri = cols.index(textkey), cols.index("row_id")
        for c in range(1, times):
            new = []
            for r in rows:
                r = list(r)
                r[ri], r[ki] = nxt, f"{r[ki]}#{c}"
                nxt += 1
                new.append(r)
            m.db.executemany(f'INSERT INTO "{tab}" VALUES({",".join("?" * len(cols))})', new)
            m.db.executemany("INSERT INTO rows VALUES(?,?)", [(r[ri], tab) for r in new])
    m.db.execute("COMMIT")
    return m


def store() -> None:
    res = {}
    src = next(d["id"] for d in D if d["title"].startswith("AP ledger extract"))
    for times in (1, 10, 100):
        m = grown(times)
        n = m.db.execute("SELECT count(*) FROM rows").fetchone()[0]
        body = m.get(src)["body"]
        ref = re.search(r"AP-\d{4}-\d+", body).group()
        q = lambda v: {"value": v, "quote": v}                                                       # noqa: E731
        due = re.search(r"Due date: (\S+)", body).group(1)

        rid = m.db.execute("SELECT row_id FROM scheduled_cash_items WHERE reference=? ORDER BY known_from DESC, row_id DESC", (ref,)).fetchone()[0]

        def put(i):                                     # a changed row: the old one has to be found, closed and replaced
            nonlocal rid
            m.db.execute("UPDATE scheduled_cash_items SET due_date=? WHERE row_id=?", (f"2030-01-0{i + 1}", rid))
            new = m.file(src, "scheduled_cash_items", {"reference": q(ref), "due_date": q(due)})
            assert new != rid
            rid = new
        r = {"rows": n, "first version: file one row, ms": ms(put), "first version: one question, ms": ms(lambda i: m.query(SQL, "2026-04-01")),
             "first version: copy everything, ms": ms(lambda i: m.copy(), 3)}
        for tab, t in m.schema().items():
            k = ",".join(f'lower("{c}")' if t["columns"][c]["type"] == "text" else f'"{c}"' for c in t["key"])
            m.db.execute(f'CREATE INDEX "ix_{tab}" ON "{tab}"({k})')
        m.db.execute("CREATE INDEX ix_due ON scheduled_cash_items(kind, due_date)")
        r["with a key index: file one row, ms"] = ms(put)
        r["asked directly, no copying, ms"] = ms(lambda i: m.db.execute(SQL + " AND known_from<='2026-04-01' AND (known_until IS NULL OR known_until>'2026-04-01')").fetchone())
        res[f"{times}x"] = r
        print(times, json.dumps(r), flush=True)
    (OUT / "scale_store.json").write_text(json.dumps(res, indent=1))


def rerun() -> None:
    """Re-asking all 16 standing questions (the hand-written ones) when one thing arrives."""
    qs = [v["sql"] for v in json.loads((OUT / "hand" / "queries.json").read_text()).values()]
    res = {}
    for times in (1, 10, 100):
        m, t = grown(times), "2026-04-01T23:59:59Z"
        s = Snap(m, t)
        for n in s.names:
            s.db.execute(f'CREATE INDEX "o_{n}" ON "{n}_history"(known_until)')
        s.db.execute("CREATE INDEX o1 ON figures_history(measure, who, period_end)")
        s.db.execute("CREATE INDEX o2 ON scheduled_cash_items_history(reference)")
        res[f"{times}x"] = {"all 16 again, asked directly, ms": ms(lambda i: [s.ask(q) for q in qs], 3),
                            "all 16 again, through the first version, ms": ms(lambda i: [m.query(re.sub(r":today", "'2026-04-01'", q), t) for q in qs], 1)}
        print(times, json.dumps(res[f"{times}x"]), flush=True)
    (OUT / "scale_rerun.json").write_text(json.dumps(res, indent=1))


def reverse() -> None:
    """Standing questions with a known answer key: which of them does each document change?"""
    vendors, customers = sorted({f["vendor"] for _, f in AP}), sorted({f["customer"] for _, f in AR})
    months = {"2026-02": "February 2026", "2026-03": "March 2026", "2026-04": "April 2026"}
    qs: dict[str, str] = {}
    for v in vendors:
        qs["v|" + v] = f"How much do we owe the vendor {v} in payables in total?"
        for m, w in months.items():
            qs[f"vm|{v}|{m}"] = f"What vendor payables to {v} are due in {w}?"
    for c in customers:
        qs["c|" + c] = f"How much does the customer {c} owe us in open invoices?"
    qs["big"] = "How many vendor payables are for USD 70,000 or more?"
    for m, w in months.items():
        qs["m|" + m] = f"What is the total of vendor payables due in {w}?"
    first = re.compile(r"\w{2,}")
    # Other questions use the same words: names mixed from the real names' words, and the same question forms. Their answers are not changed by these documents.
    rng = random.Random(3)
    w = [n.split() for n in vendors + customers]
    real = {n.lower() for n in vendors + customers}

    def name():
        while True:
            n = " ".join(rng.choice([x for x in w if len(x) > i])[i] for i in range(rng.choice((2, 3))))
            if n.lower() not in real:
                return n
    forms = ["How much do we owe the vendor {} in payables in total?", "What vendor payables to {} are due in {}?", "How much does the customer {} owe us in open invoices?",
             "What is the total of customer invoices from {} due in {}?", "How many vendor payables to {} are for USD {},000 or more?"]

    def other():
        f = rng.choice(forms)
        return f.format(name(), rng.choice([*months.values()]) if "due in" in f else rng.choice((50, 60, 70, 80)))
    res = {}
    for total in (len(qs), 10 * len(qs), 100 * len(qs)):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE VIRTUAL TABLE q USING fts5(k UNINDEXED, text)")
        db.executemany("INSERT INTO q VALUES(?,?)", list(qs.items()) + [("other", other()) for _ in range(total - len(qs))])
        hit, n, took = {10: 0, 30: 0, 100: 0}, 0, []
        named = {10: 0, 30: 0, 100: 0}
        nn = 0
        seen_ar = set()
        for d in D:
            ch = set()
            for f in facts_of(d):
                if "vendor" in f and "gross_usd" in f:
                    ch |= {k for k in (f"v|{f['vendor']}", f"vm|{f['vendor']}|{f['due'][:7]}", f"m|{f['due'][:7]}") if k in qs} | ({"big"} if f["gross_usd"] >= 70000 else set())
                a = re.search(r"AR-\d{4}-\d+", d["body"])
                if "customer" in f and "open_usd" in f and a and a.group() not in seen_ar:
                    seen_ar.add(a.group())
                    ch.add("c|" + f["customer"])
            if not ch:
                continue
            toks = list(dict.fromkeys(first.findall((d["title"] + " " + d["body"][:1500]).lower())))[:250]
            a = time.perf_counter()
            got = [k for (k,) in db.execute("SELECT k FROM q WHERE q MATCH ? ORDER BY bm25(q) LIMIT 100", (" OR ".join(f'"{t}"' for t in toks),))]
            took.append((time.perf_counter() - a) * 1000)
            for c in ch:
                n += 1
                gen = c == "big" or c.startswith("m|")
                nn += not gen
                for k in hit:
                    hit[k] += c in got[:k]
                    named[k] += (c in got[:k]) and not gen
        res[total] = {"changed answers": n, **{f"found in first {k}": f"{v}/{n}" for k, v in hit.items()}, **{f"named only, first {k}": f"{v}/{nn}" for k, v in named.items()},
                      "ms per document": round(statistics.median(took), 1)}
        print(total, json.dumps(res[total]), flush=True)
    (OUT / "scale_reverse.json").write_text(json.dumps(res, indent=1))


def lookup() -> None:
    """The same test after filing: the rows the model really filed look up the questions by exact values, then code checks the rest of each question's
    conditions. Anything missed is a filing mistake. "Not needed" counts questions woken though their answer did not change."""
    mem = Memory(str(DB))
    norm = lambda x: " ".join(str(x or "").lower().split())                                                          # noqa: E731
    vendors, customers = sorted({f["vendor"] for _, f in AP}), sorted({f["customer"] for _, f in AR})
    months = ("2026-02", "2026-03", "2026-04")
    real = [("v|" + v, "payable", v, None, 0) for v in vendors] + [(f"vm|{v}|{m}", "payable", v, m, 0) for v in vendors for m in months] + \
           [("c|" + c, "receivable", c, None, 0) for c in customers] + [("big", "payable", None, None, 70000)] + [("m|" + m, "payable", None, m, 0) for m in months]
    ids, rng, w, res = {q[0] for q in real}, random.Random(3), [n.split() for n in vendors + customers], {}
    taken = {norm(n) for n in vendors + customers}

    def name():
        while True:
            n = " ".join(rng.choice([x for x in w if len(x) > i])[i] for i in range(rng.choice((2, 3))))
            if norm(n) not in taken:
                return n
    for total in (len(real), 10 * len(real), 100 * len(real)):
        idx: dict = {}
        for q in real + [("other", rng.choice(("payable", "receivable")), name(), rng.choice((None, *months)), 0) for _ in range(total - len(real))]:
            idx.setdefault((q[1], norm(q[2]) if q[2] else None), []).append(q)
        n = found = extra = 0
        took, seen = [], set()
        for d in D:
            want = set()
            for f in facts_of(d):
                if "vendor" in f and "gross_usd" in f:
                    want |= {k for k in (f"v|{f['vendor']}", f"vm|{f['vendor']}|{f['due'][:7]}", f"m|{f['due'][:7]}") if k in ids} | ({"big"} if f["gross_usd"] >= 70000 else set())
                a = re.search(r"AR-\d{4}-\d+", d["body"])
                if "customer" in f and "open_usd" in f and a and a.group() not in seen:
                    seen.add(a.group())
                    want.add("c|" + f["customer"])
            rows = mem.db.execute("SELECT kind, counterparty, due_date, amount FROM scheduled_cash_items WHERE source=?", (d["id"],)).fetchall()
            a = time.perf_counter()
            got = {q[0] for kind, who, due, amt in rows for key in ((kind, norm(who)), (kind, None)) for q in idx.get(key, ())
                   if (not q[3] or str(due)[:7] == q[3]) and (amt or 0) >= q[4]}
            took.append((time.perf_counter() - a) * 1e6)
            n, found, extra = n + len(want), found + len(want & got), extra + len(got - want)
        res[total] = {"changed answers": n, "found": found, "not needed": extra, "microseconds per document": round(statistics.mean(took), 1)}
        print(total, json.dumps(res[total]), flush=True)
    (OUT / "scale_lookup.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        {"store": store, "reverse": reverse, "lookup": lookup, "rerun": rerun}[s]()
