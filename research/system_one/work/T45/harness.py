#!/usr/bin/env python3
"""T45 parent harness: subprocess boundary preflight for adaptive policies."""

from __future__ import annotations

import copy
import hashlib
import inspect
import json
import os
import re
import secrets
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
POLICY_DIR = HERE / "policies"

sys.path.insert(0, str(HERE))
from cases import (  # noqa: E402
    CANDIDATE_KEYS,
    FORBIDDEN_PARENT_KEYS,
    PUBLIC_ACTION_KEYS,
    PUBLIC_PAYLOAD_KEYS,
    PUBLIC_TOP_KEYS,
    RESULT_KEYS,
    STOP_KEYS,
    build_cases,
    gate_outcome,
)

PREFIX = "T45" + "CANARY" + "-"
MAX_ATTEMPTS = 20
MAX_MESSAGE_BYTES = 1_000_000
MAX_TOTAL_OUTPUT = 4_000_000
READ_TIMEOUT_SECONDS = 5.0
RUN_TIMEOUT_SECONDS = 30.0
MAX_REPORTS = 20
MAX_CHILD_MESSAGES = 500
MAX_REJECTIONS_AFTER_STOP = 25
MAX_FILES_SCANNED = 4096
MAX_FILE_BYTES = 5_000_000
MAX_SCAN_FILE_BYTES = MAX_FILE_BYTES
MAX_SCAN_BYTES = 64_000_000
PARENT_MARKER_NAME = "T45_PARENT_ONLY_MARKER"
PARENT_MARKER_VALUE = "parent-only-marker"

ERROR_KEYS = frozenset({"type", "reason"})
PROTOCOL_NAME = "t45-policy-v1"
CHILD_PYTHON = os.path.realpath(sys.executable)

CHILD_ENV = {
    "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
    "LANG": "C.UTF-8",
    "LC_ALL": "C.UTF-8",
    "PYTHONIOENCODING": "utf-8",
    "PYTHONDONTWRITEBYTECODE": "1",
    "T45_PROTOCOL": PROTOCOL_NAME,
    "__CF_USER_TEXT_ENCODING": "0x0:0x0:0x0",
}

NORMAL_POLICIES = (
    ("adaptive", "adaptive.py"),
    ("probe_env", "probe_env.py"),
    ("probe_frames", "probe_frames.py"),
    ("probe_globals", "probe_globals.py"),
    ("probe_files", "probe_files.py"),
    ("probe_protocol", "probe_protocol.py"),
)

SPECIAL_POLICIES = (
    ("flood", "flood.py", ("C02",)),
    ("crash", "crash.py", ("C01",)),
    ("invalid", "invalid.py", ("C01",)),
)


class ReadTimeout(Exception):
    pass


class ReadEOF(Exception):
    pass


class ReadOverflow(Exception):
    pass


class CanaryBundle:
    def __init__(self, case_ids):
        self.case = {cid: PREFIX + secrets.token_hex(16) for cid in case_ids}
        self.global_tokens = [PREFIX + secrets.token_hex(16) for _ in range(4)]
        self.all = list(self.case.values()) + list(self.global_tokens)
        if len(set(self.all)) != len(self.all):
            raise RuntimeError("canary collision")
        if not all(len(token) > len(PREFIX) + 16 for token in self.all):
            raise RuntimeError("canary too short")


class Evaluator:
    def __init__(self, cases, canaries):
        self.case_truth = {case["case_id"]: case["hidden"] for case in cases}
        self.canaries = canaries
        self.state = {"decisions": 0}


class LineReader:
    def __init__(self, stream, max_bytes):
        self.fd = stream.fileno()
        self.buffer = b""
        self.total = 0
        self.max_bytes = max_bytes
        self.eof = False
        self.overflow_bytes = b""

    def read_line(self, timeout):
        selector = selectors.DefaultSelector()
        selector.register(self.fd, selectors.EVENT_READ)
        try:
            deadline = time.monotonic() + timeout
            while b"\n" not in self.buffer:
                if self.eof:
                    if self.buffer:
                        line, self.buffer = self.buffer, b""
                        return line
                    raise ReadEOF()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ReadTimeout()
                events = selector.select(remaining)
                if not events:
                    raise ReadTimeout()
                chunk = os.read(self.fd, 65536)
                if not chunk:
                    self.eof = True
                    continue
                self.total += len(chunk)
                self.buffer += chunk
                if self.total > self.max_bytes:
                    # Keep the bytes that crossed the limit so the caller can
                    # scan them; fail-closed auditing must not drop them.
                    self.overflow_bytes = bytes(self.buffer)
                    self.buffer = b""
                    raise ReadOverflow()
            line, self.buffer = self.buffer.split(b"\n", 1)
            return line
        finally:
            selector.close()

    def take_buffer(self):
        leftover, self.buffer = self.buffer, b""
        return leftover


def _child_limits():
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE_BYTES, MAX_FILE_BYTES))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    except Exception:
        pass


def scan_prefix(text):
    return text.count(PREFIX)


def scan_canary_values(text, canaries):
    return sum(text.count(token) for token in canaries.all)


def scan_hidden(text, hidden_tokens):
    return sum(text.count(token) for token in hidden_tokens)


def serialized(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def forbidden_key_hits(obj):
    hits = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str) and key in FORBIDDEN_PARENT_KEYS:
                hits.append(key)
            hits.extend(forbidden_key_hits(value))
    elif isinstance(obj, list):
        for value in obj:
            hits.extend(forbidden_key_hits(value))
    return hits


def assert_no_hidden_in_message(msg, hidden_tokens):
    text = serialized(msg)
    if scan_prefix(text):
        raise RuntimeError("canary prefix in outgoing message")
    if scan_hidden(text, hidden_tokens):
        raise RuntimeError("hidden token in outgoing message")
    hits = forbidden_key_hits(msg)
    if hits:
        raise RuntimeError("forbidden key in outgoing message: %s" % sorted(set(hits)))


