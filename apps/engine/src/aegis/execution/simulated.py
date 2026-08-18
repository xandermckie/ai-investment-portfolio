from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from aegis.constants import MAX_DAILY_TURNOVER
from aegis.db import CashBalance, Position, Trade, is_kill_switch_on
from aegis.execution import validate_symbols


class SimulatedBroker:
    name = "simulated"

    def __init__(self, factory: sessionmaker[Session], starting_cash: float) -> None:
        self._factory = factory
        self._starting_cash = starting_cash

    def rebalance(self, target_weights: dict[str, float], prices: dict[str, float]) -> list[dict[str, object]]:
        weights = validate_symbols(target_weights)
        with self._factory() as session:
            if is_kill_switch_on(session):
                session.rollback()
                raise RuntimeError("kill switch is on")
            cash_row = session.get(CashBalance, 1)
            if cash_row is None:
                cash_row = CashBalance(id=1, amount=self._starting_cash, updated_at=datetime.now(UTC))
                session.add(cash_row)
                session.flush()
            current = {row.symbol: row for row in session.scalars(select(Position))}
            equity = _mark_to_market(cash_row.amount, current, prices)
            desired_qty = {
                symbol: (weights.get(symbol, 0.0) * equity) / prices[symbol]
                for symbol in set(weights) | set(current)
                if symbol in prices and prices[symbol] > 0
            }
            turnover = _turnover(current, desired_qty, prices, equity)
            if turnover > MAX_DAILY_TURNOVER:
                session.rollback()
                raise RuntimeError("daily turnover cap exceeded")

            fills: list[dict[str, object]] = []
            now = datetime.now(UTC)
            for symbol in sorted(desired_qty):
                price = prices[symbol]
                old_qty = current[symbol].qty if symbol in current else 0.0
                new_qty = desired_qty[symbol]
                delta = new_qty - old_qty
                if abs(delta * price) < 1.0:
                    continue
                side = "buy" if delta > 0 else "sell"
                notional = abs(delta) * price
                cash_row.amount -= delta * price
                if symbol in current:
                    current[symbol].qty = new_qty
                    current[symbol].avg_price = price
                else:
                    pos = Position(symbol=symbol, qty=new_qty, avg_price=price)
                    session.add(pos)
                    current[symbol] = pos
                trade = Trade(
                    ts=now,
                    symbol=symbol,
                    side=side,
                    qty=abs(delta),
                    notional=notional,
                    status="filled",
                    source=self.name,
                    note="paper simulated rebalance",
                )
                session.add(trade)
                fills.append(
                    {
                        "symbol": symbol,
                        "side": side,
                        "qty": abs(delta),
                        "notional": notional,
                        "status": "filled",
                    }
                )
            for symbol, pos in list(current.items()):
                if pos.qty <= 1e-8:
                    session.delete(pos)
            cash_row.updated_at = now
            session.commit()
            return fills

    def positions(self) -> dict[str, float]:
        with self._factory() as session:
            return {row.symbol: row.qty for row in session.scalars(select(Position)) if row.qty > 0}

    def equity(self, prices: dict[str, float]) -> float:
        with self._factory() as session:
            cash_row = session.get(CashBalance, 1)
            cash = cash_row.amount if cash_row else self._starting_cash
            current = {row.symbol: row for row in session.scalars(select(Position))}
            return _mark_to_market(cash, current, prices)


def _mark_to_market(cash: float, positions: dict[str, Position], prices: dict[str, float]) -> float:
    total = cash
    for symbol, pos in positions.items():
        price = prices.get(symbol)
        if price is None:
            price = pos.avg_price
        total += pos.qty * price
    return float(total)


def _turnover(
    current: dict[str, Position],
    desired_qty: dict[str, float],
    prices: dict[str, float],
    equity: float,
) -> float:
    if equity <= 0:
        return 0.0
    traded = 0.0
    symbols = set(desired_qty) | set(current)
    for symbol in symbols:
        price = prices.get(symbol, 0.0)
        old = current[symbol].qty if symbol in current else 0.0
        new = desired_qty.get(symbol, 0.0)
        traded += abs(new - old) * price
    return traded / 2.0 / equity
