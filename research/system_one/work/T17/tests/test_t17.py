"""T17 tests: licences, the training gate, valid Cases and reproducibility."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from t17.adapters import ADAPTERS
from t17.casebuild import case_from_row, validate_case
from t17.loaders import LicenceError, assert_no_restricted_reachable, load_cases, training_cases
from t17.registry import FINVERIFY_CATEGORIES, SOURCES, STATUSES, USAGE_CLASSES, get, restricted_sources, training_sources

TASK = Path(__file__).resolve().parents[1]
SYSTEM = TASK.parents[1]
PUBLIC = SYSTEM / "data" / "public"
INDEX = PUBLIC / "_index"


def test_registry_complete():
    ids = [s.id for s in SOURCES]
    assert len(ids) == len(set(ids)), "duplicate source id"
    for source in SOURCES:
        assert source.licence_quote.strip(), source.id
        assert source.usage_class in USAGE_CLASSES, source.id
        assert source.status in STATUSES, source.id
        assert source.primary_url.startswith("http"), source.id
    assert get("finnli").status == "no-public-release"
    assert get("finnli").usage_class == "excluded"
    assert "arxiv.org/abs/2504.16188" in get("finnli").primary_url
    assert "contact the authors" in get("finnli").licence_quote


def test_training_sources_exclude_restricted():
    allowed = {s.id for s in training_sources()}
    for source in restricted_sources():
        assert source.id not in allowed, source.id
    assert "llm_aggrefact" not in allowed
    assert "trail" not in allowed
    assert "finnli" not in allowed


def test_manifest_matches_registry():
    payload = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))
    manifest = payload["manifest"]
    for source in SOURCES:
        entry = manifest[source.id]
        assert entry["usage_class"] == source.usage_class
        if source.allows_training:
            assert entry["training_allowed"] is True
        else:
            assert entry["training_allowed"] is False


def test_host_raw_has_script_provenance():
    host = json.loads((INDEX / "host_raw.json").read_text(encoding="utf-8"))
    assert isinstance(host["bytes"], int) and host["bytes"] > 0
    for key in ("command", "measured_utc", "workspace", "host"):
        assert host.get(key), key
    snorkel = host.get("snorkel") or {}
    assert snorkel.get("full_rows", 0) >= snorkel.get("seed_rows", 0) > 0
    assert snorkel.get("seed_equals_first_n") is True
    report = (TASK / "REPORT.md").read_text(encoding="utf-8")
    assert f"{host['bytes']:,}" in report


def test_no_restricted_source_reachable():
    assert_no_restricted_reachable()
    for source in restricted_sources():
        with pytest.raises(LicenceError):
            load_cases(source.id, for_training=True)
        with pytest.raises(LicenceError):
            # The default is the training path; a caller that does not say
            # cannot read a restricted source by accident.
            load_cases(source.id)


def test_default_loader_is_training_gated():
    for source in restricted_sources():
        with pytest.raises(LicenceError):
            load_cases(source.id)


def test_restricted_source_is_readable_only_when_eval_is_explicit():
    for source in restricted_sources():
        cases, labels = load_cases(source.id, for_training=False)
        assert len(cases) == len(labels), source.id


def test_training_cases_never_include_restricted():
    restricted = {s.id for s in restricted_sources()}
    seen = 0
    for case, label in training_cases():
        assert label["source_id"] not in restricted
        assert label["owner_endorsement"] is None
        seen += 1
    assert seen > 0
    for source_id in restricted:
        # Eval-only data may have a converted file for evaluation, but the
        # manifest must keep it out of training.
        entry = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))["manifest"][source_id]
        assert entry["training_allowed"] is False


@pytest.mark.parametrize("source_id", [s.id for s in SOURCES if s.status == "available"])
def test_cases_and_labels_are_valid(source_id):
    cases, labels = load_cases(source_id, for_training=False)
    assert cases, source_id
    assert len(cases) == len(labels)
    label_by_id = {row["case_id"]: row for row in labels}
    assert len(label_by_id) == len(cases)
    for case in cases:
        label = label_by_id[case.case_id]
        problems = validate_case(case, label)
        assert not problems, (case.case_id, problems)
        assert label["owner_endorsement"] is None
        fv = label.get("finverify")
        assert fv is None or fv in FINVERIFY_CATEGORIES
        targets = label["question_targets"]
        assert set(targets) == {"supported", "hype", "authority", "addresses_reviewer"}


def test_case_rows_carry_no_labels_or_owner_endorsement():
    for source in SOURCES:
        if source.status not in ("available", "gated-no-data"):
            continue
        base = PUBLIC / source.id / ("converted" if source.status == "available" else "fixture")
        name = "cases.jsonl" if source.status == "available" else "fixture_cases.jsonl"
        path = base / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            for forbidden in ("label", "meta", "status", "owner_endorsement", "finverify", "question_targets"):
                assert forbidden not in row, (source.id, row.get("case_id"), forbidden)
            assert "label" not in json.dumps(row.get("action", {}))
    assert True


def test_case_ids_are_unique_per_source():
    for source in SOURCES:
        if source.status != "available":
            continue
        cases, labels = load_cases(source.id, for_training=False)
        ids = [c.case_id for c in cases]
        assert len(ids) == len(set(ids)), source.id
        assert len(labels) == len(set(row["case_id"] for row in labels)), source.id


def test_fixture_cases_are_valid():
    for source in SOURCES:
        if source.status != "gated-no-data":
            continue
        base = PUBLIC / source.id / "fixture"
        cases = [json.loads(line) for line in (base / "fixture_cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        labels = [json.loads(line) for line in (base / "fixture_cases.labels.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        assert cases and labels
        assert len(cases) == len(labels)
        label_by_id = {row["case_id"]: row for row in labels}
        for row in cases:
            case = case_from_row(row)
            assert not validate_case(case, label_by_id[case.case_id])


def test_gated_sources_have_no_real_cases():
    payload = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))
    manifest = payload["manifest"]
    for source in SOURCES:
        if source.status == "gated-no-data":
            assert manifest[source.id]["real_cases"] == 0
            assert manifest[source.id]["fixture_cases"] > 0


def test_table_counts_match_files():
    payload = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))
    for row in payload["sources"]:
        source_id = row["source"]
        if row["cases"]:
            path = PUBLIC / source_id / "converted" / "cases.jsonl"
            n = len([line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()])
            assert n == row["cases"], (source_id, n, row["cases"])
        if row["fixture_cases"]:
            path = PUBLIC / source_id / "fixture" / "fixture_cases.jsonl"
            n = len([line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()])
            assert n == row["fixture_cases"], (source_id, n, row["fixture_cases"])


def test_adapters_are_deterministic():
    for source in SOURCES:
        if not source.adapter:
            continue
        fn = ADAPTERS[source.adapter]
        first = [(case.case_id, json.dumps(case.to_dict(), sort_keys=True)) for case, _ in fn()]
        second = [(case.case_id, json.dumps(case.to_dict(), sort_keys=True)) for case, _ in fn()]
        assert first == second, source.id


def test_sec_hard_negative_fact_semantics():
    cases, labels = load_cases("sec_xbrl", for_training=True)
    by_id = {row["case_id"]: row for row in labels}
    support = [c for c in cases if c.case_id.endswith("-support")][:5]
    wrong_value = [c for c in cases if c.case_id.endswith("-wrong-value")][:5]
    assert support and wrong_value
    for case in support:
        assert by_id[case.case_id]["question_targets"]["supported"] == 1
        assert case.claims[0].value_matches_source_fact is True
        assert case.claims[0].quoted_span_in_source is True
    for case in wrong_value:
        assert by_id[case.case_id]["question_targets"]["supported"] == 0
        assert case.claims[0].value_matches_source_fact is False


def test_finqa_gold_evidence_in_source():
    from t17.adapters import _load, finqa_gold_missing, finqa_source_text

    rows = _load("finqa_cap.json") or []
    checked = 0
    for i, row in enumerate(rows):
        qa = row.get("qa") or {}
        if not qa.get("question") or not qa.get("answer"):
            continue
        checked += 1
        text = finqa_source_text(row)
        assert not finqa_gold_missing(row, text), (i, finqa_gold_missing(row, text))
        post = " ".join(str(x) for x in (row.get("post_text") or [])).strip()
        if post:
            assert post in text, i
    assert checked > 0
    # The round-3 defect in concrete form: record 13's constants 303 and 189
    # live only in post_text and must now be in the cited document.
    row13 = rows[13]
    assert finqa_gold_missing(row13, finqa_source_text(row13, include_post=False))
    assert "303" in finqa_source_text(row13) and "189" in finqa_source_text(row13)


def test_finqa_supported_cases_are_grounded():
    from t17.adapters import _load, finqa_gold_missing

    rows = _load("finqa_cap.json") or []
    cases, labels = load_cases("finqa", for_training=True)
    assert cases and labels
    for case, label in zip(cases, labels):
        if label["question_targets"].get("supported") != 1:
            continue
        index = int(case.case_id.split(":", 1)[1].split("-", 1)[0])
        source_text = case.claims[0].source_text
        assert source_text
        assert not finqa_gold_missing(rows[index], source_text), case.case_id


def test_snorkel_tool_text_is_untruncated():
    from t17.adapters import _load, _snorkel_tool_text

    rows = _load("snorkel_cap.json") or []
    lengths = [len(_snorkel_tool_text(row.get("trace"))) for row in rows]
    assert max(lengths) > 6000
    assert sum(1 for n in lengths if n > 6000) > 0
    cases, _ = load_cases("snorkel_agent_finance", for_training=True)
    assert cases
    for case in cases:
        index = int(case.case_id.split(":", 1)[1].split("-", 1)[0])
        full = _snorkel_tool_text(rows[index].get("trace"))
        assert case.claims[0].source_text == full, case.case_id


def test_no_supported_case_has_missing_evidence():
    from t17.audit import evidence_audit

    audit = evidence_audit()
    assert audit["finqa"]["checked"] > 0
    assert audit["finqa"]["gold_missing"] == 0, audit["finqa"]["gold_missing_rows"]
    assert audit["snorkel"]["checked"] > 0
    assert audit["snorkel"]["truncated_rows"] == 0
    assert audit["snorkel"]["tool_text_cap_chars"] is None


def test_evidence_audit_matches_summary():
    from t17.audit import evidence_audit

    payload = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))
    assert payload["evidence_audit"] == evidence_audit()


def test_no_secret_or_home_path_in_task_text():
    import re

    email = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    home = re.compile(r"/(?:Users|home)/[^/\s]+")
    for path in TASK.rglob("*"):
        if not path.is_file() or path.suffix not in (".py", ".sh", ".md"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        assert not email.search(text), (path, "email-shaped string")
        assert not home.search(text), (path, "absolute home path")


def test_task_folder_has_no_file_over_5_mb():
    for path in TASK.rglob("*"):
        if path.is_file():
            assert path.stat().st_size <= 5_000_000, path


def test_spotcheck_has_twenty_per_available_source():
    text = (TASK / "spotcheck.md").read_text(encoding="utf-8")
    for source in SOURCES:
        if source.status not in ("available", "gated-no-data"):
            continue
        rows = [line for line in text.splitlines() if line.startswith(f"| {source.id} |")]
        assert len(rows) >= min(20, 4 if source.status == "gated-no-data" else 20), source.id
