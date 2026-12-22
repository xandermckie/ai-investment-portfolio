# Aegis

Systematic **paper-trading** research desk for liquid US ETFs. Python computes the book. A dark Next.js desk shows it. An LLM may explain events and block a bad overlay. It never picks stocks.

Not financial advice. Live trading is disabled in code.

<p align="center">
  <img src="docs/media/demo.gif" alt="Aegis desk: command center, backtest, portfolio, projector and trade ledger" width="820">
</p>

> The captures use the built-in **synthetic** price data, which is what you get offline. The returns shown are not real market results.

| Backtest against SPY, after costs | Current weights and why |
| --- | --- |
| ![Backtest against SPY, after costs](docs/media/backtest.png) | ![Current weights and why](docs/media/portfolio.png) |

Worth a look in the code:

- [`backtest/engine.py`](apps/engine/src/aegis/backtest/engine.py): next-session weights and turnover costs, so there is no lookahead
- [`factors/`](apps/engine/src/aegis/factors): momentum, dual momentum, regime, and volatility targeting, each in its own file
- [`llm/agents.py`](apps/engine/src/aegis/llm/agents.py): the model can explain or block, and never picks a holding
- [`tests/`](apps/engine/tests): backtest, execution, factors, prompts, and schemas

## What v1 actually does

- Ingests daily bars (Yahoo, with a synthetic fallback) and optional FRED macro series
- Scores **12–1 momentum**, applies **dual momentum** (risk-off into `IEF`), and **volatility-targets** to ~12%
- Caps: long-only, 20% name, 40% cluster, 10 names, 5 bp turnover costs in the backtest
- Benchmarks against **SPY** after costs, with no lookahead (weights applied next session)
- Paper-executes via **Alpaca** when keys exist, otherwise a local simulated ledger
- Optional OpenAI-compatible brief / event overlay / risk guardian (six-element prompts)

If the backtest lags SPY after costs, the desk says so.

## Layout

```
apps/engine   FastAPI research engine
apps/web      Next.js desk
design-system/MASTER.md
data/         DuckDB + SQLite (gitignored)
```

## Setup

You need Python with [uv](https://docs.astral.sh/uv/) and Node.js. No API keys are required to try it.

```bash
git clone https://github.com/xandermckie/ai-investment-portfolio.git
cd ai-investment-portfolio
cp .env.example .env    # Windows cmd: copy .env.example .env
```

Optional keys (all free except the LLM):

- [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html)
- [Alpaca paper keys](https://app.alpaca.markets/signup) — paper only
- OpenAI-compatible `OPENAI_API_KEY` for memos (engine runs without it)

Engine:

```bash
cd apps/engine
uv sync --extra dev
uv run uvicorn aegis.main:app --reload --app-dir src --port 8000
```

Desk (second terminal):

```bash
cd apps/web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Click **Ingest data**, then read the backtest versus SPY. **Rebalance paper book** writes fills to the ledger.

Tests:

```bash
cd apps/engine
uv run pytest
```

## Design

Tokens and anti-patterns live in [design-system/MASTER.md](design-system/MASTER.md): dark OLED, Inter, tabular KPIs, solid vs dashed equity lines, Lucide icons, no AI-purple gradients.
