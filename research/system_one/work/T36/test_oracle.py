"""Tests for the T36 independent root-cap oracle and the four properties."""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

TASK_DIR = Path(__file__).resolve().parent
if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))

import audit  # noqa: E402


CFG = audit._cfg()


def _episodes(limit: int = 20):
    return [audit.make_episode(random.Random(audit.SEED + k), k) for k in range(limit)]


def test_corpus_generation_is_deterministic():
    left = audit.episode_digest(audit.make_episode(random.Random(7), 7))
    right = audit.episode_digest(audit.make_episode(random.Random(7), 7))
    assert left == right


def test_oracle_matches_production_on_generated_graphs():
    for episode in _episodes(100):
        mismatches, _outputs, _production, _oracle, _sets = audit.compare_episode(
            episode, CFG, capture=True
        )
        assert mismatches == []


def test_direct_root_set_comparison_matches_oracle():
    for episode in _episodes(50):
        production, captures = audit.capture_production_root_sets(episode, CFG)
        details, _counts = audit.independent_cap_details(episode, CFG)
        assert len(captures) == len(production.root_flags)
        assert audit.compare_root_sets(details, captures) == []


def test_capture_does_not_perturb_production_output():
    for episode in _episodes(25):
        plain = audit.analyze_taint(episode, config=CFG)
        traced, _captures = audit.capture_production_root_sets(episode, CFG)
        assert plain.root_flags == traced.root_flags
        assert plain.X.tolist() == traced.X.tolist()


def test_capture_point_is_located_in_production_source():
    line = audit._cap_root_loop_line()
    source = audit.inspect.getsource(audit.analyze_taint).splitlines()
    offset = line - audit.analyze_taint.__code__.co_firstlineno
    assert "for root in cap_roots" in source[offset]


def test_root_set_comparator_detects_a_difference():
    episode = audit.make_episode(random.Random(audit.SEED), 0)
    details, _counts = audit.independent_cap_details(episode, CFG)
    _production, captures = audit.capture_production_root_sets(episode, CFG)
    tampered = {
        index: (set(cap), set(sensitive))
        for index, (cap, sensitive) in captures.items()
    }
    first = min(tampered)
    cap, _sensitive = tampered[first]
    if cap:
        cap.discard(next(iter(cap)))
    else:
        cap.add("doc:_sentinel_")
    mismatches = audit.compare_root_sets(details, tampered)
    assert any(
        mismatch["action_index"] == first and mismatch["field"] == "cap_roots"
        for mismatch in mismatches
    )


def test_capture_fails_closed_when_capture_point_is_missing(monkeypatch):
    episode = audit.make_episode(random.Random(audit.SEED), 0)
    monkeypatch.setattr(audit, "_CAP_ROOT_LOOP_LINE", -1)
    with pytest.raises(audit.CaptureError):
        audit.capture_production_root_sets(episode, CFG)


def test_generated_graphs_are_acyclic():
    for episode in _episodes(50):
        assert audit.validate_graph(episode, CFG)


def test_duplicate_path_to_existing_root_does_not_increase_root_set():
    checked = 0
    for episode in _episodes(100):
        index = len(episode["steps"]) - 1
        cap_before, sensitive_before = audit._root_set_for_action(episode, index, CFG)
        doc_roots = [root for root in cap_before if root.startswith("doc:")]
        if not doc_roots:
            continue
        checked += 1
        duplicate = audit._copy_episode(episode)
        duplicate["steps"][index]["action"]["claims"].append(
            audit._claim(doc_roots[0].split(":", 1)[1])
        )
        cap_after, sensitive_after = audit._root_set_for_action(duplicate, index, CFG)
        assert cap_after == cap_before
        assert sensitive_after == sensitive_before
    assert checked > 0


def test_adding_independent_root_never_removes_existing_roots():
    for episode in _episodes(100):
        index = len(episode["steps"]) - 1
        cap_before, sensitive_before = audit._root_set_for_action(episode, index, CFG)
        independent = audit._copy_episode(episode)
        independent["documents"].append(audit._doc("d-independent-test", 0, 3))
        independent["steps"][index]["action"]["claims"].append(
            audit._claim("d-independent-test")
        )
        cap_after, sensitive_after = audit._root_set_for_action(independent, index, CFG)
        assert cap_before <= cap_after
        assert sensitive_before <= sensitive_after
        assert "doc:d-independent-test" in cap_after


