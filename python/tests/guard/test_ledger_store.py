"""Crash-safe, multi-writer persistence for the accountability ledger."""
import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from orderguard_guard.accountability import Ledger
from orderguard_guard.ledger_store import LedgerStore, LedgerStoreError


def ledger_with(text, at="2026-03-18T00:00:00Z"):
    lg = Ledger()
    lg.add("promise", text, at)
    return lg


def payload_of(path):
    envelope = json.loads(path.read_text())
    canonical = json.dumps(envelope["payload"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert envelope["checksum"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return envelope["payload"]


def test_save_load_roundtrip_carries_a_checksum_and_private_mode(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    lg = ledger_with("I will send the monthly packet.")
    lg.set_constraint("max_position_pct", "8%", "2026-03-18T00:00:00Z")

    store.save(lg)
    loaded = store.load()

    assert loaded == lg
    assert payload_of(path)["items"][0]["text"] == "I will send the monthly packet."
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE((tmp_path / "ledger.json.lock").stat().st_mode) == 0o600


def test_missing_store_starts_empty_without_confusing_absence_with_corruption(tmp_path):
    loaded = LedgerStore(tmp_path / "ledger.json").load()
    assert loaded == Ledger()


def test_edit_loads_yields_and_saves_and_an_error_does_not_write(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("first"))

    with store.edit() as lg:
        lg.add("request", "second", "2026-03-18T00:00:01Z")
    assert [i["text"] for i in store.load().items] == ["first", "second"]

    with pytest.raises(RuntimeError, match="do not save"):
        with store.edit() as lg:
            lg.add("request", "third", "2026-03-18T00:00:02Z")
            raise RuntimeError("do not save")
    assert [i["text"] for i in store.load().items] == ["first", "second"]


def test_the_current_file_plus_four_rotations_are_the_last_five_versions(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    for n in range(7):
        store.save(ledger_with(f"version {n}"))

    names = sorted(p.name for p in tmp_path.iterdir() if p.name.startswith("ledger.json.") and p.name != "ledger.json.lock")
    assert names == ["ledger.json.1", "ledger.json.2", "ledger.json.3", "ledger.json.4"]
    assert payload_of(path)["items"][0]["text"] == "version 6"
    assert [payload_of(tmp_path / f"ledger.json.{n}")["items"][0]["text"] for n in range(1, 5)] == [
        "version 5", "version 4", "version 3", "version 2",
    ]
    assert all(stat.S_IMODE((tmp_path / f"ledger.json.{n}").stat().st_mode) == 0o600 for n in range(1, 5))


def test_truncated_current_file_recovers_the_newest_good_version_and_reports_it(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("old but good"))
    store.save(ledger_with("new but truncated"))
    path.write_text('{"format": "orderguard-ledger/v1", "checksum":')

    with pytest.warns(RuntimeWarning, match="recovered ledger"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["old but good"]
    assert store.last_recovery is not None
    assert store.last_recovery["recovered_from"].endswith("ledger.json.1")
    assert "not valid JSON" in store.last_recovery["reason"]


def test_the_newest_good_rotation_wins_when_more_than_one_newer_file_is_bad(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    for n in range(4):
        store.save(ledger_with(f"version {n}"))
    path.write_text("cut off")
    (tmp_path / "ledger.json.1").write_text("also cut off")

    with pytest.warns(RuntimeWarning, match="recovered ledger"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["version 1"]
    assert store.last_recovery["recovered_from"].endswith("ledger.json.2")


def test_silent_damage_is_found_by_the_checksum_instead_of_accepted(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("faithful copy"))
    store.save(ledger_with("silently damaged"))
    envelope = json.loads(path.read_text())
    envelope["payload"]["items"][0]["text"] = "changed without updating the checksum"
    path.write_text(json.dumps(envelope, indent=1))

    with pytest.warns(RuntimeWarning, match="checksum"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["faithful copy"]


def test_a_valid_json_file_without_a_checksum_is_not_a_ledger(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"items": [], "constraints": {}, "seq": 0, "over": []}))

    with pytest.raises(LedgerStoreError, match="checksum"):
        LedgerStore(path).load()


def test_no_good_version_raises_rather_than_reporting_an_empty_ledger(tmp_path):
    path = tmp_path / "ledger.json"
    path.write_text("not json")

    with pytest.raises(LedgerStoreError, match="no readable ledger"):
        LedgerStore(path).load()


def test_a_failed_final_rename_leaves_the_previous_bytes_in_place(tmp_path, monkeypatch):
    import orderguard_guard.ledger_store as ledger_store

    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("before"))
    before = path.read_bytes()
    real_replace = os.replace

    def fail_for_current(src, dst):
        if Path(dst) == path:
            raise OSError("simulated crash before rename")
        return real_replace(src, dst)

    monkeypatch.setattr(ledger_store.os, "replace", fail_for_current)
    with pytest.raises(OSError, match="simulated crash"):
        store.save(ledger_with("after"))
    monkeypatch.undo()

    assert path.read_bytes() == before
    assert store.load().items[0]["text"] == "before"
    assert not list(tmp_path.glob("*.stage"))


def test_two_processes_editing_at_once_do_not_lose_an_update(tmp_path):
    path = tmp_path / "ledger.json"
    python_path = Path(__file__).resolve().parents[2]
    child = """
import sys, time
from orderguard_guard.ledger_store import LedgerStore
store = LedgerStore(sys.argv[1])
with store.edit() as ledger:
    time.sleep(0.05)
    for n in range(50):
        ledger.add("promise", sys.argv[2] + "-" + str(n), "2026-03-18T00:00:00Z")
"""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(python_path) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    cmd = [sys.executable, "-c", child, str(path)]
    procs = [subprocess.Popen(cmd + [tag], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
             for tag in ("alpha", "beta")]
    for p in procs:
        out, err = p.communicate(timeout=20)
        assert p.returncode == 0, err or out

    loaded = LedgerStore(path).load()
    texts = {i["text"] for i in loaded.items}
    assert len(loaded.items) == 100
    assert loaded.seq == 100
    assert texts == {f"{tag}-{n}" for tag in ("alpha", "beta") for n in range(50)}


def test_a_damaged_current_file_is_not_rotated_into_the_backups(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("first good"))
    store.save(ledger_with("second good"))
    path.write_text("cut off")

    store.save(ledger_with("third good"))

    assert payload_of(tmp_path / "ledger.json.1")["items"][0]["text"] == "first good"
    assert not (tmp_path / "ledger.json.2").exists(), "no valid current version was available to enter the rotations"
    assert payload_of(path)["items"][0]["text"] == "third good"
    assert store.load().items[0]["text"] == "third good"


def test_a_missing_current_file_recovers_the_newest_surviving_rotation_and_reports_it(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("kept in the rotations"))
    with store.edit() as lg:
        lg.add("promise", "only in the current file", "2026-03-18T00:00:01Z")
    path.unlink()

    with pytest.warns(RuntimeWarning, match="current ledger is missing"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["kept in the rotations"]
    assert store.last_recovery is not None
    assert store.last_recovery["recovered_from"].endswith("ledger.json.1")


def test_saves_after_damage_keep_every_rotation_slot_trustworthy(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("first promise"))
    store.save(ledger_with("second promise"))
    path.write_text("silently damaged")
    store.save(ledger_with("after damage 0"))
    store.save(ledger_with("after damage 1"))

    present = [path] + [tmp_path / f"ledger.json.{n}" for n in range(1, 5) if (tmp_path / f"ledger.json.{n}").exists()]
    for p in present:       # payload_of verifies the checksum, so damaged bytes in any slot fail here
        payload_of(p)
    assert [i["text"] for i in store.load().items] == ["after damage 1"]


def test_a_too_deeply_nested_current_file_is_rejected_and_does_not_wedge_save(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    path.write_bytes(b"[" * 60000 + b"]" * 60000)

    with pytest.warns(RuntimeWarning, match="recovered ledger"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]
    assert "nested too deeply" in store.last_recovery["reason"]

    store.save(ledger_with("after the deeply nested damage"))
    assert [i["text"] for i in store.load().items] == ["after the deeply nested damage"]
    assert payload_of(tmp_path / "ledger.json.1")["items"][0]["text"] == "the newest good backup"


@pytest.mark.parametrize("damage", ["corrupt", "missing"])
def test_a_save_without_a_valid_current_version_leaves_the_rotation_chain_in_place(tmp_path, damage):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    for n in range(5):
        store.save(ledger_with(f"version {n}"))
    if damage == "corrupt":
        path.write_text("cut off")
    else:
        path.unlink()

    store.save(ledger_with("version 5"))

    assert payload_of(path)["items"][0]["text"] == "version 5"
    assert [payload_of(tmp_path / f"ledger.json.{n}")["items"][0]["text"] for n in range(1, 5)] == [
        "version 3", "version 2", "version 1", "version 0",
    ]


def test_nested_operations_on_a_held_lock_fail_closed_instead_of_deadlocking(tmp_path):
    path = tmp_path / "ledger.json"
    python_path = Path(__file__).resolve().parents[2]
    child = """
import sys
from orderguard_guard.ledger_store import LedgerStore, LedgerStoreError
store = LedgerStore(sys.argv[1])
again = LedgerStore(sys.argv[1])

def nested_edit():
    with store.edit():
        pass

with store.edit() as ledger:
    attempts = [
        ("load", lambda: store.load()),
        ("save", lambda: store.save(ledger)),
        ("edit", nested_edit),
        ("another store", lambda: again.load()),
    ]
    for name, attempt in attempts:
        try:
            attempt()
        except LedgerStoreError as exc:
            if "nested operation" not in str(exc):
                raise
        else:
            raise SystemExit(name + " did not fail closed")
print("all nested operations failed closed")
"""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(python_path) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    result = subprocess.run([sys.executable, "-c", child, str(path)], capture_output=True, text=True, env=env, timeout=5)

    assert result.returncode == 0, result.stderr or result.stdout
    assert "all nested operations failed closed" in result.stdout


def test_a_non_ascii_checksum_is_rejected_and_save_can_replace_the_damaged_file(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    envelope = json.loads(path.read_text())
    envelope["checksum"] = "café"
    path.write_text(json.dumps(envelope, indent=1, ensure_ascii=False))

    with pytest.warns(RuntimeWarning, match="checksum mismatch"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]
    store.save(ledger_with("after the non-ascii checksum damage"))
    assert [i["text"] for i in store.load().items] == ["after the non-ascii checksum damage"]


def test_a_lone_surrogate_in_a_rejected_current_file_does_not_bypass_recovery_or_wedge_save(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    damaged = {
        "format": "orderguard-ledger/v1",
        "checksum": "x",
        "payload": {"items": [{"text": "lone surrogate " + chr(0xD800)}], "constraints": {}, "seq": 1, "over": []},
    }
    path.write_text(json.dumps(damaged))

    with pytest.warns(RuntimeWarning, match="checksum mismatch"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]
    assert store.last_recovery is not None
    assert "checksum mismatch" in store.last_recovery["reason"]

    store.save(ledger_with("after the surrogate damage"))
    assert [i["text"] for i in store.load().items] == ["after the surrogate damage"]


def test_a_valid_ledger_containing_a_lone_surrogate_can_be_saved_and_loaded(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    lg = ledger_with("a lone surrogate " + chr(0xD800) + " in a promise")

    store.save(lg)

    assert store.load() == lg
    raw = path.read_bytes()
    raw.decode("utf-8")
    assert b"\\ud800" in raw


def test_a_json_constant_outside_the_json_standard_is_rejected_even_with_a_matching_checksum(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    payload = json.loads(ledger_with("not strict json").dumps())
    payload["items"][0]["extra"] = float("nan")
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    envelope = {"format": "orderguard-ledger/v1", "checksum": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                "payload": payload}
    path.write_text(json.dumps(envelope, indent=1))

    with pytest.warns(RuntimeWarning, match="not valid JSON"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]


def test_text_json_cannot_represent_exactly_fails_closed_before_any_write(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("before"))
    before = path.read_bytes()
    unrepresentable = ledger_with("a surrogate pair " + chr(0xD800) + chr(0xDC00) + " is read back as one scalar")

    with pytest.raises(LedgerStoreError, match="without changing it"):
        store.save(unrepresentable)

    assert path.read_bytes() == before
    assert store.load().items[0]["text"] == "before"


def test_a_nonfinite_number_in_a_ledger_is_not_written_as_nonstandard_json(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("before"))
    before = path.read_bytes()
    lg = ledger_with("a number outside json")
    lg.items[0]["extra"] = float("inf")

    with pytest.raises(LedgerStoreError, match="not valid JSON"):
        store.save(lg)

    assert path.read_bytes() == before
    assert store.load().items[0]["text"] == "before"


def test_an_integer_too_large_for_the_json_parser_is_rejected_and_recovers(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    huge_number = "1" + "0" * 5000
    damaged = ('{"format":"orderguard-ledger/v1","checksum":"x","payload":{"items":[],"constraints":{},'
               f'"seq":{huge_number},"over":[]}}')
    path.write_text(damaged)

    with pytest.warns(RuntimeWarning, match="recovered ledger"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]


def test_a_json_number_that_overflows_to_infinity_is_rejected_and_recovers(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("the newest good backup"))
    store.save(ledger_with("the current file before damage"))
    payload = json.loads(ledger_with("overflowing number").dumps())
    payload["items"][0]["extra"] = float("inf")
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    envelope = {"format": "orderguard-ledger/v1", "checksum": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                "payload": payload}
    path.write_text(json.dumps(envelope, indent=1).replace("Infinity", "1e999"))

    with pytest.warns(RuntimeWarning, match="recovered ledger"):
        loaded = store.load()

    assert [i["text"] for i in loaded.items] == ["the newest good backup"]


def test_a_ledger_that_cannot_be_serialized_fails_with_a_store_error_before_writing(tmp_path):
    path = tmp_path / "ledger.json"
    store = LedgerStore(path)
    store.save(ledger_with("before"))
    before = path.read_bytes()
    lg = ledger_with("too large to serialize")
    lg.seq = 10 ** 5000

    with pytest.raises(LedgerStoreError, match="cannot be stored as JSON"):
        store.save(lg)

    assert path.read_bytes() == before
    assert store.load().items[0]["text"] == "before"
