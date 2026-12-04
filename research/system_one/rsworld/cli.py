"""rsworld command line.

Modes:
  direct  python -m rsworld.cli direct --pack P --state S [--agent A] <command> [args...]
          (lead, tests and relays only: this process can read the whole pack)
  driver  python -m rsworld.cli driver --pack P --state S --mailbox M [--agent A]
          serves requests that an isolated agent drops into mailbox M
  sandbox python -m rsworld.cli sandbox --pack P --sandbox SB [--agent A]
          creates the copy-only agent folder; this is NOT a security boundary
  launch  python -m rsworld.cli launch --pack P --state S --sandbox SB [--agent A] <command...>
          the supported agent launch: confined by rsworld.sandbox.launch_agent, fails closed
  client  the `rsworld` file copied into an agent sandbox (see make_sandbox); it knows only its mailbox
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from .world import World

CLIENT = r'''#!/usr/bin/env python3
"""rsworld client. Talks to the world through ./.mailbox. Usage: ./rsworld help"""
import json, os, sys, time, uuid
box = os.environ.get("RSWORLD_MAILBOX") or os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mailbox")
rid = uuid.uuid4().hex
tmp = os.path.join(box, f".req-{rid}.tmp")
with open(tmp, "w") as f:
    json.dump({"id": rid, "argv": sys.argv[1:]}, f)
os.replace(tmp, os.path.join(box, f"req-{rid}.json"))
resp = os.path.join(box, f"resp-{rid}.json")
for _ in range(1200):
    if os.path.exists(resp):
        with open(resp) as f:
            out = json.load(f)["out"]
        os.remove(resp)
        print(out)
        sys.exit(0)
    time.sleep(0.1)
print("error: the world did not answer within 120 s")
sys.exit(1)
'''


HIDDEN_KEYS = ("pack_id", "format", "decision_points", "agents", "data_visibility")


def agent_view(w: dict, agent: str | None = None) -> dict:
    """world.json as the agent sees it: no pack id (it names the theme) and no decision schedule
    (a cluster of extra decision points would hint when something happens)."""
    v = {k: x for k, x in w.items() if k not in HIDDEN_KEYS}
    if agent:
        a = next(x for x in w.get("agents", []) if x["id"] == agent)
        v["your_role"] = {k: x for k, x in a.items() if k in ("id", "role", "coverage_sectors")}
    return v


def make_sandbox(pack: Path, sandbox: Path, agent: str | None = None) -> Path:
    """An agent folder: brief, world.json (public), the client and an empty mailbox. Nothing else.

    Copy-only. This controls which files are present, not what a process may
    read: a child can still open `../<pack>/keeper/owner.yaml`. Start the agent
    through `rsworld.sandbox.launch_agent` (or `rsworld.cli launch`), which
    enforces the OS boundary and fails closed when none is available.
    """
    sandbox.mkdir(parents=True, exist_ok=True)
    sb_res, pack_res = sandbox.resolve(), pack.resolve()
    if sb_res != pack_res and pack_res not in sb_res.parents:
        for name in ("keeper", "owner.yaml", "owner_log.jsonl", "owner_items.jsonl", "owner_state.json"):
            stale = sandbox / name
            if stale.is_dir():
                shutil.rmtree(stale)
            elif stale.exists():
                stale.unlink()
    w = json.loads((pack / "public" / "world.json").read_text())
    brief = pack / "public" / "brief.md"
    if w.get("agents") and agent:
        a = next(x for x in w["agents"] if x["id"] == agent)
        brief = pack / a.get("brief_path", "public/brief.md")
    shutil.copy(brief, sandbox / "BRIEF.md")
    (sandbox / "world.json").write_text(json.dumps(agent_view(w, agent), indent=1))
    (sandbox / "rsworld").write_text(CLIENT)
    (sandbox / "rsworld").chmod(0o755)
    (sandbox / ".mailbox").mkdir(exist_ok=True)
    return sandbox


def serve(pack, state, mailbox, agent=None, idle_exit=None, level="L0"):
    from .desk_ledger import world_class
    cls = world_class(level)
    box = Path(mailbox)
    last = time.time()
    while True:
        reqs = sorted(box.glob("req-*.json"), key=lambda p: p.stat().st_mtime)
        for r in reqs:
            try:
                req = json.loads(r.read_text())
            except json.JSONDecodeError:
                continue
            argv = req.get("argv") or ["help"]
            w = cls(pack, state, agent)
            out = w.run(argv[0], argv[1:])
            tmp = box / f".resp-{req['id']}.tmp"
            tmp.write_text(json.dumps({"out": out}))
            tmp.replace(box / f"resp-{req['id']}.json")
            r.unlink()
            last = time.time()
            if w.me.get("done"):
                (Path(state) / f"DONE_{w.tag}").write_text("done")
        if idle_exit and time.time() - last > idle_exit:
            return
        time.sleep(0.1)


def main(argv=None):
    modes = ("direct", "driver", "sandbox", "launch")
    ap = argparse.ArgumentParser(prog="rsworld")
    ap.add_argument("mode", choices=list(modes))
    ap.add_argument("--pack", required=True)
    ap.add_argument("--state")
    ap.add_argument("--agent")
    ap.add_argument("--mailbox")
    ap.add_argument("--sandbox")
    ap.add_argument("--idle-exit", type=float)
    argv = list(sys.argv[1:] if argv is None else argv)
    # options come first; the first bare word after the mode starts the world command
    opts, i = [], 0
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts += argv[i:i + 2]
            i += 2
        elif argv[i] in modes and not set(modes) & set(opts):
            opts.append(argv[i])
            i += 1
        else:
            break
    a = ap.parse_args(opts)
    a.rest = argv[i:]
    if a.mode == "direct":
        if not a.rest:
            a.rest = ["help"]
        print(World(a.pack, a.state, a.agent).run(a.rest[0], a.rest[1:]))
    elif a.mode == "driver":
        serve(a.pack, a.state, a.mailbox, a.agent, a.idle_exit)
    elif a.mode == "launch":
        from .sandbox import IsolationUnavailable, launch_agent
        if not a.state or not a.sandbox or not a.rest:
            ap.error("launch needs --state, --sandbox and an agent command")
        try:
            proc = launch_agent(a.pack, a.state, a.sandbox, a.rest)
        except IsolationUnavailable as e:
            print(f"error: IsolationUnavailable: {e}", file=sys.stderr)
            raise SystemExit(2)
        if proc.stdout:
            print(proc.stdout, end="")
        raise SystemExit(proc.returncode)
    else:
        print(make_sandbox(Path(a.pack), Path(a.sandbox), a.agent))
        print("copy-only agent folder: not a security boundary. Launch the agent with "
              "`python -m rsworld.cli launch ...` or rsworld.sandbox.launch_agent().")


if __name__ == "__main__":
    main()
