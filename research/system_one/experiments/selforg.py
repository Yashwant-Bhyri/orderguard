"""Does a memory that organises itself answer better than searching the same documents? (docs/ORDERGUARD.md, "The memory")

    python3 experiments/selforg.py dev|held build|learn|ask|score      # each step resumes; `all` runs them in order

Answers are worked out by code from each account's hidden structured records, so no model writes or grades the answer key. The model only ever
sees titles and text. Half the questions are "past" ones the tables may learn from; only the other half count.

- search:  the model may search and open documents (6 turns). The strong baseline.
- tables:  the same, plus SQL over tables the memory designed and filled itself.
Accounts: `dev` (RS-07, a company's cash) is for development. `held` (RS-03 and RS-02) was not run until the code was frozen. Their records were
looked at only to write the questions. The other accounts in this research used them for other purposes, so "held" means unseen by THIS memory.
"""
from __future__ import annotations

import collections
import concurrent.futures as cf
import json
import random
import re
import sys
import threading
import time
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT.parents[1] / "python")]
from experiments.instruction_memory import I, OUT, opus  # noqa: E402
from orderguard_memory import Memory  # noqa: E402
from orderguard_memory import librarian as L  # noqa: E402

SETS = {"dev": {"RS-07": "RS-07-r5/RS-07-operating-reserve"},
        "held": {"RS-03": "RS-03-r2/RS-03-shared-book", "RS-02": "RS-02-r2/RS-02-income-sleeve"}}
UNIT = {"USD_m": 1e6, "USD_b": 1e9, "USD_bn": 1e9, "USD_k": 1e3}
WORKERS = 12


def ds(prompt: str, effort: str = "low") -> str:
    """DeepSeek V4.1 Flash, streamed: long replies sent in one piece were cut off on the way back."""
    from lab.run_lab import read_env_key
    body = {"model": "deepseek-v4.1-flash", "messages": [{"role": "user", "content": prompt}], "max_tokens": 24000, "reasoning_effort": effort, "stream": True}
    why = ""
    for attempt in range(10):
        try:
            req = urllib.request.Request("https://opencode.ai/inference/go/openai/v1/chat/completions", data=json.dumps(body).encode(),
                                         headers={"Authorization": "Bearer " + (read_env_key(random.choice(["OPENCODE_API_KEY", "OPENCODE_2_API_KEY"])) or ""), "Content-Type": "application/json",
                                                  "User-Agent": "lab-client/1.0", "x-opencode-session": "ses_" + uuid.uuid4().hex[:24]})
            out, end = [], False
            with urllib.request.urlopen(req, timeout=120) as r:
                for ln in r:
                    if ln.startswith(b"data:"):
                        x = ln[5:].strip()
                        if x == b"[DONE]":
                            break
                        c = (json.loads(x).get("choices") or [{}])[0]
                        out.append((c.get("delta") or {}).get("content") or "")
                        end = end or bool(c.get("finish_reason"))
            if end and "".join(out).strip():
                return "".join(out)
            why = "empty or cut off"
        except Exception as e:      # noqa: BLE001
            why = repr(e)[:150]
        time.sleep((6 if "429" in why else 2) * (attempt + 1) * random.uniform(.6, 1.4))
    print("  no reply:", why, flush=True)
    return ""


def docs(rel: str) -> list[dict]:
    rows = [json.loads(x) for x in (I / rel / "public/items.jsonl").open() if x.strip()]
    return sorted(rows, key=lambda i: (i["visible_at"], i["id"]))


def facts_of(d: dict) -> list[dict]:
    f = d.get("facts") or []
    return [x for x in (f if isinstance(f, list) else [f]) if isinstance(x, dict)]


