"""Durable local storage for the accountability ledger.

The current file is always replaced atomically. Beside it the store keeps enough rotations that the current file plus the
rotations are the newest five ledger versions. Every version is a checksum-protected envelope; a damaged current file is
never read as an empty ledger.
"""
from __future__ import annotations

import fcntl
import hashlib
import hmac
import json
import os
import tempfile
import threading
import warnings
from contextlib import contextmanager
from pathlib import Path

from .accountability import Ledger

FORMAT = "orderguard-ledger/v1"
VERSIONS_KEPT = 5
BACKUPS_KEPT = VERSIONS_KEPT - 1

_lock_state = threading.local()


class LedgerStoreError(RuntimeError):
    """No durable ledger copy can be trusted."""


class LedgerStore:
    """A small, fail-closed store for one `Ledger` file.

    `load()` returns an empty ledger only when no version exists at all. If the newest files are damaged it loads the
    newest checksum-valid version, sets `last_recovery`, and emits a RuntimeWarning. If no version is good it raises
    `LedgerStoreError` instead of inventing an empty book of duties.
    """

    def __init__(self, path):
        self.path = Path(path)
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self.last_recovery: dict | None = None

    def load(self) -> Ledger:
        with self._locked(exclusive=False):
            return self._load_unlocked()

    def save(self, ledger: Ledger) -> None:
        with self._locked(exclusive=True):
            self._save_unlocked(ledger)

    @contextmanager
    def edit(self):
        """Yield the ledger under the write lock, then save it. If the body raises, nothing is saved. Use the yielded
        ledger inside the body: nested store operations on the same file fail closed rather than deadlocking."""
        with self._locked(exclusive=True):
            ledger = self._load_unlocked()
            yield ledger
            self._save_unlocked(ledger)

    # ---- locking -----------------------------------------------------------------------------------------------------

    @contextmanager
    def _locked(self, exclusive: bool):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            os.chmod(self.lock_path, 0o600)
            stat = os.fstat(fd)
            lock_file = (stat.st_dev, stat.st_ino)
            held = getattr(_lock_state, "lock_files", None)
            if held is None:
                held = set()
                _lock_state.lock_files = held
            if lock_file in held:
                raise LedgerStoreError(f"nested operation on {self.path} would deadlock the ledger lock; "
                                       "use the ledger yielded by edit()")
            held.add(lock_file)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
                try:
                    yield
                finally:
                    fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                held.remove(lock_file)
        finally:
            os.close(fd)

    # ---- reading and recovery ----------------------------------------------------------------------------------------

    def _version_path(self, number: int) -> Path:
        return self.path.with_name(f"{self.path.name}.{number}")

    def _load_unlocked(self) -> Ledger:
        self.last_recovery = None
        candidates = [self.path] + [self._version_path(n) for n in range(1, BACKUPS_KEPT + 1)]
        rejected = []
        seen = False
        for candidate in candidates:
            if not candidate.exists():
                continue
            seen = True
            try:
                ledger = self._read_version(candidate)
            except LedgerStoreError as exc:
                rejected.append({"path": str(candidate), "error": str(exc)})
                continue
            if candidate != self.path or rejected:
                self._report_recovery(candidate, rejected)
            return ledger
        if not seen:
            return Ledger()
        detail = "; ".join(f"{Path(r['path']).name}: {r['error']}" for r in rejected)
        raise LedgerStoreError(f"no readable ledger version at {self.path}: {detail}")

    def _read_version(self, path: Path) -> Ledger:
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise LedgerStoreError(f"cannot be read: {exc}") from exc
        return self._parse_version(raw)

    def _parse_version(self, raw: bytes) -> Ledger:
        try:
            return self._parse_version_checked(raw)
        except RecursionError as exc:
            raise LedgerStoreError(f"JSON is nested too deeply to parse safely: {exc}") from exc
        except ValueError as exc:
            raise LedgerStoreError(f"not valid JSON: {exc}") from exc

    def _parse_version_checked(self, raw: bytes) -> Ledger:
        try:
            envelope = json.loads(raw, parse_constant=_reject_json_constant)
        except ValueError as exc:
            raise LedgerStoreError(f"not valid JSON: {exc}") from exc
        if not isinstance(envelope, dict) or envelope.get("format") != FORMAT:
            raise LedgerStoreError("missing checksum-protected ledger envelope or unsupported format")
        payload = envelope.get("payload")
        if not isinstance(payload, dict):
            raise LedgerStoreError("missing ledger payload")
        expected = hashlib.sha256(self._canonical_bytes(payload)).hexdigest()
        checksum = envelope.get("checksum")
        if not isinstance(checksum, str):
            raise LedgerStoreError("missing checksum")
        try:
            checksum_bytes = checksum.encode("ascii")
        except UnicodeEncodeError as exc:
            raise LedgerStoreError("checksum mismatch") from exc
        if not hmac.compare_digest(checksum_bytes, expected.encode("ascii")):
            raise LedgerStoreError("checksum mismatch")
        try:
            return Ledger.loads(json.dumps(payload, ensure_ascii=False))
        except (TypeError, ValueError, AttributeError) as exc:
            raise LedgerStoreError(f"valid checksum but not a ledger: {exc}") from exc

    @staticmethod
    def _canonical(payload: dict) -> str:
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

    @staticmethod
    def _canonical_bytes(payload: dict) -> bytes:
        return LedgerStore._canonical(payload).encode("utf-8", "backslashreplace")

    def _report_recovery(self, candidate: Path, rejected: list[dict]) -> None:
        if rejected:
            reason = "; ".join(f"{Path(r['path']).name}: {r['error']}" for r in rejected)
        else:
            reason = "the current ledger is missing"
        self.last_recovery = {"recovered_from": str(candidate), "reason": reason, "rejected": rejected}
        warnings.warn(f"recovered ledger from {candidate} because newer versions were unusable: {reason}",
                      RuntimeWarning, stacklevel=3)

    # ---- atomic writing and rotation ---------------------------------------------------------------------------------

    def _save_unlocked(self, ledger: Ledger) -> None:
        try:
            dumped = ledger.dumps()
            payload = json.loads(dumped, parse_constant=_reject_json_constant)
            roundtripped = Ledger.loads(dumped)
        except (TypeError, ValueError, AttributeError) as exc:
            raise LedgerStoreError(f"ledger cannot be stored as JSON: {exc}") from exc
        if roundtripped != ledger:
            raise LedgerStoreError("ledger cannot be stored as JSON without changing it")
        encoded = json.dumps({"format": FORMAT,
                              "checksum": hashlib.sha256(self._canonical_bytes(payload)).hexdigest(),
                              "payload": payload},
                             indent=1, ensure_ascii=False, allow_nan=False).encode("utf-8", "backslashreplace")
        staged_new = staged_backup = None
        try:
            staged_new = self._stage(encoded)
            if self.path.exists():
                current = self.path.read_bytes()
                try:
                    self._parse_version(current)
                except LedgerStoreError:
                    pass            # damaged bytes are not a version: they are never rotated into the backups
                else:
                    staged_backup = self._stage(current)
            if staged_backup is not None:
                self._rotate_versions()
                self._commit(staged_backup, self._version_path(1))
            self._commit(staged_new, self.path)
            self._fsync_dir()
        finally:
            for staged in (staged_new, staged_backup):
                if staged is not None:
                    try:
                        staged.unlink()
                    except FileNotFoundError:
                        pass

    def _rotate_versions(self) -> None:
        for number in range(BACKUPS_KEPT, 1, -1):
            source = self._version_path(number - 1)
            if source.exists():
                os.replace(source, self._version_path(number))

    def _stage(self, data: bytes) -> Path:
        fd, name = tempfile.mkstemp(prefix=f".{self.path.name}.", suffix=".stage", dir=self.path.parent)
        try:
            with os.fdopen(fd, "wb") as f:
                os.fchmod(f.fileno(), 0o600)
                f.write(data)
                f.flush()
                _fsync(f.fileno())
        except BaseException:
            try:
                os.unlink(name)
            except FileNotFoundError:
                pass
            raise
        return Path(name)

    def _commit(self, staged: Path, target: Path) -> None:
        os.replace(staged, target)

    def _fsync_dir(self) -> None:
        fd = os.open(self.path.parent, os.O_RDONLY)
        try:
            _fsync(fd)
        finally:
            os.close(fd)


def _reject_json_constant(value: str) -> None:
    raise LedgerStoreError(f"{value} is not valid JSON")


def _fsync(fd: int) -> None:
    """Flush all the way to durable storage. On macOS plain fsync only reaches the drive's cache, so a power cut can still
    lose the write; F_FULLFSYNC is the real flush. Where neither is understood, plain fsync is the strongest there is."""
    fullfsync = getattr(fcntl, "F_FULLFSYNC", None)
    if fullfsync is not None:
        try:
            fcntl.fcntl(fd, fullfsync)
            return
        except OSError:
            pass
    os.fsync(fd)