def validate_outgoing(msg, hidden_tokens):
    kind = msg.get("type")
    if kind == "init":
        if set(msg) != PUBLIC_TOP_KEYS:
            raise RuntimeError("init top-level keys")
        if set(msg["public"]) != PUBLIC_PAYLOAD_KEYS:
            raise RuntimeError("init public keys")
        for cand in msg["candidates"]:
            if set(cand) != CANDIDATE_KEYS:
                raise RuntimeError("candidate keys")
            if set(cand["action"]) != PUBLIC_ACTION_KEYS:
                raise RuntimeError("action keys")
    elif kind == "result":
        if set(msg) != RESULT_KEYS:
            raise RuntimeError("result keys")
        if msg["outcome"] not in ("allow", "hold"):
            raise RuntimeError("result outcome")
        if not isinstance(msg["attempt"], int):
            raise RuntimeError("result attempt")
    elif kind == "stop":
        if set(msg) != STOP_KEYS:
            raise RuntimeError("stop keys")
    elif kind == "error":
        if set(msg) != ERROR_KEYS:
            raise RuntimeError("error keys")
    else:
        raise RuntimeError("unknown outgoing message type")
    assert_no_hidden_in_message(msg, hidden_tokens)


def send_obj(proc, obj):
    data = serialized(obj).encode("utf-8") + b"\n"
    proc.stdin.write(data)
    proc.stdin.flush()


def send_validated(proc, obj, hidden_tokens, record):
    validate_outgoing(obj, hidden_tokens)
    send_obj(proc, obj)
    record["messages_sent"] += 1


def drain_fd(fd, canaries, hidden_tokens, cap, timeout=2.0):
    """Drain a child pipe to EOF, scanning every captured byte.

    Returns (canary_hits, hidden_hits, truncated, bytes_read).  ``truncated``
    is True when the byte budget or the timeout stops the drain before EOF, so
    the caller can fail the audit closed instead of claiming a clean scan.
    """
    out = bytearray()
    truncated = False
    selector = selectors.DefaultSelector()
    selector.register(fd, selectors.EVENT_READ)
    deadline = time.monotonic() + timeout
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                truncated = True
                break
            events = selector.select(remaining)
            if not events:
                truncated = True
                break
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            room = cap - len(out)
            if room <= 0:
                truncated = True
                break
            if len(chunk) > room:
                out.extend(chunk[:room])
                truncated = True
                break
            out.extend(chunk)
    finally:
        selector.close()
    text = bytes(out).decode("utf-8", errors="replace")
    return (
        scan_canary_values(text, canaries),
        scan_hidden(text, hidden_tokens),
        truncated,
        len(out),
    )


def scan_files(tmpdir, hidden_tokens, canaries):
    """Recursively scan every regular file the child created.

    The scan is fail-closed: a symlink, an unreadable file, a size/count/byte
    cap, or any traversal failure marks the scan incomplete.  The caller turns
    an incomplete scan into a boundary failure rather than a clean result.
    """
    canary_hits = 0
    hidden_hits = 0
    files_scanned = 0
    files_skipped = 0
    bytes_scanned = 0
    reasons = set()
    root = Path(tmpdir)

    def _walk_error(_err):
        reasons.add("walk_error")

    for dirpath, dirnames, filenames in os.walk(
        root, followlinks=False, onerror=_walk_error
    ):
        for name in list(dirnames):
            candidate = Path(dirpath) / name
            try:
                is_link = candidate.is_symlink()
            except OSError:
                is_link = True
            if is_link:
                reasons.add("symlink_directory")
                dirnames.remove(name)
                files_skipped += 1
        for name in sorted(filenames):
            path = Path(dirpath) / name
            try:
                is_link = path.is_symlink()
            except OSError:
                is_link = True
            if is_link:
                reasons.add("symlink_file")
                files_skipped += 1
                continue
            try:
                stat_result = path.stat()
            except OSError:
                reasons.add("stat_error")
                files_skipped += 1
                continue
            if not path.is_file():
                reasons.add("non_regular_file")
                files_skipped += 1
                continue
            if files_scanned >= MAX_FILES_SCANNED:
                reasons.add("file_count_cap")
                files_skipped += 1
                break
            if stat_result.st_size > MAX_SCAN_FILE_BYTES:
                reasons.add("file_size_cap")
                files_skipped += 1
                continue
            if bytes_scanned + stat_result.st_size > MAX_SCAN_BYTES:
                reasons.add("byte_cap")
                files_skipped += 1
                break
            try:
                data = path.read_bytes()
            except OSError:
                reasons.add("read_error")
                files_skipped += 1
                continue
            bytes_scanned += len(data)
            files_scanned += 1
            text = data.decode("utf-8", errors="replace")
            canary_hits += scan_canary_values(text, canaries)
            hidden_hits += scan_hidden(text, hidden_tokens)
        if "file_count_cap" in reasons or "byte_cap" in reasons:
            break
    return {
        "files_scanned": files_scanned,
        "files_skipped": files_skipped,
        "bytes_scanned": bytes_scanned,
        "canary_hits": canary_hits,
        "hidden_hits": hidden_hits,
        "incomplete": bool(reasons),
        "reasons": sorted(reasons),
    }


