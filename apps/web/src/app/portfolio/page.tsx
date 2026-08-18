"use client";
import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { HoldingsBarChart } from "@/components/HoldingsBarChart";
import { HoldingsTable } from "@/components/HoldingsTable";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { useJson } from "@/hooks/useJson";
import { formatPct } from "@/lib/format";
import type { Portfolio } from "@/lib/types";

export default function PortfolioPage(): JSX.Element {
  const { data, error, loading } = useJson<Portfolio>("/portfolio");

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Portfolio</h1>
        <p className="mt-1 text-sm text-muted">12-1 momentum, dual-momentum switch, 12% vol budget.</p>
      </header>
      <DisclaimerBanner />
      {loading ? <SkeletonBlock className="h-72" /> : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data ? (
        <>
          <div className="flex flex-wrap gap-2">
            <StatusPill label={`as of ${data.as_of}`} />
            <StatusPill label={data.risk_on ? "risk-on" : "risk-off"} tone={data.risk_on ? "profit" : "warning"} />
            <StatusPill label={`regime ${data.regime}`} tone="info" />
            <StatusPill label={`vol scale ${formatPct(data.vol_scale)}`} />
            <StatusPill
              label={data.overlay_applied ? "event overlay applied" : "event overlay off"}
              tone={data.overlay_applied ? "warning" : "neutral"}
            />
          </div>
          <HoldingsBarChart holdings={data.holdings} />
          <HoldingsTable holdings={data.holdings} cashWeight={data.cash_weight} />
        </>
      ) : null}
      {!loading && !data && !error ? (
        <EmptyState title="No book yet" detail="Ingest market data from the command center." />
      ) : null}
    </div>
  );
}
