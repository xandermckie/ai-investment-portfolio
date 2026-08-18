from __future__ import annotations

from functools import lru_cache
from typing import Any

import pandas as pd
from sqlalchemy.orm import sessionmaker

from aegis.backtest.engine import run_backtest
from aegis.backtest.metrics import project_contributions
from aegis.config import Settings
from aegis.constants import BACKTEST_YEARS, BENCHMARK, DISCLAIMER, UNIVERSE
from aegis.db import is_kill_switch_on, list_trades, session_scope, set_kill_switch
from aegis.execution.alpaca import AlpacaPaperBroker
from aegis.execution.simulated import SimulatedBroker
from aegis.factors.portfolio import build_target_weights
from aegis.factors.regime import classify_regime
from aegis.ingest.fred import ingest_fred, ingest_vix_yahoo, load_macro, macro_as_of, series_history, series_latest
from aegis.ingest.live_quotes import CACHE, merge_live_over_eod
from aegis.ingest.news import fetch_events
from aegis.ingest.prices import ingest_prices, load_prices, prices_to_wide
from aegis.llm.agents import analyze_events, review_risk, write_brief


class ResearchDesk:
    def __init__(self, settings: Settings, session_factory: sessionmaker) -> None:
        self.settings = settings
        self.session_factory = session_factory
        self._broker: SimulatedBroker | AlpacaPaperBroker
        if settings.has_alpaca:
            self._broker = AlpacaPaperBroker(
                settings.alpaca_api_key,
                settings.alpaca_secret_key,
                session_factory,
            )
        else:
            self._broker = SimulatedBroker(session_factory, settings.paper_capital)

    @property
    def execution_mode(self) -> str:
        return self._broker.name

    def ingest(self) -> dict[str, int]:
        prices = ingest_prices(self.settings.duckdb_path, years=BACKTEST_YEARS)
        macro = ingest_fred(self.settings)
        if macro == 0:
            macro = ingest_vix_yahoo(self.settings.duckdb_path)
        self._load_close.cache_clear()
        self._cached_backtest.cache_clear()
        return {"prices": prices, "macro": macro}

    def latest_prices(self) -> dict[str, float]:
        close = self._load_close()
        if close.empty:
            return {}
        last = close.iloc[-1]
        return {str(col): float(val) for col, val in last.items() if pd.notna(val)}

    def quotes(self) -> dict[str, Any]:
        eod = self._eod_quotes()
        live = CACHE.snapshot()
        source, live_as_of, quotes = merge_live_over_eod(eod, live)
        if source == "iex":
            as_of = live_as_of
        else:
            close = self._load_close()
            as_of = None if close.empty else close.index.max().strftime("%Y-%m-%d")
        return {"source": source, "as_of": as_of, "quotes": quotes}

    def macro(self) -> dict[str, Any]:
        close = self._load_close()
        frame = load_macro(self.settings.duckdb_path)
        regime = classify_regime(frame, close)
        latest_values = series_latest(frame)
        names = set(latest_values)
        return {
            "as_of": macro_as_of(frame),
            "regime": str(regime["label"]),
            "source": _macro_source(names),
            "latest": {
                "yield_curve": latest_values.get("yield_curve"),
                "vix": latest_values.get("vix"),
                "unemployment": latest_values.get("unemployment"),
                "cpi": latest_values.get("cpi"),
            },
            "history": series_history(frame),
            "disclaimer": DISCLAIMER,
        }

    def _eod_quotes(self) -> list[dict[str, Any]]:
        close = self._load_close()
        if close.empty:
            return []
        last = close.iloc[-1]
        prev = close.iloc[-2] if len(close) > 1 else last
        quotes: list[dict[str, Any]] = []
        for symbol in close.columns:
            last_px = last.get(symbol)
            if pd.isna(last_px):
                continue
            prev_px = prev.get(symbol)
            change = None
            if prev_px is not None and not pd.isna(prev_px) and float(prev_px) != 0:
                change = float(last_px) / float(prev_px) - 1.0
            quotes.append(
                {
                    "symbol": str(symbol),
                    "last": float(last_px),
                    "change_pct": change,
                    "ts": None,
                }
            )
        return quotes

    def project(self, principal: float, contribution: float, frequency: str, years: int) -> dict[str, Any]:
        metrics = self.metrics()
        return project_contributions(
            principal,
            contribution,
            frequency,
            years,
            float(metrics["cagr"]),
            float(metrics["spy_cagr"]),
        )

    def portfolio(self, apply_overlay: bool = True) -> dict[str, Any]:
        close = self._require_close()
        macro = load_macro(self.settings.duckdb_path)
        regime = classify_regime(macro, close)
        overlay = None
        guardian = None
        headlines: list[dict[str, Any]] = []
        base = build_target_weights(close)
        kill = self.kill_switch()
        if apply_overlay:
            headlines = fetch_events(self.settings, limit=12)
            overlay = analyze_events(self.settings, headlines, str(regime["label"]))
        if overlay is not None:
            guardian = review_risk(self.settings, base, overlay, kill)
        allowed = bool(guardian.allow_overlay) if guardian is not None else False
        if kill:
            allowed = False
        tilts = overlay.tilt_map() if overlay is not None else None
        confidence = overlay.confidence if overlay is not None else 0.0
        built = build_target_weights(
            close,
            overlay_tilts=tilts,
            overlay_confidence=confidence,
            overlay_allowed=allowed,
        )
        built["regime"] = regime["label"]
        built["regime_detail"] = regime
        built["kill_switch"] = kill
        built["execution_mode"] = self.execution_mode
        built["live_trading"] = False
        built["disclaimer"] = DISCLAIMER
        built["overlay"] = None if overlay is None else overlay.model_dump()
        built["guardian"] = None if guardian is None else guardian.model_dump()
        built["headlines"] = headlines
        return built

    def backtest(self) -> dict[str, Any]:
        return self._cached_backtest()

    def metrics(self) -> dict[str, Any]:
        return self.backtest()["metrics"]

    def events(self) -> list[dict[str, Any]]:
        close = self._load_close()
        macro = load_macro(self.settings.duckdb_path)
        regime = classify_regime(macro, close) if not close.empty else {"label": "uncertain"}
        headlines = fetch_events(self.settings, limit=20)
        overlay = analyze_events(self.settings, headlines, str(regime["label"]))
        payload = []
        for item in headlines:
            row = dict(item)
            row["regime"] = None if overlay is None else overlay.regime
            row["sector_tilts"] = {} if overlay is None else overlay.tilt_map()
            row["confidence"] = None if overlay is None else overlay.confidence
            row["what_would_falsify"] = None if overlay is None else overlay.what_would_falsify
            payload.append(row)
        return payload

    def brief(self) -> dict[str, Any]:
        built = self.portfolio(apply_overlay=True)
        metrics = None
        try:
            metrics = self.metrics()
        except ValueError:
            metrics = None
        llm_brief = write_brief(self.settings, built, metrics, str(built["regime"]))
        if llm_brief is None:
            memo = _template_brief(built, metrics)
            source = "template"
        else:
            memo = llm_brief.memo
            source = "llm"
        return {
            "as_of": built["as_of"],
            "memo": memo,
            "source": source,
            "overlay_applied": bool(built.get("overlay_applied")),
            "overlay_blocked_reason": (
                None
                if built.get("guardian") is None
                else built["guardian"].get("block_reason")
            ),
            "disclaimer": DISCLAIMER,
        }

    def trades(self, limit: int = 100) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = list_trades(session, limit=limit)
        return [
            {
                "id": row.id,
                "ts": row.ts.isoformat(),
                "symbol": row.symbol,
                "side": row.side,
                "qty": row.qty,
                "notional": row.notional,
                "status": row.status,
                "source": row.source,
                "note": row.note,
            }
            for row in rows
        ]

    def rebalance(self) -> dict[str, Any]:
        built = self.portfolio(apply_overlay=True)
        if built["kill_switch"]:
            raise RuntimeError("kill switch is on")
        prices = self.latest_prices()
        fills = self._broker.rebalance(built["weights"], prices)
        return {
            "as_of": built["as_of"],
            "execution_mode": self.execution_mode,
            "fills": fills,
            "target": built["weights"],
            "disclaimer": DISCLAIMER,
        }

    def kill_switch(self) -> bool:
        with self.session_factory() as session:
            return is_kill_switch_on(session)

    def set_kill_switch(self, enabled: bool) -> bool:
        with session_scope(self.session_factory) as session:
            set_kill_switch(session, enabled)
        return enabled

    def health(self) -> dict[str, Any]:
        close = self._load_close()
        quotes = self.quotes()
        frame = load_macro(self.settings.duckdb_path)
        return {
            "ok": True,
            "live_trading": False,
            "execution_mode": self.execution_mode,
            "has_prices": not close.empty,
            "price_rows": int(close.notna().sum().sum()) if not close.empty else 0,
            "as_of": None if close.empty else close.index.max().strftime("%Y-%m-%d"),
            "universe": list(UNIVERSE),
            "benchmark": BENCHMARK,
            "kill_switch": self.kill_switch(),
            "has_llm": self.settings.has_llm,
            "has_fred": self.settings.has_fred,
            "has_alpaca": self.settings.has_alpaca,
            "has_finnhub": self.settings.has_finnhub,
            "quote_source": quotes["source"],
            "macro_as_of": macro_as_of(frame),
        }

    def _require_close(self) -> pd.DataFrame:
        close = self._load_close()
        if close.empty:
            raise ValueError("no price data — POST /ingest first")
        return close

    @lru_cache(maxsize=1)
    def _load_close(self) -> pd.DataFrame:
        frame = load_prices(self.settings.duckdb_path)
        return prices_to_wide(frame, "close")

    @lru_cache(maxsize=1)
    def _cached_backtest(self) -> dict[str, Any]:
        close = self._require_close()
        frame = load_prices(self.settings.duckdb_path)
        opens = prices_to_wide(frame, "open")
        result = run_backtest(close, open_prices=opens)
        result["disclaimer"] = DISCLAIMER
        return result