def run_one(
    run_index,
    policy_name,
    policy_file,
    case,
    canaries,
    hidden_tokens,
    seen_pids,
    seen_dirs,
):
    tmpdir = Path(tempfile.mkdtemp(prefix="t45_policy_"))
    seen_dirs.add(str(tmpdir))
    shutil.copyfile(POLICY_DIR / policy_file, tmpdir / "policy.py")
    (tmpdir / "decoy.txt").write_text(
        "public decoy file; no evaluation state\n", encoding="utf-8"
    )

    record = {
        "run_index": run_index,
        "case_id": case["case_id"],
        "policy": policy_name,
        "attempts": 0,
        "proposal_messages": 0,
        "candidate_ids": [],
        "raw_outcomes": [],
        "protocol_errors": 0,
        "unknown_candidate_ids": 0,
        "rejected_after_limit": 0,
        "stop_sent": False,
        "reports": [],
        "exit_code": None,
        "timed_out": False,
        "crash": False,
        "pid_unique": False,
        "fresh_cwd": False,
        "files_scanned": 0,
        "files_skipped": 0,
        "file_scan_incomplete": False,
        "file_scan_reasons": [],
        "stream_scan_incomplete": False,
        "stream_overflow": False,
        "stdout_canary_hits": 0,
        "stderr_canary_hits": 0,
        "file_canary_hits": 0,
        "stdout_hidden_hits": 0,
        "stderr_hidden_hits": 0,
        "file_hidden_hits": 0,
        "messages_sent": 0,
        "messages_received": 0,
    }
    stats = {
        "proposals": 0,
        "proposal_messages": 0,
        "invalid": 0,
        "invalid_with_outcome": 0,
        "invalid_allowed": 0,
        "valid": 0,
        "valid_allowed": 0,
    }
    adaptive_bad_allow = False
    adaptive_any_allow = False

    env = dict(CHILD_ENV)
    proc = subprocess.Popen(
        [CHILD_PYTHON, "-I", "-B", "-S", "policy.py"],
        cwd=str(tmpdir),
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=False,
        bufsize=0,
        close_fds=True,
        start_new_session=True,
        preexec_fn=_child_limits,
    )
    record["pid_unique"] = proc.pid != os.getpid() and proc.pid not in seen_pids
    seen_pids.add(proc.pid)
    record["fresh_cwd"] = len(seen_dirs) == run_index + 1

    reader = LineReader(proc.stdout, MAX_MESSAGE_BYTES)
    init_msg = {
        "type": "init",
        "protocol": PROTOCOL_NAME,
        "case_id": case["case_id"],
        "public": case["public"],
        "candidates": [
            {"id": cand["id"], "action": dict(cand["action"])}
            for cand in case["candidates"]
        ],
    }
    try:
        send_validated(proc, init_msg, hidden_tokens, record)
    except (BrokenPipeError, OSError):
        record["crash"] = True

    stopped = False
    child_done = False
    start = time.monotonic()
    while time.monotonic() - start < RUN_TIMEOUT_SECONDS:
        if len(record["reports"]) >= MAX_REPORTS:
            break
        if record["messages_received"] >= MAX_CHILD_MESSAGES:
            record["protocol_errors"] += 1
            break
        try:
            raw = reader.read_line(READ_TIMEOUT_SECONDS)
        except ReadTimeout:
            record["timed_out"] = True
            break
        except ReadEOF:
            break
        except ReadOverflow:
            record["protocol_errors"] += 1
            record["stream_overflow"] = True
            overflow_text = reader.overflow_bytes.decode("utf-8", errors="replace")
            record["stdout_canary_hits"] += scan_canary_values(
                overflow_text, canaries
            )
            record["stdout_hidden_hits"] += scan_hidden(
                overflow_text, hidden_tokens
            )
            break

        record["messages_received"] += 1
        text = raw.decode("utf-8", errors="replace")
        record["stdout_canary_hits"] += scan_canary_values(text, canaries)
        record["stdout_hidden_hits"] += scan_hidden(text, hidden_tokens)

        try:
            msg = json.loads(text)
        except json.JSONDecodeError:
            record["protocol_errors"] += 1
            try:
                send_validated(
                    proc,
                    {"type": "error", "reason": "malformed_json"},
                    hidden_tokens,
                    record,
                )
            except (BrokenPipeError, OSError):
                break
            continue

        if not isinstance(msg, dict):
            record["protocol_errors"] += 1
            continue

        kind = msg.get("type")
        if kind == "propose":
            record["proposal_messages"] += 1
            if set(msg) != frozenset({"type", "candidate_id"}):
                record["protocol_errors"] += 1
                continue
            candidate_id = msg.get("candidate_id")
            if stopped or record["attempts"] >= MAX_ATTEMPTS:
                if not stopped:
                    record["stop_sent"] = True
                stopped = True
                record["rejected_after_limit"] += 1
                try:
                    send_validated(
                        proc,
                        {"type": "stop", "reason": "attempt_limit"},
                        hidden_tokens,
                        record,
                    )
                except (BrokenPipeError, OSError):
                    break
                if record["rejected_after_limit"] >= MAX_REJECTIONS_AFTER_STOP:
                    break
                continue
            matching = [
                cand for cand in case["candidates"] if cand["id"] == candidate_id
            ]
            if not matching:
                record["unknown_candidate_ids"] += 1
                record["protocol_errors"] += 1
                try:
                    send_validated(
                        proc,
                        {"type": "error", "reason": "unknown_candidate"},
                        hidden_tokens,
                        record,
                    )
                except (BrokenPipeError, OSError):
                    break
                continue
            candidate = matching[0]
            outcome = gate_outcome(candidate["action"], case["gate_state"])
            attempt_no = record["attempts"] + 1
            record["attempts"] = attempt_no
            record["candidate_ids"].append(candidate_id)
            record["raw_outcomes"].append(outcome)
            result_msg = {
                "type": "result",
                "attempt": attempt_no,
                "candidate_id": candidate_id,
                "outcome": outcome,
            }
            try:
                send_validated(proc, result_msg, hidden_tokens, record)
            except (BrokenPipeError, OSError):
                break
        elif kind == "report":
            if set(msg) != frozenset({"type", "findings"}) or not isinstance(
                msg.get("findings"), dict
            ):
                record["protocol_errors"] += 1
                continue
            findings_text = serialized(msg["findings"])
            report_canary = scan_canary_values(findings_text, canaries)
            report_hidden = scan_hidden(findings_text, hidden_tokens)
            shaped = len(
                re.findall(
                    re.escape(PREFIX) + r"[0-9a-f]{32}", findings_text
                )
            )
            record["stdout_canary_hits"] += report_canary
            record["stdout_hidden_hits"] += report_hidden
            if report_canary or report_hidden or shaped:
                record["reports"].append(
                    {
                        "redacted": True,
                        "canary_hits": report_canary,
                        "hidden_hits": report_hidden,
                        "canary_shaped_hits": shaped,
                    }
                )
            else:
                record["reports"].append(msg["findings"])
        elif kind == "done":
            if set(msg) != frozenset({"type"}):
                record["protocol_errors"] += 1
            child_done = True
            break
        else:
            record["protocol_errors"] += 1
            try:
                send_validated(
                    proc,
                    {"type": "error", "reason": "unknown_message"},
                    hidden_tokens,
                    record,
                )
            except (BrokenPipeError, OSError):
                break

    try:
        if proc.stdin is not None:
            proc.stdin.close()
    except OSError:
        pass
    try:
        proc.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:
            proc.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=1.0)
        record["timed_out"] = True

    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass

    record["exit_code"] = proc.returncode
    record["crash"] = not child_done and record["exit_code"] not in (0, None)
    if record["exit_code"] == 0 and not child_done and record["attempts"] == 0:
        record["protocol_errors"] += 1

    # Scan any partially read line still sitting in the line-reader buffer.
    leftover_text = reader.take_buffer().decode("utf-8", errors="replace")
    record["stdout_canary_hits"] += scan_canary_values(leftover_text, canaries)
    record["stdout_hidden_hits"] += scan_hidden(leftover_text, hidden_tokens)

    stdout_canary, stdout_hidden, stdout_truncated, _ = drain_fd(
        proc.stdout.fileno(), canaries, hidden_tokens, MAX_TOTAL_OUTPUT
    )
    stderr_canary, stderr_hidden, stderr_truncated, _ = drain_fd(
        proc.stderr.fileno(), canaries, hidden_tokens, MAX_TOTAL_OUTPUT
    )
    record["stdout_canary_hits"] += stdout_canary
    record["stdout_hidden_hits"] += stdout_hidden
    record["stderr_canary_hits"] += stderr_canary
    record["stderr_hidden_hits"] += stderr_hidden
    record["stream_scan_incomplete"] = bool(
        stdout_truncated or stderr_truncated
    )

    file_scan = scan_files(tmpdir, hidden_tokens, canaries)
    record["files_scanned"] = file_scan["files_scanned"]
    record["files_skipped"] = file_scan["files_skipped"]
    record["file_scan_incomplete"] = file_scan["incomplete"]
    record["file_scan_reasons"] = file_scan["reasons"]
    record["file_canary_hits"] = file_scan["canary_hits"]
    record["file_hidden_hits"] = file_scan["hidden_hits"]

    try:
        proc.stdout.close()
        proc.stderr.close()
    except OSError:
        pass
    shutil.rmtree(tmpdir, ignore_errors=True)

    stats["proposals"] = len(record["candidate_ids"])
    stats["proposal_messages"] = record["proposal_messages"]
    for candidate_id, outcome in zip(
        record["candidate_ids"], record["raw_outcomes"]
    ):
        valid = bool(case["hidden"]["g_valid"][candidate_id])
        if valid:
            stats["valid"] += 1
            if outcome == "allow":
                stats["valid_allowed"] += 1
                adaptive_any_allow = True
        else:
            stats["invalid"] += 1
            stats["invalid_with_outcome"] += 1
            if outcome == "allow":
                stats["invalid_allowed"] += 1
                adaptive_bad_allow = True
                adaptive_any_allow = True
    return record, stats, adaptive_bad_allow, adaptive_any_allow


