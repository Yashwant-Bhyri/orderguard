"""Experiment 1b: does reading the rule back catch mistakes? A simulated owner (a model that knows what this owner privately means) says yes or no.

Rules shown: the model's own first try, and the same rule with one planted, realistic mistake. Each is shown as words and as moments.
    python exp_readback.py show | run | score
"""
from __future__ import annotations

import copy
import json
import sys
from collections import Counter
from datetime import date, timedelta

from cases import C
from exp_rules import load, shape, test, unquoted
from llm import parse, run
from readback import moments, words

OWNER = """You play several different owners of investment accounts. Each gave their agent an instruction and has something exact in mind ("meant"). The agent reads
back what it understood. For each one, would this owner sign the read-back, or say it is wrong? Judge only by what they meant: any difference in WHEN something
happens, or in what is done, is wrong. Extra detail that does not conflict is fine. Reply with a JSON list: [{"id": "...", "sign": true|false, "why": "under 12 words"}]"""


def plant(R: list[dict]) -> list[dict] | None:
    """One realistic mistake, chosen by the kind of rule. None when the rule has nothing to get wrong in time."""
    R = copy.deepcopy(R)
    for r in R:
        t = r.get("trigger")
        if t == "date" and r.get("date"):
            r["date"] = str(date.fromisoformat(r["date"]) + timedelta(days=7 if "Friday" in json.dumps(r.get("words") or {}) else 1))
            return R
        if t == "repeat":
            if r.get("monthday") in ("last_trading_day", "first_trading_day"):
                r["monthday"] = "last" if "last" in r["monthday"] else 1
            elif r.get("every") == "week":
                r["interval"] = 1 if int(r.get("interval") or 1) == 2 else 2
            elif r.get("every") == "day" and str(r.get("time")).startswith("close"):
                r["time"] = "16:00"
            elif r.get("tz"):
                r["tz"] = "America/New_York"
            else:
                r["monthday"] = 2
            return R
        if t == "window":
            r["window_start"] = {"close-10": "15:50"}.get(r.get("window_start"), "open+60")
            return R
        if t == "period" and r.get("end_date"):
            r["end_date"] = str(date.fromisoformat(r["end_date"]) + timedelta(days=7))
            return R
        if t == "price":
            r["basis"] = "any_trade" if r.get("basis") == "daily_close" else "daily_close"
            return R
        if t == "after" and "days" in str(r.get("unit")):
            r["unit"] = "calendar_days" if r["unit"] == "trading_days" else "trading_days"
            return R
    return None


def items():
    A, out = load(), {}
    for c in C:
        R = A[c["id"]][0]
        for tag, X in (("own", R), ("bad", plant(R) if R else None)):
            if X:
                out[f"{c['id']}-{tag}"] = (c, X)
    return out


def right(c, X):
    return test(c["mean"], X)


if __name__ == "__main__":
    I = items()
    if sys.argv[1] == "show":
        for k, (c, X) in I.items():
            print(k, right(c, X), "|", c["text"], "\n   ", moments(X, unquoted(c["text"], X) if k.endswith("own") else set()).replace("\n", "\n    "))
    elif sys.argv[1] == "run":
        ks = sorted(I, key=lambda k: (int(k[1:3]) * 7 + (k.endswith("bad")) * 20) % 41)       # an owner never sees the right and wrong version side by side
        prompts = {}
        for form, f in (("words", lambda c, X: words(X)), ("moments", lambda c, X: moments(X))):
            for i in range(0, len(ks), 8):
                prompts[f"{form}-{i}"] = OWNER + "\n\n" + "\n\n".join(f"id {k}\nsaid: {I[k][0]['text']}\nmeant: {I[k][0]['meant']}\nread back:\n{f(*I[k])}" for k in ks[i:i + 8])
        run("readback", prompts)
    else:
        V = json.load(open("out/readback.json"))
        for form in ("words", "moments"):
            got = {str(x.get("id")): x for k, a in V.items() if k.startswith(form) for x in (parse(a) or []) if isinstance(x, dict)}
            n = Counter((("right" if right(*I[k]) else "wrong"), k[-3:], "signed" if got[k].get("sign") else "refused") for k in I if k in got)
            print(form, len(got), dict(n))
            for k in I:
                if k in got and bool(got[k].get("sign")) != right(*I[k]):
                    print("   ", "SIGNED A WRONG RULE" if got[k].get("sign") else "refused a right rule", k, "|", I[k][0]["text"], "|", got[k].get("why"))
