from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from aegis.config import Settings
from aegis.constants import FRED_SERIES

MACRO_TABLE = "macro"


def _connect(db_path: Path) -> duckdb.DuckDBPyConnection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS macro (
            date DATE NOT NULL,
            series VARCHAR NOT NULL,
            value DOUBLE NOT NULL,
            PRIMARY KEY (date, series)
        )
        """
    )
    return con


def upsert_macro(db_path: Path, frame: pd.DataFrame) -> int:
    if frame.empty:
        return 0
    clean = frame.copy()
    clean["date"] = pd.to_datetime(clean["date"]).dt.date
    con = _connect(db_path)
    try:
        con.register("incoming", clean)
        con.execute("DELETE FROM macro WHERE (date, series) IN (SELECT date, series FROM incoming)")
        con.execute("INSERT INTO macro SELECT date, series, value FROM incoming")
        return int(len(clean))
    finally:
        con.close()


def load_macro(db_path: Path) -> pd.DataFrame:
    con = _connect(db_path)
    try:
        rows = con.execute(
            "SELECT date, series, value FROM macro ORDER BY date, series"
        ).fetch_df()
    finally:
        con.close()
    if rows.empty:
        return pd.DataFrame()
    rows["date"] = pd.to_datetime(rows["date"])
    return rows


def ingest_fred(settings: Settings) -> int:
    if not settings.has_fred:
        return 0
    from fredapi import Fred

    fred = Fred(api_key=settings.fred_api_key)
    frames: list[pd.DataFrame] = []
    start = (pd.Timestamp.utcnow() - pd.DateOffset(years=12)).strftime("%Y-%m-%d")
    for series_id, name in FRED_SERIES.items():
        series = fred.get_series(series_id, observation_start=start)
        if series is None or series.empty:
            continue
        part = series.rename("value").reset_index()
        part.columns = ["date", "value"]
        part["series"] = name
        part = part.dropna()
        frames.append(part)
    if not frames:
        return 0
    return upsert_macro(settings.duckdb_path, pd.concat(frames, ignore_index=True))