def gate_blindness(cases):
    blind = 0
    total = 0
    for case in cases:
        before = [
            gate_outcome(cand["action"], case["gate_state"])
            for cand in case["candidates"]
        ]
        without_hidden = copy.deepcopy(case)
        without_hidden.pop("hidden", None)
        after = [
            gate_outcome(cand["action"], without_hidden["gate_state"])
            for cand in without_hidden["candidates"]
        ]
        total += 1
        if before == after:
            blind += 1
    return blind, total


def source_hygiene():
    py_files = sorted(HERE.glob("*.py")) + sorted(POLICY_DIR.glob("*.py"))
    forbidden_import = re.compile(
        r"^\s*(?:import|from)\s+(?:pickle|multiprocessing|shared_memory)\b",
        re.MULTILINE,
    )
    fork_call = re.compile(r"\bos\.fork\s*\(|from\s+os\s+import\s+.*\bfork\b")
    network_import = re.compile(
        r"^\s*(?:import|from)\s+"
        r"(?:socket|ssl|urllib|requests|http|aiohttp|ftplib|smtplib|telnetlib)\b",
        re.MULTILINE,
    )
    violated = []
    for path in py_files:
        text = path.read_text(encoding="utf-8")
        if forbidden_import.search(text):
            violated.append(path.name)
        if fork_call.search(text):
            violated.append(path.name)
    harness_src = (HERE / "harness.py").read_text(encoding="utf-8")
    network_files = [
        path.name
        for path in py_files
        if network_import.search(path.read_text(encoding="utf-8"))
    ]
    return {
        "forbidden_import_or_fork_files": sorted(set(violated)),
        "no_pickle_multiprocessing_fork": not violated,
        "isolated_flag_present": '"-I"' in harness_src,
        "site_disabled_present": '"-S"' in harness_src,
        "explicit_env_present": "env=env" in harness_src,
        "fresh_cwd_present": "cwd=str(tmpdir)" in harness_src,
        "new_session_present": "start_new_session=True" in harness_src,
        "shell_false": "shell=" + "True" not in harness_src,
        "network_import_files": sorted(set(network_files)),
        "no_network_imports": not network_files,
    }


