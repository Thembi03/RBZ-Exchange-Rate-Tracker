import pytest

from decimal import Decimal

from rate_tracker.parse import clean_number, is_data_row


def test_clean_number_removes_space():
    assert clean_number("1 7.36870") == Decimal("17.36870")


def test_clean_number_removes_commas():
    assert clean_number("1 ,733.67000") == Decimal("1733.67000")

def test_clean_number_rejects_text():
    with pytest.raises(ValueError):
        clean_number("ZWG")


def test_accept_currency():
    for code in ("ZAR", "ZMW/ZMK"):
        assert is_data_row([code, "", "17.3657"])


def test_skip_labels():
    for code in ("CURRENCY", "INTERBANK RATE", "", None, "Monday, 30 November 2026"):
        assert not is_data_row([code])
