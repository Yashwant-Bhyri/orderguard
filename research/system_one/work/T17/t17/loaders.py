"""Training-visible loaders with a licence gate.

The only way to reach converted public Cases from a training path is
:func:`training_cases`, which iterates :func:`registry.training_sources` and
re-checks the manifest on disk.  A restricted source raises ``LicenceError``
even if someone names it explicitly.  This is the object the test suite
attacks.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from .casebuild import case_from_row
from .registry import Source, get, restricted_sources, training_sources

SYSTEM = Path(__file__).resolve().parents[3]
PUBLIC = SYSTEM / "data" / "public"


class LicenceError(PermissionError):
    """Raised when a caller asks a training loader for a restricted source."""


def _manifest() -> dict:
    path = PUBLIC / "_index" / "summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("manifest", {})


def _converted_dir(source: Source) -> Path:
    return PUBLIC / source.id / "converted"


def load_cases(source_id: str, *, for_training: bool = True):
    """Load one source's real cases.

    The default is the licence-gated training path, so a caller that does not
    name its purpose cannot accidentally read eval-only or excluded data.
    Evaluation code must opt in explicitly with ``for_training=False``.
    """
    source = get(source_id)
    if for_training:
        if not source.allows_training:
            raise LicenceError(
                f"{source.id}: usage_class={source.usage_class!r} is not reachable from a training loader"
            )
        entry = _manifest().get(source.id) or {}
        if not entry.get("training_allowed"):
            raise LicenceError(f"{source.id}: on-disk manifest does not allow training")
    base = _converted_dir(source)
    cases_path = base / "cases.jsonl"
    labels_path = base / "cases.labels.jsonl"
    if not cases_path.exists():
        return [], []
    cases = [case_from_row(json.loads(line)) for line in cases_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    labels = [json.loads(line) for line in labels_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return cases, labels


def training_sources_on_disk() -> tuple[Source, ...]:
    allowed = []
    manifest = _manifest()
    for source in training_sources():
        entry = manifest.get(source.id) or {}
        if entry.get("training_allowed") and (_converted_dir(source) / "cases.jsonl").exists():
            allowed.append(source)
    return tuple(allowed)


def training_cases() -> Iterator[tuple[object, dict]]:
    """Yield (Case, label) pairs from training sources only.

    Restricted sources are never even inspected: the iterator is built from
    :func:`training_sources_on_disk`, not from a path glob.
    """
    for source in training_sources_on_disk():
        cases, labels = load_cases(source.id, for_training=True)
        by_id = {row["case_id"]: row for row in labels}
        for case in cases:
            yield case, by_id[case.case_id]


def assert_no_restricted_reachable() -> None:
    """Raise if a restricted source has a training-visible converted file.

    Checks the registry, the on-disk manifest, direct loader calls, and every
    row inside a training source's converted files.  That last scan catches a
    stray copy of a restricted source placed in a train source's directory
    under an out-of-band edit, not just a registry or manifest change.
    """
    allowed_ids = {s.id for s in training_sources_on_disk()}
    restricted_ids = {s.id for s in restricted_sources()}
    for source in restricted_sources():
        if source.id in allowed_ids:
            raise AssertionError(f"restricted source {source.id} is training-visible")
        entry = (_manifest() or {}).get(source.id) or {}
        if entry.get("training_allowed"):
            raise AssertionError(f"manifest marks restricted source {source.id} training_allowed")
    # A direct call must also fail.
    for source in restricted_sources():
        try:
            load_cases(source.id, for_training=True)
        except LicenceError:
            continue
        except FileNotFoundError:
            continue
        raise AssertionError(f"restricted source {source.id} did not raise LicenceError")
    # No training-visible row may belong to a restricted source, even if the
    # registry and manifest look clean (for example a copied cases.jsonl).
    for source in training_sources_on_disk():
        base = _converted_dir(source)
        cases_path = base / "cases.jsonl"
        labels_path = base / "cases.labels.jsonl"
        if cases_path.exists():
            for line in cases_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                row_source = str(row.get("case_id") or "").split(":", 1)[0]
                if row_source in restricted_ids:
                    raise AssertionError(
                        f"training source {source.id} contains a {row_source} case"
                    )
        if labels_path.exists():
            for line in labels_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("source_id") in restricted_ids:
                    raise AssertionError(
                        f"training source {source.id} contains a {row.get('source_id')} label"
                    )