def _macro_source(series_names: set[str]) -> str:
    if not series_names:
        return "empty"
    extras = series_names - {"vix"}
    if extras:
        return "fred"
    return "vix_yahoo"


def _template_brief(portfolio: dict[str, Any], metrics: dict[str, Any] | None) -> str:
    names = ", ".join(
        f"{row['symbol']} {row['weight']:.1%}" for row in portfolio.get("holdings", [])[:6]
    ) or "cash"
    lag = ""
    if metrics is not None:
        excess = metrics.get("excess_cagr") or 0.0
        if excess < 0:
            lag = (
                f" After 5 bp costs the backtest lags SPY by {abs(excess):.1%} CAGR. "
                "That is a miss, not a rounding error."
            )
        else:
            lag = f" After 5 bp costs the backtest leads SPY by {excess:.1%} CAGR. Do not treat that as a forecast."
    switch = "IEF" if not portfolio.get("risk_on") else "a negative 12-month SPY trend"
    return (
        f"As of {portfolio.get('as_of')}, the book is "
        f"{'risk-on' if portfolio.get('risk_on') else 'risk-off'} with regime "
        f"{portfolio.get('regime')}. Target weights: {names}. "
        f"Vol scale is {portfolio.get('vol_scale', 1):.2f} versus a 12% budget; "
        f"cash is {portfolio.get('cash_weight', 0):.1%}. "
        f"The next mechanical change is {switch}. Overlay applied: "
        f"{'yes' if portfolio.get('overlay_applied') else 'no'}."
        f"{lag} Not financial advice. Paper trading only."
    )
