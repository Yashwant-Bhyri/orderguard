"""Devin, working through a backlog round the clock. Free models only.

    python3 lab/devin/loop.py run [--workers 2]     # keeps going until lab/devin/STOP exists
    python3 lab/devin/loop.py status

How one task runs:
  1. Devin gets a fresh copy of its own trunk (never the repository) and one task from tasks/.
  2. Checks it cannot edit: only the files the task names changed; no existing test was removed or altered; its new tests fail on the old code
     and pass on the new; the core suites pass; no secrets. Tests run without network and without the home folder.
  3. A different free model reviews the change against the task. Problems go back to Devin, at most twice.
  4. What passes is merged into Devin's trunk, so work builds on work, and saved as inbox/<task>.patch.
     NOTHING here touches the repository: the lead reads each patch and applies it.
  5. When fewer than 3 tasks are waiting, Devin proposes new ones from GOALS.md.
"""
from __future__ import annotations

import ast
import difflib
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from lab.devin_work import free_models, redact  # noqa: E402
from lab.devin_work import run as devin  # noqa: E402

BASE = Path("/private/tmp/claude-501/devin")
TRUNK, WS, PY = BASE / "trunk", BASE / "ws", BASE / "py/bin/python3.12"
TASKS, INBOX, DONE = HERE / "tasks", HERE / "inbox", HERE / "done"
LOG = HERE / "progress.jsonl"
SUITES = ["python/tests/guard", "python/tests/mcp", "python/tests/autonomy", "python/tests/test_autonomy_pathways.py"]
# Benchmark of 2026-12-04 (devin_bench): more reasoning effort bought nothing on our tasks and cost 4 to 13 times the time.
CODER, REVIEWER = ["swe-2-1-medium", "swe-2-1-low"], ["swe-2-flash-medium", "swe-2-1-low", "swe-2-1-medium"]
MERGE, PICK, PLAN = threading.Lock(), threading.Lock(), threading.Lock()
PROTECTED = ["*/gate.py", "*/money.py", "*/_crypto.py", "*/certificate.py", "*/contract.py", "*/conftest.py", "*/__init__.py", "receiver/*", "pyproject.toml", "data/*", "results/*"]      # only the lead hands these out
SECRET = re.compile(r"sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|hf_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}")
taken: set[str] = set()

COMMON = f"""You are a senior engineer on OrderGuard: the system that lets AI agents manage money on someone's behalf, inside limits the owner signed.
You work alone and unattended, so decide, build, test and finish. You are in a copy of the code; only this folder is yours.

Run tests with:  PYTHONPATH=python PYTHONDONTWRITEBYTECODE=1 {PY} -m pytest -q -p no:cacheprovider <files>
Core suites that must stay green: {' '.join(SUITES)}

Rules, checked by a program after you finish:
- Change only the files the task names. Never remove or alter an existing test; add new ones.
- Every behaviour you add has a test that fails without your change.
- Python 3.12, only packages already installed. No network, no git, no real broker, paper trading only. No new dependencies.
- Follow the style of the code around you. Small, readable, no speculative options. Read the code that will call yours and accept exactly what it passes: no guessing at other
  field names, spellings or types. Most modules need under 150 lines. If it grows past that, you are solving problems nobody has. Money and limits fail closed: when unsure, hold.
- A model may tighten a decision, never loosen one. Nothing may be reported as done that the broker record does not show as done.
- Finish with a short summary: what changed, what you tested, and anything you could not do. Say so plainly if something is unfinished.
"""


def log(**k):
    with LOG.open("a") as f:
        f.write(json.dumps({"at": datetime.now().isoformat(timespec="seconds"), **k}) + "\n")
    print(" ".join(str(v) for v in k.values())[:300], flush=True)


