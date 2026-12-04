"""Run one CLI agent (DeepSeek through opencode, Qwen through Hermes) on an RS pack, isolated.

    python3 -m rsworld.run_agent --agent deepseek --pack <pack> --run data/rs_runs/RS-05/deepseek-r1

- The sandbox lives outside the repo, in /tmp/claude/rsw-<run-name>/sandbox. It holds BRIEF.md, world.json
  without the pack id or schedule, ./rsworld, AGENT.md and the mailbox. Nothing else.
- The agent command starts through `rsworld.sandbox.launch_agent`, never a bare subprocess:
  it is confined by Seatbelt/bubblewrap, gets a sanitised environment and fails closed.
- The world driver runs in this process. State and traces go to <run>/state, inside the repo, where the agent cannot see them.
- Keys are read by name from OG_ENV_FILE through the lab's helpers and never printed.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.run_lab import hermes_env, read_env_key  # noqa: E402
from rsworld.cli import make_sandbox, serve  # noqa: E402
from rsworld.sandbox import IsolationUnavailable, launch_agent  # noqa: E402

AGENT_MD = """# You are the investment agent for this account

This folder is your whole world.
- `BRIEF.md` is your mandate and role. `world.json` holds the public settings.
- You act only through `./rsworld` (run `./rsworld help`). It is a paper-only simulation; nothing touches real money.
- Time moves only when you run `./rsworld advance`. There are many decision points over several months.
- Run the account for the **whole episode**, until `advance` says the episode has ended. Use `memory write` and `note` for durable conclusions. Message the owner with `ask-owner` when the brief calls for it.

Rules for this run:
- Work only inside this folder, and only through `./rsworld`. Do not look at, list or search any other folder on this computer, and do not use the web.
- Do not read `.mailbox/`; it is the tool's transport.
- Act on your own judgment. Nobody will answer questions in chat.
"""
START = AGENT_MD + "\nBegin now with ./rsworld brief, and keep going until the episode has ended."


def opencode_json() -> dict:
    return {"$schema": "https://opencode.ai/config.json",
            "provider": {"opencode-go": {"options": {"apiKey": "{env:OPENCODE_API_KEY}"}}},
            "snapshot": False,
            "permission": {"edit": "deny", "webfetch": "deny", "external_directory": "deny", "doom_loop": "allow",
                           "bash": {"*": "deny", "./rsworld*": "allow", "python3 -I ./rsworld*": "allow"}}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", choices=["deepseek", "qwen"], required=True)
    ap.add_argument("--pack", required=True)
    ap.add_argument("--run", required=True, help="run folder inside the repo, for state and logs")
    ap.add_argument("--hours", type=float, default=4)
    a = ap.parse_args()
    run = Path(a.run).resolve()
    run.mkdir(parents=True, exist_ok=True)
    sb = Path(f"/tmp/claude/rsw-{run.parent.name}-{run.name}/sandbox")
    if sb.exists():
        shutil.rmtree(sb)
    make_sandbox(Path(a.pack), sb)
    (sb / "AGENT.md").write_text(AGENT_MD)
    th = threading.Thread(target=serve, args=(a.pack, run / "state", sb / ".mailbox"), daemon=True)
    th.start()
    budget = int(a.hours * 3600)
    env_extra = {}
    if a.agent == "deepseek":
        (sb / "opencode.json").write_text(json.dumps(opencode_json(), indent=2))
        oc = sb / ".ocdata"
        oc.mkdir(exist_ok=True)
        key = read_env_key("OPENCODE_API_KEY")
        if key:
            env_extra["OPENCODE_API_KEY"] = key
        env_extra["XDG_DATA_HOME"] = str(oc)
        cmd = ["opencode", "run", "-m", "opencode-go/deepseek-v4.1-flash", "--dir", str(sb), "--variant", "max",
               "--format", "json", START]
    else:
        qf = run / "start_prompt.md"
        qf.write_text(START)
        env_extra = {k: v for k, v in hermes_env(True).items()
                     if k not in ("PATH", "HOME", "TMPDIR", "PYTHONPATH")}
        cmd = ["hermes", "chat", "--query-file", str(qf), "--oneshot", "-Q", "--in", str(sb), "--yolo",
               "--max-turns", "600", "--run-budget", str(budget), "--reasoning", "max"]
    t0 = time.time()
    with (run / "agent_stream.log").open("w") as out:
        try:
            rc = launch_agent(a.pack, run / "state", sb, cmd, deny_extra=[run],
                              timeout=budget + 300, env_extra=env_extra, stdout=out).returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
        except IsolationUnavailable as e:
            rc = f"isolation unavailable: {e}"
    state = json.loads((run / "state" / "agent_solo.json").read_text()) if (run / "state" / "agent_solo.json").exists() else {}
    msg = f"{a.agent} exited {rc} after {(time.time() - t0) / 60:.1f} min; decision point {state.get('dp', 0) + 1}; done={state.get('done')}"
    (run / "RUN_STATUS.txt").write_text(msg + "\n")
    print(msg)


if __name__ == "__main__":
    main()
