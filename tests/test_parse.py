import pytest

from decimal import Decimal

from rate_tracker.parse import clean_number


def test_clean_number_removes_space():
    assert clean_number("1 7.36870") == Decimal("17.36870")
    
    
def test_clean_number_removes_commas():
    assert clean_number("1 ,733.67000") == Decimal("1733.67000")
    
def test_clean_number_rejects_text():
    with pytest.raises(ValueError):
        clean_number("ZWG")