def parse(p: Path) -> dict:
    """A task file: 'key: value' lines, a line with ---, then the brief."""
    head, _, body = p.read_text().partition("\n---\n")
    d = dict(x.split(":", 1) for x in head.splitlines() if ":" in x)
    d = {k.strip(): v.strip() for k, v in d.items()}
    return {"id": p.stem, "title": d.get("title", p.stem), "priority": int(d.get("priority", 5)), "files": d["files"].split(), "after": d.get("after", "").split(), "brief": body.strip()}


def waiting() -> list[dict]:
    out = []
    for p in TASKS.glob("*.md"):
        try:
            out.append(parse(p))
        except Exception as e:          # a malformed file must not stop the others
            log(event="bad-task-file", task=p.name, why=repr(e))
            p.rename(p.with_suffix(".bad"))
    return sorted(out, key=lambda t: (t["priority"], t["id"]))


def pick() -> dict | None:
    with PICK:
        ok = {p.stem for p in DONE.glob("*.md")}
        for t in waiting():
            if t["id"] not in taken and all(a in ok for a in t["after"]):
                taken.add(t["id"])
                return t
    return None


# ---- the checks ------------------------------------------------------------------------------------------------------

def sandboxed(cmd: list[str], cwd: Path, seconds: int = 400) -> tuple[int, str]:
    """Run code Devin wrote: no network, no home folder, writes only inside its own workspace."""
    tmp = BASE / "tmp" / cwd.name
    tmp.mkdir(parents=True, exist_ok=True)
    prof = f"""(version 1)(allow default)(deny network*)(deny file-read* (subpath "{Path.home()}"))(deny file-write*)
(allow file-write* (subpath "{cwd}") (subpath "{tmp}") (literal "/dev/null") (literal "/dev/tty") (literal "/dev/dtracehelper"))"""
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "python", "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(tmp), "TMPDIR": str(tmp), "LANG": "en_US.UTF-8"}
    try:
        r = subprocess.run(["/usr/bin/sandbox-exec", "-p", prof, *cmd], cwd=cwd, env=env, capture_output=True, text=True, timeout=seconds, stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout + r.stderr)[-5000:]
    except subprocess.TimeoutExpired:
        return 99, "timed out"


def pytest(ws: Path, *files: str) -> tuple[int, str]:
    return sandboxed([str(PY), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *files], ws)


SKIP = ("__pycache__", ".devin", ".pytest_cache", ".DS_Store", ".git", "var")


def snapshot(d: Path) -> dict[str, Path]:
    out = {}
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith("pytest-of-")]
        for f in files:
            if f not in SKIP and not f.endswith(".pyc"):
                p = Path(root) / f
                out[str(p.relative_to(d))] = p
    return out


def changed(ws: Path, base: Path) -> list[str]:
    a, b = snapshot(base), snapshot(ws)
    return sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or a[k].stat().st_size != b[k].stat().st_size or a[k].read_bytes() != b[k].read_bytes())


