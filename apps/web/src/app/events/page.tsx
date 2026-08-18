"use client";
import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { EventsList } from "@/components/EventsList";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { useJson } from "@/hooks/useJson";
import { countEventSources } from "@/lib/countEventSources";
import type { MarketEvent } from "@/lib/types";

export default function EventsPage(): JSX.Element {
  const { data, error, loading } = useJson<MarketEvent[]>("/events");
  const counts = data ? countEventSources(data) : {};
  const countEntries = Object.entries(counts);

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Events</h1>
        <p className="mt-1 text-sm text-muted">
          Headlines from GDELT, Yahoo RSS, and Finnhub when keyed. Unvalidated JSON is discarded.
        </p>
      </header>
      <DisclaimerBanner />
      {countEntries.length > 0 ? (
        <div className="flex flex-wrap gap-2" aria-label="Headline sources">
          {countEntries.map(([source, count]) => (
            <StatusPill key={source} label={`${source} ${count}`} tone="info" />
          ))}
        </div>
      ) : null}
      {loading ? (
        <div className="flex flex-col gap-3">
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
        </div>
      ) : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data && data.length > 0 ? <EventsList events={data} /> : null}
      {data && data.length === 0 ? (
        <EmptyState
          title="No headlines right now"
          detail="GDELT, Yahoo RSS, and Finnhub all returned nothing. The quant book still runs without an overlay."
        />
      ) : null}
    </div>
  );
}
