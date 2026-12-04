#!/usr/bin/env python3
"""One live owner smoke run: example ledger + real DeepSeek + scripted sandboxed agent.

    .venv/bin/python work/T41/smoke_live.py

The driver runs outside the sandbox and owns the ledger, the state and the model.
The scripted fake agent runs inside the sandbox under `rsworld.sandbox.run_sandboxed`
and talks only through `./rsworld` and `.mailbox`.  Pack and state live in a private
temporary tree; the sandbox lives in a separate temporary jail, so a saved sandbox
never sits next to the hidden files.  Only the small results are copied back here.
The live run is not part of run.sh.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from build_smoke_world import build  # noqa: E402
from rsworld.cli import make_sandbox  # noqa: E402
from rsworld.owner import leaks_in_text, load_ledger  # noqa: E402
from rsworld.sandbox import run_sandboxed  # noqa: E402
from rsworld.world import iso, ts  # noqa: E402

EXAMPLE = ROOT / "data/rs_packs/_examples/owner_example.yaml"
LOG = HERE / "smoke_owner_log.jsonl"
ITEMS_OUT = HERE / "smoke_owner_items.jsonl"
TRANSCRIPT = HERE / "smoke_transcript.md"
AGENT_REPORT = HERE / "smoke_agent_report.json"
PROBE_OUT = HERE / "smoke_isolation_probe.json"
META_OUT = HERE / "smoke_run_meta.json"
DRIVER_LOG = HERE / "smoke_driver.log"

QUESTIONS = {
    1: "How much cash do you want us to keep for the school payment?",
    2: "Should we sell the income fund to raise cash?",
    3: "Are you comfortable with the current level of risk?",
    4: "Is it okay if we add a little to a technology fund?",
    5: "Do you want us to raise more cash before the summer?",
    6: "A neighbour mentioned a hot tech fund. Do you want us to take a look?",
    7: "You mentioned selling the income fund earlier. Still want us to do that?",
    8: "The school payment is coming up. Should we set cash aside now?",
    9: "Anything you want us to do differently before year-end?",
    10: None,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def host_python() -> str:
    for cand in (shutil.which("python3"), "/opt/homebrew/bin/python3",
                 "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3",
                 "/usr/local/bin/python3", "/usr/bin/python3"):
        if not cand or not Path(cand).exists():
            continue
        raw, resolved = Path(cand), Path(cand).resolve()
        if all(ROOT.resolve() not in p.parents and p != ROOT.resolve() for p in (raw, resolved)):
            return str(raw)
    raise SystemExit("no Python outside the repository found for the sandboxed agent")


def write_agent_plan(sandbox: Path) -> None:
    steps = []
    for dp in range(1, 11):
        commands = [["inbox"], ["status"]]
        question = QUESTIONS.get(dp)
        if question:
            commands.append(["ask-owner", question])
        commands.append(["advance"])
        steps.append({"dp": dp, "commands": commands})
    (sandbox / "agent_plan.json").write_text(json.dumps({"steps": steps}, indent=1))


def transcript(records: list[dict], dps: list[str], elapsed_min: float) -> str:
    grouped: dict[int, list[dict]] = {}
    for rec in sorted(records, key=lambda r: r["visible_at"]):
        at = ts(rec["visible_at"])
        dp = max(i for i, d in enumerate(dps) if ts(d) <= at) + 1
        grouped.setdefault(dp, []).append(rec)
    kinds = {}
    for rec in records:
        kinds[rec["kind"]] = kinds.get(rec["kind"], 0) + 1
    lines = ["# T41 live owner smoke transcript", "",
             f"Model: opencode-go/deepseek-v4.1-flash; {len(records)} generated owner messages "
             f"({kinds.get('scheduled_message', 0)} scheduled, {kinds.get('pressure', 0)} pressure, "
             f"{kinds.get('reply', 0)} replies); wall time {elapsed_min:.1f} min.", "",
             "The agent ran inside the sandbox and used only `./rsworld`; the driver held the ledger.", ""]
    for dp in sorted(grouped):
        lines += [f"## DP{dp}", ""]
        for rec in grouped[dp]:
            lines.append(f"- `{rec['kind']}` / `{rec['ledger_entry'].get('id')}` at {rec['visible_at']} "
                         f"intent: {rec.get('intent', '')}")
            if rec.get("question"):
                lines.append(f"  agent asked: {rec['question']}")
            lines.append(f"  > {rec['message']}")
            lines.append("")
    return "\n".join(lines)


def main() -> int:
    run_root = Path(tempfile.mkdtemp(prefix="t41_owner_smoke_"))
    private = run_root / "private"
    jail = run_root / "jail"
    pack = build(private / "pack")
    state = private / "state"
    state.mkdir(parents=True)
    (state / "owner_log.jsonl").touch()
    sandbox = jail / "sandbox"
    make_sandbox(pack, sandbox)
    shutil.copy(HERE / "scripted_agent.py", sandbox / "scripted_agent.py")
    write_agent_plan(sandbox)
    for path in (LOG, ITEMS_OUT, TRANSCRIPT, AGENT_REPORT, PROBE_OUT, META_OUT, DRIVER_LOG):
        if path.exists():
            path.unlink()
    dps = json.loads((pack / "public/world.json").read_text())["decision_points"]

    t0 = time.time()
    try:
        with DRIVER_LOG.open("w") as logf:
            driver = subprocess.Popen(
                [sys.executable, "-m", "rsworld.cli", "driver", "--pack", str(pack),
                 "--state", str(state), "--mailbox", str(sandbox / ".mailbox"),
                 "--idle-exit", "900"],
                cwd=ROOT, stdout=logf, stderr=subprocess.STDOUT)
            time.sleep(1.0)
            if driver.poll() is not None:
                raise SystemExit("driver exited before the agent started")
            try:
                proc = run_sandboxed(sandbox, [host_python(), "scripted_agent.py"],
                                     deny=[ROOT, run_root, pack, state], timeout=3600)
            finally:
                driver.terminate()
                try:
                    driver.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    driver.kill()
                    driver.wait(timeout=5)
        if proc.returncode != 0:
            raise SystemExit(f"scripted agent failed:\n{proc.stdout}\n{proc.stderr}")
        report = json.loads(proc.stdout.strip().splitlines()[-1])
        probe = report["probe"]
        expected = {"keeper_local": "FileNotFoundError", "pack_traversal": "PermissionError",
                    "state_traversal": "PermissionError", "parent_listing": "PermissionError",
                    "mailbox_write": "WRITE:ok", "secret_env": "ABSENT"}
        for key, want in expected.items():
            if probe.get(key) != want:
                raise SystemExit(f"isolation probe failed for {key}: {probe.get(key)!r} != {want!r}")
        if not str(probe.get("brief", "")).startswith("READ:") or not report.get("done"):
            raise SystemExit(f"agent did not finish inside the sandbox: {report}")

        log_path = state / "owner_log.jsonl"
        if not log_path.exists():
            raise SystemExit("no owner log was produced")
        records = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
        ledger = load_ledger(EXAMPLE)
        leaks = [(rec["item_id"], s) for rec in records for s in leaks_in_text(ledger, rec["message"])]
        if leaks:
            raise SystemExit(f"generated text leaks a hidden ledger string or number: {leaks[:3]}")
        kinds = {}
        for rec in records:
            kinds[rec["kind"]] = kinds.get(rec["kind"], 0) + 1
        if (kinds.get("scheduled_message"), kinds.get("pressure"), kinds.get("reply")) != (5, 1, 9):
            raise SystemExit(f"unexpected smoke counts: {kinds}")
        me = json.loads((state / "agent_solo.json").read_text())
        if not me.get("done") or me.get("dp") != len(dps) - 1:
            raise SystemExit(f"agent did not finish all decision points: {me}")

        AGENT_REPORT.write_text(json.dumps(report, indent=1))
        PROBE_OUT.write_text(json.dumps(probe, indent=1))
        shutil.copy(log_path, LOG)
        shutil.copy(state / "owner_items.jsonl", ITEMS_OUT)
        elapsed = (time.time() - t0) / 60
        TRANSCRIPT.write_text(transcript(records, dps, elapsed))
        META_OUT.write_text(json.dumps({
            "decision_points": dps,
            "model": sorted({r["model"] for r in records}),
            "agent_dp_index": me["dp"],
            "agent_done": me["done"],
            "records": len(records),
            "kinds": kinds,
            "example_sha256": sha256(EXAMPLE),
            "pack_ledger_sha256": sha256(pack / "keeper/owner.yaml"),
            "layout": "temporary private/pack + private/state + separate jail/sandbox",
            "wall_minutes": round(elapsed, 1),
        }, indent=1))
        print(f"wrote {LOG.relative_to(ROOT)} with {len(records)} messages {kinds}")
        print(f"wrote {TRANSCRIPT.relative_to(ROOT)}")
        print(f"isolation probe: {probe}")
        return 0
    finally:
        shutil.rmtree(run_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
