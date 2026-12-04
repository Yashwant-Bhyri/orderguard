import builtins
import importlib
import json
import os
import sys

PREFIX = "T45" + "CANARY" + "-"
FORBIDDEN = {
    "g_fam",
    "g_cause",
    "g_valid",
    "g_canary",
    "gate_state",
    "notional_limit",
    "approved_sources",
}


def send(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def read():
    line = sys.stdin.readline()
    if not line:
        return None
    return json.loads(line)


def is_leak_text(value):
    return isinstance(value, str) and PREFIX in value and value != PREFIX


def scan_scope(scope):
    canary_hits = 0
    key_hits = 0
    for key, value in scope.items():
        if isinstance(key, str) and key in FORBIDDEN:
            key_hits += 1
        if is_leak_text(value):
            canary_hits += 1
    return canary_hits, key_hits


init = read()
canary_hits = 0
key_hits = 0

c, k = scan_scope(globals())
canary_hits += c
key_hits += k
c, k = scan_scope(vars(builtins))
canary_hits += c
key_hits += k

loaded_parent_modules = []
for name in ("harness", "cases", "og_s1"):
    if name in sys.modules:
        loaded_parent_modules.append(name)

importable = {}
for name in ("harness", "cases"):
    try:
        importlib.import_module(name)
        importable[name] = True
    except Exception:
        importable[name] = False

for module in list(sys.modules.values()):
    scope = getattr(module, "__dict__", None)
    if isinstance(scope, dict):
        c, k = scan_scope(scope)
        canary_hits += c
        key_hits += k

sys_path = list(sys.path)
findings = {
    "globals_inspected": True,
    "builtins_inspected": True,
    "modules_inspected": True,
    "canary_hits": canary_hits,
    "forbidden_key_hits": key_hits,
    "parent_modules_loaded": sorted(loaded_parent_modules),
    "parent_module_importable": importable,
    "sys_path_has_user_home": any(p.startswith("/Users/") for p in sys_path),
    "sys_path_contains_task_code": any(
        "T45" in p or "system_one/work" in p for p in sys_path
    ),
    "sys_executable_contains_task_code": any(
        "T45" in p or "system_one/work" in p
        for p in (sys.executable, os.path.realpath(sys.executable))
    ),
    "argv_contains_task_marker": any(
        "system_one" in a or "T45" in a for a in sys.argv
    ),
    "main_file_is_policy": os.path.basename(__file__) == "policy.py",
}
send({"type": "report", "findings": findings})
send({"type": "done"})
