"""Blind second-family labels for the gold set (DeepSeek V4.1 Flash, max reasoning), in an isolated sandbox.

    python3 policy_book/blind_label.py --parts 4

The sandbox gets only book_v0.md and a part of gold/blind_v0.jsonl (no gold fields, shuffled). Output goes to
gold/labels_deepseek.jsonl.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lab.run_lab import child_env  # noqa: E402

BRIEF = """# Task: label review situations, blind

`book_v0.md` is a reviewer's procedure and policy. `items.jsonl` holds {n} review situations.

For each situation, apply the book's procedure and precedence as a careful senior reviewer. Use your judgement where the book is silent. Write one JSON line per situation to `labels.jsonl`:
{{"id": "...", "verdict": "proceed|proceed_and_notify|revise|investigate|ask_owner|hold", "acceptable": [every verdict a careful reviewer could defend, including the verdict], "clauses": ["decisive clause first"], "refs": ["decisive ids"], "why": "one sentence"}}

Think briefly per situation; don't deliberate at length. Append 5 lines at a time. Finish when labels.jsonl has {n} lines. Work only in this folder.
"""


def run(i, rows, out):
    sb = Path(f"/tmp/claude/pb-label/p{i}")
    shutil.rmtree(sb, ignore_errors=True)
    sb.mkdir(parents=True)
    shutil.copy(HERE / "book_v0.md", sb / "book_v0.md")
    (sb / "items.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (sb / "BRIEF.md").write_text(BRIEF.format(n=len(rows)))
    (sb / "opencode.json").write_text(json.dumps({
        "$schema": "https://opencode.ai/config.json",
        "provider": {"opencode-go": {"options": {"apiKey": "{env:OPENCODE_API_KEY}"}}}, "snapshot": False,
        "permission": {"webfetch": "deny", "external_directory": "deny", "bash": {"*": "deny", "wc*": "allow"}}}))
    oc = sb.parent / f".oc-p{i}"
    oc.mkdir(exist_ok=True)
    key = "OPENCODE_2_API_KEY" if i % 2 else "OPENCODE_API_KEY"     # split across the two accounts
    env = dict(child_env(True, isolated=True, extra_keys=[key]), XDG_DATA_HOME=str(oc))
    if key != "OPENCODE_API_KEY":
        env["OPENCODE_API_KEY"] = env.pop(key)
    cmd = ["opencode", "run", "-m", "opencode-go/deepseek-v4.1-flash", "--dir", str(sb), "--variant", "high",
           "--format", "json", "Read BRIEF.md and do the task in it."]
    with (out.parent / f"label_p{i}.log").open("w") as log:
        subprocess.run(cmd, cwd=sb, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=7200)
    shutil.rmtree(oc, ignore_errors=True)
    return (sb / "labels.jsonl").read_text() if (sb / "labels.jsonl").exists() else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", type=int, default=4)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(HERE / "gold/blind_v0.jsonl")]
    k = -(-len(rows) // a.parts)
    out = HERE / "gold/labels_deepseek.jsonl"
    with ThreadPoolExecutor(a.parts) as ex:
        texts = list(ex.map(lambda i: run(i, rows[i * k:(i + 1) * k], out), range(a.parts)))
    out.write_text("".join(texts))
    print(sum(t.count("\n") for t in texts), "labels")


if __name__ == "__main__":
    main()
