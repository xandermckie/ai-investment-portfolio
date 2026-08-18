"use client";
import type { JSX } from "react";
import Link from "next/link";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { DrawdownChart } from "@/components/DrawdownChart";
import { EmptyState } from "@/components/EmptyState";
import { EquityChart } from "@/components/EquityChart";
import { ErrorAlert } from "@/components/ErrorAlert";
import { HoldingsTable } from "@/components/HoldingsTable";
import { KpiCard } from "@/components/KpiCard";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { TickerTape } from "@/components/TickerTape";
import { useJson } from "@/hooks/useJson";
import { useQuotesStream } from "@/hooks/useQuotesStream";
import { formatNumber, formatPct, formatSignedPct, vsBenchmarkLabel } from "@/lib/format";
import type { Backtest, Health, Portfolio } from "@/lib/types";

export function CommandCenter(): JSX.Element {
  const health = useJson<Health>("/health");
  const backtest = useJson<Backtest>("/backtest");
  const portfolio = useJson<Portfolio>("/portfolio");
  const quotes = useQuotesStream();

  const metrics = backtest.data?.metrics;
  const excessTone = metrics && metrics.excess_cagr >= 0 ? "profit" : "loss";

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Command center</h1>
          <p className="mt-1 text-sm text-muted">
            Dual-momentum ETF book versus SPY. LLM explains; it does not pick names.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <StatusPill label={health.data?.execution_mode ?? "connecting"} tone="info" />
          <StatusPill
            label={health.data?.kill_switch ? "kill switch on" : "kill switch off"}
            tone={health.data?.kill_switch ? "loss" : "profit"}
          />
          <StatusPill label="live trading disabled" tone="neutral" />
        </div>
      </header>
      <DisclaimerBanner />
      {quotes.data ? <TickerTape quotes={quotes.data.quotes} source={quotes.data.source} /> : null}
      <p className="text-sm text-muted">
        Full tape on{" "}
        <Link href="/quotes" className="text-info underline-offset-2 hover:underline">
          Quotes
        </Link>
        . Regime and curve on{" "}
        <Link href="/macro" className="text-info underline-offset-2 hover:underline">
          Macro
        </Link>
        . Ingest and keys on{" "}
        <Link href="/settings" className="text-info underline-offset-2 hover:underline">
          Settings
        </Link>
        .
      </p>
      {health.error ? <ErrorAlert message={health.error} /> : null}
      {quotes.error ? <ErrorAlert message={quotes.error} /> : null}
      {health.loading || backtest.loading ? (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
        </div>
      ) : null}
      {metrics ? (
        <section aria-label="Performance" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <KpiCard
            label="CAGR vs SPY"
            value={formatSignedPct(metrics.excess_cagr)}
            hint={vsBenchmarkLabel(metrics.excess_cagr)}
            tone={excessTone}
          />
          <KpiCard label="Strategy Sharpe" value={formatNumber(metrics.sharpe)} hint={`SPY ${formatNumber(metrics.spy_sharpe)}`} />
          <KpiCard
            label="Max drawdown"
            value={formatPct(metrics.max_drawdown)}
            hint={`${metrics.n_days} sessions · ${metrics.cost_bps} bp costs`}
            tone="loss"
          />
          <KpiCard
            label="Hit rate vs SPY"
            value={formatPct(metrics.hit_rate)}
            hint={`${metrics.start} → ${metrics.end}`}
          />
        </section>
      ) : null}
      {backtest.error ? (
        <EmptyState
          title="No backtest yet"
          detail="Ingest prices from Settings. Yahoo is preferred; if it fails the engine falls back to synthetic demo bars so you can still tour the desk."
        />
      ) : null}
      {backtest.data ? <EquityChart points={downsample(backtest.data.equity, 400)} /> : null}
      {backtest.data ? <DrawdownChart points={downsample(backtest.data.equity, 400)} /> : null}
      {portfolio.data ? (
        <section aria-label="Current book" className="flex flex-col gap-3">
          <h2 className="text-lg font-semibold">Target book · {portfolio.data.as_of}</h2>
          <HoldingsTable holdings={portfolio.data.holdings} cashWeight={portfolio.data.cash_weight} />
        </section>
      ) : null}
    </div>
  );
}

function downsample<T>(items: T[], maxPoints: number): T[] {
  if (items.length <= maxPoints) {
    return items;
  }
  const step = Math.ceil(items.length / maxPoints);
  return items.filter((_, index) => index % step === 0 || index === items.length - 1);
}
