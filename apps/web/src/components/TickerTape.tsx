"use client";

import type { JSX } from "react";
import { TrendingDown, TrendingUp } from "lucide-react";

import { cn } from "@/lib/cn";
import { formatNumber, formatSignedPct } from "@/lib/format";
import type { Quote } from "@/lib/types";

interface TickerTapeProps {
  quotes: Quote[];
}

export function TickerTape({ quotes }: TickerTapeProps): JSX.Element {
  if (quotes.length === 0) {
    return <p className="text-sm text-muted">No quotes yet. Ingest prices first.</p>;
  }
  return (
    <div
      className="overflow-hidden rounded-lg border border-border bg-surface"
      aria-label="ETF last close and daily change"
    >
      <ul className="ticker-track flex w-max min-h-11 items-center gap-6 px-4 py-2">
        {quotes.map((quote) => (
          <TickerItem key={`${quote.symbol}-a`} quote={quote} />
        ))}
        {quotes.map((quote) => (
          <TickerItem key={`${quote.symbol}-b`} quote={quote} />
        ))}
      </ul>
    </div>
  );
}

interface TickerItemProps {
  quote: Quote;
}

function TickerItem({ quote }: TickerItemProps): JSX.Element {
  const changePct = quote.change_pct;
  const up = changePct !== null && changePct >= 0;
  const Icon = changePct !== null && !up ? TrendingDown : TrendingUp;
  return (
    <li className="flex items-center gap-2 whitespace-nowrap text-sm tabular-nums">
      <span className="font-medium">{quote.symbol}</span>
      <span>{formatNumber(quote.last)}</span>
      {changePct === null ? (
        <span className="text-muted">—</span>
      ) : (
        <span className={cn("inline-flex items-center gap-1", up ? "text-profit" : "text-loss")}>
          <Icon className="size-3.5" aria-hidden="true" />
          <span>{formatSignedPct(changePct)}</span>
        </span>
      )}
    </li>
  );
}
