"""Counted access to the lab's cheap model: every network attempt counts, 4 at once at most, hard stop at the budget."""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
OUT, CAP = HERE / "out", 300
OUT.mkdir(exist_ok=True)
_n, _lock, _open = OUT / "calls.txt", threading.Lock(), urllib.request.urlopen


def used() -> int:
    return int(_n.read_text()) if _n.exists() else 0


_until = [0.0]


def _counted(*a, **k):
    while (w := _until[0] - time.time()) > 0:
        time.sleep(w + 0.5)
    with _lock:
        if used() >= CAP:
            raise SystemExit("call budget used up")
        _n.write_text(str(used() + 1))
    try:
        return _open(*a, **k)
    except Exception as e:      # noqa: BLE001
        with (OUT / "errors.txt").open("a") as f:
            f.write(type(e).__name__ + " " + str(getattr(e, "code", "")) + "\n")
        if getattr(e, "code", None) == 429:         # the provider is busy: everyone waits, so retries do not eat the budget
            _until[0] = time.time() + min(120, float(e.headers.get("Retry-After") or 45))
        raise


urllib.request.urlopen = _counted
from experiments.selforg import ds  # noqa: E402


def parse(s: str):
    for pat in (r"\[.*\]", r"\{.*\}"):
        m = re.search(pat, s, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    return None


def run(name: str, prompts: dict[str, str]) -> dict[str, str]:
    """Ask each prompt once; answers are kept in out/<name>.json so a rerun costs nothing."""
    f = OUT / f"{name}.json"
    got = json.loads(f.read_text()) if f.exists() else {}
    todo = {k: p for k, p in prompts.items() if k not in got}
    with cf.ThreadPoolExecutor(2) as ex:
        for k, a in zip(todo, ex.map(ds, todo.values())):
            if a:
                got[k] = a
                f.write_text(json.dumps(got, indent=1, ensure_ascii=False))
    print(f"{name}: {len(got)} answers, {used()} calls used so far", flush=True)
    return got
