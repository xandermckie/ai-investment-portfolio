from __future__ import annotations

from typing import Any

import pandas as pd

from aegis.backtest.metrics import compute_metrics, drawdown_series, equity_curve
from aegis.constants import BENCHMARK, COST_RATE
from aegis.factors.portfolio import build_target_weights, month_end_dates


def run_backtest(
    close: pd.DataFrame,
    open_prices: pd.DataFrame | None = None,
    cost_rate: float = COST_RATE,
) -> dict[str, Any]:
    """Monthly rebalance, weights applied the next session (no lookahead)."""
    if BENCHMARK not in close.columns:
        raise ValueError("benchmark missing from price panel")
    panel = close.sort_index().dropna(how="all")
    rebalance_days = month_end_dates(panel.index)
    # Need enough history for 12-1 momentum
    eligible = [ts for ts in rebalance_days if ts >= panel.index[min(len(panel.index) - 1, 260)]]
    if len(rebalance_days) < 14:
        raise ValueError("not enough history for a 12-1 momentum backtest")

    weight_rows: list[pd.Series] = []
    for ts in rebalance_days:
        loc = panel.index.get_loc(ts)
        if isinstance(loc, slice) or loc < 260:
            continue
        try:
            result = build_target_weights(panel, as_of=ts)
        except (ValueError, KeyError, IndexError):
            continue
        weights = pd.Series(result["weights"], dtype=float)
        weights.name = ts
        weight_rows.append(weights)

    if len(weight_rows) < 6:
        raise ValueError("could not form enough rebalance snapshots")

    target = pd.DataFrame(weight_rows).fillna(0.0)
    target = target.reindex(panel.index).ffill().fillna(0.0)
    # Apply known-at-close weights starting the next trading day
    positioned = target.shift(1).fillna(0.0)

    asset_returns = panel.pct_change().fillna(0.0)
    if open_prices is not None and not open_prices.empty:
        # Next-open execution approximation: return from today's open to next open
        aligned_open = open_prices.reindex(panel.index).ffill()
        asset_returns = aligned_open.pct_change().fillna(0.0)

    common_cols = [col for col in positioned.columns if col in asset_returns.columns]
    gross = positioned[common_cols].mul(asset_returns[common_cols]).sum(axis=1)
    turnover = positioned.diff().abs().sum(axis=1) / 2.0
    costs = turnover * cost_rate
    net = gross - costs
    spy = asset_returns[BENCHMARK].reindex(net.index).fillna(0.0)

    # Drop warm-up zeros
    active = positioned.sum(axis=1) > 0
    net = net.loc[active]
    spy = spy.loc[net.index]
    turnover = turnover.loc[net.index]
    metrics = compute_metrics(net, spy, turnover)

    strat_eq = equity_curve(net)
    spy_eq = equity_curve(spy)
    dd = drawdown_series(strat_eq)
    equity = [
        {
            "date": ts.strftime("%Y-%m-%d"),
            "strategy": float(strat_eq.loc[ts]),
            "spy": float(spy_eq.loc[ts]),
            "drawdown": float(dd.loc[ts]),
        }
        for ts in strat_eq.index
    ]
    return {
        "metrics": metrics,
        "equity": equity,
        "last_weights": positioned.iloc[-1][positioned.iloc[-1] > 1e-8].to_dict(),
    }
