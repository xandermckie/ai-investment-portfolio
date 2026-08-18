from __future__ import annotations

import numpy as np
import pandas as pd

from aegis.backtest.metrics import compute_metrics, equity_curve
from aegis.constants import COST_BPS


def test_equity_curve_compounds() -> None:
    rets = pd.Series([0.10, -0.10, 0.10])
    curve = equity_curve(rets, start_value=1.0)
    expected = 1.1 * 0.9 * 1.1
    assert abs(float(curve.iloc[-1]) - expected) < 1e-12


def test_metrics_vs_spy() -> None:
    idx = pd.bdate_range("2020-01-01", periods=252)
    strat = pd.Series(0.001, index=idx)
    spy = pd.Series(0.0004, index=idx)
    turnover = pd.Series(0.0, index=idx)
    metrics = compute_metrics(strat, spy, turnover, cost_bps=COST_BPS)
    assert metrics["cagr"] > metrics["spy_cagr"]
    assert metrics["excess_cagr"] > 0
    assert metrics["n_days"] == 252
    assert metrics["max_drawdown"] <= 0
    assert np.isfinite(metrics["sharpe"])
