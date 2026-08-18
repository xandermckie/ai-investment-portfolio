from aegis.factors.dual_momentum import is_risk_on
from aegis.factors.momentum import momentum_12_1
from aegis.factors.portfolio import build_target_weights
from aegis.factors.regime import classify_regime
from aegis.factors.vol_target import vol_scale

__all__ = [
    "build_target_weights",
    "classify_regime",
    "is_risk_on",
    "momentum_12_1",
    "vol_scale",
]
