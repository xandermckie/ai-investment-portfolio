from __future__ import annotations

from aegis.constants import MAX_CLUSTER_WEIGHT, MAX_NAME_WEIGHT, MOMENTUM_LONG_DAYS, MOMENTUM_SKIP_DAYS
from aegis.factors.momentum import momentum_12_1
from aegis.factors.portfolio import apply_risk_caps, build_target_weights
from aegis.factors.vol_target import vol_scale
from tests.helpers import synthetic_close


def test_momentum_uses_only_past_prices() -> None:
    close = synthetic_close(periods=300)
    scores = momentum_12_1(close)
    as_of = close.index[MOMENTUM_LONG_DAYS + 5]
    spy = close["SPY"]
    expected = spy.shift(MOMENTUM_SKIP_DAYS).loc[as_of] / spy.shift(MOMENTUM_LONG_DAYS).loc[as_of] - 1
    assert abs(float(scores.loc[as_of, "SPY"]) - float(expected)) < 1e-12


def test_vol_scale_never_levers() -> None:
    assert vol_scale(0.06) == 1.0
    assert 0 < vol_scale(0.24) < 1.0
    assert vol_scale(float("nan")) == 1.0


def test_risk_caps_name_and_cluster() -> None:
    import pandas as pd

    heavy = pd.Series({"SPY": 0.5, "QQQ": 0.4, "IWM": 0.1})
    capped = apply_risk_caps(heavy)
    assert float(capped.max()) <= MAX_NAME_WEIGHT + 1e-9
    assert float(capped[["SPY", "QQQ", "IWM"]].sum()) <= MAX_CLUSTER_WEIGHT + 1e-9
    assert abs(float(capped.sum()) - 0.40) < 1e-8


def test_build_target_weights_long_only() -> None:
    close = synthetic_close()
    result = build_target_weights(close)
    assert result["cash_weight"] >= -1e-9
    weights = result["weights"]
    assert all(value >= 0 for value in weights.values())
    assert len(result["holdings"]) <= 10
    assert result["as_of"]
