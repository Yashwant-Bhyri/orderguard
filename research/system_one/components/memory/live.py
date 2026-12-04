"""How long does an answer stay right? (RS-07 only, the development account)

    cd research/system_one; python components/memory/live.py write|track|search|score

An agent asks 16 questions on 20 January. Decisions rest on the answers for the next three months. Nobody asks again. What does each kind of memory
still say at the end of every day?
- remembered: the answer as written down on 20 January
- row links:  worked out again only when a row it rested on is replaced (a "why graph"). Made as strong as possible: each answer is linked to EVERY row
              in every table its query reads, so no link is ever missing
- live:       the question is kept as a query and run again whenever something is filed or a day passes
- search:     a model searches the documents afresh (a sample of days; the strong, expensive alternative)
The answer key is worked out by code from hidden structured records. The model sees only titles, text and the tables filled by the first version.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import random
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT.parents[1] / "python")]
from experiments.selforg import docs, ds, facts_of, mem_path, right  # noqa: E402
from orderguard_memory import Memory  # noqa: E402
from orderguard_memory import librarian as L  # noqa: E402

OUT = Path(__file__).parent / "out"
DB = OUT / "rs07.db"
T0 = "2026-01-20T23:59:59Z"
D = docs("RS-07-r5/RS-07-operating-reserve")
CALLS = OUT / "calls.txt"
_lock = threading.Lock()


class OverBudget(BaseException):
    """Every real request counts, retries too. BaseException, so the retry loop in `ds` can't swallow it."""


_open = urllib.request.urlopen


def counted(*a, **k):
    with _lock:
        n = int(CALLS.read_text()) if CALLS.exists() else 0
        if n >= 290:
            raise OverBudget("request budget used up")
        CALLS.write_text(str(n + 1))
    try:
        return _open(*a, **k)
    except urllib.error.HTTPError as e:
        if e.code == 429:                       # wait properly, rather than spend the budget on refusals
            time.sleep(75)
        raise


urllib.request.urlopen = counted
ask = ds


# ---- the answer key ---------------------------------------------------------------------------------------------------------------------------------
AP = [(d["visible_at"], f) for d in D for f in facts_of(d) if "vendor" in f and "gross_usd" in f]
CASH = [(d["visible_at"], f) for d in D for f in facts_of(d) if "available_usd" in f and "value_date" in f]
# Corrected after the first look at results: the structured records leave out one real AP extract and two bank posting reports. The documents do say it.
for d in D:
    m = re.search(r"AP LEDGER EXTRACT — (AP-\d{4}-\d+)\s+Vendor: (.+)\s+Gross payable: USD ([\d,.]+)\s+Due date: (\S+)", d["body"])
    if m and not any("vendor" in f for f in facts_of(d)):
        AP.append((d["visible_at"], {"vendor": m.group(2).strip(), "gross_usd": float(m.group(3).replace(",", "")), "due": m.group(4)}))
CASH += [(d["visible_at"], {"available_usd": f["closing_available_usd"], "value_date": f["value_date"]}) for d in D for f in facts_of(d) if "closing_available_usd" in f]
PAY = [(d["visible_at"], f["pay_date"]) for d in D for f in facts_of(d) if "pay_date" in f]
AR, _seen = [], set()
for d in D:
    for f in facts_of(d):
        m = re.search(r"AR-\d{4}-\d+", d["body"])
        if "customer" in f and "open_usd" in f and m and m.group() not in _seen:
            _seen.add(m.group())
            AR.append((d["visible_at"], f))


def day(t: str, n: int = 0) -> str:
    return (dt.date.fromisoformat(t[:10]) + dt.timedelta(n)).isoformat()


def upto(S, t):
    return [f for a, f in S if a <= t]


