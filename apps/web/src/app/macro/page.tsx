"use client";

import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { KpiCard } from "@/components/KpiCard";
import { MacroChart } from "@/components/MacroChart";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { useJson } from "@/hooks/useJson";
import { formatNumber } from "@/lib/format";
import type { MacroPoint, MacroSnapshot } from "@/lib/types";

function chartSeries(data: MacroSnapshot): { name: string; points: MacroPoint[] } | null {
  const preferred = ["vix", "yield_curve", "unemployment", "cpi"];
  for (const name of preferred) {
    const points = data.history[name];
    if (points && points.length > 1) {
      return { name, points };
    }
  }
  return null;
}

export default function MacroPage(): JSX.Element {
  const { data, error, loading } = useJson<MacroSnapshot>("/macro");
  const chart = data ? chartSeries(data) : null;

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Macro</h1>
          <p className="mt-1 text-sm text-muted">
            Regime from FRED when keyed; otherwise Yahoo ^VIX so the book is not flying blind.
          </p>
        </div>
        {data ? (
          <div className="flex flex-wrap gap-2">
            <StatusPill label={data.regime.replaceAll("_", " ")} tone="info" />
            <StatusPill label={data.source === "fred" ? "FRED" : data.source === "vix_yahoo" ? "VIX fallback" : "empty"} />
          </div>
        ) : null}
      </header>
      <DisclaimerBanner text={data?.disclaimer} />
      {loading ? (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
        </div>
      ) : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data && data.source === "empty" ? (
        <EmptyState
          title="No macro series"
          detail="Set FRED_API_KEY or ingest from Settings. Without FRED the engine pulls ^VIX from Yahoo."
        />
      ) : null}
      {data && data.source !== "empty" ? (
        <section aria-label="Latest prints" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <KpiCard
            label="VIX"
            value={data.latest.vix === null ? "—" : formatNumber(data.latest.vix)}
            hint={data.as_of ? `as of ${data.as_of}` : undefined}
          />
          <KpiCard
            label="Yield curve"
            value={data.latest.yield_curve === null ? "—" : formatNumber(data.latest.yield_curve)}
            hint="10y − 2y"
          />
          <KpiCard
            label="Unemployment"
            value={data.latest.unemployment === null ? "—" : formatNumber(data.latest.unemployment)}
          />
          <KpiCard label="CPI" value={data.latest.cpi === null ? "—" : formatNumber(data.latest.cpi)} />
        </section>
      ) : null}
      {chart ? <MacroChart seriesName={chart.name} points={chart.points} /> : null}
    </div>
  );
}
