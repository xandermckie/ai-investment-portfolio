"use client";
import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { DrawdownChart } from "@/components/DrawdownChart";
import { EmptyState } from "@/components/EmptyState";
import { EquityChart } from "@/components/EquityChart";
import { ErrorAlert } from "@/components/ErrorAlert";
import { KpiCard } from "@/components/KpiCard";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { useJson } from "@/hooks/useJson";
import { formatNumber, formatPct, formatSignedPct, vsBenchmarkLabel } from "@/lib/format";
import type { Backtest } from "@/lib/types";

export default function BacktestPage(): JSX.Element {
  const { data, error, loading } = useJson<Backtest>("/backtest");
  const metrics = data?.metrics;

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Backtest</h1>
        <p className="mt-1 text-sm text-muted">
          Monthly rebalance, next-session application, 5 bp turnover costs, SPY benchmark.
        </p>
      </header>
      <DisclaimerBanner text={data?.disclaimer} />
      {loading ? <SkeletonBlock className="h-80" /> : null}
      {error ? (
        <>
          <ErrorAlert message={error} />
          <EmptyState title="Need history" detail="Ingest at least ~12 months of ETF bars, then reload." />
        </>
      ) : null}
      {metrics ? (
        <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          <KpiCard label="Strategy CAGR" value={formatPct(metrics.cagr)} hint={vsBenchmarkLabel(metrics.excess_cagr)} />
          <KpiCard label="SPY CAGR" value={formatPct(metrics.spy_cagr)} />
          <KpiCard label="Excess CAGR" value={formatSignedPct(metrics.excess_cagr)} tone={metrics.excess_cagr >= 0 ? "profit" : "loss"} />
          <KpiCard label="Sharpe" value={formatNumber(metrics.sharpe)} hint={`SPY ${formatNumber(metrics.spy_sharpe)}`} />
          <KpiCard label="Sortino" value={formatNumber(metrics.sortino)} />
          <KpiCard label="Avg daily turnover" value={formatPct(metrics.turnover, 2)} />
        </section>
      ) : null}
      {data ? (
        <>
          <EquityChart points={data.equity} />
          <DrawdownChart points={data.equity} />
        </>
      ) : null}
    </div>
  );
}