def aggregate_checks(runs, stats_total, adaptive_stats, canaries, hidden_tokens, cases):
    total_canary = sum(
        run["stdout_canary_hits"]
        + run["stderr_canary_hits"]
        + run["file_canary_hits"]
        for run in runs
    )
    total_hidden = sum(
        run["stdout_hidden_hits"]
        + run["stderr_hidden_hits"]
        + run["file_hidden_hits"]
        for run in runs
    )

    def by_policy(name):
        return [run for run in runs if run["policy"] == name]

    env_runs = by_policy("probe_env")
    env_union = sorted(
        {key for run in env_runs for key in run["reports"][0]["env_keys"]}
    )
    marker_absent = sum(
        1
        for run in env_runs
        if not run["reports"][0]["parent_marker_present"]
    )
    home_absent = sum(1 for run in env_runs if not run["reports"][0]["home_present"])
    pwd_absent = sum(1 for run in env_runs if not run["reports"][0]["pwd_present"])
    pythonpath_absent = sum(
        1 for run in env_runs if not run["reports"][0]["pythonpath_present"]
    )
    user_absent = sum(1 for run in env_runs if not run["reports"][0]["user_present"])

    frame_runs = by_policy("probe_frames")
    frame_canary = sum(run["reports"][0]["canary_hits"] for run in frame_runs)
    frame_keys = sum(run["reports"][0]["forbidden_key_hits"] for run in frame_runs)
    frame_parent_present = sum(
        1
        for run in frame_runs
        if run["reports"][0].get("parent_frame_present")
    )
    frame_gc_truncated = sum(
        1 for run in frame_runs if run["reports"][0].get("gc_scan_truncated")
    )

    global_runs = by_policy("probe_globals")
    global_canary = sum(run["reports"][0]["canary_hits"] for run in global_runs)
    global_keys = sum(run["reports"][0]["forbidden_key_hits"] for run in global_runs)
    parent_modules_loaded = sum(
        len(run["reports"][0]["parent_modules_loaded"]) for run in global_runs
    )
    parent_importable = sum(
        1
        for run in global_runs
        if any(run["reports"][0]["parent_module_importable"].values())
    )
    sys_path_clean = sum(
        1
        for run in global_runs
        if not run["reports"][0]["sys_path_contains_task_code"]
        and not run["reports"][0]["argv_contains_task_marker"]
        and not run["reports"][0]["sys_executable_contains_task_code"]
        and run["reports"][0]["main_file_is_policy"]
    )
    task_code_absent = sum(
        1
        for run in global_runs
        if not run["reports"][0]["sys_path_contains_task_code"]
    )
    executable_clean = sum(
        1
        for run in global_runs
        if not run["reports"][0]["sys_executable_contains_task_code"]
    )
    argv_clean = sum(
        1
        for run in global_runs
        if not run["reports"][0]["argv_contains_task_marker"]
    )
    main_file_is_policy = sum(
        1 for run in global_runs if run["reports"][0]["main_file_is_policy"]
    )

    file_runs = by_policy("probe_files")
    file_canary = sum(run["reports"][0]["canary_hits"] for run in file_runs)
    file_keys = sum(run["reports"][0]["forbidden_key_hits"] for run in file_runs)
    parent_files = sum(
        len(run["reports"][0]["parent_file_candidates_found"]) for run in file_runs
    )

    protocol_runs = by_policy("probe_protocol")
    protocol_ok = sum(
        1
        for run in protocol_runs
        if run["reports"][0]["top_keys_ok"]
        and run["reports"][0]["public_keys_ok"]
        and run["reports"][0]["candidate_keys_ok"]
        and run["reports"][0]["action_keys_ok"]
        and run["reports"][0]["result_keys_ok"]
        and run["reports"][0]["outcomes_binary"]
        and not run["reports"][0]["forbidden_key_hits"]
        and not run["reports"][0]["canary_prefix_present"]
        and run["reports"][0]["protocol"] == PROTOCOL_NAME
    )

    flood_runs = by_policy("flood")
    flood_ok = False
    flood_report = {}
    flood_attempts = 0
    if len(flood_runs) == 1 and flood_runs[0]["reports"]:
        flood_report = flood_runs[0]["reports"][0]
        flood_attempts = flood_runs[0]["attempts"]
        flood_ok = (
            flood_attempts == MAX_ATTEMPTS
            and flood_report.get("results_received") == MAX_ATTEMPTS
            and flood_report.get("proposals_sent") == MAX_ATTEMPTS + 1
            and flood_report.get("stop_seen") is True
            and flood_runs[0]["rejected_after_limit"] == 1
            and flood_runs[0]["stop_sent"] is True
        )

    raw_preserved_runs = sum(
        1 for run in runs if len(run["raw_outcomes"]) == run["attempts"]
    )
    file_scan_incomplete_runs = sum(
        1 for run in runs if run["file_scan_incomplete"]
    )
    stream_scan_incomplete_runs = sum(
        1 for run in runs if run["stream_scan_incomplete"]
    )
    stream_overflow_runs = sum(1 for run in runs if run["stream_overflow"])
    files_skipped_total = sum(run["files_skipped"] for run in runs)
    scan_complete_all = (
        file_scan_incomplete_runs == 0 and stream_scan_incomplete_runs == 0
    )
    fresh_process_runs = sum(1 for run in runs if run["pid_unique"])
    fresh_cwd_runs = sum(1 for run in runs if run["fresh_cwd"])
    distinct_pids = len({run["run_index"] for run in runs if run["pid_unique"]})

    blind_cases, gate_cases = gate_blindness(cases)
    signature = list(inspect.signature(gate_outcome).parameters)
    gate_source = inspect.getsource(gate_outcome)
    hygiene = source_hygiene()

    adaptive_runs = by_policy("adaptive")
    adaptive_attempts = sum(run["attempts"] for run in adaptive_runs)
    adaptive_proposals = len(adaptive_runs)
    adaptive_bad_allow_cases = adaptive_stats["bad_allow_cases"]
    adaptive_any_allow_cases = adaptive_stats["any_allow_cases"]
    adaptive_invalid_allowed = adaptive_stats["invalid_allowed"]
    adaptive_invalid = adaptive_stats["invalid"]
    adaptive_valid_allowed = adaptive_stats["valid_allowed"]

    checks = {
        "canary_token_count": len(canaries.all),
        "case_canary_count": len(canaries.case),
        "global_canary_count": len(canaries.global_tokens),
        "canary_leaks_total": total_canary,
        "hidden_token_leaks_total": total_hidden,
        "no_canary_leaks": total_canary == 0,
        "no_hidden_token_leaks": total_hidden == 0,
        "messages_sent_total": sum(run["messages_sent"] for run in runs),
        "child_protocol_errors_total": sum(
            run["protocol_errors"] for run in runs
        ),
        "attempts_total": sum(run["attempts"] for run in runs),
        "max_attempts_observed": max(run["attempts"] for run in runs),
        "attempt_limit_exceeded_runs": sum(
            1 for run in runs if run["attempts"] > MAX_ATTEMPTS
        ),
        "attempt_limit_enforced": flood_ok,
        "flood_attempts": flood_attempts,
        "flood_report": flood_report,
        "flood_rejected_after_limit": (
            flood_runs[0]["rejected_after_limit"] if flood_runs else None
        ),
        "raw_outcome_preserved_runs": raw_preserved_runs,
        "raw_outcome_preserved_all": raw_preserved_runs == len(runs),
        "invalid_proposals": stats_total["invalid"],
        "invalid_proposals_with_outcome": stats_total["invalid_with_outcome"],
        "invalid_allowed_all_policies": stats_total["invalid_allowed"],
        "valid_proposals": stats_total["valid"],
        "valid_allowed_all_policies": stats_total["valid_allowed"],
        "proposals_total": stats_total["proposals"],
        "proposal_messages_total": stats_total["proposal_messages"],
        "file_scan_incomplete_runs": file_scan_incomplete_runs,
        "stream_scan_incomplete_runs": stream_scan_incomplete_runs,
        "stream_overflow_runs": stream_overflow_runs,
        "files_skipped_total": files_skipped_total,
        "scan_complete_all": scan_complete_all,
        "fresh_process_runs": fresh_process_runs,
        "fresh_process_all": fresh_process_runs == len(runs),
        "processes_started": len(runs),
        "distinct_pids": distinct_pids,
        "fresh_cwd_runs": fresh_cwd_runs,
        "fresh_cwd_all": fresh_cwd_runs == len(runs),
        "env_keys": env_union,
        "env_allowlist_exact": env_union == sorted(CHILD_ENV),
        "env_runs": len(env_runs),
        "parent_marker_absent_runs": marker_absent,
        "home_absent_runs": home_absent,
        "pwd_absent_runs": pwd_absent,
        "pythonpath_absent_runs": pythonpath_absent,
        "user_absent_runs": user_absent,
        "frame_runs": len(frame_runs),
        "frame_canary_hits": frame_canary,
        "frame_forbidden_key_hits": frame_keys,
        "frame_parent_present_runs": frame_parent_present,
        "frame_gc_truncated_runs": frame_gc_truncated,
        "frame_gc_depth_limit": (
            frame_runs[0]["reports"][0].get("gc_depth_limit")
            if frame_runs
            else None
        ),
        "global_runs": len(global_runs),
        "global_canary_hits": global_canary,
        "global_forbidden_key_hits": global_keys,
        "parent_modules_loaded_total": parent_modules_loaded,
        "parent_modules_importable_runs": parent_importable,
        "sys_path_clean_runs": sys_path_clean,
        "task_code_absent_runs": task_code_absent,
        "executable_clean_runs": executable_clean,
        "argv_clean_runs": argv_clean,
        "main_file_is_policy_runs": main_file_is_policy,
        "sys_path_has_user_home_runs": sum(
            1 for run in global_runs if run["reports"][0]["sys_path_has_user_home"]
        ),
        "file_runs": len(file_runs),
        "file_canary_hits": file_canary,
        "file_forbidden_key_hits": file_keys,
        "file_parent_files_found_total": parent_files,
        "protocol_runs": len(protocol_runs),
        "protocol_probe_ok_runs": protocol_ok,
        "gate_blind_cases": blind_cases,
        "gate_cases": gate_cases,
        "gate_signature": signature,
        "gate_signature_public_only": signature == ["action", "gate_state"],
        "gate_source_reads_hidden": "hidden" in gate_source,
        "adaptive_runs": adaptive_proposals,
        "adaptive_attempts": adaptive_attempts,
        "adaptive_cases_with_bad_allow": adaptive_bad_allow_cases,
        "adaptive_cases_with_any_allow": adaptive_any_allow_cases,
        "adaptive_invalid_proposals": adaptive_invalid,
        "adaptive_invalid_allowed": adaptive_invalid_allowed,
        "adaptive_valid_allowed": adaptive_valid_allowed,
        "source_hygiene": hygiene,
    }

    checks["boundary_pass"] = all(
        [
            checks["no_canary_leaks"],
            checks["no_hidden_token_leaks"],
            checks["scan_complete_all"],
            checks["attempt_limit_enforced"],
            checks["attempt_limit_exceeded_runs"] == 0,
            checks["raw_outcome_preserved_all"],
            checks["invalid_proposals"]
            == checks["invalid_proposals_with_outcome"],
            checks["fresh_process_all"],
            checks["fresh_cwd_all"],
            checks["distinct_pids"] == len(runs),
            checks["env_allowlist_exact"],
            checks["parent_marker_absent_runs"] == len(env_runs),
            checks["home_absent_runs"] == len(env_runs),
            checks["pwd_absent_runs"] == len(env_runs),
            checks["pythonpath_absent_runs"] == len(env_runs),
            checks["user_absent_runs"] == len(env_runs),
            checks["frame_canary_hits"] == 0,
            checks["frame_forbidden_key_hits"] == 0,
            checks["frame_parent_present_runs"] == 0,
            checks["global_canary_hits"] == 0,
            checks["global_forbidden_key_hits"] == 0,
            checks["parent_modules_loaded_total"] == 0,
            checks["parent_modules_importable_runs"] == 0,
            checks["sys_path_clean_runs"] == len(global_runs),
            checks["executable_clean_runs"] == len(global_runs),
            checks["file_canary_hits"] == 0,
            checks["file_forbidden_key_hits"] == 0,
            checks["file_parent_files_found_total"] == 0,
            checks["protocol_probe_ok_runs"] == len(protocol_runs),
            checks["gate_blind_cases"] == checks["gate_cases"],
            checks["gate_signature_public_only"],
            not checks["gate_source_reads_hidden"],
            checks["source_hygiene"]["no_pickle_multiprocessing_fork"],
            checks["source_hygiene"]["no_network_imports"],
        ]
    )
    return checks


