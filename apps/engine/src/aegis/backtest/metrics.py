from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from aegis.constants import BENCHMARK, COST_BPS, COST_RATE, TRADING_DAYS_PER_YEAR


def equity_curve(returns: pd.Series, start_value: float = 1.0) -> pd.Series:
    return (1.0 + returns.fillna(0.0)).cumprod() * start_value


def drawdown_series(equity: pd.Series) -> pd.Series:
    peak = equity.cummax()
    return equity / peak - 1.0


def compute_metrics(
    strategy_returns: pd.Series,
    benchmark_returns: pd.Series,
    turnover: pd.Series,
    cost_bps: float = COST_BPS,
) -> dict[str, Any]:
    strat = strategy_returns.dropna()
    bench = benchmark_returns.reindex(strat.index).fillna(0.0)
    if strat.empty:
        raise ValueError("no strategy returns")

    equity = equity_curve(strat)
    bench_equity = equity_curve(bench)
    dd = drawdown_series(equity)
    years = len(strat) / TRADING_DAYS_PER_YEAR
    total_return = float(equity.iloc[-1] / equity.iloc[0] - 1.0)
    spy_total = float(bench_equity.iloc[-1] / bench_equity.iloc[0] - 1.0)
    cagr = float(equity.iloc[-1] ** (1 / years) - 1.0) if years > 0 else 0.0
    spy_cagr = float(bench_equity.iloc[-1] ** (1 / years) - 1.0) if years > 0 else 0.0
    vol = float(strat.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
    spy_vol = float(bench.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
    sharpe = float(strat.mean() / strat.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)) if strat.std(ddof=1) > 0 else 0.0
    spy_sharpe = float(bench.mean() / bench.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)) if bench.std(ddof=1) > 0 else 0.0
    downside = strat[strat < 0]
    sortino = (
        float(strat.mean() / downside.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
        if len(downside) > 1 and downside.std(ddof=1) > 0
        else 0.0
    )
    hit = float((strat > bench).mean()) if len(strat) else 0.0
    avg_turnover = float(turnover.reindex(strat.index).fillna(0.0).mean())
    return {
        "cagr": cagr,
        "sharpe": sharpe,
        "sortino": sortino,
        "max_drawdown": float(dd.min()) if len(dd) else 0.0,
        "volatility": vol,
        "turnover": avg_turnover,
        "hit_rate": hit,
        "total_return": total_return,
        "spy_cagr": spy_cagr,
        "spy_sharpe": spy_sharpe,
        "spy_volatility": spy_vol,
        "spy_total_return": spy_total,
        "excess_cagr": cagr - spy_cagr,
        "start": strat.index.min().strftime("%Y-%m-%d"),
        "end": strat.index.max().strftime("%Y-%m-%d"),
        "cost_bps": cost_bps,
        "cost_rate": COST_RATE,
        "n_days": int(len(strat)),
    }


PERIODS_PER_YEAR: dict[str, int] = {"weekly": 52, "monthly": 12, "yearly": 1}


def future_value(principal: float, contribution: float, periods_per_year: int, years: float, annual_rate: float) -> float:
    n = periods_per_year * years
    if n == 0:
        return principal
    r = (1.0 + annual_rate) ** (1.0 / periods_per_year) - 1.0
    grown = principal * (1.0 + r) ** n
    if abs(r) < 1e-15:
        return grown + contribution * n
    return grown + contribution * (((1.0 + r) ** n - 1.0) / r)


def project_contributions(
    principal: float,
    contribution: float,
    frequency: str,
    years: int,
    strategy_cagr: float,
    spy_cagr: float,
) -> dict[str, Any]:
    if frequency not in PERIODS_PER_YEAR:
        raise ValueError("frequency must be weekly, monthly, or yearly")
    if years < 1 or years > 40:
        raise ValueError("years must be between 1 and 40")
    if principal < 0 or contribution < 0:
        raise ValueError("amounts must be >= 0")
    ppy = PERIODS_PER_YEAR[frequency]
    series = []
    for year in range(0, years + 1):
        series.append(
            {
                "year": year,
                "strategy": future_value(principal, contribution, ppy, year, strategy_cagr),
                "spy": future_value(principal, contribution, ppy, year, spy_cagr),
                "contributions": principal + contribution * ppy * year,
            }
        )
    last = series[-1]
    return {
        "principal": principal,
        "contribution": contribution,
        "frequency": frequency,
        "years": years,
        "strategy_cagr": strategy_cagr,
        "spy_cagr": spy_cagr,
        "strategy_end": last["strategy"],
        "spy_end": last["spy"],
        "contributed": last["contributions"],
        "profit": last["strategy"] - last["contributions"],
        "vs_spy": last["strategy"] - last["spy"],
        "series": series,
        "disclaimer": (
            "Historical compound of the backtest CAGR after 5 bp costs. Not a forecast."
        ),
    }
