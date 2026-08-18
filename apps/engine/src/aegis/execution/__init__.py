from __future__ import annotations

from typing import Protocol

from aegis.constants import UNIVERSE


class Broker(Protocol):
    name: str

    def rebalance(self, target_weights: dict[str, float], prices: dict[str, float]) -> list[dict[str, object]]:
        ...

    def positions(self) -> dict[str, float]:
        ...

    def equity(self, prices: dict[str, float]) -> float:
        ...


def validate_symbols(weights: dict[str, float]) -> dict[str, float]:
    allowed = set(UNIVERSE)
    cleaned: dict[str, float] = {}
    for symbol, weight in weights.items():
        ticker = symbol.upper().strip()
        if ticker not in allowed:
            continue
        if weight <= 0:
            continue
        cleaned[ticker] = float(weight)
    return cleaned
