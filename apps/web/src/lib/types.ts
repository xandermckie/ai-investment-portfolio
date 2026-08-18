export interface Holding {
  symbol: string;
  weight: number;
  momentum_12_1: number | null;
  trailing_vol: number | null;
  cluster: string;
}

export interface Portfolio {
  as_of: string;
  regime: string;
  risk_on: boolean;
  vol_scale: number;
  target_vol: number;
  cash_weight: number;
  holdings: Holding[];
  kill_switch: boolean;
  execution_mode: string;
  live_trading: boolean;
  overlay_applied: boolean;
  disclaimer: string;
  overlay: Record<string, unknown> | null;
  guardian: Record<string, unknown> | null;
}

export interface Metrics {
  cagr: number;
  sharpe: number;
  sortino: number;
  max_drawdown: number;
  volatility: number;
  turnover: number;
  hit_rate: number;
  total_return: number;
  spy_cagr: number;
  spy_sharpe: number;
  spy_volatility: number;
  spy_total_return: number;
  excess_cagr: number;
  start: string;
  end: string;
  cost_bps: number;
  n_days: number;
}

export interface EquityPoint {
  date: string;
  strategy: number;
  spy: number;
  drawdown: number;
}

export interface Backtest {
  metrics: Metrics;
  equity: EquityPoint[];
  disclaimer: string;
}

export interface MarketEvent {
  id: string;
  headline: string;
  source: string;
  url: string | null;
  published_at: string;
  regime: string | null;
  sector_tilts: Record<string, number>;
  confidence: number | null;
  what_would_falsify: string | null;
}

export interface Trade {
  id: number;
  ts: string;
  symbol: string;
  side: string;
  qty: number;
  notional: number;
  status: string;
  source: string;
  note: string | null;
}

export interface Brief {
  as_of: string;
  memo: string;
  source: string;
  overlay_applied: boolean;
  overlay_blocked_reason: string | null;
  disclaimer: string;
}

export interface Health {
  ok: boolean;
  live_trading: boolean;
  execution_mode: string;
  has_prices: boolean;
  price_rows: number;
  as_of: string | null;
  universe: string[];
  benchmark: string;
  kill_switch: boolean;
  has_llm: boolean;
  has_fred: boolean;
  has_alpaca: boolean;
  has_finnhub: boolean;
  quote_source: "iex" | "eod";
  macro_as_of: string | null;
}

export interface Quote {
  symbol: string;
  last: number;
  change_pct: number | null;
  ts: string | null;
}

export interface QuotesSnapshot {
  source: "iex" | "eod";
  as_of: string | null;
  quotes: Quote[];
}

export interface MacroPoint {
  date: string;
  value: number;
}

export interface MacroSnapshot {
  as_of: string | null;
  regime: string;
  source: "fred" | "vix_yahoo" | "empty";
  latest: {
    yield_curve: number | null;
    vix: number | null;
    unemployment: number | null;
    cpi: number | null;
  };
  history: Record<string, MacroPoint[]>;
  disclaimer: string;
}

export type Frequency = "weekly" | "monthly" | "yearly";

export interface ProjectPoint {
  year: number;
  strategy: number;
  spy: number;
  contributions: number;
}

export interface Projection {
  principal: number;
  contribution: number;
  frequency: Frequency;
  years: number;
  strategy_cagr: number;
  spy_cagr: number;
  strategy_end: number;
  spy_end: number;
  contributed: number;
  profit: number;
  vs_spy: number;
  series: ProjectPoint[];
  disclaimer: string;
}
