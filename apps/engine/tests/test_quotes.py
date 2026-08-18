import pytest

from aegis.ingest.live_quotes import merge_live_over_eod


def test_quotes_merge_prefers_live_last() -> None:
    eod = [{"symbol": "SPY", "last": 100.0, "change_pct": 0.02, "ts": None}]
    live = {"SPY": {"last": 101.0, "ts": "2026-08-18T14:00:00+00:00"}}
    source, as_of, quotes = merge_live_over_eod(eod, live)
    assert source == "iex"
    assert as_of == "2026-08-18T14:00:00+00:00"
    assert quotes[0]["last"] == 101.0
    assert quotes[0]["change_pct"] == pytest.approx(0.01)


def test_quotes_merge_stays_eod_without_live() -> None:
    eod = [{"symbol": "SPY", "last": 100.0, "change_pct": 0.02, "ts": None}]
    source, as_of, quotes = merge_live_over_eod(eod, {})
    assert source == "eod"
    assert as_of is None
    assert quotes[0]["last"] == 100.0
    assert quotes[0]["change_pct"] == 0.02
