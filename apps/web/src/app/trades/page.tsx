"use client";
import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { TradesTable } from "@/components/TradesTable";
import { useJson } from "@/hooks/useJson";
import type { Trade } from "@/lib/types";

export default function TradesPage(): JSX.Element {
  const { data, error, loading } = useJson<Trade[]>("/trades");

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Trades</h1>
        <p className="mt-1 text-sm text-muted">Immutable paper ledger. Alpaca when keys exist; local simulator otherwise.</p>
      </header>
      <DisclaimerBanner />
      {loading ? <SkeletonBlock className="h-48" /> : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data && data.length > 0 ? <TradesTable trades={data} /> : null}
      {data && data.length === 0 ? (
        <EmptyState title="No fills yet" detail="Run a paper rebalance from the command center." />
      ) : null}
    </div>
  );
}