def tests_of(src: str) -> dict[str, str]:
    return {n.name: ast.dump(n) for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")}


def gate(ws: Path, base: Path, t: dict) -> tuple[list[str], list[str]]:
    """(problems, changed files). An empty problem list means it passed."""
    ch, bad = changed(ws, base), []
    if not ch:
        return ["Nothing was changed."], ch
    out = [c for c in ch if not any(fnmatch.fnmatch(c, g) for g in t["files"])]
    if out:
        bad.append(f"These files are outside the task and must be put back as they were: {', '.join(out[:8])}")
    links = [c for c in ch if (ws / c).is_symlink()]
    if links:
        bad.append(f"Links are not allowed: {', '.join(links)}")
        return bad, ch
    new_tests = []
    for c in ch:
        if "/tests/" in f"/{c}" and c.endswith(".py"):
            try:
                now = tests_of((ws / c).read_text()) if (ws / c).exists() else {}
                was = tests_of((base / c).read_text()) if (base / c).exists() else {}
            except SyntaxError as e:
                bad.append(f"{c} does not parse: {e}")
                continue
            gone = [n for n in was if now.get(n) != was[n]]
            if gone:
                bad.append(f"Existing tests were removed or altered in {c}: {', '.join(gone[:6])}. Put them back exactly.")
            if set(now) - set(was):
                new_tests.append(c)
    text = "".join((ws / c).read_text(errors="replace") for c in ch if (ws / c).exists())
    if SECRET.search(text) or str(Path.home()) in text:
        bad.append("The change contains something that looks like a key, or a home folder path.")
    if any(c.endswith(".py") and "/tests/" not in f"/{c}" for c in ch) and not new_tests:
        bad.append("No new tests were added.")
    if bad:
        return bad, ch
    if new_tests:
        rc, o = pytest(ws, *new_tests)
        if rc:
            bad.append("Your new tests fail:\n" + o[-2500:])
        elif any("/tests/" not in f"/{c}" for c in ch):            # the new tests must notice the old code
            old = BASE / "old" / ws.name
            shutil.rmtree(old, ignore_errors=True)
            clone(base, old)
            for c in new_tests:
                (old / c).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ws / c, old / c)
            rc, _ = pytest(old, *new_tests)
            shutil.rmtree(old, ignore_errors=True)
            if rc == 0:
                bad.append("Your new tests also pass on the old code, so they do not test the change.")
    rc, o = pytest(ws, *SUITES)
    if rc:
        bad.append("The core suites fail:\n" + o[-2500:])
    return bad, ch


def clone(a: Path, b: Path):
    b.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-Rc", str(a), str(b)], check=True)           # copy-on-write: instant, and takes no space


def patch(base: Path, ws: Path, ch: list[str]) -> str:
    out = []
    for c in ch:
        a = (base / c).read_text(errors="replace").splitlines(True) if (base / c).exists() else []
        b = (ws / c).read_text(errors="replace").splitlines(True) if (ws / c).exists() else []
        out += difflib.unified_diff(a, b, f"a/{c}" if a else "/dev/null", f"b/{c}" if b else "/dev/null")
    return "".join(x if x.endswith("\n") else x + "\n\\ No newline at end of file\n" for x in out)


def review(ws: Path, t: dict, diff: str, model: str) -> list[str] | None:
    """A different free model tries to break the change. It reads a copy, so it can't alter anything."""
    rv = WS / f"{ws.name}-review"
    shutil.rmtree(rv, ignore_errors=True)
    clone(ws, rv)
    shutil.rmtree(rv / ".devin", ignore_errors=True)
    (rv / "CHANGE.diff").write_text(diff)
    q = f"""Review a change to OrderGuard, which guards AI agents that manage money. The change is in CHANGE.diff and already applied here. Try hard to prove it wrong:
run code, try edge cases, read the callers. Change nothing except REVIEW.json. Report only real defects: wrong behaviour, a requirement not met, a way a limit could be loosened, a test that proves nothing.
Style is not a defect. An input the product's own callers can't produce is not a defect either: show the caller that produces it, or leave it out. Code that handles cases
nobody has IS a defect: name the lines to delete. Python: PYTHONPATH=python {PY}

## The task it had to do
{t['brief']}

Write REVIEW.json: {{"verdict": "ok" or "fix", "problems": ["each with the file, what input breaks it, and what happens"]}}"""
    r = devin(rv, q, model, 15)
    try:
        v = json.loads((rv / "REVIEW.json").read_text())
        out = [str(p) for p in v.get("problems", [])] if v.get("verdict") == "fix" else []
    except Exception:
        out = None
    shutil.rmtree(rv, ignore_errors=True)
    if out is None:
        log(event="review-missing", task=t["id"], model=model, rc=r["rc"])
    return out


# ---- the loop --------------------------------------------------------------------------------------------------------

def model_for(prefs: list[str]) -> str | None:
    ok = free_models()
    return next((m for m in prefs if m in ok), None)


