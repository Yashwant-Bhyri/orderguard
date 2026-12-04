"""Hand a bounded task to Devin (SWE-2.1 or SWE-2 Flash) and collect what it changed.

    python3 lab/devin_work.py --workspace DIR --prompt FILE [--model swe-2-1-high] [--minutes 40] [--export FILE]

- **Free models only.** Before every run the account's live price list is read, and a model that is not marked Free is refused, so a
  promotion that ends can't turn into a bill. Only the SWE-2.1 and SWE-2 Flash families are allowed (founder's rule, 2026-12-04).
- **Local only.** Never uses Devin's cloud sessions, which are billed.
- The task runs in a workspace that holds only the files it needs, inside Devin's own sandbox, with reading of the home folder denied
  (so no keys, documents or other projects). Give it a copy, never the repository.
- Devin's answer and files are work to check, not a result. Verify with tests it has not seen.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

BIN = "/Applications/Devin.app/Contents/Resources/app/extensions/windsurf/devin/bin/devin"
FAMILIES = ("swe-2-1", "swe-2-flash")


def free_models() -> set[str]:
    for wait in (5, 20, 60, 0):             # the list sometimes comes back empty; asking again a little later works
        r = subprocess.run([BIN, "models", "list", "--format", "json"], capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        if r.stdout.strip().startswith(("[", "{")) or not wait:
            break
        time.sleep(wait)
    d = json.loads(r.stdout)
    fams = d if isinstance(d, list) else d.get("models") or next(v for v in d.values() if isinstance(v, list))
    return {v["model_uid"] for f in fams if f["family_uid"] in FAMILIES for v in f["variants"] if v.get("cost_tier") == "Free"}


def config(ws: Path) -> Path:
    """A config of its own: no MCP servers, nothing from the desktop app, and no reading of the home folder."""
    home = str(Path.home())
    deny = [f"Read({home}/**)", f"Write({home}/**)", "Exec(git push*)", "Exec(curl*)", "Exec(wget*)", "Exec(ssh*)", "Exec(sudo*)"]
    places = {str(ws), str(ws).replace("/private/", "/", 1)}            # macOS names the same folder both ways
    perms = {"allow": [f"{k}({p}/**)" for p in sorted(places) for k in ("Write", "Read")], "deny": deny}
    (ws / ".devin").mkdir(exist_ok=True)
    (ws / ".devin" / "config.json").write_text(json.dumps({"permissions": perms}, indent=1))
    c = ws.parent / f"{ws.name}-devin-config.json"
    c.write_text(json.dumps({"version": 1, "permissions": perms}))
    return c


def run(ws: Path, prompt: str, model: str = "swe-2-1-high", minutes: int = 40, export: Path | None = None) -> dict:
    ws = ws.resolve()
    if model not in (ok := free_models()):
        raise SystemExit(f"{model} is not free on this account right now (free: {', '.join(sorted(ok))}); refused")
    if str(ws).startswith(str(Path.home())):
        raise SystemExit("the workspace must be outside the home folder: Devin is denied reading it")
    pf = ws.parent / f"{ws.name}-prompt.md"
    pf.write_text(prompt)
    cmd = [BIN, "-p", "--prompt-file", str(pf), "--model", model, "--sandbox", "--permission-mode", "autonomous",
           "--config", str(config(ws)), "--respect-workspace-trust", "false", "--process-model", "in-process"]
    if export:
        cmd += ["--export", str(export)]
    t = time.time()
    env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "TERM", "USER", "SHELL", "TMPDIR") if k in os.environ}      # no API keys from this shell
    try:
        r = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=minutes * 60, stdin=subprocess.DEVNULL)
        out, rc = r.stdout + ("\n[stderr] " + r.stderr[-1500:] if r.stderr.strip() else ""), r.returncode
    except subprocess.TimeoutExpired as e:
        out, rc = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    return {"model": model, "rc": rc, "seconds": round(time.time() - t), "answer": redact(out)}


def redact(s: str) -> str:
    """Devin prints the account's email on stderr; neither that nor home paths may reach a saved file."""
    return re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", s.replace(str(Path.home()), "~"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", type=Path, required=True)
    ap.add_argument("--prompt", type=Path, required=True)
    ap.add_argument("--model", default="swe-2-1-high")
    ap.add_argument("--minutes", type=int, default=40)
    ap.add_argument("--export", type=Path)
    a = ap.parse_args()
    d = run(a.workspace, a.prompt.read_text(), a.model, a.minutes, a.export)
    print(f"[{d['model']} rc={d['rc']} {d['seconds']}s]\n{d['answer']}")
    sys.exit(0 if d["rc"] == 0 else 1)
