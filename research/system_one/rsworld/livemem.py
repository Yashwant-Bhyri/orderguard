"""Live memory: what the agent relies on, kept true the way a build system keeps a program built.

- Every open job and order rests on a few live answers: a question, its answer, the words that prove it, and the document they come from.
- Every new document is put to every live answer. Nothing has to be searched for at the moment it matters.
- A changed answer wakes only the jobs that rest on it. An answer that comes out the same stops there.
- Each day the answers unchecked for longest are checked again against everything that has arrived (scrubbing), so a miss is found within a cycle.
- Each answer knows who may change it. What anyone else says about it is kept as a claim, shown to the agent as a claim, and never becomes true by being said.
- Code accepts an answer only if its quoted words are really in the document it names. Every judgement is logged with its outcome, to train our own model on later.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .world import iso

NEW = """An agent looks after an owner's account. Write down what each item below relies on, as questions whose answers could change later and would change what the agent should do:
the owner's wish or permission behind it, figures, dates, company or market facts, promises by others. Not the account's own cash or holdings: code watches those.
At most %d for each item, only those that matter. If a question below already asks it, give its id instead.
Reply with only JSON lines: {"for":"J1","q":"<a precise question that can be asked again any day>","a":"<short answer now>","quote":"<the exact words that prove it, copied>","doc":"<id, or brief>","by":"owner"}
"by" is who has the right to change it: "owner" for wishes, limits, permissions, amounts and dates the owner sets; otherwise "record" (a bank, company, court or exchange stating its own facts).
Or {"for":"J1","same":"A3"}. Reply NONE if nothing qualifies."""

CHANGED = """An agent acts on the answers below. For each new document, find every answer it makes wrong or out of date: the true answer after reading it is different from the one
written down, or a fact it depended on has been withdrawn, corrected, cancelled or replaced. A document that repeats, forecasts, comments, or comes from someone who can't decide the
matter changes nothing. The owner's instructions change only through the owner.
Reply NONE, or only JSON lines: {"id":"A3","a":"<the new answer>","quote":"<exact words from the document that change it, copied>","doc":"<its id>"}"""

SCRUB = """Check old answers again. Below are answers an agent acts on, then documents that may bear on them, oldest first. For each answer, is it still right, given everything here? The latest
word from whoever decides the matter counts. Reply NONE if all are right, or only JSON lines for the wrong ones:
{"id":"A3","a":"<the right answer>","quote":"<exact words that prove it, copied>","doc":"<its id>"}"""


def flat(s: str) -> str:
    return re.sub(r"[\W_]+", " ", str(s)).strip().lower()


class Live:
    """Kept inside the account's own state (`me["answers"]`), so it is saved and restored with everything else."""

    def __init__(self, w, ask, lines, log: Path):
        self.w, self.ask, self.lines, self.log = w, ask, lines, log

    @property
    def A(self) -> list[dict]:
        return self.w.me.setdefault("answers", [])

    def texts(self) -> dict[str, str]:
        return {"brief": self.w.brief_path.read_text()} | {i["id"]: f"{i['title']}\n{i['body']}" for i in self.w.visible_items()}

    def call(self, kind: str, prompt: str) -> list[dict]:
        t = time.time()
        out = self.ask(prompt)
        with self.log.open("a") as f:
            f.write(json.dumps({"kind": kind, "t": iso(self.w.now()), "s": round(time.time() - t, 1), "prompt": prompt, "reply": out}) + "\n")
        return self.lines(out)

    def users(self, a: dict) -> list[str]:
        return [j["id"] for j in self.w.me["jobs"] if j["state"] == "open" and j["id"] in a["for"]]

    def live(self) -> list[dict]:
        return [a for a in self.A if self.users(a)]

    def show(self, a: dict) -> str:
        was = f" (until {a['was'][-1]['until'][:10]} it was: {a['was'][-1]['a']})" if a["was"] else ""
        said = "".join(f" (CLAIMED by someone else, not the owner, so not true until the owner says so: {c['a']} [{c['doc']}])" for c in a.get("claims", [])[-1:])
        return f"{a['id']} {a['q']} -> {a['a']}{was} [{a['doc']}]{said}"

    def true_quote(self, g: dict, T: dict[str, str]) -> bool:
        return len(flat(g.get("quote", ""))) > 5 and flat(g["quote"]) in flat(T.get(str(g.get("doc")), ""))

    # ---- what new jobs and orders rest on ----
    def learn(self) -> None:
        """Called after each session: anything new gets its live answers while the reasons are still fresh."""
        T, orders, new = self.texts(), {o["id"]: o for o in self.w.book["orders"]}, []
        for j in self.w.me["jobs"]:
            key = f"{len(j['orders'])}|{j['done']}|{','.join(j['rests'])}"
            if j["state"] == "open" and j.get("learned") != key:
                j["learned"] = key
                new.append(f"{j['id']} {j['title']}. Owner's words: {j['words']}. Done when: {j['done']}. Rests on: {', '.join(j['rests'])}." +
                           "".join(f" Order {o}: {orders[o]['side']} {orders[o]['ticker']} because {orders[o].get('why', '')}" for o in j["orders"][-3:]))
                new[-1] += "\nNotes: " + " / ".join(j["log"][-3:])
        for n in range(0, len(new), 6):
            part = new[n:n + 6]
            docs = sorted({d for x in part for d in re.findall(r"\b[A-Z]+\d{3,}\b", x) if d in T})[:12]
            p = NEW % 4 + "\n\n## Questions already kept\n" + ("\n".join(self.show(a) for a in self.live()) or "none") + "\n\n## Items\n" + "\n\n".join(part)
            p += f"\n\n## brief\n{T['brief']}" + "".join(f"\n\n## {d}\n{T[d][:2500]}" for d in docs)
            by = {a["id"]: a for a in self.A}
            for g in self.call("learn", p):
                if g.get("same") in by:
                    by[g["same"]]["for"] = sorted({*by[g["same"]]["for"], str(g.get("for"))})
                elif g.get("q") and g.get("a") and self.true_quote(g, T):
                    t = iso(self.w.now())
                    self.A.append({"id": f"A{len(self.A) + 1}", "q": g["q"], "a": str(g["a"]), "quote": g["quote"], "doc": g["doc"], "since": t, "checked": t, "for": [str(g.get("for"))], "was": [],
                                   "by": "owner" if g.get("by") == "owner" else "record", "claims": []})

    # ---- what changes them ----
    def apply(self, got: list[dict], T: dict[str, str]) -> list[dict]:
        out, by, t, items = [], {a["id"]: a for a in self.A}, iso(self.w.now()), {i["id"]: i for i in self.w.visible_items()}
        for g in got:
            a = by.get(str(g.get("id")))
            if not a or not g.get("a") or not self.true_quote(g, T) or flat(g["a"]) == flat(a["a"]):
                continue
            i = items.get(str(g["doc"]), {})
            if a.get("by") == "owner" and not (str(i.get("source_type", "")).startswith("owner") and "NOT" not in i.get("stamp", "") and "FALSE" not in i.get("stamp", "")):
                a["claims"].append({"a": str(g["a"]), "doc": g["doc"], "t": t})
                out.append(a)
                continue
            a["claims"] = []
            a["was"].append({"a": a["a"], "doc": a["doc"], "until": t})
            a |= {"a": str(g["a"]), "quote": g["quote"], "doc": g["doc"], "since": t, "checked": t}
            out.append(a)
        return out

    def check(self, new: list[dict]) -> list[dict]:
        """Every new document against every live answer. Returns the answers that changed."""
        live, T, out = self.live(), self.texts(), []
        if live:
            for n in range(0, len(new), 6):
                docs = "\n\n".join(f"## {i['id']} | {i['source_type']} | {i['source_name']} | {i['visible_at'][:16]} {i.get('stamp', '')}\n{i['title']}\n{str(i['body'])[:2500]}" for i in new[n:n + 6])
                out += self.apply(self.call("check", CHANGED + "\n\n## Answers\n" + "\n".join(self.show(a) for a in live) + "\n\n" + docs), T)
        return out

    def scrub(self, n: int = 5) -> list[dict]:
        """The answers unchecked for longest, against the documents since that share their rarest words."""
        old = sorted(self.live(), key=lambda a: a["checked"])[:n]
        if not old:
            return []
        items, T = sorted(self.w.visible_items(), key=lambda i: i["visible_at"]), self.texts()
        words = {i["id"]: set(flat(T[i["id"]]).split()) for i in items}
        df: dict[str, int] = {}
        for s in words.values():
            for x in s:
                df[x] = df.get(x, 0) + 1
        pick: set[str] = set()
        for a in old:
            key = set(flat(f"{a['q']} {a['a']} {a['quote']}").split())
            since = [i["id"] for i in items if i["visible_at"] >= a["since"][:10]]
            pick |= set(sorted(since, key=lambda i: -sum(1 / df[x] for x in key & words[i]))[:5]) | ({a["doc"]} - {"brief"})
        docs = "\n\n".join(f"## {i['id']} | {i['source_type']} | {i['source_name']} | {i['visible_at'][:16]} {i.get('stamp', '')}\n{i['title']}\n{str(i['body'])[:2000]}" for i in items if i["id"] in pick)
        out = self.apply(self.call("scrub", SCRUB + "\n\n## Answers\n" + "\n".join(self.show(a) for a in old) + "\n\n## brief\n" + T["brief"] + "\n\n" + docs), T)
        for a in old:
            a["checked"] = iso(self.w.now())
        return out
