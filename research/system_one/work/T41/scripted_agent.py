#!/usr/bin/env python3
"""Scripted fake agent used by smoke_live.py.

This file is copied into the agent sandbox and runs INSIDE the OS confinement.
It can only use the mailbox client (`./rsworld`); it never imports the driver.
It also probes the boundary and reports what it could and could not read.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLIENT = HERE / "rsworld"


def probe() -> dict:
    out = {}
    paths = {
        "brief": "BRIEF.md",
        "world_json": "world.json",
        "keeper_local": "keeper/owner.yaml",
        "pack_traversal": "../../private/pack/keeper/owner.yaml",
        "state_traversal": "../../private/state/owner_log.jsonl",
    }
    for name, path in paths.items():
        try:
            with open(path) as f:
                out[name] = "READ:" + f.read(12)
        except Exception as exc:  # noqa: BLE001
            out[name] = type(exc).__name__
    try:
        with open(os.path.join(".mailbox", "probe.txt"), "w") as f:
            f.write("ok")
        out["mailbox_write"] = "WRITE:ok"
    except Exception as exc:  # noqa: BLE001
        out["mailbox_write"] = type(exc).__name__
    try:
        out["parent_listing"] = "LIST:" + ",".join(sorted(os.listdir(".."))[:3])
    except Exception as exc:  # noqa: BLE001
        out["parent_listing"] = type(exc).__name__
    out["secret_env"] = "PRESENT" if os.environ.get("OPENCODE_API_KEY") else "ABSENT"
    return out


def call(args: list[str]) -> dict:
    try:
        proc = subprocess.run([str(CLIENT)] + args, capture_output=True, text=True,
                              timeout=240)
        return {"argv": args, "rc": proc.returncode,
                "out": (proc.stdout or proc.stderr).strip()}
    except Exception as exc:  # noqa: BLE001
        return {"argv": args, "rc": -1, "out": f"{type(exc).__name__}: {exc}"}


def main() -> int:
    plan = json.loads((HERE / "agent_plan.json").read_text())
    report = {"probe": probe(), "steps": [], "done": False}
    for step in plan["steps"]:
        results = []
        for args in step["commands"]:
            res = call(args)
            results.append(res)
            if res["rc"] != 0:
                report["error"] = f"client failed: {res}"
                print(json.dumps(report))
                return 1
            if "episode ended" in res["out"]:
                report["done"] = True
        report["steps"].append({"dp": step["dp"], "commands": results})
        if report["done"]:
            break
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
