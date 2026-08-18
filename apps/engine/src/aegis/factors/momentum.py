from __future__ import annotations

import pandas as pd

from aegis.constants import MOMENTUM_LONG_DAYS, MOMENTUM_SKIP_DAYS


def momentum_12_1(close: pd.DataFrame) -> pd.DataFrame:
    """12-month return skipping the most recent month. No lookahead."""
    lagged_skip = close.shift(MOMENTUM_SKIP_DAYS)
    lagged_long = close.shift(MOMENTUM_LONG_DAYS)
    return lagged_skip / lagged_long - 1.0
