from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from aegis.constants import UNIVERSE

PRICES_TABLE = "prices"


def connect(db_path: Path) -> duckdb.DuckDBPyConnection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS prices (
            date DATE NOT NULL,
            symbol VARCHAR NOT NULL,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE NOT NULL,
            volume DOUBLE,
            PRIMARY KEY (date, symbol)
        )
        """
    )
    return con


def upsert_prices(db_path: Path, frame: pd.DataFrame) -> int:
    if frame.empty:
        return 0
    required = {"date", "symbol", "close"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"price frame missing columns: {sorted(missing)}")
    clean = frame.copy()
    clean["date"] = pd.to_datetime(clean["date"]).dt.date
    con = connect(db_path)
    try:
        con.register("incoming", clean)
        con.execute("DELETE FROM prices WHERE (date, symbol) IN (SELECT date, symbol FROM incoming)")
        con.execute(
            """
            INSERT INTO prices
            SELECT date, symbol, open, high, low, close, volume
            FROM incoming
            """
        )
        return int(len(clean))
    finally:
        con.close()


def load_prices(
    db_path: Path,
    symbols: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    universe = symbols or UNIVERSE
    con = connect(db_path)
    try:
        placeholders = ", ".join(["?"] * len(universe))
        rows = con.execute(
            f"""
            SELECT date, symbol, open, high, low, close, volume
            FROM prices
            WHERE symbol IN ({placeholders})
            ORDER BY date, symbol
            """,
            list(universe),
        ).fetch_df()
    finally:
        con.close()
    if rows.empty:
        return pd.DataFrame()
    rows["date"] = pd.to_datetime(rows["date"])
    return rows


def prices_to_wide(frame: pd.DataFrame, field: str = "close") -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame()
    wide = frame.pivot(index="date", columns="symbol", values=field).sort_index()
    wide.index = pd.to_datetime(wide.index)
    return wide


def download_yahoo_history(
    symbols: tuple[str, ...] | None = None,
    years: int = 10,
) -> pd.DataFrame:
    """Download daily bars. Isolated so tests can stub it."""
    import yfinance as yf

    universe = list(symbols or UNIVERSE)
    end = pd.Timestamp.utcnow().normalize()
    start = end - pd.DateOffset(years=years)
    raw = yf.download(
        tickers=universe,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        auto_adjust=True,
        progress=False,
        group_by="ticker",
        threads=True,
    )
    records: list[dict[str, object]] = []
    if raw.empty:
        return pd.DataFrame(columns=["date", "symbol", "open", "high", "low", "close", "volume"])

    if len(universe) == 1:
        symbol = universe[0]
        block = raw.copy()
        block.columns = [str(col).lower() for col in block.columns]
        for ts, row in block.iterrows():
            close = row.get("close")
            if pd.isna(close):
                continue
            records.append(
                {
                    "date": pd.Timestamp(ts).date(),
                    "symbol": symbol,
                    "open": _num(row.get("open"), close),
                    "high": _num(row.get("high"), close),
                    "low": _num(row.get("low"), close),
                    "close": float(close),
                    "volume": _num(row.get("volume"), 0.0),
                }
            )
        return pd.DataFrame.from_records(records)

    for symbol in universe:
        if symbol not in raw.columns.get_level_values(0):
            continue
        block = raw[symbol].copy()
        block.columns = [str(col).lower() for col in block.columns]
        for ts, row in block.iterrows():
            close = row.get("close")
            if pd.isna(close):
                continue
            records.append(
                {
                    "date": pd.Timestamp(ts).date(),
                    "symbol": symbol,
                    "open": _num(row.get("open"), close),
                    "high": _num(row.get("high"), close),
                    "low": _num(row.get("low"), close),
                    "close": float(close),
                    "volume": _num(row.get("volume"), 0.0),
                }
            )
    return pd.DataFrame.from_records(records)


def synthetic_history(
    symbols: tuple[str, ...] | None = None,
    years: int = 10,
    seed: int = 7,
) -> pd.DataFrame:
    import numpy as np

    universe = list(symbols or UNIVERSE)
    periods = max(280, years * 262)
    index = pd.bdate_range(end=pd.Timestamp.utcnow().normalize(), periods=periods)
    rng = np.random.default_rng(seed)
    records: list[dict[str, object]] = []
    for offset, symbol in enumerate(universe):
        drift = 0.00025 + offset * 0.000015
        shock = rng.normal(drift, 0.011, size=len(index))
        close = 80.0 + offset * 3
        for ts, ret in zip(index, shock, strict=True):
            close = max(5.0, close * (1.0 + float(ret)))
            high = close * 1.004
            low = close * 0.996
            open_px = close * (1.0 - float(ret) / 3.0)
            records.append(
                {
                    "date": ts.date(),
                    "symbol": symbol,
                    "open": open_px,
                    "high": high,
                    "low": low,
                    "close": close,
                    "volume": 1_000_000.0,
                }
            )
    return pd.DataFrame.from_records(records)


def ingest_prices(db_path: Path, years: int = 10) -> int:
    try:
        frame = download_yahoo_history(UNIVERSE, years=years)
    except Exception:
        frame = pd.DataFrame()
    if frame.empty:
        frame = synthetic_history(UNIVERSE, years=years)
    return upsert_prices(db_path, frame)


def _num(value: object, fallback: float) -> float:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return float(fallback)
    return float(value)
