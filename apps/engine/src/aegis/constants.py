from __future__ import annotations

UNIVERSE: tuple[str, ...] = (
    "SPY",
    "QQQ",
    "IWM",
    "EFA",
    "EEM",
    "TLT",
    "IEF",
    "BIL",
    "GLD",
    "DBC",
    "XLF",
    "XLK",
    "XLE",
    "XLV",
    "XLI",
    "XLY",
    "XLP",
    "XLU",
)

BENCHMARK = "SPY"
SAFE_ASSET = "IEF"
CASH_PROXY = "BIL"

SECTOR_CLUSTERS: dict[str, tuple[str, ...]] = {
    "us_equity_core": ("SPY", "QQQ", "IWM"),
    "intl_equity": ("EFA", "EEM"),
    "rates": ("TLT", "IEF", "BIL"),
    "real_assets": ("GLD", "DBC"),
    "financials": ("XLF",),
    "technology": ("XLK",),
    "energy": ("XLE",),
    "health": ("XLV",),
    "industrials": ("XLI",),
    "discretionary": ("XLY",),
    "staples": ("XLP",),
    "utilities": ("XLU",),
}

SYMBOL_TO_CLUSTER: dict[str, str] = {
    symbol: cluster
    for cluster, members in SECTOR_CLUSTERS.items()
    for symbol in members
}

MOMENTUM_LONG_DAYS = 252
MOMENTUM_SKIP_DAYS = 21
VOL_LOOKBACK_DAYS = 20
TARGET_VOL = 0.12
MAX_GROSS_EXPOSURE = 1.0
TOP_N = 8
MAX_NAMES = 10
MAX_NAME_WEIGHT = 0.20
MAX_CLUSTER_WEIGHT = 0.40
COST_BPS = 5.0
COST_RATE = COST_BPS / 10_000.0
OVERLAY_TILT_CAP = 0.10
OVERLAY_MIN_CONFIDENCE = 0.55
TRADING_DAYS_PER_YEAR = 252
BACKTEST_YEARS = 10
MAX_DAILY_TURNOVER = 1.0
KILL_SWITCH_KEY = "kill_switch"

FRED_SERIES: dict[str, str] = {
    "T10Y2Y": "yield_curve",
    "CPIAUCSL": "cpi",
    "UNRATE": "unemployment",
    "VIXCLS": "vix",
}

DISCLAIMER = (
    "Not financial advice. Paper trading only. Past backtests do not predict "
    "future results. Costs are modeled at 5 bps of one-way turnover."
)
