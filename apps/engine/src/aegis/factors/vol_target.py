from __future__ import annotations

import numpy as np
import pandas as pd

from aegis.constants import MAX_GROSS_EXPOSURE, TARGET_VOL, TRADING_DAYS_PER_YEAR, VOL_LOOKBACK_DAYS


def realized_vol(returns: pd.Series, lookback: int = VOL_LOOKBACK_DAYS) -> float:
    window = returns.dropna().tail(lookback)
    if len(window) < max(5, lookback // 2):
        return float("nan")
    return float(window.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))


def vol_scale(
    trailing_vol: float,
    target_vol: float = TARGET_VOL,
    max_gross: float = MAX_GROSS_EXPOSURE,
) -> float:
    """Scale exposure down to the target vol. Long-only: never lever above max_gross."""
    if trailing_vol is None or np.isnan(trailing_vol) or trailing_vol <= 0:
        return 1.0
    raw = target_vol / trailing_vol
    return float(min(max_gross, max(0.0, raw)))
