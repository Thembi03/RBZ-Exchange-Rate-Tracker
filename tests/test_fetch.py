from datetime import date
from unittest.mock import Mock, patch

import pytest

from rate_tracker.fetch import build_url, fetch

DAY = date(2026, 12, 1)


@patch("rate_tracker.fetch.requests.get")
def test_fallback(get, tmp_path):
    assert build_url(DAY).endswith("/2026/December/RATES_1_DECEMBER_2026.pdf")
    get.side_effect = [Mock(status_code=404), Mock(status_code=200, content=b"%PDF-demo")]
    assert fetch(DAY, tmp_path).read_bytes() == b"%PDF-demo"
    assert "RATES_01_" in get.call_args.args[0]
    assert fetch(DAY, tmp_path).name == "2026-12-01.pdf"
    assert get.call_count == 2


@patch("rate_tracker.fetch.requests.get")
def test_missing_and_html(get, tmp_path):
    get.return_value.status_code = 404
    assert fetch(DAY, tmp_path) is None
    get.return_value.status_code = 200
    get.return_value.content = b"<html>"
    with pytest.raises(ValueError):
        fetch(DAY, tmp_path)
