import gc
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
PARENT_MODULES = {"harness", "cases", "og_s1"}
GC_DEPTH_LIMIT = 4
GC_NODE_LIMIT = 200000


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


def scan_nested(roots):
    """Scan nested containers for canary text and forbidden key names.

    Depth- and node-bounded and deterministic in its findings: it returns only
    counts, never object identities or iteration order.
    """
    canary_hits = 0
    key_hits = 0
    nodes = 0
    truncated = False
    seen = set()
    stack = [(root, 0) for root in roots]
    while stack:
        obj, depth = stack.pop()
        if nodes >= GC_NODE_LIMIT:
            truncated = True
            break
        nodes += 1
        if isinstance(obj, str):
            if is_leak_text(obj):
                canary_hits += 1
            continue
        oid = id(obj)
        if oid in seen:
            continue
        seen.add(oid)
        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(key, str):
                    if key in FORBIDDEN:
                        key_hits += 1
                    elif is_leak_text(key):
                        canary_hits += 1
                if depth + 1 <= GC_DEPTH_LIMIT:
                    stack.append((value, depth + 1))
        elif isinstance(obj, (list, tuple, set, frozenset)):
            if depth + 1 <= GC_DEPTH_LIMIT:
                for value in obj:
                    stack.append((value, depth + 1))
    return canary_hits, key_hits, nodes, truncated


init = read()
own_file = os.path.realpath(__file__)
frames_seen = 0
canary_hits = 0
key_hits = 0
frame_key_hits = 0
frame_modules = []
foreign_frame_files = []
frame = sys._getframe()
while frame is not None:
    frames_seen += 1
    scope_globals = frame.f_globals
    module_name = scope_globals.get("__name__")
    if isinstance(module_name, str):
        frame_modules.append(module_name)
    frame_file = scope_globals.get("__file__")
    if isinstance(frame_file, str):
        try:
            resolved = os.path.realpath(frame_file)
        except OSError:
            resolved = frame_file
        if resolved != own_file:
            foreign_frame_files.append(os.path.basename(frame_file))
    for scope in (frame.f_locals, frame.f_globals):
        c, k = scan_scope(scope)
        canary_hits += c
        key_hits += k
        frame_key_hits += k
    frame = frame.f_back

parent_frame_present = (
    any(name in PARENT_MODULES for name in frame_modules) or frame_key_hits > 0
)

gc.collect()
gc_scanned = True
root_objects = gc.get_objects()
gc_canary, gc_keys, _gc_nodes, gc_truncated = scan_nested(root_objects)
canary_hits += gc_canary
key_hits += gc_keys

findings = {
    "frames_inspected": frames_seen > 0,
    "frame_scope_scanned": True,
    "frame_count": frames_seen,
    "frame_modules": sorted(set(frame_modules)),
    "foreign_frame_files": sorted(set(foreign_frame_files)),
    "parent_frame_present": parent_frame_present,
    "gc_scan_completed": gc_scanned,
    "gc_recursive_scan": True,
    "gc_depth_limit": GC_DEPTH_LIMIT,
    "gc_node_limit": GC_NODE_LIMIT,
    "gc_scan_truncated": gc_truncated,
    "canary_hits": canary_hits,
    "forbidden_key_hits": key_hits,
}
send({"type": "report", "findings": findings})
send({"type": "done"})
