from __future__ import annotations

import logging
from pathlib import Path

import duckdb
import pandas as pd

from aegis.config import Settings
from aegis.constants import FRED_SERIES

MACRO_TABLE = "macro"
log = logging.getLogger(__name__)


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


def series_latest(frame: pd.DataFrame) -> dict[str, float]:
    if frame.empty or "series" not in frame.columns:
        return {}
    out: dict[str, float] = {}
    for series_name, group in frame.groupby("series"):
        ordered = group.dropna(subset=["value"]).sort_values("date")
        if ordered.empty:
            continue
        out[str(series_name)] = float(ordered.iloc[-1]["value"])
    return out


def series_history(frame: pd.DataFrame, max_points: int = 252) -> dict[str, list[dict[str, object]]]:
    if frame.empty or "series" not in frame.columns:
        return {}
    out: dict[str, list[dict[str, object]]] = {}
    for series_name, group in frame.groupby("series"):
        ordered = group.dropna(subset=["value"]).sort_values("date").tail(max_points)
        out[str(series_name)] = [
            {
                "date": pd.Timestamp(row.date).strftime("%Y-%m-%d"),
                "value": float(row.value),
            }
            for row in ordered.itertuples()
        ]
    return out


def macro_as_of(frame: pd.DataFrame) -> str | None:
    if frame.empty or "date" not in frame.columns:
        return None
    return pd.to_datetime(frame["date"]).max().strftime("%Y-%m-%d")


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


def ingest_vix_yahoo(db_path: Path) -> int:
    """Keep regime from going empty when FRED is missing or returns nothing."""
    from aegis.ingest.prices import download_yahoo_history

    try:
        frame = download_yahoo_history(("^VIX",), years=10)
    except Exception:
        log.exception("Yahoo VIX ingest failed")
        return 0
    if frame.empty:
        return 0
    macro = frame.rename(columns={"close": "value"})[["date", "value"]].copy()
    macro["series"] = "vix"
    return upsert_macro(db_path, macro)
