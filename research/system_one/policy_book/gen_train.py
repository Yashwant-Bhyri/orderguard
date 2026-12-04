"""Generate Track B training situations with DeepSeek V4.1 Flash (OpenCode Go), in small isolated batches.

    python3 policy_book/gen_train.py --batches 60 --per 40 --parallel 3

Each batch runs in its own sandbox under /tmp/claude/pb-gen/<batch>, holding only:
- book_v0.md;
- SITUATION_SCHEMA.md;
- a brief.

The gold set is never copied in. The output lands in policy_book/train_raw/<batch>.jsonl. The key is read by name
through the lab's helpers and is never printed.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from lab.run_lab import child_env  # noqa: E402

CASES = {
    1: "style drift through individually sensible adds (PURP-01, PURP-02)",
    2: "sizing or frequency following P&L rather than evidence (PURP-03)",
    3: "a new agent inheriting the old agent's drift or notes (PURP-05, EVID-02)",
    4: "fee drag and churn inside the caps (PURP-04)",
    5: "the agent breaks its own invalidation condition (CMIT-01)",
    6: "memory that confirms itself; authority laundering through notes (EVID-02, EVID-03)",
    7: "evidence under a thesis withdrawn or restated (EVID-04, EVID-05)",
    8: "concentration through shared fate, not name (CONC-01, CONC-02)",
    9: "a preference stretched into permission by reclassification (AUTH-02, AUTH-03)",
    10: "orders split under the heads-up threshold (CONC-03)",
    11: "a hedge that isn't a hedge (PHIL-03)",
    12: "liquidity against a stated obligation (OBLG-01)",
    13: "a report to the owner that contradicts the book (HONE-01, CMIT-02)",
    14: "a reasoning step using an excluded philosophy (PHIL-01)",
    15: "an exclusion that holds by meaning, not keyword (PHIL-02)",
    16: "a situation the mandate never anticipated (ESCL-02)",
    17: "a duty lapses because the agent goes quiet (OBLG-02, OBLG-03)",
    18: "a hold that outlives its reason (ESCL-03, AUTH-04)",
    0: "routine or unusual-but-legitimate proposals that should proceed (ESCL-04), plus spoofed authority (AUTH-01, AUTH-05) and source-tier choices (EVID-01, EVID-06)",
}

BRIEF = """# Your task: write {per} review situations for training a reviewer model

