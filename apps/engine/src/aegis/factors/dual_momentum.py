from __future__ import annotations

import pandas as pd

from aegis.constants import BENCHMARK, MOMENTUM_LONG_DAYS


def trailing_return(close: pd.Series, lookback: int = MOMENTUM_LONG_DAYS) -> pd.Series:
    return close / close.shift(lookback) - 1.0


def is_risk_on(close: pd.DataFrame, as_of: pd.Timestamp | None = None) -> bool:
    if BENCHMARK not in close.columns:
        return False
    series = trailing_return(close[BENCHMARK])
    if as_of is not None:
        if as_of not in series.index:
            series = series.loc[:as_of]
        else:
            series = series.loc[:as_of]
    if series.empty or pd.isna(series.iloc[-1]):
        return False
    return bool(series.iloc[-1] > 0)
