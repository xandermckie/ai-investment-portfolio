from __future__ import annotations

from typing import Any

import pandas as pd

from aegis.constants import BENCHMARK


def classify_regime(macro: pd.DataFrame, close: pd.DataFrame) -> dict[str, Any]:
    """Map FRED series into a coarse risk regime. Overlay, not a forecast."""
    latest = _latest_by_series(macro)
    curve = latest.get("yield_curve")
    vix = latest.get("vix")
    unemployment = latest.get("unemployment")

    if BENCHMARK in close.columns and len(close[BENCHMARK].dropna()) >= 63:
        spy = close[BENCHMARK].dropna()
        trend_3m = float(spy.iloc[-1] / spy.iloc[-63] - 1.0)
    else:
        trend_3m = None

    inverted = curve is not None and curve < 0
    high_vol = vix is not None and vix >= 25
    rising_unemp = unemployment is not None and unemployment >= 5.5
    weak_trend = trend_3m is not None and trend_3m < 0

    if high_vol or (inverted and weak_trend) or (rising_unemp and weak_trend):
        label = "risk_off"
    elif weak_trend:
        label = "mixed"
    elif inverted:
        label = "cautious"
    else:
        label = "risk_on"

    return {
        "label": label,
        "yield_curve": curve,
        "vix": vix,
        "unemployment": unemployment,
        "spy_3m": trend_3m,
        "inverted_curve": inverted,
        "high_vol": high_vol,
    }


def _latest_by_series(macro: pd.DataFrame) -> dict[str, float]:
    if macro.empty or "series" not in macro.columns:
        return {}
    out: dict[str, float] = {}
    for series_name, group in macro.groupby("series"):
        ordered = group.dropna(subset=["value"]).sort_values("date")
        if ordered.empty:
            continue
        out[str(series_name)] = float(ordered.iloc[-1]["value"])
    return out
