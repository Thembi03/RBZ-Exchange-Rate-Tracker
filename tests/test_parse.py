from decimal import Decimal

from rate_tracker.parse import clean_number


def test_clean_number_removes_space():
    assert clean_number("1 7.36870") == Decimal("17.36870")