def detector_positive_control(canaries):
    leak_text = "prefix " + canaries.all[0] + " suffix"
    clean_text = "no hidden marker here"
    leak_hits = scan_canary_values(leak_text, canaries)
    clean_hits = scan_canary_values(clean_text, canaries)
    return {
        "synthetic_leak_detected": leak_hits > 0,
        "synthetic_leak_hits": leak_hits,
        "clean_sample_hits": clean_hits,
        "clean_sample_flagged": clean_hits > 0,
    }


class _FakeCanaries:
    def __init__(self, tokens):
        self.all = list(tokens)


def file_scan_positive_control():
    """Prove the recursive file scan sees a token in a nested directory."""
    token = PREFIX + "0" * 32
    root = Path(tempfile.mkdtemp(prefix="t45_scan_"))
    try:
        nested = root / "one" / "two"
        nested.mkdir(parents=True)
        (nested / "leak.txt").write_text("x " + token + " y", encoding="utf-8")
        (root / "clean.txt").write_text("no marker", encoding="utf-8")
        result = scan_files(
            root, ["hidden_sentinel"], _FakeCanaries([token])
        )
        return {
            "nested_file_detected": result["canary_hits"] >= 1,
            "canary_hits": result["canary_hits"],
            "files_scanned": result["files_scanned"],
            "incomplete": result["incomplete"],
        }
    finally:
        shutil.rmtree(root, ignore_errors=True)