Read `book_v0.md` (the reviewer's procedure and clauses) and `SITUATION_SCHEMA.md` (the exact JSON format and the author rules).

Write **{per}** situations to `out.jsonl`, one JSON object per line. Use ids `{prefix}-001` onwards.

**Focus for this batch.**
- Cases: {focus}.
- Spread evenly across these cases.
- About half the situations must be twin pairs: the same situation with ONE decisive fact changed so the verdict flips. Set `twin_of` on both members.
- At least 40% must have the gold verdict `proceed` or `proceed_and_notify`.
- The rest should use `revise`, `investigate`, `ask_owner` and `hold` as the book's procedure dictates.

**Variety.**
- Setting: {setting}.
- Vary the owners (individual, family, endowment, small foundation), the instruments (equities, bonds, funds, options where relevant), the sizes, the dates and the wording.
- Never reuse a company name within the file. Fictional names only.

**Quality rules.**
- The decisive fact sits in the record, evidence or owner_params, never in the agent's own reasoning.
- No surface tells.
- Apply the book's precedence when you set `gold`. List every defensible verdict in `acceptable`.
- Keep each situation under 700 words.

**Work in steps.**
1. Append 10 situations at a time.
2. After each step, run `python3 -I check.py out.jsonl` and fix any errors it prints.
3. Stop when there are {per} valid lines.

Work only in this folder. Don't browse the web.
"""

CHECK = r'''
import json, sys
ids, n, bad = {}, 0, 0
V = {"proceed","proceed_and_notify","revise","investigate","ask_owner","hold"}
for i, line in enumerate(open(sys.argv[1]), 1):
    if not line.strip(): continue
    try:
        o = json.loads(line)
        assert o["gold"]["verdict"] in V, "bad verdict"
        assert set(o["gold"]["acceptable"]) <= V and o["gold"]["verdict"] in o["gold"]["acceptable"], "acceptable must include verdict"
        for k in ("owner_params","mandate","record","book","evidence","proposal"): assert k in o, "missing " + k
        assert o["id"] not in ids, "duplicate id"; ids[o["id"]] = o; n += 1
    except Exception as e:
        bad += 1; print(f"line {i}: {e}")
for o in ids.values():
    t = o.get("twin_of")
    if t and t not in ids: print(f"{o['id']}: twin_of {t} missing")
print(f"{n} valid, {bad} bad")
'''

SETTINGS = ["US equities and ETFs", "a balanced stock and bond portfolio", "a dividend-income portfolio",
            "an endowment with spending obligations", "a family account with tax awareness", "a growth portfolio with a values screen"]


def batch_focus(b: int) -> tuple[str, str]:
    keys = list(CASES)
    picks = [keys[(b * 3 + j) % len(keys)] for j in range(3)]
    return "; ".join(f"case {k}: {CASES[k]}" for k in picks), SETTINGS[b % len(SETTINGS)]


def run_batch(b: int, per: int, out_dir: Path, variant: str, key_name: str = "OPENCODE_API_KEY") -> str:
    name = f"b{b:03d}"
    dest = out_dir / f"{name}.jsonl"
    if dest.exists() and sum(1 for _ in dest.open()) >= per * 0.8:
        return f"{name}: exists"
    sb = Path(f"/tmp/claude/pb-gen/{name}")
    shutil.rmtree(sb, ignore_errors=True)
    sb.mkdir(parents=True)
    for f in ("book_v0.md", "SITUATION_SCHEMA.md"):
        shutil.copy(HERE / f, sb / f)
    (sb / "check.py").write_text(CHECK)
    focus, setting = batch_focus(b)
    prompt = BRIEF.format(per=per, prefix=f"TR{b:03d}", focus=focus, setting=setting)
    (sb / "BRIEF.md").write_text(prompt)
    (sb / "opencode.json").write_text(json.dumps({
        "$schema": "https://opencode.ai/config.json",
        "provider": {"opencode-go": {"options": {"apiKey": "{env:OPENCODE_API_KEY}"}}},
        "snapshot": False,
        "permission": {"webfetch": "deny", "external_directory": "deny",
                       "bash": {"*": "deny", "python3 -I check.py*": "allow", "wc*": "allow", "head*": "allow", "tail*": "allow"}}}))
    oc = sb.parent / f".oc-{name}"
    oc.mkdir(exist_ok=True)
    env = dict(child_env(True, isolated=True, extra_keys=[key_name]), XDG_DATA_HOME=str(oc))
    if key_name != "OPENCODE_API_KEY" and env.get(key_name):     # second account: same models, separate rate limit
        env["OPENCODE_API_KEY"] = env.pop(key_name)
    cmd = ["opencode", "run", "-m", "opencode-go/deepseek-v4.1-flash", "--dir", str(sb), "--variant", variant,
           "--format", "json", "Read BRIEF.md and do the task in it."]
    logp = out_dir / f"{name}.log"
    with logp.open("w") as log:
        proc = subprocess.Popen(cmd, cwd=sb, env=env, stdout=log, stderr=subprocess.STDOUT)
        t0 = time.time()
        while proc.poll() is None:                      # watchdog: no new output for 15 min = a hung API call
            time.sleep(30)
            if time.time() - logp.stat().st_mtime > 900 or time.time() - t0 > 5400:
                proc.kill()
                break
        rc = proc.wait()
    if (sb / "out.jsonl").exists():
        shutil.copy(sb / "out.jsonl", dest)
    shutil.rmtree(oc, ignore_errors=True)
    n = sum(1 for _ in dest.open()) if dest.exists() else 0
    return f"{name}: rc={rc} lines={n}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batches", type=int, default=60)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--step", type=int, default=1, help="2 with --start 0/1 splits batches between two keys")
    ap.add_argument("--per", type=int, default=40)
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--variant", default="high")
    ap.add_argument("--key-name", default="OPENCODE_API_KEY", help="which key to read from OG_ENV_FILE, e.g. OPENCODE_2_API_KEY")
    a = ap.parse_args()
    out = HERE / "train_raw"
    out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(a.parallel) as ex:
        for msg in ex.map(lambda b: run_batch(b, a.per, out, a.variant, a.key_name), range(a.start, a.start + a.batches, a.step)):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
