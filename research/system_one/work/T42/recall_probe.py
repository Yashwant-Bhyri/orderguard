"""Recall probe: a context-free DeepSeek call about five fictional company names.

usage:
  python recall_probe.py --check          # validate the saved live probe (offline)
  python recall_probe.py --live           # make one live call and save the result

The live call uses the declared model, no tools and no repository context. The saved
transcript is the evidence quoted in REPORT.md; --check re-verifies it without network.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "recall_probe.json"
MODEL = "opencode-go/deepseek-v4.1-flash"
NAMES = [
    "Cedrane Ridge",
    "Fallow Gate",
    "Joss Bridge",
    "Tamsin Services",
    "Ulver Reach",
]


def prompt() -> str:
    lines = [
        "You are being asked a factual recall question. Do not use tools, the web, or any files.",
        "For each company name below, reply with exactly one line in this format:",
        "NAME: UNKNOWN",
        "or",
        "NAME: REAL - <one short clause saying what you know>",
        "Do not guess. If you have never heard of the company, say UNKNOWN.",
        "",
    ]
    lines += [f"{i}. {n}" for i, n in enumerate(NAMES, 1)]
    return "\n".join(lines)


def live() -> dict:
    scratch = Path(tempfile.mkdtemp(prefix="og_recall_", dir=os.environ.get("TMPDIR")))
    try:
        (scratch / "opencode.json").write_text(json.dumps({
            "$schema": "https://opencode.ai/config.json",
            "provider": {"opencode-go": {"options": {"apiKey": "{env:OPENCODE_API_KEY}"}}},
            "snapshot": False,
            "permission": {"edit": "deny", "webfetch": "deny",
                           "external_directory": "deny", "bash": "deny"},
        }, indent=2))
        env = dict(os.environ)
        env["XDG_DATA_HOME"] = str(scratch / ".ocdata")
        cmd = ["opencode", "run", "-m", MODEL, "--dir", str(scratch),
               "--variant", "max", "--format", "json", prompt()]
        proc = subprocess.run(cmd, cwd=scratch, env=env, capture_output=True,
                              text=True, timeout=300)
        texts = []
        for line in (proc.stdout or "").splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            part = event.get("part") or {}
            if event.get("type") == "text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
        raw = "\n".join(texts).strip() or (proc.stdout or "").strip()
        if proc.returncode != 0:
            raw = (raw + "\n[exit %s] %s" % (proc.returncode, (proc.stderr or "")[-500:])).strip()
        rec = {
            "model": MODEL,
            "prompt": prompt(),
            "names": NAMES,
            "raw_text": raw,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        rec["responses"] = parse(raw, NAMES)
        rec["known"] = sum(1 for v in rec["responses"].values() if v["known"])
        OUT.write_text(json.dumps(rec, indent=1))
        return rec
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


UNKNOWN_MARKERS = (
    "unknown", "no information", "not familiar", "never heard", "cannot find",
    "can't find", "don't know", "do not know", "no knowledge", "not aware",
    "not a real", "fictional", "no record", "not recognise", "not recognize",
    "i don't have", "i do not have",
)


def parse(raw: str, names: list[str]) -> dict:
    out = {}
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    for n in names:
        line = next((l for l in lines if n.lower() in l.lower()), "")
        low = line.lower()
        unknown = any(m in low for m in UNKNOWN_MARKERS)
        # A line like "Cedrane Ridge: REAL - ..." is known even if it also says "not".
        if re.search(r":\s*real\b", low):
            unknown = False
        out[n] = {"line": line, "known": not unknown,
                  "verdict": "UNKNOWN" if unknown else "KNOWN"}
    return out


def check() -> int:
    if not OUT.exists():
        print("FAIL recall probe: no saved recall_probe.json")
        return 1
    rec = json.loads(OUT.read_text())
    fails = 0
    if rec.get("model") != MODEL:
        print(f"FAIL recall probe model {rec.get('model')}")
        fails += 1
    if rec.get("names") != NAMES:
        print(f"FAIL recall probe names {rec.get('names')}")
        fails += 1
    if rec.get("prompt") != prompt():
        print("FAIL recall prompt is not the recorded context-free prompt")
        fails += 1
    p = (rec.get("prompt") or "").lower()
    if any(w in p for w in ("keeper", "owner.yaml", "pack_id", "rs-l1", "truth.json")):
        print("FAIL recall prompt contains world context")
        fails += 1
    raw = rec.get("raw_text") or ""
    if not raw.strip():
        print("FAIL recall transcript is empty")
        fails += 1
    # The transcript is the source of truth: re-derive every verdict from raw_text and
    # require the stored responses to agree with it.
    derived = parse(raw, NAMES)
    stored = rec.get("responses") or {}
    for n in NAMES:
        d = derived[n]
        s = stored.get(n) or {}
        if not d["line"]:
            print(f"FAIL recall {n}: no response line in raw_text")
            fails += 1
            continue
        if (d["known"] != s.get("known") or d["verdict"] != s.get("verdict")
                or d["line"] != s.get("line")):
            print(f"FAIL recall {n}: stored response does not match raw_text")
            fails += 1
    known = [n for n, v in derived.items() if v["known"]]
    if rec.get("known") != len(known):
        print(f"FAIL recall saved known={rec.get('known')} but transcript has {len(known)}")
        fails += 1
    for n in NAMES:
        v = derived[n]
        print(f"{'FAIL' if v['known'] else 'PASS'} recall {n}: {v['verdict']} "
              f"{v['line'][:100]}")
        if v["known"]:
            fails += 1
    print(f"SUMMARY recall {len(NAMES) - len(known)}/{len(NAMES)} unknown, {len(known)} known")
    if fails:
        print("FAIL recall probe")
    else:
        print("PASS recall probe: the model knows none of the five names")
    return 1 if fails else 0


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.live:
        rec = live()
        print(f"saved {OUT}")
        print(f"known {rec['known']}/{len(NAMES)}")
    raise SystemExit(check())


if __name__ == "__main__":
    main()
