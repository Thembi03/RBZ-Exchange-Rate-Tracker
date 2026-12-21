from datetime import date, timedelta
from decimal import Decimal

import pytest

from rate_tracker.parse import parse_pdf
from rate_tracker.storage import history, save


def test_atomic_history(tmp_path):
    db = tmp_path / "rates.sqlite"
    day = date(2026, 11, 30)
    rates = parse_pdf("tests/fixtures/2026-11-30.pdf", day)
    save(day, rates, db)
    save(day, rates, db)
    assert len(history(path=db)) == 40
    usd = rates[0]
    for invalid in [[], rates + [usd], [usd._replace(bid=Decimal("-1"))],
                    [usd._replace(bid=Decimal("0"))], [usd._replace(ask=Decimal("2"))]]:
        with pytest.raises(ValueError):
            save(day + timedelta(days=1), invalid, db)
    assert history("USD", db)[0]["zwg_mid"] == "26.3897"
    assert len(history("USD", db)) == 1
