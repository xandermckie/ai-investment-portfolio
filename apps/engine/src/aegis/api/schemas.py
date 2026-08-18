from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from aegis.constants import DISCLAIMER


class HealthOut(BaseModel):
    ok: bool
    live_trading: bool
    execution_mode: str
    has_prices: bool
    price_rows: int
    as_of: str | None
    universe: list[str]
    benchmark: str
    kill_switch: bool
    has_llm: bool
    has_fred: bool
    has_alpaca: bool
    has_finnhub: bool = False
    quote_source: str = "eod"
    macro_as_of: str | None = None


class HoldingOut(BaseModel):
    symbol: str
    weight: float
    momentum_12_1: float | None
    trailing_vol: float | None
    cluster: str


class PortfolioOut(BaseModel):
    as_of: str
    regime: str
    risk_on: bool
    vol_scale: float
    target_vol: float
    cash_weight: float
    holdings: list[HoldingOut]
    kill_switch: bool
    execution_mode: str
    live_trading: bool
    overlay_applied: bool
    disclaimer: str = DISCLAIMER
    overlay: dict[str, Any] | None = None
    guardian: dict[str, Any] | None = None


class MetricsOut(BaseModel):
    cagr: float
    sharpe: float
    sortino: float
    max_drawdown: float
    volatility: float
    turnover: float
    hit_rate: float
    total_return: float
    spy_cagr: float
    spy_sharpe: float
    spy_volatility: float = 0.0
    spy_total_return: float = 0.0
    excess_cagr: float
    start: str
    end: str
    cost_bps: float
    n_days: int


class EquityPoint(BaseModel):
    date: str
    strategy: float
    spy: float
    drawdown: float


class BacktestOut(BaseModel):
    metrics: MetricsOut
    equity: list[EquityPoint]
    disclaimer: str = DISCLAIMER


class EventOut(BaseModel):
    id: str
    headline: str
    source: str
    url: str | None = None
    published_at: str
    regime: str | None = None
    sector_tilts: dict[str, float] = Field(default_factory=dict)
    confidence: float | None = None
    what_would_falsify: str | None = None


class TradeOut(BaseModel):
    id: int
    ts: str
    symbol: str
    side: str
    qty: float
    notional: float
    status: str
    source: str
    note: str | None = None


class BriefOut(BaseModel):
    as_of: str
    memo: str
    source: str
    overlay_applied: bool
    overlay_blocked_reason: str | None = None
    disclaimer: str = DISCLAIMER


class KillSwitchIn(BaseModel):
    enabled: bool


class IngestOut(BaseModel):
    prices: int
    macro: int


class QuoteOut(BaseModel):
    symbol: str
    last: float
    change_pct: float | None = None
    ts: str | None = None


class QuotesSnapshotOut(BaseModel):
    source: str
    as_of: str | None = None
    quotes: list[QuoteOut]


class MacroPointOut(BaseModel):
    date: str
    value: float


class MacroOut(BaseModel):
    as_of: str | None = None
    regime: str
    source: str
    latest: dict[str, float | None]
    history: dict[str, list[MacroPointOut]]
    disclaimer: str = DISCLAIMER


class ProjectPoint(BaseModel):
    year: int
    strategy: float
    spy: float
    contributions: float


class ProjectOut(BaseModel):
    principal: float
    contribution: float
    frequency: str
    years: int
    strategy_cagr: float
    spy_cagr: float
    strategy_end: float
    spy_end: float
    contributed: float
    profit: float
    vs_spy: float
    series: list[ProjectPoint]
    disclaimer: str