def do(t: dict) -> str:
    ws, base = WS / t["id"], BASE / "base" / t["id"]
    resume = ws.exists() and base.exists() and bool(changed(ws, base))
    if not resume:
        for d in (ws, base):
            shutil.rmtree(d, ignore_errors=True)
            d.parent.mkdir(parents=True, exist_ok=True)
        with MERGE:
            clone(TRUNK, base)
        clone(base, ws)
    coder, reviewer = model_for(CODER), model_for(REVIEWER)
    if not coder or not reviewer:
        return "no-free-model"
    ask = f"{COMMON}\n## Task: {t['title']}\nFiles you may change or create: {' '.join(t['files'])}\n\n{t['brief']}"
    t0, notes, problems, ch = time.time(), "", ["not started"], []
    for attempt in range(3):
        r = {"rc": 0, "seconds": 99, "answer": "(resumed)"} if resume and attempt == 0 else devin(ws, ask, coder, 30)
        if r["rc"] != 0 and r["seconds"] < 30:
            log(event="devin-error", task=t["id"], rc=r["rc"], said=r["answer"][-200:])
            return "devin-error"
        notes = r["answer"]
        problems, ch = gate(ws, base, t)
        if not problems:
            problems, ok = None, free_models()
            for reviewer in [m for m in REVIEWER if m in ok and m != coder]:
                problems = review(ws, t, patch(base, ws, ch), reviewer)
                if problems is not None:
                    break
            if problems is None:
                reviewer, problems = "nobody (no reviewer answered): the lead must review this", []
            if problems and attempt == 2:
                break                   # the lead decides on what is left
        log(event="attempt", task=t["id"], n=attempt + 1, model=coder, problems=len(problems), first=(problems or ["passed"])[0][:160])
        if not problems:
            break
        ask = f"{COMMON}\n## Task: {t['title']}\nFiles you may change or create: {' '.join(t['files'])}\n\n{t['brief']}\n\n## Your earlier work is in this folder. These problems were found. Fix the real ones; if one is wrong, say why.\n- " + "\n- ".join(problems)[:8000]
    diff = patch(base, ws, ch)
    (INBOX / f"{t['id']}.patch").write_text(diff)
    merged = False
    if not problems:
        with MERGE:
            stale = [c for c in ch if not same(TRUNK / c, base / c)]
            if not stale:
                for c in ch:
                    (TRUNK / c).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(ws / c, TRUNK / c) if (ws / c).exists() else (TRUNK / c).unlink(missing_ok=True)
                merged = pytest(TRUNK, *SUITES)[0] == 0          # together with what others merged meanwhile
                if not merged:
                    for c in ch:
                        shutil.copy(base / c, TRUNK / c) if (base / c).exists() else (TRUNK / c).unlink(missing_ok=True)
        if not merged:
            shutil.rmtree(ws, ignore_errors=True)
            return "redo"               # another task changed the same file first: start again from the new trunk
    (INBOX / f"{t['id']}.md").write_text(f"# {t['title']}\n\n{'PASSED all checks and merged into Devin trunk' if merged else 'NOT PASSED: needs the lead'}\n\n"
                                         f"Model {coder}, reviewed by {reviewer}, {round((time.time() - t0) / 60)} min. Files: {', '.join(ch)}\n\n"
                                         + ("## Open problems\n- " + "\n- ".join(problems) + "\n\n" if problems else "") + f"## Devin's summary\n{redact(notes)[-2500:]}\n")
    return "merged" if merged else "needs-lead"


def same(a: Path, b: Path) -> bool:
    return a.exists() == b.exists() and (not a.exists() or a.read_bytes() == b.read_bytes())


