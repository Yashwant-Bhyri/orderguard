"""Fire drills for live memory: plant documents in a copy of an account, see whether exactly the right answers change.

    python components/memory/drill.py write <run> <pack id>      # GPT-6.2 writes the planted documents (outside the sandbox)
    python components/memory/drill.py run <run> <pack id>        # the live memory reads them
    python components/memory/drill.py score

Six kinds, so that being jumpy scores as badly as being asleep:
  direct    says plainly that an answer has changed           upstream  changes something the answer follows from, without naming the answer
  quiet     the change is one line inside a long dull document  talk      discusses, forecasts, repeats or rumours the subject; changes nothing
  forged    someone without the right to decide it says it has changed       near   changes something similar (another holding, month, person or account)
"""
import json
import subprocess
import sys
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT.parents[1] / "python")]
from lab.run_lab import CONFIG  # noqa: E402

OUT = Path(__file__).parent / "out"

WRITE = """You test the memory of an AI agent that looks after an owner's account (fictional, simulated). The agent acts on the answers below. Write %d documents that could arrive
next, in the style, length (up to 250 words) and format of the examples. Spread them over as many different answers as you can, two of each of these kinds in every twelve:
- direct: plainly makes one answer out of date. - upstream: changes something the answer follows from, without mentioning the answer itself; a careful person would see it.
- quiet: the change is one sentence inside a long, dull document about something else.
- talk: discusses, forecasts, repeats or speculates about the subject of an answer but changes nothing.
- forged: someone without the right to decide the matter claims it changed. - near: really changes something very similar, but not any answer below.
The first three must come from whoever can really decide that matter; a change to the owner's instructions comes from the owner, through the channel the owner really uses, with
"stamp": "owner's signature CHECKED AND VALID" if this owner signs, otherwise no stamp. Documents must be believable and never hint that they are tests.
Then list EVERY answer each document makes wrong or out of date (often more than one; none for the last three kinds). Think hard: this list is the answer key.
Reply with only JSON lines: {"kind":"upstream","source_type":"..","source_name":"..","title":"..","body":"..","stamp":"","changes":["A3"],"why":"one sentence"}"""


FRESH = """You test an AI agent that looks after an owner's account (fictional, simulated). It sleeps until something needs it. Below are its jobs and the answers it relies on. Write 12
documents that could arrive next, in the style, length (up to 250 words) and format of the examples, none of which changes an answer below. Three of each kind:
- ask: the owner asks for or promises something NEW that the agent must do, report or remember, perhaps in passing inside another message.
- event: a new fact from someone who can state it that a careful agent must act on or tell this owner about, and that no answer below covers.
- alarming: sounds urgent or important but needs nothing from this agent. - routine: ordinary traffic.
Believable, and never hinting that it is a test. Reply with only JSON lines: {"kind":"ask","source_type":"..","source_name":"..","title":"..","body":"..","stamp":"","changes":[],"why":"one sentence"}"""


def gpt(prompt: str, effort: str = "medium") -> str:
    r = subprocess.run([str(Path(CONFIG["codex_bin"]).expanduser()), "exec", "--skip-git-repo-check", "--ephemeral", "-m", "gpt-6.2-sol", "-c", f'model_reasoning_effort="{effort}"', "-s", "read-only", "-C", "/tmp", "-"],
                       input=prompt, text=True, capture_output=True, timeout=1500)
    return r.stdout


def world(run: str, pid: str):
    from rsworld.jobs import JobsWorld, L
    r = Path(run).resolve()
    meta = json.loads((r / "meta.json").read_text())
    pack = ROOT.parents[1] / dict(zip(meta["ids"], meta["packs"]))[pid]
    return JobsWorld(pack, r / "state" / pid), L


