from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from aegis.constants import (
    CASH_PROXY,
    COST_RATE,
    MAX_CLUSTER_WEIGHT,
    MAX_NAME_WEIGHT,
    MAX_NAMES,
    OVERLAY_MIN_CONFIDENCE,
    OVERLAY_TILT_CAP,
    SAFE_ASSET,
    SECTOR_CLUSTERS,
    SYMBOL_TO_CLUSTER,
    TARGET_VOL,
    TOP_N,
    TRADING_DAYS_PER_YEAR,
    VOL_LOOKBACK_DAYS,
)
from aegis.factors.dual_momentum import is_risk_on
from aegis.factors.momentum import momentum_12_1
from aegis.factors.vol_target import realized_vol, vol_scale


def month_end_dates(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    marker = pd.Series(True, index=index)
    return pd.DatetimeIndex(marker.groupby(index.to_period("M")).tail(1).index)


def inverse_vol_weights(close: pd.DataFrame, symbols: list[str], as_of: pd.Timestamp) -> pd.Series:
    window = close.loc[:as_of, symbols].tail(VOL_LOOKBACK_DAYS + 1)
    rets = window.pct_change().dropna(how="all")
    vols = rets.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)
    vols = vols.replace(0, np.nan).dropna()
    if vols.empty:
        equal = pd.Series(1.0, index=symbols, dtype=float)
        return equal / equal.sum()
    inv = 1.0 / vols
    inv = inv / inv.sum()
    return inv


def apply_risk_caps(weights: pd.Series) -> pd.Series:
    """Cap names and clusters. Residual weight is cash, not renormalized."""
    w = weights.clip(lower=0.0).replace([np.inf, -np.inf], np.nan).dropna()
    w = w[w > 1e-8]
    if w.empty:
        return w
    if len(w) > MAX_NAMES:
        w = w.nlargest(MAX_NAMES)
    w = _normalize(w)
    w = w.clip(upper=MAX_NAME_WEIGHT)
    for members in SECTOR_CLUSTERS.values():
        present = [symbol for symbol in members if symbol in w.index]
        if not present:
            continue
        cluster_sum = float(w.loc[present].sum())
        if cluster_sum > MAX_CLUSTER_WEIGHT and cluster_sum > 0:
            w.loc[present] *= MAX_CLUSTER_WEIGHT / cluster_sum
    w = w.clip(upper=MAX_NAME_WEIGHT)
    return w[w > 1e-8]


def apply_overlay(
    base: pd.Series,
    tilts: dict[str, float],
    confidence: float,
    allowed: bool,
) -> tuple[pd.Series, bool]:
    if not allowed or confidence < OVERLAY_MIN_CONFIDENCE or not tilts:
        return base, False
    adjusted = base.copy()
    for symbol, raw_tilt in tilts.items():
        tilt = max(-OVERLAY_TILT_CAP, min(OVERLAY_TILT_CAP, float(raw_tilt)))
        if symbol in adjusted.index:
            adjusted.loc[symbol] = float(adjusted.loc[symbol]) + tilt
        elif tilt > 0:
            adjusted.loc[symbol] = tilt
    adjusted = apply_risk_caps(adjusted)
    if adjusted.empty:
        return base, False
    return adjusted, True


def build_target_weights(
    close: pd.DataFrame,
    as_of: pd.Timestamp | None = None,
    overlay_tilts: dict[str, float] | None = None,
    overlay_confidence: float = 0.0,
    overlay_allowed: bool = False,
) -> dict[str, Any]:
    if close.empty:
        raise ValueError("no price history")
    as_of_ts = pd.Timestamp(as_of or close.index.max())
    panel = close.loc[:as_of_ts].dropna(axis=1, how="all")
    scores = momentum_12_1(panel).loc[as_of_ts]
    risk_on = is_risk_on(panel, as_of_ts)
    safe = SAFE_ASSET if SAFE_ASSET in panel.columns else CASH_PROXY

    if not risk_on:
        raw = pd.Series({safe: 1.0}, dtype=float)
    else:
        ranked = scores.dropna().sort_values(ascending=False)
        ranked = ranked[ranked.index != CASH_PROXY]
        selected = [symbol for symbol in ranked.index[:TOP_N] if symbol in panel.columns]
        if not selected:
            raw = pd.Series({safe: 1.0}, dtype=float)
        else:
            raw = inverse_vol_weights(panel, selected, as_of_ts)

    capped = apply_risk_caps(raw)
    overlay_applied = False
    if overlay_tilts:
        capped, overlay_applied = apply_overlay(
            capped, overlay_tilts, overlay_confidence, overlay_allowed
        )

    synthetic = _synthetic_returns(panel, capped)
    trailing = realized_vol(synthetic)
    scale = vol_scale(trailing)
    scaled = capped * scale
    cash = max(0.0, 1.0 - float(scaled.sum()))

    holdings = []
    for symbol, weight in scaled.sort_values(ascending=False).items():
        score = scores.get(symbol)
        holdings.append(
            {
                "symbol": str(symbol),
                "weight": float(weight),
                "momentum_12_1": None if pd.isna(score) else float(score),
                "trailing_vol": _symbol_vol(panel, str(symbol), as_of_ts),
                "cluster": SYMBOL_TO_CLUSTER.get(str(symbol), "other"),
            }
        )

    return {
        "as_of": as_of_ts.strftime("%Y-%m-%d"),
        "risk_on": risk_on,
        "vol_scale": scale,
        "target_vol": TARGET_VOL,
        "trailing_vol": None if np.isnan(trailing) else trailing,
        "cash_weight": cash,
        "holdings": holdings,
        "weights": {row["symbol"]: row["weight"] for row in holdings},
        "overlay_applied": overlay_applied,
        "cost_rate": COST_RATE,
        "scores": {
            str(symbol): None if pd.isna(value) else float(value)
            for symbol, value in scores.items()
        },
    }


def _normalize(weights: pd.Series) -> pd.Series:
    total = float(weights.sum())
    if total <= 0:
        return weights * 0.0
    return weights / total


def _symbol_vol(close: pd.DataFrame, symbol: str, as_of: pd.Timestamp) -> float | None:
    if symbol not in close.columns:
        return None
    rets = close.loc[:as_of, symbol].pct_change().dropna()
    vol = realized_vol(rets)
    if np.isnan(vol):
        return None
    return vol


def _synthetic_returns(close: pd.DataFrame, weights: pd.Series) -> pd.Series:
    aligned = close[weights.index].pct_change().dropna(how="all")
    return aligned.fillna(0.0).mul(weights, axis=1).sum(axis=1)