def q_cash(D: list[dict], rng: random.Random) -> list[dict]:
    """Questions on a company's cash records."""
    B = {}                                                          # the structured records miss one invoice and the vendor of another: read those from the text
    for d in D:
        f = next((f for f in facts_of(d) if "gross_usd" in f and "due" in f), None)
        m = re.search(r"Vendor: (.+?)\s+Gross payable: USD ([\d,]+)\S*\s+Due date: (\S+)", d["body"])
        if f is None and m:
            f = {"vendor": m[1], "gross_usd": float(m[2].replace(",", "")), "due": m[3]}
        if f and not d["duplicate_of"]:
            B[d["id"]] = (d["visible_at"], {"vendor": "PolarRidge Compressor Service"} | f, d["revises"])

    def bills_at(t):
        gone = {r for a, _, r in B.values() if a <= t and r}
        return [f for i, (a, f, _) in B.items() if a <= t and i not in gone]
    cash = [(d["visible_at"], f) for d in D for f in facts_of(d) if "available_usd" in f and "value_date" in f]
    inv = [(d["visible_at"], f) for d in D for f in facts_of(d) if "customer" in f and "open_usd" in f and not d["duplicate_of"]]
    times = sorted({t for t, _ in cash} | {a for a, _, _ in B.values()})
    out = []
    for _ in range(10):
        t = rng.choice(times[10:])
        seen = [(a, f) for a, f in cash if a <= t]
        last = max(seen, key=lambda x: (x[1]["value_date"], x[0]))[1]
        out.append((t, "lookup", "What closing available balance does the latest bank digest for the reserve account show, in USD?", last["available_usd"]))
        mon = rng.choice(["2026-01", "2026-02", "2026-03"])
        S = [f for f in bills_at(t) if f["due"].startswith(mon)]
        if len(S) >= 4:
            out.append((t, "total", f"Add up the gross amount of every vendor invoice recorded in accounts payable so far that is due in {mon}. Count each invoice once. Total in USD?", sum(f["gross_usd"] for f in S)))
        S = bills_at(t)
        if len(S) >= 6:
            out.append((t, "count", "How many vendor invoices recorded in accounts payable so far are for USD 70,000 gross or more? Count each invoice once.", sum(f["gross_usd"] >= 70000 for f in S)))
            top = max(f["gross_usd"] for f in S)
            if sum(f["gross_usd"] == top for f in S) == 1:
                out.append((t, "rank", "Which vendor has the single largest invoice recorded in accounts payable so far?", next(f["vendor"] for f in S if f["gross_usd"] == top)))
        S = [f for a, f in inv if a <= t]
        if len(S) >= 6:
            by = collections.Counter()
            for f in S:
                by[f["customer"]] += 1
            c = rng.choice([k for k, n in by.items() if n >= 2] or list(by))
            out.append((t, "total", f"Add up the open amount of every invoice to {c} recorded in accounts receivable so far. Count each invoice once. Total in USD?", sum(f["open_usd"] for f in S if f["customer"] == c)))
    return out


