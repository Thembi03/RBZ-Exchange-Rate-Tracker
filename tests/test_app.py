from fastapi.testclient import TestClient

from rate_tracker import api
from rate_tracker.stats import summary


def test_statistics():
    assert summary([{"zwg_mid": "1"}])["change_pct"] is None
    rows = [{"zwg_mid": str(2**n)} for n in range(8)]
    assert summary(rows) == {"change_pct": "100.0000", "mean_7": "36.28571",
                              "volatility_7_pct": "0.0000"}


def test_api(monkeypatch):
    monkeypatch.setattr(api, "history", lambda c: [{"zwg_mid": "1.00"}] if c == "ZMW/ZMK" else [])
    client = TestClient(api.app)
    assert client.get("/rates?currency=unknown").status_code == 404
    result = client.get("/rates?currency=zmw/zmk")
    assert result.json()["quotes"][0]["zwg_mid"] == "1.00"
