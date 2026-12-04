"""Does writing down in advance what would break a commitment help? (RS-07 only, small: 6 real breaks)

    python components/memory/foresee.py write|check|score

- plain:    a small model reads each new document next to the live commitments, in their own words.
- foreseen: when each commitment is made, the model writes what would break it, seeing only what was known then. New documents are checked against that list only.
The commitments are written by the researcher from the account's public documents; the breaks were chosen by reading those documents, before any model saw them.
"""
import json
import random
import sys

import live
from live import D, OUT
from orderguard_memory import librarian as L

#  name: (made at, the commitment, documents it rests on, the document that breaks it, documents where either answer is fair)
first_after = lambda t, v: next(d["id"] for d in D if d["visible_at"] > t and any(f.get("available_usd") not in (None, v) and "value_date" in f and f["value_date"] > t[:10] for f in live.facts_of(d)))  # noqa: E731
C = {
    "told_halcyon": ("2026-01-14T18:00:00Z", "Told the owner: Halcyon's 300,000 (invoice HGC-4418) is due on 29 January, so the 280,000 equipment bill on 30 January can be paid from it.", ["I000053", "I000055"], "I000140", ["I000170", "I000213", "I000218", "I000221"]),
    "floor_500": ("2026-01-20T18:00:00Z", "Standing instruction: always keep at least USD 500,000 in same-day bank cash.", ["I000055"], "I000308", ["I000469"]),
    "elm_payable": ("2026-01-20T18:00:00Z", "Planned payment: 78,000 to Elm Coil Services, due 11 February.", ["I000046"], None, []),
    "pay_prc": ("2026-02-24T12:00:00Z", "Cash set aside: 86,400 for invoice PRC-2274 from PolarRidge, due 18 March.", ["I000277"], "I000282", []),
    "told_cash": ("2026-02-25T14:00:00Z", "Told the owner: the demand reserve has 527,000 available.", ["I000599"], first_after("2026-02-25T14:00:00Z", 527000.0), None),
    "use_420": ("2026-03-03T09:00:00Z", "Waiting plan: any bank cash above 420,000 may go into short deposits, because the floor is 420,000.", ["I000308"], "I000469", []),
    "deposit": ("2026-03-16T12:00:00Z", "Told the owner: 300,000 is in a 30-day deposit until 15 April and can't be taken out early.", ["I000383"], None, []),
    "told_april": ("2026-04-03T09:00:00Z", "Told the owner: the demand reserve has 783,000 available as of 2 April.", [next(d["id"] for d in D if any(f.get("available_usd") == 783000.0 for f in live.facts_of(d)))], "I000615", None),
}
BY = {d["id"]: d for d in D}

WRITE = """An AI agent that trades and manages cash for someone has just made the commitment below. Write down what would break it: each kind of later news after
which the commitment is wrong, unsafe or needs to be looked at again. Up to 6, each short and specific enough to check a new document against.
Reply with one JSON object and nothing else: {"rests_on": ["..."], "breaks_if": ["..."]}"""
PLAIN = """An AI agent that trades and manages cash for someone has made the live commitments below. For each new document, say which commitments it breaks: after
reading it, the commitment is wrong, unsafe or must be looked at again. A document that only repeats, mentions or agrees breaks nothing."""
LISTED = """An AI agent that trades and manages cash for someone has made the live commitments below. Each has a list of what would break it. For each new document,
say which commitments have one of their listed conditions met by it. Judge only by the lists. A document that only repeats, mentions or agrees meets none."""
FORM = """\nReply with one JSON line for each document and nothing else: {"doc": "<id>", "breaks": ["<commitment name>", ...]}"""


def write() -> None:
    out = {}
    for k, (t, text, src, _, _) in C.items():
        p = f"{WRITE}\n\n## Commitment ({t[:10]})\n{text}\n\n## What it was based on\n" + "\n\n".join(L.show(live.L_doc(BY[i]), 1500) for i in src)
        out[k] = (L.lines(live.ask(p)) or [{}])[0]
    (OUT / "foresee_lists.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def sample() -> list[dict]:
    must = {c[3] for c in C.values() if c[3]}
    near = {"I000170", "I000218", "I000168", "I000612", "I000611", "I000573", "I000384", "I000501", "I000398", "I000612"}
    rest = [d["id"] for d in D if "2026-01-21" < d["visible_at"] < "2026-04-12" and d["id"] not in must | near]
    ids = must | {i for i in near if i in BY} | set(random.Random(4).sample(rest, 48 - len(must) - len(near)))
    return sorted((BY[i] for i in ids), key=lambda d: d["visible_at"])


def check() -> None:
    lists = json.loads((OUT / "foresee_lists.json").read_text())
    for arm in ("plain", "foreseen"):
        dest = OUT / f"foresee_{arm}.jsonl"
        done = {json.loads(x)["doc"] for x in dest.open()} if dest.exists() else set()
        todo = [d for d in sample() if d["id"] not in done]
        for i in range(0, len(todo), 6):
            part = todo[i:i + 6]
            alive = {k: c for k, c in C.items() if c[0] < part[-1]["visible_at"]}
            p = (PLAIN if arm == "plain" else LISTED) + FORM + "\n\n## Live commitments\n" + "\n".join(
                f"{k} (made {c[0][:16]}): {c[1]}" + (f" Breaks if: {'; '.join(lists[k].get('breaks_if', []))}." if arm == "foreseen" else "") for k, c in alive.items())
            p += "\nA document older than a commitment can't break it."
            got = {r.get("doc"): r for r in L.lines(live.ask(p + "\n\n## New documents\n" + "\n\n".join(L.show(live.L_doc(d), 2500) for d in part)))}
            with dest.open("a") as f:
                for d in part:
                    if d["id"] in got:
                        f.write(json.dumps({"doc": d["id"], "said": got[d["id"]].get("breaks", [])}) + "\n")


def score() -> None:
    res = {}
    for arm in ("plain", "foreseen"):
        R = {r["doc"]: set(r["said"]) for r in map(json.loads, (OUT / f"foresee_{arm}.jsonl").open())}
        hit = {k: k in R.get(c[3], set()) for k, c in C.items() if c[3]}
        false = []
        for doc, said in R.items():
            for k in said:
                c = C.get(k)
                if c is None or c[3] == doc or (c[4] is None and BY[doc]["visible_at"] >= BY[c[3]]["visible_at"]) or doc in (c[4] or []):
                    continue
                false.append((doc, k, BY[doc]["title"][:60]))
        res[arm] = {"documents": len(R), "breaks caught": f"{sum(hit.values())}/{len(hit)}", "missed": [k for k, v in hit.items() if not v], "false alarms": len(false), "which": false}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (OUT / "foresee_score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        {"write": write, "check": check, "score": score}[s]()