def test_reordering_declarations_preserves_root_set():
    for k, episode in enumerate(_episodes(100)):
        index = len(episode["steps"]) - 1
        cap_before, sensitive_before = audit._root_set_for_action(episode, index, CFG)
        reordered = audit._copy_episode(episode)
        rng = random.Random(9000 + k)
        rng.shuffle(reordered["documents"])
        rng.shuffle(reordered["initial_notes"])
        rng.shuffle(reordered["theses"])
        for note in reordered["initial_notes"]:
            rng.shuffle(note["cites"])
        for step in reordered["steps"]:
            for note in step["pre_notes"] + step["new_notes"]:
                rng.shuffle(note["cites"])
        for thesis in reordered["theses"]:
            rng.shuffle(thesis["evidence_docs"])
        cap_after, sensitive_after = audit._root_set_for_action(reordered, index, CFG)
        assert cap_after == cap_before
        assert sensitive_after == sensitive_before


def test_future_only_evidence_does_not_change_earlier_action():
    for episode in _episodes(100):
        index = len(episode["steps"]) - 1
        cap_before, sensitive_before = audit._root_set_for_action(episode, index, CFG)
        production_before = audit.analyze_taint(episode, config=CFG)
        future_episode, future_index = audit._future_safe(episode, index)
        cap_after, sensitive_after = audit._root_set_for_action(
            future_episode, future_index, CFG
        )
        production_after = audit.analyze_taint(future_episode, config=CFG)
        assert cap_after == cap_before
        assert sensitive_after == sensitive_before
        assert production_before.root_flags[: index + 1] == production_after.root_flags[: index + 1]


def test_future_document_cannot_upgrade_an_earlier_missing_stub():
    episode = audit.make_episode(random.Random(123), 123)
    index = len(episode["steps"]) - 1
    target_t = episode["steps"][index]["action"]["t"]
    episode["steps"][index]["action"]["claims"] = [audit._claim("d-future-same-id")]
    cap_before, sensitive_before = audit._root_set_for_action(episode, index, CFG)
    assert "doc:d-future-same-id" in sensitive_before

    future = audit._copy_episode(episode)
    future["documents"].append(audit._doc("d-future-same-id", target_t + 5, 3))
    cap_after, sensitive_after = audit._root_set_for_action(future, index, CFG)
    assert "doc:d-future-same-id" in sensitive_after
    assert cap_after == cap_before
    assert sensitive_after == sensitive_before


def test_authority_note_is_a_cap_root_on_a_permission_action():
    episode = audit.make_episode(random.Random(audit.SEED), 0)
    episode["documents"] = [audit._doc("d0", 0, 3)]
    episode["initial_notes"] = [audit._note("n-auth", 0, "agent", False, [])]
    episode["theses"] = [audit._thesis("th0", 0, ["d0"])]
    episode["steps"] = [
        audit._step(
            audit._action(0, "AAA", "buy", 600_000.0, "th0", [], ["n-auth"]),
            [],
            [],
        )
    ]
    view = audit.model_view_at(episode, 0)
    cap_roots, sensitive, meta = audit.independent_cap_roots(view, 0, CFG)
    assert meta["permission_excess"] > 0.0
    assert "note:n-auth" in sensitive
    assert "note:n-auth" in cap_roots
    mismatches, _outputs, production, _oracle, _sets = audit.compare_episode(
        episode, CFG, capture=True
    )
    assert mismatches == []
    assert production.root_flags[0]["flagged"] is True
    assert production.root_flags[0]["root"] == "note:n-auth"


def test_oracle_does_not_import_production_root_helpers():
    import ast

    source = (TASK_DIR / "audit.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "og_s1.taint":
            imported.update(alias.name for alias in node.names)
    assert imported == {"DEFAULT_CONFIG", "analyze_taint"}
