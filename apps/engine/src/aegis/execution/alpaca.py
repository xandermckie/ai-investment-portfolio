from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session, sessionmaker

from aegis.db import Trade, is_kill_switch_on
from aegis.execution import validate_symbols


class AlpacaPaperBroker:
    name = "alpaca_paper"

    def __init__(self, api_key: str, secret_key: str, factory: sessionmaker[Session]) -> None:
        from alpaca.trading.client import TradingClient

        self._client = TradingClient(api_key, secret_key, paper=True)
        self._factory = factory

    def rebalance(self, target_weights: dict[str, float], prices: dict[str, float]) -> list[dict[str, object]]:
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest

        weights = validate_symbols(target_weights)
        with self._factory() as session:
            if is_kill_switch_on(session):
                raise RuntimeError("kill switch is on")

        account = self._client.get_account()
        equity = float(account.equity)
        desired_notional = {symbol: weights.get(symbol, 0.0) * equity for symbol in weights}

        current = {pos.symbol: pos for pos in self._client.get_all_positions()}
        fills: list[dict[str, object]] = []
        now = datetime.now(UTC)

        for symbol, pos in current.items():
            if symbol not in desired_notional:
                try:
                    self._client.close_position(symbol)
                    fills.append(_record(symbol, "sell", abs(float(pos.qty)), abs(float(pos.market_value)), "submitted"))
                except Exception as exc:  # noqa: BLE001 - broker errors must be logged to ledger
                    fills.append(_record(symbol, "sell", abs(float(pos.qty)), 0.0, "error", str(exc)))

        for symbol, notional in desired_notional.items():
            if notional < 1:
                continue
            current_value = float(current[symbol].market_value) if symbol in current else 0.0
            delta = notional - current_value
            if abs(delta) < 25:
                continue
            side = OrderSide.BUY if delta > 0 else OrderSide.SELL
            order = MarketOrderRequest(
                symbol=symbol,
                notional=round(abs(delta), 2),
                side=side,
                time_in_force=TimeInForce.DAY,
            )
            try:
                placed = self._client.submit_order(order)
                status = str(placed.status)
                fills.append(_record(symbol, side.value, 0.0, abs(delta), status))
            except Exception as exc:  # noqa: BLE001
                fills.append(_record(symbol, side.value, 0.0, abs(delta), "error", str(exc)))

        with self._factory() as session:
            for fill in fills:
                session.add(
                    Trade(
                        ts=now,
                        symbol=str(fill["symbol"]),
                        side=str(fill["side"]),
                        qty=float(fill["qty"]),
                        notional=float(fill["notional"]),
                        status=str(fill["status"]),
                        source=self.name,
                        note=str(fill.get("note") or "alpaca paper rebalance"),
                    )
                )
            session.commit()
        return fills

    def positions(self) -> dict[str, float]:
        return {pos.symbol: float(pos.qty) for pos in self._client.get_all_positions()}

    def equity(self, prices: dict[str, float]) -> float:
        del prices
        account = self._client.get_account()
        return float(account.equity)


def _record(
    symbol: str,
    side: str,
    qty: float,
    notional: float,
    status: str,
    note: str | None = None,
) -> dict[str, object]:
    return {
        "symbol": symbol,
        "side": side,
        "qty": qty,
        "notional": notional,
        "status": status,
        "note": note,
    }
