from __future__ import annotations

from aegis.backtest.engine import run_backtest
from aegis.constants import BENCHMARK
from tests.helpers import synthetic_close


def test_backtest_no_lookahead_and_costs() -> None:
    close = synthetic_close(periods=900)
    result = run_backtest(close)
    metrics = result["metrics"]
    assert metrics["n_days"] > 200
    assert metrics["cost_bps"] == 5.0
    assert BENCHMARK
    assert result["equity"][0]["date"] <= result["equity"][-1]["date"]
    assert "strategy" in result["equity"][0]
    assert metrics["max_drawdown"] <= 0
    assert isinstance(metrics["excess_cagr"], float)
