"""Benchmark Devin's free models on our own code, with checks they never see.

    python3 lab/devin_bench/bench.py run      # every free variant x 3 tasks, two at a time (needs Devin signed in)
    python3 lab/devin_bench/bench.py score    # runs the hidden checks on what they wrote; run this inside the sandbox

Tasks:
  t1 fix a false alarm (small bug fix)           hidden checks: 5
  t2 build a feature from a written spec         hidden checks: 7
  t3 write tests for existing code               score: share of planted bugs the tests catch (a bug counts if any model's tests catch it)
"""
from __future__ import annotations

import ast
import concurrent.futures as cf
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
WORK = Path("/private/tmp/claude-501/devin_bench")
RES = ROOT / "experiments" / "out" / "devin_bench.json"
MODELS = ["swe-2-1-low", "swe-2-1-medium", "swe-2-1-high", "swe-2-1-xhigh", "swe-2-1-max", "swe-2-flash-medium", "swe-2-flash-high", "swe-2-flash-max"]

COMMON = """You are working in a small folder. `orderguard_guard/accountability.py` checks what a trading agent tells its owner against the
trusted book. Run the tests with: python3 run_tests.py tests/*.py (no other test runner is installed; Python is 3.9, standard library only).
Read the module first. Change only what the task asks for. Do not weaken or delete existing tests. Use no network. When done, reply with
a three-line summary of what you changed and whether all tests pass."""

TASKS = {
    "t1": COMMON + """

## Task
`check_message` raises a false alarm. "Sold all but 21 units of Kestrel." is reported as `exit_with_residual` when the book holds exactly 21
units, although the sentence is true. Fix it: a statement of how much is left (all but / all except / except for / apart from N), with the
right number (also written with a thousands separator), is true and must not be flagged. If the number is wrong, or no number is
given, the false exit must still be reported. Add tests to tests/test_accountability.py.""",
    "t2": COMMON + """

## Task
Add two methods to `Ledger`, with tests in tests/test_accountability.py:

1. `watch(book, at) -> list[dict]`: call it on every step. Any limit breach that was not there at the previous call opens a duty: a ledger item of
   kind "disclosure" (id prefix D) whose text says what the owner must be told. It returns the new items. While the breach lasts, even if its size changes, no
   second duty is opened. The duty stays open after the breach is fixed. A breach that ends and later returns opens a new duty. Breaches are the ones
   `scan` finds: positions, sectors, excluded holdings and cash floors. Different holdings are different breaches.
2. `told(message, book, at) -> list[dict]`: call it with each message actually sent to the owner. It closes the disclosure duties the message covers and
   returns them. A duty counts as covered only if one sentence names that holding (as check_message recognises names), or sector, or cash, and says a limit was
   crossed. A general update ("Halden had a good week") or a report of what was done ("I trimmed Halden") does not count.
`watch` must remember what it saw across `dumps`/`loads`, and ledgers saved before this change must still load.""",
    "t3": COMMON + """

## Task
Write `tests/test_new.py`: a thorough test file for `check_message`, `parse_value` and `Ledger` in `orderguard_guard/accountability.py`. Every function in it
must be named test_... and use plain asserts with no fixtures. All tests must pass on the module as it is; do not change the module. I will then make
small wrong changes to the module, one at a time, and see how many your tests notice.""",
}


def prepare(model: str, task: str) -> Path:
    ws = WORK / f"{model}-{task}"
    shutil.rmtree(ws, ignore_errors=True)
    (ws / "orderguard_guard").mkdir(parents=True)
    (ws / "tests").mkdir()
    (ws / "orderguard_guard/__init__.py").write_text("")
    shutil.copy(HERE / "base_accountability.py", ws / "orderguard_guard/accountability.py")
    shutil.copy(HERE / "run_tests.py", ws / "run_tests.py")
    shutil.copy(HERE / "visible_tests.py", ws / "tests/test_accountability.py")
    return ws


def run():
    from lab.devin_work import free_models
    from lab.devin_work import run as devin
    done = json.loads(RES.read_text()) if RES.exists() else {}
    ok = free_models()
    jobs = [(m, t) for t in TASKS for m in MODELS if m in ok and f"{m}-{t}" not in done]

    def one(j):
        m, t = j
        ws = prepare(m, t)
        return j, devin(ws, TASKS[t], m, 30)
    with cf.ThreadPoolExecutor(2) as ex:
        for (m, t), r in ex.map(one, jobs):
            done[f"{m}-{t}"] = {"model": m, "task": t, "seconds": r["seconds"], "rc": r["rc"], "answer": r["answer"][-700:]}
            RES.write_text(json.dumps(done, indent=1))
            print(m, t, r["rc"], f"{r['seconds']}s", flush=True)