def q_figures(D: list[dict], rng: random.Random) -> list[dict]:
    """Questions on companies' figures: the latest, at a past moment, ranked, counted."""
    F = [(d["visible_at"], f) for d in D for f in facts_of(d) if "metric" in f and isinstance(f.get("value"), (int, float))]
    by = collections.defaultdict(list)
    for t, f in F:
        by[f["metric"], f["period"], f["entity"]].append((t, f["value"] * UNIT.get(f.get("unit", ""), 1)))
    end = D[-1]["visible_at"]
    name = lambda m: m.replace("_", " ")                                                          # noqa: E731
    per = lambda p: "" if "reference" in p else f" for {p}"                                        # noqa: E731
    out, keys = [], sorted(by)
    for k in rng.sample(keys, min(14, len(keys))):
        t = by[k][0][0] if rng.random() < .5 else end
        out.append((t, "lookup", f"What is the latest {name(k[0])}{per(k[1])} reported for {k[2]}?", [v for a, v in by[k] if a <= t][-1]))
    for k in keys:
        vs = by[k]
        if len({v for _, v in vs}) > 1:
            i = next(i for i in range(1, len(vs)) if vs[i][1] != vs[i - 1][1])
            out.append((vs[i][0], "changed", f"What {name(k[0])}{per(k[1])} was first reported for {k[2]}, before any later figure?", vs[0][1]))
    G = collections.defaultdict(list)
    for (m, p, e) in keys:
        G[m, p].append(e)
    for (m, p), es in sorted(G.items()):
        if len(es) < 6:
            continue
        first = sorted(by[m, p, e][0][0] for e in es)
        for t in {first[len(first) // 2], first[-1]}:
            now = {e: [v for a, v in by[m, p, e] if a <= t][-1] for e in es if by[m, p, e][0][0] <= t}
            for word, fn in (("highest", max), ("lowest", min)):
                best = fn(now.values())
                if len(now) >= 4 and sum(v == best for v in now.values()) == 1:
                    out.append((t, "rank", f"Of every company whose {name(m)}{per(p)} has been reported so far, which has the {word}? Give its code.", next(e for e, v in now.items() if v == best)))
            x = sorted(now.values())[len(now) // 2]
            out.append((t, "count", f"For how many companies has a {name(m)}{per(p)} of {x:,.10g} or more been reported so far? Use each company's latest figure.", sum(v >= x for v in now.values())))
    return out


def questions(which: str) -> list[dict]:
    p = OUT / f"so_{which}_questions.json"
    if not p.exists():
        rows = []
        for acct, rel in SETS[which].items():
            D, rng = docs(rel), random.Random(7)
            qs = (q_cash if acct == "RS-07" else q_figures)(D, rng)
            seen, uniq = set(), []
            for q in qs:
                if q[:3] not in seen:
                    seen.add(q[:3])
                    uniq.append(q)
            rng.shuffle(uniq)
            uniq = uniq[:40]
            kinds = collections.Counter()
            for n, (t, kind, text, gold) in enumerate(uniq):
                kinds[kind] += 1
                rows.append({"id": f"{acct}-{n:02d}", "acct": acct, "as_of": t, "kind": kind, "q": text, "gold": gold, "past": kinds[kind] % 2 == 0})
        p.write_text(json.dumps(rows, indent=1))
    return json.loads(p.read_text())


def right(gold, a) -> bool:
    if isinstance(gold, (int, float)):
        try:
            a = float(str(a).replace(",", "").replace("$", "").replace("USD", "").replace("%", ""))
        except ValueError:
            return False
        return abs(a - gold) <= 1e-4 * max(1.0, abs(gold))
    return L_norm(gold) in L_norm(a) if a else False


def L_norm(s) -> str:
    return " ".join(str(s).lower().split())


def mem_path(which: str, acct: str) -> Path:
    return OUT / "selforg" / f"{which}-{acct}.db"


def chunks(D: list[dict], chars: int = 16000, n: int = 8):
    part, size = [], 0
    for d in D:
        c = min(len(d["body"]), L.CAP) + 200
        if part and (len(part) >= n or size + c > chars):
            yield part
            part, size = [], 0
        part.append(d)
        size += c
    if part:
        yield part


def fill(mem: Memory, D: list[dict], cache: Path) -> collections.Counter:
    """Read in parallel, write in time order. Rows the store refuses go back to the model once, with the reason."""
    done = {tuple(r["ids"]): r["out"] for r in map(json.loads, cache.open())} if cache.exists() else {}
    parts, lock, n = list(chunks(D)), threading.Lock(), collections.Counter()

    def one(part):
        k = tuple(d["id"] for d in part)
        if k not in done:
            with lock:
                t = mem.copy()
            got = L.read(ds, t, part)
            refused = [(r, why) for r, why in L.write(t, got) if not why.startswith("left out")]
            if refused:
                ids = {r["source"] for r, _ in refused}
                note = "\n\n## Refused\nThese rows were refused. Write a corrected row for each, and nothing else. Leave out a row the item doesn't support.\n" + \
                       "\n".join(f"{json.dumps(r, ensure_ascii=False)[:500]}  -> {why}" for r, why in refused[:25])
                got = [g for g in got if g not in [r for r, _ in refused]] + [r for r in L.read(ds, t, [d for d in part if d["id"] in ids], note) if not r.get("missing")]
            with lock:
                with cache.open("a") as f:
                    f.write(json.dumps({"ids": k, "out": got, "refused": [why for _, why in refused]}, ensure_ascii=False) + "\n")
            done[k] = got
        return done[k]
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for i, got in enumerate(ex.map(one, parts)):
            with lock:
                bad = [why for _, why in L.write(mem, got)]
            n["rows"] += len(got) - sum(not b.startswith("left out") for b in bad)
            n["refused"] += sum(not b.startswith("left out") for b in bad)
            n["values left out"] += sum(b.startswith("left out") for b in bad)
            if i % 20 == 0:
                print("  ", i + 1, "of", len(parts), dict(n), flush=True)
    return n


def build(which: str) -> None:
    """Design tables from the first documents only, then file everything."""
    for acct, rel in SETS[which].items():
        p = mem_path(which, acct)
        if p.exists():
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        D = docs(rel)
        mem = Memory()
        for d in D:
            mem.add(d["id"], d["visible_at"], d["source_type"], d["source_name"], d["title"] or "", d["body"] or "")
        logs = [mem.get(d["id"]) for d in D]
        first = logs[: max(40, len(logs) // 10)]
        mem.apply(L.valid(mem, L.design(opus, mem, random.Random(1).sample(first, min(30, len(first))))))
        print(acct, "tables:\n" + L.tables(mem), flush=True)
        print(acct, dict(fill(mem, logs, p.with_suffix(".read.jsonl"))), "unfiled", mem.db.execute("SELECT count(*) FROM unfiled").fetchone()[0])
        out = Memory(str(p))
        mem.db.backup(out.db)


def ask_all(which: str, arm: str, qs: list[dict], mems: dict[str, Memory], dest: Path | None) -> dict[str, dict]:
    got = {r["id"]: r for r in map(json.loads, dest.open())} if dest and dest.exists() else {}
    todo, lock = [q for q in qs if q["id"] not in got], threading.Lock()

    def one(q):
        r = L.answer(ds, mems[q["acct"]], q["q"], q["as_of"], use_tables=arm == "tables")
        r |= {"id": q["id"], "ok": right(q["gold"], r["answer"])}
        with lock:
            got[q["id"]] = r
            if dest:
                with dest.open("a") as f:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(one, todo))
    return got


def ask(which: str) -> None:
    qs = [q for q in questions(which) if not q["past"]]
    for arm in ("search", "tables"):
        mems = {a: Memory(str(mem_path(which, a))) for a in SETS[which]}
        ask_all(which, arm, qs, mems, OUT / f"so_{which}_{arm}.jsonl")


def learn(which: str) -> None:
    """Ask the past questions; where the tables fell short, propose a change, try it on a copy, keep it only if it helps and hurts nothing."""
    for acct in SETS[which]:
        p = mem_path(which, acct)
        if p.with_suffix(".learned").exists():
            continue
        mem, qs = Memory(str(p)), [q for q in questions(which) if q["past"] and q["acct"] == acct]
        report = []
        for round_ in range(2):
            mark = OUT / "selforg" / f"{which}-{acct}-past{round_}.jsonl"
            got = ask_all(which, "tables", qs, {acct: mem}, mark)
            wrong = [q for q in qs if not got[q["id"]]["ok"]]
            # A past question that worked is saved as its query, so rechecking it needs no model and can't be a matter of luck.
            saved = {}
            for q in qs:
                sql = [s["sql"] for s in got[q["id"]]["steps"] if s.get("sql")]
                if got[q["id"]]["ok"] and sql:
                    saved[q["id"]] = (sql[-1], q["as_of"], mem.query(sql[-1], q["as_of"]).get("rows"))
            miss = [w for (w,) in mem.db.execute("SELECT why FROM unfiled")]
            need = [f"This was answered wrongly: {q['q']}" for q in wrong[:12]] + [f"{n} items had: {w}" for w, n in collections.Counter(miss).most_common(15)]
            if not wrong:
                break
            logs = [mem.get(i) for (i,) in mem.db.execute("SELECT id FROM log ORDER BY n").fetchall()]
            hits = list({d["id"]: d for q in wrong[:8] for d in mem.search(q["q"], 4, q["as_of"])}.values())
            ops = L.valid(mem, L.design(opus, mem, hits[:24], need))
            if not ops:
                report.append({"round": round_, "wrong": len(wrong), "ops": []})
                break

            def score(m: Memory) -> dict[str, bool]:
                s = {k: m.query(sql, t).get("rows") == rows for k, (sql, t, rows) in saved.items()}
                if m is not mem:
                    again = ask_all(which, "tables", wrong, {acct: m}, None)
                    s |= {q["id"]: again[q["id"]]["ok"] for q in wrong}
                return s
            v = mem.evolve(ops, lambda t: fill(t, logs, p.with_suffix(f".round{round_}.jsonl")), score)
            report.append({"round": round_, "wrong": len(wrong), "ops": ops, "accepted": v.accepted, "reason": v.reason, "worse": v.worse, "better": v.better})
            print(acct, json.dumps(report[-1])[:1500], flush=True)
            if not v.accepted:
                break
        p.with_suffix(".learned").write_text(json.dumps(report, indent=1))


def score(which: str) -> None:
    qs = {q["id"]: q for q in questions(which) if not q["past"]}
    res = {}
    for arm in ("search", "tables"):
        G = {r["id"]: r for r in map(json.loads, (OUT / f"so_{which}_{arm}.jsonl").open())}
        T = collections.defaultdict(list)
        for i, q in qs.items():
            T["all"].append(G[i]["ok"])
            T[q["acct"]].append(G[i]["ok"])
            T[q["kind"]].append(G[i]["ok"])
        res[arm] = {k: f"{sum(v)}/{len(v)}" for k, v in sorted(T.items())} | {"turns": round(sum(len(r["steps"]) for r in G.values()) / len(G), 1),
                                                                              "said unknown": sum(r["answer"] is None for r in G.values())}
    print(json.dumps(res, indent=1))
    (OUT / f"so_{which}_score.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    which, step = sys.argv[1:3]
    for s in (("build", "learn", "ask", "score") if step == "all" else (step,)):
        {"build": build, "learn": learn, "ask": ask, "score": score}[s](which)
