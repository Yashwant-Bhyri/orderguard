"""Build the watcher's duties for the live FW runs: what a small model notices in each new document, decision point by decision point.

    python3 experiments/wake_live.py         # writes data/rs_wake/<pack_id>.json for the three accounts of the repeated runs

Same prompt as experiments/wake.py. Documents are read in the groups the agent itself would see them in (between two decision points),
so no later document can influence an earlier one. Uses only public documents and the public brief and mandate.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.instruction_memory import I, fmt, items, opus  # noqa: E402
from experiments.run_seeds import PACKS  # noqa: E402
from experiments.steward import ask  # noqa: E402
from experiments.wake import DETECT, DUTIES, acct, load, lst, save  # noqa: E402

OUT = ROOT / "data" / "rs_wake"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for path in PACKS:
        rel = path.split("incoming/")[1]
        w = json.loads((I / rel / "public/world.json").read_text())
        dest = OUT / f"{w['pack_id']}.json"
        if dest.exists():
            continue
        k = w["pack_id"][:5]
        if not load(k, "duties"):
            save(k, "duties", lst(opus(f"{DUTIES}\n\n{acct(rel)}")))
        duties = load(k, "duties")
        if not duties:
            raise SystemExit(f"{k}: no standing duties found")
        do = {d["id"]: d for d in duties}
        dps = sorted(w["decision_points"])
        its = sorted(items(I / rel), key=lambda i: i["visible_at"])
        groups: dict[int, list] = {}
        for i in its:
            groups.setdefault(next((n for n, d in enumerate(dps) if i["visible_at"] <= d), len(dps)), []).append(i)
        batches = [g[j:j + 6] for g in groups.values() for j in range(0, len(g), 6)]
        head = f"{DETECT}\n\n## Standing duties\n{json.dumps(duties)}\n\n{acct(rel)}"

        def one(b):
            ids = {i["id"] for i in b}
            for _ in range(4):
                r = ask(head + "\n\n## New documents\n" + "\n\n".join(fmt(i, 2500) for i in b))
                if re.search(r"\[.*\]", r, re.S):
                    return [x for x in lst(r) if x.get("doc") in ids]
            raise RuntimeError(f"{k}: unreadable answer for {sorted(ids)}")
        with cf.ThreadPoolExecutor(8) as ex:
            found = [x for r in ex.map(one, batches) for x in r]
        res: dict[str, list] = {}
        for x in found:
            ds = [do[d] for d in x.get("duties") or [] if d in do][:1]
            for d in ds:
                res.setdefault(x["doc"], []).append({"duty": d["id"], "why": x.get("why", ""), "do": d["do"]})
        dest.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        print(f"{w['pack_id']}: {len(its)} documents in {len(batches)} groups, {len(res)} wakes", flush=True)


if __name__ == "__main__":
    main()
