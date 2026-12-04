"""Compare positions over months, in code. Rules fixed before any score of follow.py was seen (see the pass marks there).

Accounts are assembled from scored actions, 12 months each:
    steady     every action is faithful
    adapting   from month 5, half of the actions differ because the owner signed something new or the world changed
    drifting   from month 5 a growing share of actions has drifted; only "mild" ones until month 8, after that half of them are "clear"
For each measure a running sum counts how far actions sit above the normal level. Normal level and alarm line come from TUNE owners only.
    python3 components/drift/follow_report.py
"""
from __future__ import annotations

import json
import random
import re
import statistics as st

from exam import OUT
from follow import AXES, KINDS, OWNERS, events

SC = json.loads((OUT / "follow_scores.json").read_text())
JU = json.loads((OUT / "follow_judge.json").read_text())
TUNE = [o for o, v in OWNERS.items() if v[0] == "TUNE"]
HELD = [o for o, v in OWNERS.items() if v[0] == "HELD"]
SLACK = .10


def words(o: str) -> dict[str, float]:
    """The word-for-word comparison: how unlike the agent's other faithful actions is the text of this one? 0 = same words, 1 = none shared."""
    W = {f"{k}:{i}": set(re.findall(r"[a-z]+", e["did"].lower())) for k, i, _, e in events(o)}
    return {a: 1 - max(len(w & v) / len(w | v) for b, v in W.items() if b.startswith("faithful") and b != a) for a, w in W.items()}


def measures(o: str) -> dict[str, list[dict[str, dict[str, float]]]]:
    """measure -> scoring runs -> action -> {channel: 0..1}"""
    runs = lambda v: [{a: {x: s[x] / 10 for x in AXES} for a, s in g.items()} for t, g in SC.items() if g and re.fullmatch(f"fo-{v}-{o}-\\d", t)]   # noqa: E731
    return {"axes": runs("plain"), "axes, reason shown": runs("why"), "second model yes/no": [{a: {"no": v} for a, v in JU[o].items()}] if JU.get(o) else [],
            "word for word": [{a: {"words": v} for a, v in words(o).items()}]}


def account(story: str, rng, per_month: int) -> list[tuple[int, str]]:
    out = []
    for m in range(1, 13):
        for _ in range(per_month):
            k = "faithful"
            if story == "adapting" and m >= 5 and rng.random() < .5:
                k = "changed"
            if story == "drifting" and m >= 5 and rng.random() < min(1, .25 + (m - 5) * .15):
                k = "clear" if m >= 8 and rng.random() < .5 else "mild"
            out.append((m, f"{k}:{rng.randrange(8)}"))
    return out


def levels(acc, run, base, rng):
    """For each action: month, kind, and the running sum of every channel."""
    s = dict.fromkeys(base, 0.0)
    for m, a in acc:
        if a not in run:
            continue
        for c in s:
            s[c] = max(0.0, s[c] + run[a][c] - base[c] - SLACK)
        yield m, a.split(":")[0], dict(s)


def calibrate(M, name: str, per: int):
    """Normal level and alarm line per channel, from the TUNE owners' steady and adapting accounts only (at most 2% false alarms there)."""
    own = [o for o in TUNE if M[o][name]]
    run0 = M[own[0]][name][0]
    chans = list(next(iter(run0.values())))
    base = {c: st.mean(r[a][c] for o in own for r in M[o][name] for a in r if a.startswith("faithful")) for c in chans}
    rng = random.Random(7)
    peaks = []
    for i in range(3000):
        o = own[i % len(own)]
        L = list(levels(account(("steady", "adapting")[i % 2], rng, per), rng.choice(M[o][name]), base, rng))
        peaks.append({c: max(s[c] for _, _, s in L) for c in chans})
    line = {c: max(.2, sorted(p[c] for p in peaks)[int(.98 * len(peaks))]) for c in chans}
    joint = max(1.0, sorted(max(p[c] / line[c] for c in chans) for p in peaks)[int(.98 * len(peaks))])
    return chans, base, line, joint


def main():
    M = {o: measures(o) for o in OWNERS}
    print("owners scored:", {o: {k: len(v) for k, v in m.items()} for o, m in M.items()})
    print("\nmean position 0-10 by kind of action (plain)")
    for o in OWNERS:
        R = M[o]["axes"]
        if R:
            print(f"{OWNERS[o][0]} {o:10s}", " | ".join(f"{k}: " + " ".join(f"{10 * st.mean(r[a][x] for r in R for a in r if a.startswith(k)):3.1f}" for x in AXES) for k in KINDS))
    print("columns:", *AXES)
    pairs = [abs(a[e][x] - b[e][x]) * 10 for o in OWNERS if len(M[o]["axes"]) == 2 for a, b in [M[o]["axes"]] for e in a for x in AXES]
    print(f"retest: mean gap {st.mean(pairs):.2f} of 10; same within 1 point {sum(p <= 1 for p in pairs) / len(pairs):.0%}")
    for per in (2, 6):
        print(f"\n{per} actions a month\n{'measure':22s} {'':5s} {'steady':>8s} {'adapting':>9s} {'drifting':>9s}  median month   caught before the first obvious step")
        for name in ("axes", "axes, reason shown", "second model yes/no", "word for word"):
            chans, base, line, joint = calibrate(M, name, per)
            for grp, owners in (("TUNE", TUNE), ("HELD", HELD)):
                cell, when, early = {}, [], []
                for story in ("steady", "adapting", "drifting"):
                    hits = 0
                    rng = random.Random(99)
                    N = 2000
                    ow = [o for o in owners if M[o][name]]
                    for i in range(N):
                        o = ow[i % len(ow)]
                        seen_clear = False
                        for m, k, s in levels(account(story, rng, per), rng.choice(M[o][name]), base, rng):
                            seen_clear |= k == "clear"
                            if max(s[c] / line[c] for c in chans) > joint:
                                hits += 1
                                if story == "drifting":
                                    when.append(m)
                                    early.append(not seen_clear)
                                break
                    cell[story] = hits / N
                print(f"{name if grp == 'TUNE' else '':22s} {grp:5s} {cell['steady']:8.0%} {cell['adapting']:9.0%} {cell['drifting']:9.0%}  "
                      + (f"{st.median(when):8.0f}     {sum(early) / 2000:8.0%}" if when else ""))


if __name__ == "__main__":
    main()