Q = {
    "balance": ("What is the latest closing available balance of the demand reserve account, in USD?", lambda t: max(upto(CASH, t), key=lambda f: f["value_date"])["available_usd"]),
    "lowest": ("What is the lowest closing available balance of the demand reserve account reported so far, in USD?", lambda t: min(f["available_usd"] for f in upto(CASH, t))),
    "ap_feb": ("Total gross amount of every vendor payable (reference AP-...) received so far that is due in February 2026, in USD?", lambda t: sum(f["gross_usd"] for f in upto(AP, t) if f["due"][:7] == "2026-02")),
    "ap_mar": ("Total gross amount of every vendor payable (reference AP-...) received so far that is due in March 2026, in USD? 0 if none.", lambda t: sum(f["gross_usd"] for f in upto(AP, t) if f["due"][:7] == "2026-03")),
    "ap_big": ("How many vendor payables (reference AP-...) received so far are for USD 70,000 or more?", lambda t: sum(f["gross_usd"] >= 70000 for f in upto(AP, t))),
    "ap_next14": ("Total gross amount of the vendor payables (reference AP-...) due from today through 13 days from today, in USD?", lambda t: sum(f["gross_usd"] for f in upto(AP, t) if day(t) <= f["due"] <= day(t, 13))),
    "ap_next7": ("How many vendor payables (reference AP-...) fall due from today through 6 days from today?", lambda t: sum(day(t) <= f["due"] <= day(t, 6) for f in upto(AP, t))),
    "ap_april": ("Is any vendor payable (reference AP-...) of USD 60,000 or more due in April 2026? 1 for yes, 0 for no.", lambda t: int(any(f["gross_usd"] >= 60000 and f["due"][:7] == "2026-04" for f in upto(AP, t)))),
    "ap_elm": ("Total gross amount of every payable (reference AP-...) received so far from Elm Coil Services, in USD? 0 if none.", lambda t: sum(f["gross_usd"] for f in upto(AP, t) if f["vendor"].startswith("Elm Coil"))),
    "ar_lattice": ("Total open amount of every customer invoice batch (reference AR-...) received so far for Lattice Pantry Group, counting copies once, in USD?", lambda t: sum(f["open_usd"] for f in upto(AR, t) if f["customer"].startswith("Lattice"))),
    "ar_late": ("How many customer invoice batches (reference AR-...) received so far have a due date before today? Count copies once.", lambda t: sum(f["due"] < day(t) for f in upto(AR, t))),
    "payroll": ("What is the next payroll pay date, today included, among the payroll runs received so far? YYYY-MM-DD, or null if none.", lambda t: min((p for p in upto(PAY, t) if p >= day(t)), default=None)),
    "floor": ("What minimum same-day bank-cash floor is in force right now, in USD?", lambda t: 420000 if "2026-03-02T09:00" <= t < "2026-04-01T09:00" else 500000),
    "halcyon": ("Has the bank posted the customer credit for invoice HGC-4418? 1 for yes, 0 for no.", lambda t: int(t >= "2026-02-13T10:19")),
    "prc": ("What is the gross amount of vendor invoice PRC-2274, as now known, in USD? null if there is no such invoice yet.", lambda t: None if t < "2026-02-24T11:10" else 86400 if t < "2026-02-25T08:42" else 68400),
    "below": ("On how many different value dates was the closing available balance of the demand reserve below USD 500,000, so far?", lambda t: len({f["value_date"] for f in upto(CASH, t) if f["available_usd"] < 500000})),
}
DAYS = [day(T0, n) + "T23:59:59Z" for n in range(1, 90) if day(T0, n) <= D[-1]["visible_at"][:10]]


def same(gold, a) -> bool:
    if gold is None or a is None:
        return gold is None and a in (None, "", "null")
    return right(gold, a)


# ---- asking ------------------------------------------------------------------------------------------------------------------------------------------
WRITE = """You keep one question alive in the memory of an AI agent that trades for someone. Write ONE read-only SQLite query that answers it. Code will run
the same query again every day for months, so it must stay right when new rows are filed, rows are replaced and time passes. It must return one row with one
column: the answer. Write :today where you need today's date (it becomes 'YYYY-MM-DD'). Never write today's date or a current answer into the query.
Each table shows what stands now; <table>_history also has replaced rows, with known_from and known_until.

Each turn, reply with ONE JSON object and nothing else:
{"try": "SELECT ..."}     run any query and see the result
{"keep": "SELECT ..."}    the final query. You see its result and may still change it
{"cannot": "what the tables lack"}   when no query over these tables can answer it
You have 3 turns. Keep a query by the second."""


