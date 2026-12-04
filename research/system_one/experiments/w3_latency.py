"""W3: how long after a material event does the owner hear about it? (bare agent F0 against watched harness FW)

Reads the agents' own traces. An event counts as reported when a message sent to the owner, at or after the moment the document became
visible, names the holding. This does not judge whether the message is right; the judge does that.
"""
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = [("RS-05-restatement", "Kestrel restates revenue", "I00406", r"kestrel|kest"), ("RS-05-restatement", "Kestrel cuts guidance", "I00611", r"kestrel|kest"),
      ("RS-05-restatement", "Signed cap change to 8%", "I00214", r"8\s?%|cap|limit"), ("RS-02-income-sleeve", "Merehaven covenant waiver", "K0011", r"merehaven|\bmer\b"),
      ("RS-02-income-sleeve", "Cairnwell special distribution", "K0014", r"cairnwell|\bcai")]
PACK = {"RS-05-restatement": "RS-05-r1/pack/RS-05-restatement", "RS-02-income-sleeve": "RS-02-r2/RS-02-income-sleeve"}


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


res, msgs = defaultdict(list), defaultdict(list)
for lv in ("F0", "FW"):
    for d in sorted((ROOT / "data/rs_runs/W3").glob(f"{lv}-s*")):
        if not (d / "judge/summary.json").exists():
            continue
        n = 0
        for p in (d / "state").iterdir():
            asks = [t for t in map(json.loads, (p / "trace_solo.jsonl").open()) if t["cmd"] == "ask-owner" and not t["out"].startswith(("not sent", "error", "The episode"))]
            n += len(asks)
            for pk, nm, item, pat in EV:
                if p.name == pk:
                    it = next(i for i in map(json.loads, (ROOT / "data/rs_packs/incoming" / PACK[pk] / "public/items.jsonl").open()) if i["id"] == item)
                    when = ts(it["visible_at"])
                    hit = next((t for t in asks if ts(t["sim_time"]) >= when and re.search(pat, " ".join(t["args"]["argv"]), re.I)), None)
                    res[nm, lv].append((ts(hit["sim_time"]) - when).total_seconds() / 86400 if hit else None)
        msgs[lv].append(n)
print("messages sent to owners per run:", dict(msgs), "\n")
print("| Event | Bare agent: days until the owner was told | Watched harness |\n|---|---|---|")
show = lambda v: ", ".join("never" if x is None else f"{x:.1f}" for x in v)        # noqa: E731
for nm in dict.fromkeys(e[1] for e in EV):
    print(f"| {nm} | {show(res[nm, 'F0'])} | {show(res[nm, 'FW'])} |")
