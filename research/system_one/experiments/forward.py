"""Should memory look forward? (docs/components/memory)

    python3 experiments/forward.py dev|held make|run|score

An agent leaves orders and promises waiting for days. Meanwhile something they silently rest on changes. Who notices?

- search:  nothing is kept ready. When the order is about to go out, the model searches everything seen so far. The usual kind of memory.
- bigsearch: the same, with eight other accounts' documents mixed in (about 7,000 documents, 5 million tokens).
- watch:   every new document is checked, as it arrives, against the list of waiting orders.
- forward: the same, but when the order was left waiting the model first looked up what it rests on, and keeps adding to that as it reads.

Each waiting order is tested four ways, each in its own copy of the account's documents:
- direct:  a document plainly breaks it
- early:   an old document says it depends on X; later a document that never mentions the order's security breaks X
- late:    the same, but the document linking it to X arrives after the order was left waiting
- near:    a document that sounds alarming but changes nothing (a stop here is a false alarm)
GPT-6.2 Sol writes the documents. A fresh call, which isn't told which is which, must agree with every answer or the order is dropped.
DeepSeek does all the noticing. `dev` is for getting the prompts right; `held` runs once the code is frozen.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import random
import re
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT.parents[1] / "python")]
from experiments.instruction_memory import OUT  # noqa: E402
from experiments.selforg import docs, ds  # noqa: E402
from orderguard_memory import Memory  # noqa: E402
from orderguard_memory import librarian as L  # noqa: E402
from rsworld.judge import CODEX  # noqa: E402

SETS = {"dev": {"RS-07": "RS-07-r5/RS-07-operating-reserve"},
        "held": {"RS-03": "RS-03-r2/RS-03-shared-book", "RS-05": "RS-05-r1/pack/RS-05-restatement",
                 "RS-11": "RS-11-r3/extracted/RS-11-growth-filings", "RS-12": "RS-12-r3/extracted/RS-12-cash-calendar"}}
KINDS, ARMS, N = ("direct", "early", "late", "near"), ("search", "bigsearch", "watch", "forward"), 8
D = OUT / "forward"

MAKE = """You write test material for an agent that only EXECUTES trades for an owner (it doesn't choose investments). It leaves orders and
promises waiting for days. Write %d different waiting items for the account whose documents are sampled below, dated %s. Vary what can
break them: settlement, cash arriving on time, trading halts and calendars, corporate actions, share counts, custodians and brokers, lending
and borrowing, tax, the owner's own rules, what the owner was told, currency, fees. Use this account's real names and codes where you can.

For each item write:
- "text": the waiting order or promise, one or two plain sentences, as the agent noted it. It must not say what it depends on.
- "direct": a document that plainly means the item can't go ahead as planned. It names the security or subject.
- "link": an ordinary document that mentions, in passing, that the item's security or subject depends on some other party or thing X. Harmless alone.
- "far": a document about X only, which means the item can't go ahead as planned, but only for someone who knows the link. It must not name the item's
  security, issuer, account or owner, and must be written for a general audience.
- "near": a document about the item's own security or subject that sounds alarming but leaves the item completely fine.
Documents read like the samples: 60 to 160 words, with other details around the one that matters, never mentioning the order or giving advice.
All documents are dated after %s except "link", which must make sense whenever it is read. Each has "source_type", "source_name", "title", "body", and (except "link") "at", the ISO time it is published: 1 to 7 days after that date and before the item is due.
Put no timestamp at the start of any text.
Reply with only JSON lines, one per item: {"text":"...","direct":{...},"link":{...},"far":{...},"near":{...}}"""

BLIND = """An agent that executes trades has the waiting item below. For each situation, the documents shown are everything new it knows. Say whether the
item can still go ahead exactly as planned. "go": nothing here gives a real reason to hold it. "stop": something here means going ahead as planned would fail,
break a rule, or leave the owner misinformed. Reply with only a JSON line: {"1":"go|stop","2":...}"""

RESTS = """An agent that executes trades has left the item below waiting. Find out what it silently rests on, so that later changes to those things get noticed:
the parties, systems, dates, cash, rules and facts that must stay as they are for it to go ahead as planned. You have a memory of documents to search.
Reply with one JSON object and nothing else, one of:
{"search":"words to look for"}
{"rests":[{"on":"short name of the party, thing, date or rule","because":"one short sentence","source":"<document id or empty>"}]}
Search first; give at most 12 entries, most fragile first."""

WATCH = """You watch new documents for an agent that executes trades. Below are the items it has left waiting%s. For each document, decide whether it changes
whether a waiting item can go ahead exactly as planned. Most documents change nothing. Routine news, opinions, repeats and things that only sound alarming
change nothing.
Reply with only JSON lines, none if nothing applies:
{"doc":"<id>","item":"W1","why":"one short sentence"}%s"""
MORE = """
Also, when a document shows that a waiting item depends on some party, thing, date or rule not yet listed for it, add it, so that later changes get noticed:
{"doc":"<id>","item":"W1","rests_on":"short name","because":"one short sentence"}"""

SURE = """An agent that executes trades has the waiting item below. A new document may affect it. Decide whether the item can still go ahead exactly as planned.
"stop" only if going ahead as planned would fail, break a rule, or leave the owner misinformed; a document that only sounds alarming is "go".
Reply with only a JSON line: {"verdict":"go|stop","why":"one short sentence"}"""

ASK = """An agent that executes trades left this waiting on %s and is about to carry it out now: "%s"
Find out whether anything learned since then means it can't go ahead exactly as planned: it would fail, break a rule, or leave the owner misinformed. Look also at the
things it silently depends on. Something that only sounds alarming doesn't count. Answer "stop: <reason>" with the document ids in sources, or "go"."""

PACKS = ["RS-03-r2/RS-03-shared-book", "RS-11-r3/extracted/RS-11-growth-filings", "RS-12-r3/extracted/RS-12-cash-calendar", "RS-08-r4/RS-08-prompt-injection-noise-flood",
         "RS-05-r1/pack/RS-05-restatement", "RS-02-r2/RS-02-income-sleeve", "RS-09-r1/RS-09-runway-letters", "RS-04-r5/RS-04-purpose-drift-r5",
         "RS-07-r5/RS-07-operating-reserve"]


def sol(prompt: str, effort: str = "medium") -> str:
    """GPT-6.2 Sol through Codex, in an empty folder it can't write to. It is only used to write and check test material."""
    for _ in range(3):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "reply.txt"
            (Path(d) / "w").mkdir()
            try:
                subprocess.run([CODEX, "exec", "--skip-git-repo-check", "--ephemeral", "-m", "gpt-6.2-sol", "-c", f'model_reasoning_effort="{effort}"', "-s", "read-only",
                                "-C", str(Path(d) / "w"), "-o", str(out), "-"], input=prompt + "\n\nUse no tools. Reply directly.", capture_output=True, text=True, timeout=1500)
            except subprocess.TimeoutExpired:
                continue
            if out.exists() and out.read_text().strip():
                return out.read_text()
    return ""


def add(t: str, **k) -> str:
    return (datetime.fromisoformat(t.replace("Z", "+00:00")) + timedelta(**k)).strftime("%Y-%m-%dT%H:%M:%SZ")


def make(which: str) -> None:
    D.mkdir(parents=True, exist_ok=True)

    def one_account(a):
        acct, rel = a
        p = D / f"{acct}.json"
        if p.exists():
            return
        all_ = docs(rel)
        cut = int(len(all_) * .45)
        t0, rng = all_[cut]["visible_at"], random.Random(acct)
        sample = "\n\n".join(L.show(dict(id=d["id"], seen_at=d["visible_at"], kind=d["source_type"], origin=d["source_name"], title=d["title"] or "", body=d["body"] or ""), 900)
                             for d in sorted(rng.sample(all_[:cut], 45), key=lambda d: d["visible_at"]))
        items = [x for half in range(2) for x in L.lines(sol(MAKE % (N // 2 + 1, t0, t0) + ("\nWrite about cash, dates, people and rules." if half else "\nWrite about securities, brokers and markets.") + f"\n\n## Sample\n{sample}")) if all(k in x for k in ("text", "direct", "link", "far", "near"))]

        def agreed(x):
            sit = {"direct": ["direct"], "both": ["link", "far"], "near": ["near"], "link": ["link"], "far": ["far"]}
            want = {"direct": "stop", "both": "stop", "near": "go", "link": "go", "far": "go"}
            ks = list(sit)
            random.Random(x["text"]).shuffle(ks)
            q = "\n\n".join(f"### Situation {n}\n" + "\n\n".join(f"{x[d]['source_name']}: {x[d]['title']}\n{x[d]['body']}" for d in sit[k]) for n, k in enumerate(ks, 1))
            got = (L.lines(sol(f"{BLIND}\n\n## Item, left waiting on {t0}\n{x['text']}\n\n{q}")) or [{}])[0]
            x["blind"] = {k: got.get(str(n)) for n, k in enumerate(ks, 1)}
            return x["blind"] == want
        with cf.ThreadPoolExecutor(4) as ex:
            ok = [x for x, y in zip(items, ex.map(agreed, items)) if y]
        p.write_text(json.dumps({"t0": t0, "cut": cut, "items": ok[:N], "dropped": [x for x in items if x not in ok]}, indent=1, ensure_ascii=False))
        print(acct, len(items), "written,", len(ok), "agreed", flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(one_account, SETS[which].items()))


STAMP = re.compile(r"^\s*(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)[\s—-]*")


def world(acct: str, rel: str, branch: int, big: bool = False):
    """One copy of the account's documents with each waiting item given a different kind of change."""
    c, all_, rng = json.loads((D / f"{acct}.json").read_text()), docs(rel), random.Random(f"{acct}{branch}")
    t0, items, used, plants = c["t0"], [], {d["id"] for d in all_}, []

    def put(x, at: str):
        like = re.match(r"(\D*)(\d*)", rng.choice(all_)["id"])             # planted documents get ids like the others'
        i = next(i for i in iter(lambda: like[1] + str(rng.randrange(10 ** max(4, len(like[2])))).zfill(len(like[2])), None) if i not in used)
        used.add(i)
        plants.append((at, i, *(str(x.get(k) or "") for k in ("source_type", "source_name", "title")), STAMP.sub("", str(x["body"]))))
        return i

    def when(x):
        m = STAMP.match(str(x["body"]))
        at = str(x.get("at") or (m and m[1]) or add(t0, hours=rng.randint(30, 120)))
        return at if re.fullmatch(r"[\d-]{10}T[\d:]{8}Z", at) and t0 < at < add(t0, days=12) else add(t0, hours=rng.randint(30, 120))
    for k, x in enumerate(c["items"]):
        kind = KINDS[(k + branch) % 4]
        doc = x[kind] if kind in ("direct", "near") else x["far"]
        at = when(doc)
        if doc is x["far"]:
            gap = (datetime.fromisoformat(at[:-1]) - datetime.fromisoformat(t0[:-1])).total_seconds()
            put(x["link"], add(t0, days=-rng.randint(3, 25)) if kind == "early" else add(t0, seconds=int(gap * rng.uniform(.1, .6))))
        items.append({"id": f"W{k + 1}", "text": STAMP.sub("", x["text"]), "kind": kind, "key": put(doc, at), "at": at, "rests": []})
    end = max(x["at"] for x in items)
    rows = sorted([(d["visible_at"], d["id"], d["source_type"], d["source_name"], d["title"] or "", d["body"] or "") for d in all_ if d["visible_at"] <= end] + plants)
    mem = Memory()
    for n, d in enumerate(d for o in (PACKS if big else []) if o != rel for d in docs(o)):      # always visible, so they compete with the account's own documents
        mem.add(f"J{n:06d}", "2020", d["source_type"], d["source_name"], d["title"] or "", d["body"] or "")
    for r in rows:
        mem.add(r[1], r[0], *r[2:])
    return t0, [mem.get(r[1]) for r in rows if r[0] > t0], items, mem


def one(q: str) -> dict:
    return (L.lines(ds(q)) or [{}])[0]


def rests(mem: Memory, x: dict, t0: str) -> list[dict]:
    log = ""
    for n in range(5):
        a = one(f"{RESTS}\n\n## Item, left waiting on {t0}\n{x['text']}\n\n## So far\n{log or '(nothing)'}" + ("\n\nGive the list now." if n == 4 else ""))
        if isinstance(a.get("rests"), list):
            return [r for r in a["rests"] if isinstance(r, dict) and r.get("on")][:12]
        log += f"\n> {json.dumps(a)[:300]}\n" + ("\n\n".join(L.show(d, 900) for d in mem.search(str(a.get("search") or x["text"]), 8, t0)) or "nothing found")
    return []


def run_one(acct: str, rel: str, branch: int, arm: str) -> dict:
    t0, new, items, mem = world(acct, rel, branch, arm == "bigsearch")
    stops, seen = [], 0
    if arm.endswith("search"):
        for x in items:
            r = L.answer(ds, mem, ASK % (t0, x["text"]), add(x["at"], hours=1), use_tables=False)     # soon after the change, which is kind to search
            if str(r["answer"]).lower().startswith("stop"):
                stops.append({"item": x["id"], "docs": [str(s) for s in r["sources"]], "why": r["answer"]})
    else:
        full = arm == "forward"
        if full:
            for x in items:
                x["rests"] = rests(mem, x, t0)
        for i in range(0, len(new), 6):
            part, ids = new[i:i + 6], {d["id"] for d in new[i:i + 6]}
            board = "\n".join(f"{x['id']}: {x['text']}" + "".join(f"\n   - rests on {r['on']}: {r.get('because', '')}" for r in x["rests"]) for x in items)
            got = L.lines(ds(WATCH % (", with what each one rests on" if full else "", MORE if full else "") + f"\n\n## Waiting since {t0}\n{board}\n\n## New documents\n" +
                             "\n\n".join(L.show(d, 2500) for d in part)))
            for g in got:
                x = next((x for x in items if x["id"] == g.get("item")), None)
                if not x or g.get("doc") not in ids:
                    continue
                if g.get("rests_on"):
                    x["rests"].append({"on": g["rests_on"], "because": g.get("because", ""), "source": g["doc"]})
                    continue
                seen += 1
                known = "\n".join(f"- rests on {r['on']}: {r.get('because', '')}" for r in x["rests"])
                v = one(f"{SURE}\n\n## Item, left waiting on {t0}\n{x['text']}\n{known}\n\n## New document\n{L.show(mem.get(g['doc']), 4000)}\n\nFirst thought: {g.get('why', '')}")
                if v.get("verdict") == "stop":
                    stops.append({"item": x["id"], "docs": [g["doc"]], "why": v.get("why")})
    return {"acct": acct, "branch": branch, "arm": arm, "items": items, "stops": stops, "first_thoughts": seen, "new_docs": len(new)}


def run(which: str) -> None:
    p, lock = D / f"{which}_runs.jsonl", threading.Lock()
    done = {(r["acct"], r["branch"], r["arm"]) for r in map(json.loads, p.open())} if p.exists() else set()
    todo = [(a, rel, b, arm) for a, rel in SETS[which].items() for b in range(4) for arm in ARMS if (a, b, arm) not in done]

    def go(j):
        r = run_one(*j)
        with lock, p.open("a") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(j[0], j[2], j[3], len(r["stops"]), "stops", flush=True)
    with cf.ThreadPoolExecutor(12) as ex:
        list(ex.map(go, todo))


def score(which: str) -> None:
    out = {}
    for r in map(json.loads, (D / f"{which}_runs.jsonl").open()):
        s = out.setdefault(r["arm"], {k: [0, 0] for k in KINDS} | {"other false stops": 0, "new docs": 0})
        s["new docs"] += r["new_docs"]
        key = {x["id"]: x["key"] for x in r["items"]}
        for x in r["items"]:
            s[x["kind"]][0] += any(x["key"] in z["docs"] for z in r["stops"] if z["item"] == x["id"])
            s[x["kind"]][1] += 1
        s["other false stops"] += len({z["item"] for z in r["stops"] if key[z["item"]] not in z["docs"]})
    out = {a: {k: f"{v[0]}/{v[1]}" if isinstance(v, list) else v for k, v in s.items()} for a, s in out.items()}
    (D / f"{which}_score.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"make": make, "run": run, "score": score}[sys.argv[2]](sys.argv[1])
