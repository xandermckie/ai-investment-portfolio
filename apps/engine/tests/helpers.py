from __future__ import annotations

import numpy as np
import pandas as pd

from aegis.constants import UNIVERSE


def synthetic_close(periods: int = 800, seed: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    index = pd.bdate_range("2018-01-02", periods=periods)
    data: dict[str, np.ndarray] = {}
    for offset, symbol in enumerate(UNIVERSE):
        drift = 0.0002 + offset * 0.00002
        rets = rng.normal(drift, 0.01, size=periods)
        data[symbol] = 100.0 * np.exp(np.cumsum(rets))
    return pd.DataFrame(data, index=index)
