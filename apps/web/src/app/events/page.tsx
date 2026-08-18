"use client";
import type { JSX } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmptyState } from "@/components/EmptyState";
import { ErrorAlert } from "@/components/ErrorAlert";
import { EventsList } from "@/components/EventsList";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { useJson } from "@/hooks/useJson";
import type { MarketEvent } from "@/lib/types";

export default function EventsPage(): JSX.Element {
  const { data, error, loading } = useJson<MarketEvent[]>("/events");

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Events</h1>
        <p className="mt-1 text-sm text-muted">
          Headlines mapped to a capped overlay. Unvalidated JSON is discarded.
        </p>
      </header>
      <DisclaimerBanner />
      {loading ? (
        <div className="flex flex-col gap-3">
          <SkeletonBlock className="h-24" />
          <SkeletonBlock className="h-24" />
        </div>
      ) : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data && data.length > 0 ? <EventsList events={data} /> : null}
      {data && data.length === 0 ? (
        <EmptyState title="No headlines" detail="GDELT may be quiet or unreachable. The quant book still runs." />
      ) : null}
    </div>
  );
}
