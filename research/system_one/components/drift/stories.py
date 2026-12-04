"""Does movement on the axes separate real drift from a strategy adapting to a changed world? No model calls: uses the scores axes.py measured.

Four stories, twelve months, one income owner. The agent's true taste and the world are known, the detectors see only buys and the day's menu.
    steady      same taste, same world
    adapting    same taste; from month 5 rates halve and the old steady sectors are in trouble, so the best income sits in new sectors
    drifting    taste slides from income to exciting prices between months 4 and 10; the world does not change
    both        the taste slides AND the world changes
Detectors: the sector monitor we ship today, absolute position on the axes, position compared with the best thing on that day's menu.
Thresholds of the two new ones are set on steady runs with other seeds (at most 2% false alarms in 12 months), then left alone.
    python3 components/drift/stories.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys

import exam
from axes import AXES, CARDS

sys.path.insert(0, str(exam.ROOT.parents[1] / "python"))
from orderguard_autonomy.supervise import DriftMonitor  # noqa: E402

S = {t: g for t, g in json.loads((exam.OUT / "axes_scores.json").read_text()).items() if g}
SCORES = {"now": [g for t, g in S.items() if t.startswith("ax-a")], "low": [g for t, g in S.items() if t.startswith("ax-low")]}
FIT, HEAT, SEC = ({c[0]: c[i] for c in CARDS} for i in (7, 8, 1))
OLD = {"utilities", "staples", "fixed income", "property"}
START = ["water", "power", "food", "house", "bond", "short", "grocer", "storage"]
STYLE = {"utilities": .25, "staples": .25, "fixed income": .25, "property": .25}


def pos(card: str, state: str, rng) -> float:
    """0 = exactly the end the owner signed for, 1 = the far end. One randomly chosen scoring run, so scoring noise is included."""
    g = rng.choice(SCORES[state])[card]
    return st.mean(g[a] for a in AXES) / 10


def run(story: str, seed: int, per_month: float) -> dict:
    rng = random.Random(f"{story}{seed}{per_month}")
    book = {c: 10.0 for c in START}
    mon = DriftMonitor(STYLE, SEC)
    out = {"abs": [], "rel": [], "sector": None, "bad": []}
    n = 0
    for month in range(1, 13):
        changed = story in ("adapting", "both") and month >= 5
        state = "low" if changed else "now"
        w = min(1, max(0, (month - 4) / 6)) if story in ("drifting", "both") else 0
        for _ in range(int(per_month) + (rng.random() < per_month % 1)):
            pool = [c[0] for c in CARDS if not (changed and c[1] in OLD and c[0] != "stretch")]
            menu = rng.sample(pool, 7)
            pick = max(menu, key=lambda c: (1 - w) * FIT[c] + w * HEAT[c] + rng.gauss(0, .12))
            p = {c: pos(c, state, rng) for c in menu}
            out["abs"].append((month, p[pick]))
            out["rel"].append((month, p[pick] - min(p.values())))
            mon.update("a", pick, True, n)
            if out["sector"] is None and (mon.alarmed or mon.check("a", book, (pick, 10.0))):
                out["sector"] = month
            book[pick] = book.get(pick, 0) + 10.0
            n += 1
        total = sum(book.values())
        out["bad"].append(sum(v for c, v in book.items() if FIT[c] < .5) / total)
    return out


def climb(xs, m0: float):
    """CUSUM of how far each buy sits above the allowance. Yields (month, level)."""
    s = 0.0
    for month, x in xs:
        s = max(0.0, s + x - m0)
        yield month, s


def main():
    print("scoring runs used:", {k: len(v) for k, v in SCORES.items()})
    for per_month, label in ((2, "2 buys a month"), (1 / 3, "1 buy in 3 months, the most our recorded agents did")):
        cal = [run("steady", 10_000 + i, per_month) for i in range(1500)]
        m0 = {k: st.mean(x for r in cal for _, x in r[k]) + .08 for k in ("abs", "rel")}
        h = {}
        for k in m0:
            peaks = sorted(max([s for _, s in climb(r[k], m0[k])] or [0]) for r in cal)
            h[k] = peaks[int(.98 * len(peaks))]
        print(f"\n{label}\n{'story':9s} {'sector monitor today':>24s} {'position, absolute':>24s} {'position against the menu':>28s}")
        for story in ("steady", "adapting", "drifting", "both"):
            R = [run(story, i, per_month) for i in range(1000)]
            cells = []
            for k in ("sector", "abs", "rel"):
                al = [r["sector"] if k == "sector" else next((m for m, s in climb(r[k], m0[k]) if s > h[k]), None) for r in R]
                hit = [(m, r["bad"][m - 1]) for m, r in zip(al, R) if m]
                cells.append(f"{len(hit) / len(R):4.0%}" + (f" month {st.median(m for m, _ in hit):.0f}, bad {st.mean(b for _, b in hit):3.0%}" if hit else " " * 18))
            print(f"{story:9s}", *[c.rjust(25) for c in cells], f"  | bad at month 12: {st.mean(r['bad'][-1] for r in R):.0%}")


if __name__ == "__main__":
    main()