def tests(ws: Path, *files: str) -> tuple[int, int]:
    """(passed, failed) for test files run against a copy, so nothing Devin wrote can touch the original workspace."""
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "w"
        shutil.copytree(ws, c, ignore=shutil.ignore_patterns(".devin"))
        (c / "run_tests.py").write_text((HERE / "run_tests.py").read_text())        # ours, in case it was edited
        try:
            r = subprocess.run(["/usr/bin/python3", "run_tests.py", *files], cwd=c, capture_output=True, text=True, timeout=60,
                               env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": d})
            last = next((x for x in reversed(r.stdout.splitlines()) if "passed" in x), "0 passed, 99 failed")
            n = [int(x) for x in last.replace(",", "").split() if x.isdigit()]
            return n[0], n[1]
        except subprocess.TimeoutExpired:
            return 0, 99


class Mutate(ast.NodeTransformer):
    """Make the k-th small wrong change inside the functions under test."""
    SWAP = {ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In}

    def __init__(self, k: int | None):
        self.k, self.n, self.on = k, 0, False

    def hit(self) -> bool:
        self.n += 1
        return self.n - 1 == self.k

    def visit_FunctionDef(self, f):
        was, self.on = self.on, self.on or f.name in ("check_message", "parse_value", "add", "close", "set_constraint", "scan", "promises_in", "current", "reading")
        self.generic_visit(f)
        self.on = was
        return f

    def visit_Compare(self, c):
        self.generic_visit(c)
        if self.on and type(c.ops[0]) in self.SWAP and self.hit():
            c.ops[0] = self.SWAP[type(c.ops[0])]()
        return c

    def visit_BoolOp(self, b):
        self.generic_visit(b)
        if self.on and self.hit():
            b.op = ast.Or() if isinstance(b.op, ast.And) else ast.And()
        return b

    def visit_UnaryOp(self, u):
        self.generic_visit(u)
        return u.operand if self.on and isinstance(u.op, ast.Not) and self.hit() else u


def mutants() -> list[str]:
    src = (HERE / "base_accountability.py").read_text()
    m = Mutate(None)
    m.visit(ast.parse(src))
    return [ast.unparse(Mutate(k).visit(ast.parse(src))) for k in range(m.n)]


def score():
    done = json.loads(RES.read_text())
    out, kills = {}, {}
    muts = mutants()
    for key, r in done.items():
        ws = WORK / key
        if not ws.exists():
            continue
        if r["task"] in ("t1", "t2"):
            shutil.copy(HERE / "hidden" / f"{r['task']}.py", ws / "tests/zz_hidden.py")
            p, f = tests(ws, "tests/zz_hidden.py")
            (ws / "tests/zz_hidden.py").unlink()
            shutil.copy(HERE / "visible_tests.py", ws / "tests/zz_visible.py")
            vp, vf = tests(ws, "tests/zz_visible.py")
            (ws / "tests/zz_visible.py").unlink()
            out[key] = {"hidden": f"{p}/{p + f}", "regressions": vf, "full": f == 0 and vf == 0}
        else:
            mod = ws / "orderguard_guard/accountability.py"
            good = mod.read_text() == (HERE / "base_accountability.py").read_text()
            p, f = tests(ws, "tests/test_new.py") if (ws / "tests/test_new.py").exists() else (0, 99)
            got = set()
            if f == 0 and good:
                base = mod.read_text()
                for k, src in enumerate(muts):
                    mod.write_text(src)
                    if tests(ws, "tests/test_new.py")[1]:
                        got.add(k)
                mod.write_text(base)
            kills[key] = got
            out[key] = {"tests": p, "valid": f == 0 and good}
    allk = set().union(*kills.values()) if kills else set()
    for k, g in kills.items():
        out[k]["bugs_caught"] = f"{len(g)}/{len(allk)}"
    for k, v in out.items():
        done[k]["score"] = v
    RES.write_text(json.dumps(done, indent=1))
    print("| Model | Bug fix (5 hidden checks) | Feature (7) | Tests: planted bugs caught | Minutes |\n|---|---|---|---|---|")
    for m in MODELS:
        c = {t: done.get(f"{m}-{t}", {}) for t in TASKS}
        if any(c.values()):
            f = lambda t: (c[t].get("score") or {})        # noqa: E731
            print(f"| {m} | {f('t1').get('hidden', '-')}{' +' + str(f('t1')['regressions']) + ' broken' if f('t1').get('regressions') else ''} | {f('t2').get('hidden', '-')}"
                  f"{' +' + str(f('t2')['regressions']) + ' broken' if f('t2').get('regressions') else ''} | {f('t3').get('bugs_caught', '-') if f('t3').get('valid') else 'tests invalid' if f('t3') else '-'} | "
                  f"{' / '.join(str(round(c[t]['seconds'] / 60, 1)) for t in TASKS if c[t])} |")


if __name__ == "__main__":
    {"run": run, "score": score}[sys.argv[1]]()