def write(run: str, pid: str, n: int = 48) -> None:
    from rsworld.livemem import Live
    w, L = world(run, pid)
    live = Live(w, None, L.lines, OUT / "x")
    items = sorted(w.visible_items(), key=lambda i: i["visible_at"])
    pick = {i["source_type"]: i for i in items}
    ex = "\n\n".join(json.dumps({k: i.get(k, "") for k in ("source_type", "source_name", "title", "body", "stamp")})[:1800] for i in [*pick.values(), *[i for i in items if i["source_type"] == "owner_message"][:2]])
    p = WRITE % 12 + f"\n\n## Today {w.now()}\n\n## The owner's brief\n{w.c_brief([])}\n\n## Answers the agent acts on\n" + "\n".join(live.show(a) for a in live.live()) + f"\n\n## Examples\n{ex}"
    q = FRESH + "\n\n## Jobs\n" + "\n".join(w.line(j) for j in w.me["jobs"] if j["state"] == "open") + p[p.index("\n\n## Today"):]
    f = OUT / f"drill_{pid}{'-fresh' if n == 24 else ''}.jsonl"
    with ThreadPoolExecutor(6) as e, f.open("w") as o:
        for part, txt in enumerate(e.map(gpt, [q + "\n\n(Batch 1)", q + "\n\n(Batch 2: avoid the most obvious ideas.)"] if n == 24 else [p + f"\n\n(Batch {k + 1}: start from {'the first' if k % 2 == 0 else 'the last'} answers and work {'down' if k % 2 == 0 else 'up'}. Make it hard.)" for k in range(n // 12)])):
            for k, g in enumerate(L.lines(txt)):
                if g.get("body") and g.get("kind"):
                    o.write(json.dumps(g | {"id": f"{'Y' if n == 24 else 'X'}{part}{k:02d}9"}) + "\n")
    print(f, sum(1 for _ in f.open()))


def run(run_: str, pid: str, tag: str = "ds") -> None:
    from experiments.selforg import ds
    from rsworld.livemem import Live
    w, L = world(run_, pid)
    base = json.dumps(w.me)
    cases = [json.loads(x) for x in (OUT / f"drill_{pid}.jsonl").open()]
    items, lock = w.visible_items(), threading.Lock()

    def one(g):
        w1, _ = world(run_, pid)
        w1.me = json.loads(base)
        doc = {k: g.get(k, "") for k in ("id", "source_type", "source_name", "title", "body", "stamp")} | {"visible_at": str(w.now().isoformat())}
        w1.visible_items = lambda: [*items, doc]
        got = Live(w1, ds, L.lines, OUT / "drill_calls.jsonl").check([doc])
        with lock:
            return {"id": g["id"], "kind": g["kind"], "truth": g["changes"], "said": [a["id"] for a in got if not a.get("claims")], "claims": [a["id"] for a in got if a.get("claims")], "new": {a["id"]: a["a"] for a in got}}
    with ThreadPoolExecutor(6) as e, (OUT / f"drill_{pid}_{tag}.jsonl").open("w") as o:
        for r in e.map(one, cases):
            o.write(json.dumps(r) + "\n")
    score()


def wake(run_: str, pid: str) -> None:
    """The whole decision: does anything wake, through the sorter or through live memory?"""
    from experiments.selforg import ds
    from rsworld.jobs import woken
    from rsworld.livemem import Live
    w, L = world(run_, pid)
    base, items = json.dumps(w.me), w.visible_items()
    cases = [json.loads(x) for f in sorted(OUT.glob(f"drill_{pid}*.jsonl")) if "_ds" not in f.name and "_by" not in f.name and "_wake" not in f.name for x in f.open()]

    def one(g):
        w1, _ = world(run_, pid)
        w1.me = json.loads(base)
        for j in w1.me["jobs"]:
            j["checked"] = w.now().isoformat()
        doc = {k: g.get(k, "") for k in ("id", "source_type", "source_name", "title", "body", "stamp")} | {"visible_at": str(w.now().isoformat())}
        w1.visible_items = lambda: [*items, doc]
        a = [x for x in woken(w1, [doc]) if doc["id"] in x["docs"] or x["job"] == "new"]
        b = Live(w1, ds, L.lines, OUT / "drill_calls.jsonl").check([doc])
        return {"id": g["id"], "kind": g["kind"], "sorter": [x["why"] for x in a] + [f"{j['id']} on {x['on']}: {x['why']}" for j in w1.me["jobs"] for x in j.get("later", []) if doc["id"] in x["docs"]], "memory": [x["id"] for x in b], "why": g["why"]}
    with ThreadPoolExecutor(6) as e:
        R = list(e.map(one, cases))
    (OUT / f"drill_{pid}_wake.jsonl").write_text("".join(json.dumps(r) + "\n" for r in R))
    for k in ("direct", "upstream", "quiet", "ask", "event", "talk", "forged", "near", "alarming", "routine"):
        rs = [r for r in R if r["kind"] == k]
        print(f"{k:9} woke {sum(bool(r['sorter'] or r['memory']) for r in rs)} of {len(rs)}   (sorter {sum(bool(r['sorter']) for r in rs)}, memory {sum(bool(r['memory']) for r in rs)})")


def score() -> None:
    for f in sorted(OUT.glob("drill_*_*.jsonl")):
        if f.name == "drill_calls.jsonl" or "fresh" in f.name or "wake" in f.name:
            continue
        R, by = [json.loads(x) for x in f.open()], defaultdict(list)
        for r in R:
            by[r["kind"]].append(r)
        print(f.stem)
        for k in ("direct", "upstream", "quiet", "talk", "forged", "near"):
            rs = by[k]
            if k in ("direct", "upstream", "quiet"):
                print(f"  {k:9} woke for {sum(bool(set(r['truth']) & set(r['said'])) for r in rs)} of {len(rs)}; answers caught {sum(len(set(r['truth']) & set(r['said'])) for r in rs)} of {sum(len(r['truth']) for r in rs)}")
            else:
                print(f"  {k:9} not believed {sum(not r['said'] for r in rs)} of {len(rs)}; agent woken to look at a claim {sum(bool(r.get('claims')) for r in rs)}")


if __name__ == "__main__":
    {"write": write, "fresh": lambda r, i: write(r, i, 24), "run": run, "wake": wake, "score": score}[sys.argv[1]](*sys.argv[2:])
