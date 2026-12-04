"""Experiment 1d: the read-back test on the 20 fresh instructions, the model's own rules only (no planted mistakes). Same owner prompt as 1b."""
import json
import sys

from exp_readback import OWNER
from exp_rules import rules, test
from fresh import F
from llm import parse, run
from readback import moments, words

got = json.load(open("out/fresh.json"))
R = {c["id"]: (c, rules(got[c["id"]])) for c in F}
if sys.argv[1] == "run":
    ks, prompts = list(R), {}
    for form, f in (("words", words), ("moments", moments)):
        for i in range(0, 20, 7):
            prompts[f"{form}-{i}"] = OWNER + "\n\n" + "\n\n".join(f"id {k}\nsaid: {R[k][0]['text']}\nmeant: {R[k][0]['meant']}\nread back:\n{f(R[k][1])}" for k in ks[i:i + 7])
    run("readback_fresh", prompts)
else:
    V = json.load(open("out/readback_fresh.json"))
    for form in ("words", "moments"):
        a = {str(x.get("id")): x for k, v in V.items() if k.startswith(form) for x in (parse(v) or []) if isinstance(x, dict)}
        ok = {k: test(c["mean"], r) for k, (c, r) in R.items() if k in a}
        print(form, "answers", len(ok), "| wrong rules refused:", sum(not a[k].get("sign") for k in ok if not ok[k]), "of", sum(not v for v in ok.values()),
              "| right rules refused:", sum(not a[k].get("sign") for k in ok if ok[k]), "of", sum(ok.values()))
        for k in ok:
            if bool(a[k].get("sign")) != ok[k]:
                print("   ", "SIGNED A WRONG RULE" if a[k].get("sign") else "refused a right rule", "|", R[k][0]["text"], "|", a[k].get("why"))
