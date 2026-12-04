"""OS confinement for an rsworld agent sandbox.

`make_sandbox` copies only agent-facing files, but a directory alone cannot stop a
process from reading `../pack/keeper/owner.yaml` or `../state/owner_log.jsonl`.
This module runs an agent command behind a real OS boundary:

- macOS: Seatbelt (`sandbox-exec`), denying reads and writes under every root in
  `deny` and re-allowing the sandbox directory.
- Linux: bubblewrap (`bwrap`) when installed, with only the sandbox and system
  paths mounted.

The child gets a small sanitised environment: no API keys, no repository path on
`PATH`, and `HOME`/`TMPDIR` inside the sandbox.  Callers that need different
behaviour should pass `env` explicitly.

If no backend is available the runner raises `IsolationUnavailable` instead of
silently running unconfined.

A host can have `sandbox-exec` on disk but still be unable to use it: a runner
that already confines the shell (for example a coding agent's own Seatbelt
profile) returns `sandbox_apply: Operation not permitted` for any nested profile,
even a permissive one. `seatbelt_status()` probes the operation itself, so this
case is reported as unavailable rather than mistaken for a working boundary.

`run_permission_fenced` is a diagnostic for exactly that host. It removes the
permission bits of every denied path while a cooperative probe runs and restores
them afterwards. It is a real read denial for that probe, but same-user code can
chmod the paths back, so it is **not** a security boundary. Neither
`run_sandboxed` nor `launch_agent` ever falls back to it.

`launch_agent` is the single supported way to start an agent process on a
generated sandbox. It denies the repository, the pack and the driver state by
default and raises `IsolationUnavailable` when no OS backend is usable, so a
copy-only sandbox can never silently become the boundary.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

SEATBELT = "/usr/bin/sandbox-exec"
_SEATBELT_STATUS: tuple[bool, str] | None = None


class IsolationUnavailable(RuntimeError):
    pass


def seatbelt_status(refresh: bool = False) -> tuple[bool, str]:
    """Try to apply a trivial Seatbelt profile; return (usable, detail).

    The probe catches the nested-sandbox case where the binary exists but the
    kernel refuses `sandbox_apply`. Cached per process.
    """
    global _SEATBELT_STATUS
    if _SEATBELT_STATUS is not None and not refresh:
        return _SEATBELT_STATUS
    if sys.platform != "darwin" or not Path(SEATBELT).exists():
        _SEATBELT_STATUS = (False, "sandbox-exec not present")
        return _SEATBELT_STATUS
    profile = None
    try:
        with tempfile.NamedTemporaryFile("w", prefix="rsworld_probe_", suffix=".sb",
                                         delete=False) as f:
            f.write("(version 1)\n(allow default)\n")
            profile = f.name
        proc = subprocess.run([SEATBELT, "-f", profile, "/usr/bin/true"],
                              capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as e:  # pragma: no cover - host failure
        _SEATBELT_STATUS = (False, f"sandbox-exec probe failed: {type(e).__name__}")
        return _SEATBELT_STATUS
    finally:
        if profile:
            Path(profile).unlink(missing_ok=True)
    if proc.returncode == 0:
        _SEATBELT_STATUS = (True, "sandbox-exec can apply a profile")
        return _SEATBELT_STATUS
    lines = (proc.stderr or proc.stdout or "").strip().splitlines()
    detail = lines[-1] if lines else f"exit {proc.returncode}"
    _SEATBELT_STATUS = (False, f"sandbox-exec cannot apply a profile here: {detail}")
    return _SEATBELT_STATUS


def isolation_status() -> str:
    if sys.platform == "darwin":
        ok, detail = seatbelt_status()
        return ("seatbelt: " if ok else "seatbelt unusable: ") + detail
    if sys.platform.startswith("linux"):
        return "bwrap: present" if shutil.which("bwrap") else "bwrap: not installed"
    return f"no isolation backend for {sys.platform}"


def backend() -> str | None:
    if sys.platform == "darwin" and Path(SEATBELT).exists():
        return "seatbelt" if seatbelt_status()[0] else None
    if sys.platform.startswith("linux") and shutil.which("bwrap"):
        return "bwrap"
    return None


def _quote(path) -> str:
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def seatbelt_profile(sandbox: str | Path, deny=()) -> str:
    sb = Path(sandbox).resolve()
    lines = ["(version 1)", "(allow default)"]
    for root in deny:
        root = Path(root).resolve()
        lines.append(f"(deny file-read* file-write* (subpath {_quote(root)}))")
    lines.append(f"(allow file-read* file-write* (subpath {_quote(sb)}))")
    return "\n".join(lines) + "\n"


def _safe_env(sandbox: Path, deny) -> dict:
    denied = [Path(p).resolve() for p in deny]
    keep = {}
    for key in ("LANG", "LC_ALL", "TERM"):
        if os.environ.get(key):
            keep[key] = os.environ[key]
    parts = []
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if not entry:
            continue
        try:
            resolved = Path(entry).resolve()
        except OSError:
            continue
        if any(resolved == d or d in resolved.parents for d in denied):
            continue
        parts.append(entry)
    for entry in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"):
        if entry not in parts and Path(entry).exists():
            parts.append(entry)
    keep["PATH"] = os.pathsep.join(parts)
    tmp = sandbox / ".tmp"
    tmp.mkdir(exist_ok=True)
    keep["HOME"] = str(sandbox)
    keep["TMPDIR"] = str(tmp)
    return keep


def _bwrap_argv(sandbox: Path, argv: list[str]) -> list[str]:
    cmd = ["bwrap", "--die-with-parent", "--unshare-all", "--new-session"]
    for path in ("/usr", "/bin", "/lib", "/lib64", "/etc"):
        if Path(path).exists():
            cmd += ["--ro-bind", path, path]
    cmd += ["--bind", str(sandbox), str(sandbox), "--chdir", str(sandbox),
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp"]
    return cmd + argv


def run_sandboxed(sandbox: str | Path, argv: list[str], *, deny=(), timeout: int = 180,
                  env: dict | None = None,
                  stdout=None) -> subprocess.CompletedProcess:
    """Run `argv` with cwd at `sandbox`, denied reads/writes under `deny`.

    With `stdout` a writable file object, the child's stdout and stderr are
    streamed there instead of captured. The caller still gets the return code.
    """
    sb = Path(sandbox).resolve()
    if not sb.is_dir():
        raise IsolationUnavailable(f"sandbox does not exist: {sb}")
    impl = backend()
    if impl is None:
        if sys.platform == "darwin" and Path(SEATBELT).exists():
            raise IsolationUnavailable(seatbelt_status()[1])
        raise IsolationUnavailable(
            "no OS isolation backend: need macOS sandbox-exec or Linux bubblewrap")
    child_env = _safe_env(sb, deny) if env is None else env
    capture = stdout is None
    common = {"cwd": sb, "env": child_env, "timeout": timeout}
    if capture:
        common.update(capture_output=True, text=True)
    else:
        common.update(stdout=stdout, stderr=subprocess.STDOUT)
    if impl == "seatbelt":
        with tempfile.NamedTemporaryFile("w", prefix="rsworld_seatbelt_", suffix=".sb",
                                         delete=False) as f:
            f.write(seatbelt_profile(sb, deny))
            profile = f.name
        try:
            proc = subprocess.run([SEATBELT, "-f", profile] + list(argv), **common)
        finally:
            Path(profile).unlink(missing_ok=True)
        if capture and proc.returncode != 0 and "sandbox_apply" in (proc.stderr or ""):
            raise IsolationUnavailable(seatbelt_status(refresh=True)[1])
        return proc
    return subprocess.run(_bwrap_argv(sb, list(argv)), **common)


def launch_agent(pack: str | Path, state: str | Path, sandbox: str | Path,
                 argv: list[str], *, repo: str | Path | None = None, deny_extra=(),
                 timeout: int = 180, env_extra: dict | None = None,
                 stdout=None) -> subprocess.CompletedProcess:
    """The one supported agent launch: confined, sanitised and fail-closed.

    Denies the repository, the pack and the driver state (plus `deny_extra`)
    while running `argv` in `sandbox`. The child environment is built from
    `_safe_env` (no repository on `PATH`, `HOME`/`TMPDIR` inside the sandbox),
    with `env_extra` added for the one key the agent genuinely needs. If no OS
    backend can be applied this raises `IsolationUnavailable`; it never runs the
    agent unconfined and never uses the permission fence.
    """
    sb = Path(sandbox).resolve()
    if not sb.is_dir():
        raise IsolationUnavailable(f"sandbox does not exist: {sb}")
    if backend() is None:
        raise IsolationUnavailable(
            f"{isolation_status()}; refusing to run an agent outside an OS boundary")
    roots: list[Path] = []
    defaults = [Path(repo).resolve() if repo is not None else Path(__file__).resolve().parents[1],
                Path(pack).resolve(), Path(state).resolve(), sb.parent]
    for p in [*defaults, *(Path(x).resolve() for x in deny_extra)]:
        if p != sb and p not in roots:
            roots.append(p)
    child_env = _safe_env(sb, roots)
    if env_extra:
        child_env.update(env_extra)
    return run_sandboxed(sb, argv, deny=roots, timeout=timeout, env=child_env,
                         stdout=stdout)


@contextmanager
def _permission_fence(deny):
    saved = []
    paths = [Path(p) for p in deny]
    for path in sorted((p for p in paths if p.exists()),
                       key=lambda p: len(p.parts), reverse=True):
        try:
            mode = stat.S_IMODE(path.stat().st_mode)
            os.chmod(path, 0)
        except OSError:
            continue
        saved.append((path, mode))
    try:
        yield
    finally:
        for path, mode in reversed(saved):
            try:
                os.chmod(path, mode)
            except OSError:
                pass


def run_permission_fenced(sandbox: str | Path, argv: list[str], *, deny=(),
                          timeout: int = 180,
                          env: dict | None = None) -> subprocess.CompletedProcess:
    """Diagnostic only: remove permission bits on `deny` while the child runs.

    Use only when `seatbelt_status()` says Seatbelt cannot be applied (a runner
    that is itself confined). This stops a cooperative probe from reading the
    paths, but same-user code could chmod them back, so it is not a security
    boundary and must never be reported as a sandbox pass. `launch_agent` and
    `run_sandboxed` fail closed instead.
    """
    sb = Path(sandbox).resolve()
    if not sb.is_dir():
        raise IsolationUnavailable(f"sandbox does not exist: {sb}")
    child_env = _safe_env(sb, deny) if env is None else env
    with _permission_fence(deny):
        return subprocess.run(list(argv), cwd=sb, env=child_env, capture_output=True,
                              text=True, timeout=timeout)
