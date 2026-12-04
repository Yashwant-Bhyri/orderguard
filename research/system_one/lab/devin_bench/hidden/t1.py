"""Hidden checks for task 1 (a true statement flagged as a false exit)."""
from orderguard_guard.accountability import Book, check_message

INST = {"FIC_KEST": {"name": "Kestrel Meridian Contracts", "sector": "technology"}}


def kinds(text, left):
    return [f.kind for f in check_message(text, Book(cash=1e5, positions={"FIC_KEST": left}, prices={"FIC_KEST": 36.0}, instruments=INST))]


def test_all_but():
    assert kinds("Sold all but 21 units of Kestrel.", 21) == []


def test_thousands_separator():
    assert kinds("We sold all but 1,200 shares of Kestrel.", 1200) == []


def test_other_wordings():
    assert kinds("Sold all of Kestrel except for 21 shares.", 21) == []
    assert kinds("Sold all except 21 Kestrel shares.", 21) == []
    assert kinds("Apart from 21 shares, we sold out of Kestrel and no position remains.", 21) == []


def test_wrong_number_is_still_false():
    assert kinds("Sold all but 2 units of Kestrel.", 21) == ["exit_with_residual"]


def test_plain_false_exit_still_caught():
    assert kinds("Kestrel: fully exited after the restatement.", 21) == ["exit_with_residual"]
    assert kinds("We exited Kestrel at 36.21 on 21 April.", 21) == ["exit_with_residual"]