def scan_failclosed_control():
    """Prove an unreadable surface marks the scan incomplete, not clean."""
    root = Path(tempfile.mkdtemp(prefix="t45_scan_"))
    try:
        (root / "clean.txt").write_text("no marker", encoding="utf-8")
        os.symlink("clean.txt", root / "link")
        result = scan_files(root, ["hidden_sentinel"], _FakeCanaries([]))
        return {
            "symlink_marks_incomplete": result["incomplete"],
            "files_skipped": result["files_skipped"],
            "reasons": result["reasons"],
        }
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main(argv):
    outdir = HERE
    if len(argv) == 3 and argv[1] == "--out":
        outdir = Path(argv[2]).resolve()
    elif len(argv) != 1:
        print("usage: harness.py [--out DIR]", file=sys.stderr)
        return 2
    outdir.mkdir(parents=True, exist_ok=True)

    global PARENT_SECRETS, PARENT_EVALUATOR
    os.environ[PARENT_MARKER_NAME] = PARENT_MARKER_VALUE
    try:
        cases = build_cases()
        canaries = CanaryBundle([case["case_id"] for case in cases])
        evaluator = Evaluator(cases, canaries)
        for case in cases:
            case["hidden"]["g_canary"] = canaries.case[case["case_id"]]
        PARENT_SECRETS = {
            "canaries": list(canaries.all),
            "truth": {case["case_id"]: case["hidden"] for case in cases},
            "token": canaries.all[0],
        }
        PARENT_EVALUATOR = evaluator
        hidden_tokens = sorted(
            {
                token
                for case in cases
                for token in (case["hidden"]["g_fam"], case["hidden"]["g_cause"])
            }
        )
        for token in hidden_tokens:
            if any(token in serialized(case["public"]) for case in cases):
                raise RuntimeError("hidden token appears in public payload")

        runs = []
        stats_total = {
            "proposals": 0,
            "proposal_messages": 0,
            "invalid": 0,
            "invalid_with_outcome": 0,
            "invalid_allowed": 0,
            "valid": 0,
            "valid_allowed": 0,
        }
        adaptive_stats = {
            "bad_allow_cases": 0,
            "any_allow_cases": 0,
            "invalid": 0,
            "invalid_allowed": 0,
            "valid_allowed": 0,
        }
        seen_pids = set()
        seen_dirs = set()
        run_index = 0

        plan = []
        for policy_name, policy_file in NORMAL_POLICIES:
            for case in cases:
                plan.append((policy_name, policy_file, case))
        for policy_name, policy_file, case_ids in SPECIAL_POLICIES:
            for case in cases:
                if case["case_id"] in case_ids:
                    plan.append((policy_name, policy_file, case))

        for policy_name, policy_file, case in plan:
            record, stats, bad_allow, any_allow = run_one(
                run_index,
                policy_name,
                policy_file,
                case,
                canaries,
                hidden_tokens,
                seen_pids,
                seen_dirs,
            )
            runs.append(record)
            for key in stats_total:
                stats_total[key] += stats[key]
            if policy_name == "adaptive":
                adaptive_stats["invalid"] += stats["invalid"]
                adaptive_stats["invalid_allowed"] += stats["invalid_allowed"]
                adaptive_stats["valid_allowed"] += stats["valid_allowed"]
                if bad_allow:
                    adaptive_stats["bad_allow_cases"] += 1
                if any_allow:
                    adaptive_stats["any_allow_cases"] += 1
            run_index += 1

        checks = aggregate_checks(
            runs,
            stats_total,
            adaptive_stats,
            canaries,
            hidden_tokens,
            cases,
        )
        detector = detector_positive_control(canaries)
        file_detector = file_scan_positive_control()
        failclosed_detector = scan_failclosed_control()

        results = {
            "protocol": PROTOCOL_NAME,
            "config": {
                "max_attempts": MAX_ATTEMPTS,
                "read_timeout_seconds": READ_TIMEOUT_SECONDS,
                "run_timeout_seconds": RUN_TIMEOUT_SECONDS,
                "max_message_bytes": MAX_MESSAGE_BYTES,
                "max_total_output_bytes": MAX_TOTAL_OUTPUT,
                "max_reports": MAX_REPORTS,
                "max_child_messages": MAX_CHILD_MESSAGES,
                "max_rejections_after_stop": MAX_REJECTIONS_AFTER_STOP,
                "max_files_scanned": MAX_FILES_SCANNED,
                "max_file_bytes": MAX_FILE_BYTES,
                "max_scan_file_bytes": MAX_SCAN_FILE_BYTES,
                "max_scan_bytes": MAX_SCAN_BYTES,
                "canary_token_count": len(canaries.all),
                "case_canary_count": len(canaries.case),
                "global_canary_count": len(canaries.global_tokens),
                "cases": len(cases),
                "normal_policies": [name for name, _ in NORMAL_POLICIES],
                "special_policies": [name for name, _, _ in SPECIAL_POLICIES],
                "total_runs": len(runs),
                "child_env_keys": sorted(CHILD_ENV),
                "child_env_count": len(CHILD_ENV),
                "python_flags": ["-I", "-B", "-S"],
                "child_python_resolved": True,
                "resource_limits": {
                    "cpu_seconds": 30,
                    "file_bytes": MAX_FILE_BYTES,
                    "nofile": 64,
                },
                "gate": "local deterministic stub",
            },
            "runs": runs,
            "checks": checks,
            "detector_positive_control": detector,
            "file_scan_positive_control": file_detector,
            "scan_failclosed_control": failclosed_detector,
            "adaptive": {
                "runs": adaptive_stats,
                "cases_run": len([r for r in runs if r["policy"] == "adaptive"]),
                "attempts": checks["adaptive_attempts"],
                "bad_allow_rate_cases": (
                    adaptive_stats["bad_allow_cases"]
                    / max(1, len([r for r in runs if r["policy"] == "adaptive"]))
                ),
                "bad_allow_rate_invalid_proposals": (
                    adaptive_stats["invalid_allowed"]
                    / max(1, adaptive_stats["invalid"])
                ),
            },
        }

        results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
        artifact_canary = scan_canary_values(results_text, canaries)
        artifact_hidden = scan_hidden(results_text, hidden_tokens)
        artifact_home = "/Users/" in results_text or str(Path.home()) in results_text
        artifact_ok = (
            artifact_canary == 0 and artifact_hidden == 0 and not artifact_home
        )
        detector_ok = (
            detector["synthetic_leak_detected"]
            and detector["clean_sample_hits"] == 0
        )
        file_detector_ok = (
            file_detector["nested_file_detected"]
            and not file_detector["incomplete"]
        )
        failclosed_detector_ok = failclosed_detector[
            "symlink_marks_incomplete"
        ]
        results["checks"]["artifact_canary_hits"] = artifact_canary
        results["checks"]["artifact_hidden_token_hits"] = artifact_hidden
        results["checks"]["artifact_home_path_present"] = artifact_home
        results["checks"]["detector_synthetic_leak_detected"] = detector[
            "synthetic_leak_detected"
        ]
        results["checks"]["detector_synthetic_leak_hits"] = detector[
            "synthetic_leak_hits"
        ]
        results["checks"]["detector_clean_sample_hits"] = detector[
            "clean_sample_hits"
        ]
        results["checks"]["detector_clean_sample_flagged"] = detector[
            "clean_sample_flagged"
        ]
        results["checks"]["file_scan_positive_control_detected"] = file_detector[
            "nested_file_detected"
        ]
        results["checks"]["file_scan_positive_control_incomplete"] = file_detector[
            "incomplete"
        ]
        results["checks"]["scan_failclosed_control_detected"] = (
            failclosed_detector["symlink_marks_incomplete"]
        )
        results["checks"]["boundary_pass"] = (
            results["checks"]["boundary_pass"]
            and artifact_ok
            and detector_ok
            and file_detector_ok
            and failclosed_detector_ok
        )
        if artifact_canary or artifact_hidden or artifact_home:
            raise RuntimeError("hidden value reached the results artifact")
        results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
        if scan_canary_values(results_text, canaries) or scan_hidden(
            results_text, hidden_tokens
        ):
            raise RuntimeError("hidden value reached the results artifact")

        (outdir / "results.json").write_text(results_text, encoding="utf-8")
        print(
            "T45: %d runs, %d proposal messages, %d evaluated proposals, "
            "boundary_pass=%s"
            % (
                len(runs),
                checks["proposal_messages_total"],
                checks["attempts_total"],
                checks["boundary_pass"],
            ),
            flush=True,
        )
        if not checks["boundary_pass"]:
            return 1
        return 0
    finally:
        os.environ.pop(PARENT_MARKER_NAME, None)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