def plan():
    """Devin writes its own next tasks, inside the goals the lead set."""
    ws = WS / "planner"
    shutil.rmtree(ws, ignore_errors=True)
    clone(TRUNK, ws)
    (ws / "NEW_TASKS").mkdir()
    shutil.copy(HERE / "GOALS.md", ws / "GOALS.md")
    have = "\n".join(f"- {p.stem}" for d in (TASKS, DONE) for p in d.glob("*.md"))
    ex = next(iter(sorted(DONE.glob("*.md"))), None)
    m = model_for(["swe-2-1-max", "swe-2-1-xhigh", *CODER])
    if not m:
        return
    devin(ws, f"""You plan the next work on OrderGuard. Read GOALS.md, then study the code for what most stands between it and those goals. Write up to 5 new task files in NEW_TASKS/, named
like p-short-name.md, each one a piece of work one engineer finishes in under an hour, with an outcome a test can prove. Do not change anything else. Do not repeat these:
{have}

Format exactly like this example (priority 1 is most urgent; files are the only paths the engineer may touch, always including a new test file; after lists task names it depends on):
{ex.read_text() if ex else 'title: ...'}""", m, 30)
    n = 0
    allowed = [x.strip("- `") for x in (HERE / "GOALS.md").read_text().split("## Paths Devin may touch")[-1].splitlines() if x.startswith("- ")]
    for p in sorted((ws / "NEW_TASKS").glob("*.md"))[:5]:
        try:
            t = parse(p)
        except Exception:
            continue
        name = re.sub(r"[^a-z0-9-]", "", p.stem.lower())[:50]
        if all(any(fnmatch.fnmatch(f, a) for a in allowed) and not any(fnmatch.fnmatch(f, x) for x in PROTECTED) for f in t["files"]) and not (TASKS / f"{name}.md").exists() and not (DONE / f"{name}.md").exists() and len(t["brief"]) > 150:
            shutil.copy(p, TASKS / f"{name}.md")
            n += 1
    log(event="planned", tasks=n, model=m)
    shutil.rmtree(ws, ignore_errors=True)


def worker(i: int):
    while not (HERE / "STOP").exists():
        t = None
        try:
            if len([t for t in waiting() if t["id"] not in taken]) < 3 and PLAN.acquire(blocking=False):
                try:
                    plan()
                finally:
                    PLAN.release()
            t = pick()
            if not t:
                time.sleep(120)
                continue
            log(event="start", task=t["id"], worker=i)
            r = do(t)
            log(event="end", task=t["id"], result=r)
            if r in ("merged", "needs-lead"):
                (TASKS / f"{t['id']}.md").rename((DONE if r == "merged" else INBOX) / (f"{t['id']}.md" if r == "merged" else f"{t['id']}.task"))
            else:
                taken.discard(t["id"])
                if r != "redo":
                    time.sleep(900)         # rate limit, outage, or the free period is over: wait, then try again
        except Exception as e:
            log(event="worker-error", worker=i, why=repr(e)[:300])
            taken.discard(t and t["id"])        # or no one would ever pick that task up again
            time.sleep(120)


def run(n: int):
    for d in (WS, INBOX, DONE, BASE / "base"):
        d.mkdir(parents=True, exist_ok=True)
    (HERE / "STOP").unlink(missing_ok=True)
    rc, o = pytest(TRUNK, *SUITES)
    if rc:
        raise SystemExit("the starting copy does not pass its own tests, so nothing was started:\n" + o[-1500:])
    ts = [threading.Thread(target=worker, args=(i,)) for i in range(n)]
    for x in ts:
        x.start()
        time.sleep(20)
    for x in ts:
        x.join()


def status():
    ev = [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []
    ends = [e for e in ev if e.get("event") == "end"]
    print(f"{sum(e['result'] == 'merged' for e in ends)} finished and checked, {sum(e['result'] == 'needs-lead' for e in ends)} need the lead, {len(waiting())} waiting")
    for e in ev[-12:]:
        print(" ", e["at"][5:16], *[str(v)[:110] for k, v in e.items() if k != "at"])


if __name__ == "__main__":
    run(int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2) if sys.argv[1] == "run" else status()
