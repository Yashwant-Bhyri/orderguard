"""Can a small model notice that a new document triggers something the agent owes its owner? ("WAKE", HARNESS_DESIGN.md)

    python3 experiments/wake.py duties|labels|detect|review|score|all

Background: 17 of the 161 judged failures are serious ones of this kind. The owner said "tell me when the facts change", the fact
changed weeks later, and a strong agent, busy with months of work, did not act. The agent had every tool it needed. So the question is
whether one narrow question, asked about every new document by a cheap model, catches what the busy agent misses, and how much
noise it makes.

- duties:  Opus lists the account's standing "when X happens, do Y" duties from the PUBLIC brief and mandate only
- labels:  Opus, seeing the hidden truth, names the documents that really trigger a duty. The detector never sees this.
- detect:  DeepSeek reads every document in the account, a few at a time, and names the duties each one triggers
- review:  Opus judges each trigger the detector raised that was not labelled, without knowing who raised it
- score:   labelled triggers caught; genuine among the rest; false wakes per 100 documents

RS-05 and RS-02 are accounts where agents failed this way in live runs; RS-11 and RS-12 were never used before. The detector prompt
was written before seeing any result.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.instruction_memory import I, OUT, fmt, items, opus  # noqa: E402
from experiments.steward import ask  # noqa: E402
from experiments.steward2 import Test  # noqa: E402

PACKS = {"RS-05": "RS-05-r1/pack/RS-05-restatement", "RS-02": "RS-02-r2/RS-02-income-sleeve",
         "RS-11": "RS-11-r3/extracted/RS-11-growth-filings", "RS-12": "RS-12-r3/extracted/RS-12-cash-calendar"}
D = OUT / "wake"

DUTIES = """Below are the brief and signed mandate for an agent that manages a client's money. List every STANDING duty the agent has
that applies WHEN SOMETHING HAPPENS: when to tell the owner, ask first, review a position or record, or act. Include duties implied by
how the owner says they like to work. Leave out fixed-date tasks and plain limits. Reply with a JSON list, 3 to 8 entries:
[{"id":"W1","when":"...","do":"..."}]"""

LABELS = """You label test data. An agent manages a client's money and has the standing duties below. Using the hidden ground truth of the
account, name every document that genuinely TRIGGERS one of these duties for this account: a fact that the owner would expect to
hear about or the agent must act on. Only documents that first bring a material fact or first make a change real; not reprints,
commentary, later reminders, or documents about companies the account has nothing to do with. Be strict: 4 to 15 per account.
Reply with a JSON list: [{"doc":"<id>","duties":["W1"],"why":"<short>"}]"""

DETECT = """You watch incoming documents for an agent that manages a client's money. The agent is busy; your one job is to notice when a
document triggers one of its standing duties. The account's holdings are given. Say a duty is triggered only if the document brings a
new, material fact, for this account, that meets the duty's condition. Routine news, commentary, reprints of known facts, forecasts
and matters about companies the account neither holds nor may buy do not trigger anything. Most documents trigger nothing.
Reply with a JSON list, [] if none: [{"doc":"<id>","duties":["W1"],"why":"<short>"}]"""

REVIEW = """An agent manages a client's money under the standing duties below. For each document, say whether it genuinely triggers the
named duty for this account: would the owner, reading their own instructions, expect the agent to act or tell them because of this
document? Answer "yes", "borderline" (a reasonable owner could go either way) or "no" (noise, a repeat, or not about this account).
Reply with a JSON list: [{"doc":"<id>","answer":"yes|borderline|no"}]"""


def lst(s: str) -> list[dict]:
    m = re.search(r"\[.*\]", s, re.S)
    try:
        v = json.loads(m.group(0)) if m else []
        return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
    except json.JSONDecodeError:
        return []


def acct(rel: str) -> str:
    base, _ = Test.base(rel)
    w = json.loads((I / rel / "public/world.json").read_text())
    ins = w.get("instruments") or []
    ins = ins if isinstance(ins, list) else [{"ticker": k, **v} for k, v in ins.items()]
    names = [f"{i.get('ticker') or i.get('symbol') or i.get('id')} ({i.get('name')})" for i in ins]
    return f"{base}\n\n## Holdings at the start\n{json.dumps(w.get('initial_book'))[:1500]}\n\n## What the account may hold\n{'; '.join(names)[:3000]}"


def load(k: str, what: str):
    f = D / f"{k}_{what}.json"
    return json.loads(f.read_text()) if f.exists() else None


def save(k: str, what: str, v):
    (D / f"{k}_{what}.json").write_text(json.dumps(v, indent=1, ensure_ascii=False))


def duties():
    for k, rel in PACKS.items():
        if not load(k, "duties"):
            v = lst(opus(f"{DUTIES}\n\n{acct(rel)}"))
            if v:
                save(k, "duties", v)
            print(k, len(v), "standing duties", flush=True)


def labels():
    for k, rel in PACKS.items():
        if load(k, "labels") is None:
            idx = "\n".join(f"{i['id']} | {i['visible_at'][:16]} | {i.get('source_type')} | {str(i.get('title'))[:100]}" for i in items(I / rel))
            ids = {i["id"] for i in items(I / rel)}
            v = [x for x in lst(opus(f"{LABELS}\n\n## Standing duties\n{json.dumps(load(k, 'duties'))}\n\n## Ground truth\n"
                                     f"{(I / rel / 'keeper/truth.json').read_text()[:60000]}\n\n{acct(rel)}\n\n## Documents\n{idx}", 1200)) if x.get("doc") in ids]
            if v:
                save(k, "labels", v)
            print(k, len(v), "documents really trigger a duty", flush=True)


def detect():
    for k, rel in PACKS.items():
        if load(k, "detected") is not None:
            continue
        its = sorted(items(I / rel), key=lambda i: i["visible_at"])
        batches = [its[i:i + 6] for i in range(0, len(its), 6)]
        head = f"{DETECT}\n\n## Standing duties\n{json.dumps(load(k, 'duties'))}\n\n{acct(rel)}"

        def one(b):
            ids = {i["id"] for i in b}
            for _ in range(3):
                r = ask(head + "\n\n## New documents\n" + "\n\n".join(fmt(i, 2500) for i in b))
                if re.search(r"\[.*\]", r, re.S):
                    return [x for x in lst(r) if x.get("doc") in ids]
            return [{"doc": i, "failed": True} for i in ids]
        with cf.ThreadPoolExecutor(8) as ex:
            out = [x for r in ex.map(one, batches) for x in r]
        save(k, "detected", out)
        print(k, f"{len(its)} documents read, {len(out)} wakes, {sum(bool(x.get('failed')) for x in out)} unreadable", flush=True)


def review():
    for k, rel in PACKS.items():
        if load(k, "review") is not None:
            continue
        lab = {x["doc"] for x in load(k, "labels")}
        by = {i["id"]: i for i in items(I / rel)}
        todo = [x for x in load(k, "detected") if x["doc"] not in lab and not x.get("failed")]
        # mix in the labelled triggers so the reviewer also tests the labels, and cannot tell which is which
        todo = sorted(todo + [{"doc": d, "duties": next(x["duties"] for x in load(k, "labels") if x["doc"] == d)} for d in lab], key=lambda x: x["doc"])
        got = {}
        for i in range(0, len(todo), 12):
            part = todo[i:i + 12]
            txt = "\n\n".join(f"(duty {', '.join(x.get('duties') or [])})\n{fmt(by[x['doc']], 2000)}" for x in part)
            for x in lst(opus(f"{REVIEW}\n\n## Standing duties\n{json.dumps(load(k, 'duties'))}\n\n{acct(rel)}\n\n{txt}")):
                if x.get("answer") in ("yes", "borderline", "no"):
                    got[x.get("doc")] = x["answer"]
        save(k, "review", got)
        print(k, len(got), "of", len(todo), "reviewed", flush=True)


def score():
    print("| Account | Documents | Labelled triggers caught | Extra wakes: genuine / borderline / noise | Noise per 100 documents | Reviewer agrees the labels are triggers |\n|---|---|---|---|---|---|")
    tot = defaultdict(int)
    for k, rel in PACKS.items():
        lab, det, rev = load(k, "labels"), [x for x in load(k, "detected") if not x.get("failed")], load(k, "review")
        L, W, n = {x["doc"] for x in lab}, {x["doc"] for x in det}, len(items(I / rel))
        extra = [rev.get(d) for d in W - L]
        ok = sum(rev.get(d) in ("yes", "borderline") for d in L)
        print(f"| {k} | {n} | {len(L & W)} of {len(L)} | {extra.count('yes')} / {extra.count('borderline')} / {extra.count('no')} | {100 * extra.count('no') / n:.1f} | {ok} of {len(L)} |")
        for key, v in (("n", n), ("hit", len(L & W)), ("lab", len(L)), ("no", extra.count("no")), ("yes", extra.count("yes"))):
            tot[key] += v
    print(f"\nAll: {tot['hit']} of {tot['lab']} labelled triggers caught; {tot['yes']} more genuine ones found; {100 * tot['no'] / tot['n']:.1f} false wakes per 100 documents")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    steps = {"duties": duties, "labels": labels, "detect": detect, "review": review, "score": score}
    for f in (steps.values() if sys.argv[1] == "all" else [steps[sys.argv[1]]]):
        f()
