import type { JSX } from "react";
import { formatPct } from "@/lib/format";
import type { MarketEvent } from "@/lib/types";

interface EventsListProps {
  events: MarketEvent[];
}

export function EventsList({ events }: EventsListProps): JSX.Element {
  return (
    <ul className="flex flex-col gap-3">
      {events.map((event) => (
        <li key={event.id} className="rounded-lg border border-border bg-surface p-4">
          <p className="font-medium">{event.headline}</p>
          <p className="mt-1 text-xs text-muted">
            {event.source} · {new Date(event.published_at).toLocaleString()}
            {event.confidence !== null ? ` · confidence ${formatPct(event.confidence)}` : ""}
          </p>
          {event.url ? (
            <a
              href={event.url}
              className="mt-2 inline-flex min-h-11 cursor-pointer items-center text-sm text-info underline-offset-2 hover:underline"
              rel="noreferrer"
              target="_blank"
            >
              Open source
            </a>
          ) : null}
          {event.what_would_falsify ? (
            <p className="mt-2 text-sm text-muted">Falsify: {event.what_would_falsify}</p>
          ) : null}
        </li>
      ))}
    </ul>
  );
}
