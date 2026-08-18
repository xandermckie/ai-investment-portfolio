"use client";

import type { JSX } from "react";
import Link from "next/link";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { QuotesTable } from "@/components/QuotesTable";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { useQuotesStream } from "@/hooks/useQuotesStream";

export default function QuotesPage(): JSX.Element {
  const { data, error, loading, connected } = useQuotesStream();

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Quotes</h1>
          <p className="mt-1 text-sm text-muted">
            Alpaca IEX when paper keys are set; otherwise last two DuckDB closes.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <StatusPill label={connected ? "stream connected" : "stream idle"} tone={connected ? "profit" : "warning"} />
          <StatusPill label={(data?.source ?? "eod").toUpperCase()} tone="info" />
        </div>
      </header>
      <DisclaimerBanner />
      {loading && !data ? <SkeletonBlock className="h-64" /> : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data && data.quotes.length > 0 ? (
        <QuotesTable quotes={data.quotes} source={data.source} />
      ) : null}
      {data && data.quotes.length === 0 ? (
        <EmptyState
          title="No quotes"
          detail="Ingest prices from Settings. Live IEX ticks require ALPACA_API_KEY and ALPACA_SECRET_KEY."
        />
      ) : null}
      <p className="text-sm text-muted">
        Manage keys on <Link href="/settings" className="text-info underline-offset-2 hover:underline">Settings</Link>.
      </p>
    </div>
  );
}