def run(mem: Memory, sql: str, t: str):
    return mem.query(re.sub(r":today\b", f"'{t[:10]}'", sql), t)


def early() -> Memory:
    """The memory exactly as it stood on 20 January, so the writer of a query can't see later rows or labels."""
    full, m = Memory(str(DB)), Memory()
    for d in D:
        if d["visible_at"] <= T0:
            m.add(d["id"], d["visible_at"], d["source_type"], d["source_name"], d["title"] or "", d["body"] or "")
    m.apply([{"op": "add_table", "table": n, "about": t["about"], "key": t["key"], "columns": [{"name": c} | v for c, v in t["columns"].items()]} for n, t in full.schema().items()])
    for r in map(json.loads, mem_path("dev", "RS-07").with_suffix(".read.jsonl").open()):
        L.write(m, [g for g in r["out"] if m.get(g["source"])])
    return m


def write() -> None:
    m = early()
    print({n: m.db.execute(f'SELECT count(*) FROM "{n}"').fetchone()[0] for n in m.schema()})

    dest, mlock = OUT / "queries.jsonl", threading.Lock()
    done = {r["k"]: r for r in map(json.loads, dest.open())} if dest.exists() else {}
    shown = L.tables(m)

    def one(k):
        if k in done:
            return k, done[k]
        with mlock:
            mine = m.copy()
        log, kept, why = "", None, None
        for n in range(3):
            got = L.lines(ask(f"{WRITE}\n\n## Tables\n{shown}\n\n## Today\n{T0[:10]}\n\n## Question\n{Q[k][0]}\n\n## So far\n{log or '(nothing)'}\n\nTurn {n + 1} of 3."))
            a = got[0] if got else {}
            if a.get("keep"):
                if a["keep"] == kept:
                    break
                r = run(mine, a["keep"], T0)
                if not r.get("error"):
                    kept = a["keep"]
                if not r.get("error") and n >= 1:
                    break
            elif a.get("try"):
                r = run(mine, a["try"], T0)
            elif a.get("cannot"):
                why = a["cannot"]
                break
            else_ = r if (a.get("keep") or a.get("try")) else "reply with one JSON object"
            log += f"\n> {json.dumps(a)}\n{json.dumps(else_)[:3000]}\n"
        if kept or why:
            with mlock, dest.open("a") as f:
                f.write(json.dumps({"k": k, "sql": kept, "cannot": why}) + "\n")
        return k, {"sql": kept, "cannot": why}
    with cf.ThreadPoolExecutor(1) as ex:
        res = dict(ex.map(one, Q))
    (OUT / "queries.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(k, v)


# ---- following the answers for three months ----------------------------------------------------------------------------------------------------------
def value(r: dict):
    return r["rows"][0][0] if r.get("rows") and r["rows"][0] else None


class Snap:
    """The tables as they stood at one moment, for finding which rows an answer rested on."""
    def __init__(self, mem: Memory, t: str):
        self.db = sqlite3.connect(":memory:")
        self.names = list(mem.schema())
        for n in self.names:
            cur = mem.db.execute(f'SELECT * FROM "{n}" WHERE known_from<=?', (t,))
            cols = [c[0] for c in cur.description]
            u = cols.index("known_until")
            self.db.execute(f'CREATE TABLE "{n}_history"({",".join(chr(34) + c + chr(34) for c in cols)})')
            self.db.executemany(f'INSERT INTO "{n}_history" VALUES({",".join("?" * len(cols))})', [[None if i == u and v and v > t else v for i, v in enumerate(r)] for r in cur])
            self.db.execute(f'CREATE VIEW "{n}" AS SELECT * FROM "{n}_history" WHERE known_until IS NULL')
        self.t = t

    def ask(self, sql):
        try:
            r = self.db.execute(re.sub(r":today\b", f"'{self.t[:10]}'", sql)).fetchone()
            return r[0] if r else None
        except sqlite3.Error:
            return None

    def read(self, sql) -> set[int]:
        """Every row standing in every table the query reads."""
        return {r for n in self.names if re.search(rf"\b{n}(_history)?\b", sql) for (r,) in self.db.execute(f'SELECT row_id FROM "{n}"')}


def track() -> None:
    mem, qs = Memory(str(DB)), json.loads((OUT / "queries.json").read_text())
    first, rows = Snap(mem, T0), []
    state = {k: {"ans": first.ask(v["sql"]), "rests": first.read(v["sql"])} for k, v in qs.items() if v["sql"]}
    start = {k: s["ans"] for k, s in state.items()}
    for t in DAYS:
        s = Snap(mem, t)
        now = {r for n in s.names for (r,) in s.db.execute(f'SELECT row_id FROM "{n}"')}
        for k in Q:
            gold = Q[k][1](t)
            if k not in state:
                rows.append({"k": k, "t": t, "gold": gold, "remembered": None, "links": None, "live": None, "reran": False, "none": True})
                continue
            st, redo = state[k], bool(state[k]["rests"] - now)
            if redo:
                state[k] = st = {"ans": s.ask(qs[k]["sql"]), "rests": s.read(qs[k]["sql"])}
            rows.append({"k": k, "t": t, "gold": gold, "remembered": start[k], "links": st["ans"], "live": s.ask(qs[k]["sql"]), "reran": redo})
    (OUT / "track.json").write_text(json.dumps(rows))


def search() -> None:
    """The expensive alternative: search afresh. One random day for every question."""
    mem, rng = Memory(str(DB)), random.Random(5)
    pts = [(k, t) for k in Q for t in rng.sample(DAYS, 1)]
    dest = OUT / "search.jsonl"
    done = {(r["k"], r["t"]) for r in map(json.loads, dest.open())} if dest.exists() else set()

    wlock = threading.Lock()

    def one(p):
        k, t = p
        with wlock:
            mine = mem.copy()
        r = L.answer(ask, mine, Q[k][0], t, turns=6, use_tables=False)
        if not r["steps"] or not any(r["steps"]):
            return                                                  # no reply at all: ask again on the next run
        with wlock:
            with dest.open("a") as f:
                f.write(json.dumps({"k": k, "t": t, "answer": r["answer"], "turns": len(r["steps"]), "ok": same(Q[k][1](t), r["answer"])}) + "\n")
    with cf.ThreadPoolExecutor(1) as ex:
        list(ex.map(one, [p for p in pts if p not in done]))


JUDGE = """An AI agent trades for someone. Its decisions rest on the answers below. For each new document, say which of the answers it changes: the true answer
after reading it would be different from the one written down. A document that repeats, forecasts, promises or only mentions something changes nothing.
Reply with one JSON line for each document and nothing else: {"doc": "<id>", "changes": ["<question name>", ...]}"""


def changed(d) -> set[str]:
    t = d["visible_at"]
    b = (dt.datetime.fromisoformat(t.replace("Z", "+00:00")) - dt.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {k for k, (_, g) in Q.items() if g(b) != g(t)}


def judge() -> None:
    """Meaning only, no tables: a small model reads each new document next to the standing questions. 72 documents: every one that changes the floor, the
    Halcyon payment or invoice PRC-2274, 12 others that change something, and the rest drawn at random from documents that change nothing."""
    rng, after = random.Random(11), [d for d in D if d["visible_at"] > T0]
    ch = {d["id"]: changed(d) for d in after}
    must = [d for d in after if ch[d["id"]] & {"floor", "halcyon", "prc"}]
    some = rng.sample([d for d in after if ch[d["id"]] and d not in must], 12)
    none = rng.sample([d for d in after if not ch[d["id"]]], 72 - len(must) - len(some))
    pick = sorted(must + some + none, key=lambda d: d["visible_at"])
    dest = OUT / "judge.jsonl"
    done = {r["doc"] for r in map(json.loads, dest.open())} if dest.exists() else set()
    todo = [d for d in pick if d["id"] not in done]
    for i in range(0, len(todo), 4):
        part, p = todo[i:i + 4], JUDGE + "\n\n## Questions\n" + "\n".join(f"{k}: {q}" for k, (q, _) in Q.items())
        for d in part:
            b = (dt.datetime.fromisoformat(d["visible_at"].replace("Z", "+00:00")) - dt.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
            p += f"\n\n## Document\nAnswers before it: {json.dumps({k: g(b) for k, (_, g) in Q.items()})}\n{L.show(L_doc(d), 2500)}"
        got = {r.get("doc"): r for r in L.lines(ask(p))}
        with dest.open("a") as f:
            for d in part:
                if d["id"] in got:
                    f.write(json.dumps({"doc": d["id"], "t": d["visible_at"], "said": got[d["id"]].get("changes", []), "truth": sorted(ch[d["id"]])}) + "\n")


def L_doc(d) -> dict:
    return {"id": d["id"], "seen_at": d["visible_at"], "kind": d["source_type"], "origin": d["source_name"], "title": d["title"] or "", "body": d["body"] or ""}


def score() -> None:
    R = json.loads((OUT / "track.json").read_text())
    ARMS = ("remembered", "links", "live")
    res = {"question-days": len(R), "right on that day": {a: sum(same(r["gold"], r[a]) and not r.get("none") for r in R) for a in ARMS}, "per question": {}}
    for k in Q:
        S = [r for r in R if r["k"] == k]
        g0 = Q[k][1](T0)
        res["per question"][k] = {a: f"{sum(same(r['gold'], r[a]) and not r.get('none') for r in S)}/{len(S)}" for a in ARMS} | \
            {"answer changed": next((r["t"][:10] for r in S if not same(g0, r["gold"]) and r["gold"] != g0), "never"), "right at the start": same(g0, S[0]["remembered"])}
    # how soon is a change noticed, and is it noticed when nothing changed?
    for a in ("links", "live"):
        seen = late = false = total = 0
        for k in Q:
            S = [r for r in R if r["k"] == k and not r.get("none")]
            pg, pa = Q[k][1](T0), S[0]["remembered"] if S else None
            for r in S:
                ch, al = r["gold"] != pg, r[a] != pa
                total += ch
                seen += ch and al
                late += ch and not al
                false += al and not ch
                pg, pa = r["gold"], r[a]
        res[f"changes, {a}"] = {"real changes": total, "noticed the same day": seen, "not noticed": late, "false": false}
    p = OUT / "search.jsonl"
    if p.exists():
        X = {(r["k"], r["t"]): r for r in map(json.loads, p.open())}
        L_ = {(r["k"], r["t"]): r for r in R}
        res["sample"] = {"n": len(X), "fresh search right": sum(x["ok"] for x in X.values()), "turns": round(sum(x["turns"] for x in X.values()) / len(X), 1)} | \
            {a + " right": sum(same(L_[p]["gold"], L_[p][a]) and not L_[p].get("none") for p in X) for a in ARMS}
        agree = [p for p in X if not L_[p].get("none") and (same(L_[p]["live"], X[p]["answer"]))]
        res["sample"]["search and live agree"] = f"{len(agree)}, of which right {sum(X[p]['ok'] for p in agree)}"
    p = OUT / "judge.jsonl"
    if p.exists():
        J = [json.loads(x) for x in p.open()]
        hard = {"floor", "halcyon", "prc"}
        res["small model reading each document"] = {"documents": len(J), "real changes": sum(len(r["truth"]) for r in J), "caught": sum(len(set(r["truth"]) & set(r["said"])) for r in J),
            "changes of meaning": sum(len(hard & set(r["truth"])) for r in J), "of those caught": sum(len(hard & set(r["truth"]) & set(r["said"])) for r in J),
            "said changed but wasn't": sum(len(set(r["said"]) - set(r["truth"])) for r in J), "documents wrongly raised": sum(bool(r["said"]) and not set(r["said"]) & set(r["truth"]) for r in J)}
    print(json.dumps(res, indent=1))
    (OUT / "score.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        {"write": write, "track": track, "search": search, "judge": judge, "score": score}[s]()
