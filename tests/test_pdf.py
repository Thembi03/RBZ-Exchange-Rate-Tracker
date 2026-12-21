from datetime import date
from decimal import Decimal

import pytest

from rate_tracker.parse import parse_pdf, parse_row

PDF = "tests/fixtures/2026-11-30.pdf"
DAY = date(2026, 11, 30)


def test_bulletin():
    rates = parse_pdf(PDF, DAY)
    by_code = {r.currency: r for r in rates}
    assert len(by_code) == len(rates) == 40
    assert by_code["GBP"].starred
    assert by_code["USD"].zwg_mid == Decimal("26.3897")
    assert by_code["ZAR"].mid == Decimal("17.36870")
    assert "MZN/MET" in by_code and "DEM" in by_code


def test_wrong_day():
    with pytest.raises(ValueError):
        parse_pdf(PDF, date(2026, 12, 1))


@pytest.mark.parametrize("bad", [None, "", "NaN", "1,2"])
def test_bad_rate(bad):
    with pytest.raises(ValueError):
        parse_row(["USD", "", bad, "1", "1", "1", "1", "1"])


def test_month_first():
    from rate_tracker.parse import extract_date
    assert extract_date([["Friday, December 4, 2026"]]) == date(2026, 12, 4)
