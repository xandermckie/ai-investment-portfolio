from __future__ import annotations

import logging
from datetime import UTC, datetime
from threading import Lock, Thread
from typing import Any

from aegis.constants import UNIVERSE

log = logging.getLogger(__name__)


class QuoteCache:
    def __init__(self) -> None:
        self._lock = Lock()
        self._ticks: dict[str, dict[str, Any]] = {}

    def upsert(self, symbol: str, last: float, ts: str) -> None:
        with self._lock:
            self._ticks[symbol] = {"symbol": symbol, "last": last, "ts": ts}

    def snapshot(self) -> dict[str, dict[str, Any]]:
        with self._lock:
            return {symbol: dict(tick) for symbol, tick in self._ticks.items()}

    def has_live(self) -> bool:
        with self._lock:
            return bool(self._ticks)


CACHE = QuoteCache()


def merge_live_over_eod(
    eod: list[dict[str, Any]],
    live: dict[str, dict[str, Any]],
) -> tuple[str, str | None, list[dict[str, Any]]]:
    """Prefer live last over DuckDB close. change_pct is vs the EOD close."""
    by_symbol: dict[str, dict[str, Any]] = {}
    for row in eod:
        item = dict(row)
        item.setdefault("ts", None)
        by_symbol[str(item["symbol"])] = item
    if not live:
        return "eod", None, list(by_symbol.values())

    latest_ts: str | None = None
    for symbol, tick in live.items():
        last = float(tick["last"])
        prev_close = by_symbol.get(symbol, {}).get("last")
        change = None
        if prev_close is not None and float(prev_close) != 0:
            change = last / float(prev_close) - 1.0
        ts = tick.get("ts")
        if isinstance(ts, str) and (latest_ts is None or ts > latest_ts):
            latest_ts = ts
        existing = by_symbol.get(symbol, {"symbol": symbol, "change_pct": None})
        existing["last"] = last
        existing["change_pct"] = change
        existing["ts"] = ts
        by_symbol[symbol] = existing
    return "iex", latest_ts, list(by_symbol.values())


class IexQuoteStream:
    def __init__(self, api_key: str, secret_key: str) -> None:
        self._api_key = api_key
        self._secret_key = secret_key
        self._thread: Thread | None = None
        self._stream: Any = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = Thread(target=self._run, name="iex-quotes", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        stream = self._stream
        if stream is None:
            return
        try:
            stream.stop()
        except Exception:
            log.exception("IEX quote stream stop failed")

    def _run(self) -> None:
        from alpaca.data.enums import DataFeed
        from alpaca.data.live import StockDataStream

        stream = StockDataStream(self._api_key, self._secret_key, feed=DataFeed.IEX)
        self._stream = stream

        async def on_trade(trade: Any) -> None:
            symbol = str(trade.symbol)
            price = float(trade.price)
            stamp = getattr(trade, "timestamp", None)
            if stamp is None:
                ts = datetime.now(UTC).isoformat()
            else:
                ts = stamp.isoformat() if hasattr(stamp, "isoformat") else str(stamp)
            CACHE.upsert(symbol, price, ts)

        stream.subscribe_trades(on_trade, *UNIVERSE)
        try:
            stream.run()
        except Exception:
            log.exception("IEX quote stream exited")
