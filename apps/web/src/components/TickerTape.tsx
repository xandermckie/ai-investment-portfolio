"use client";

import type { JSX } from "react";
import { TrendingDown, TrendingUp } from "lucide-react";

import { cn } from "@/lib/cn";
import { formatNumber, formatSignedPct } from "@/lib/format";
import type { Quote } from "@/lib/types";

interface TickerTapeProps {
  quotes: Quote[];
  source?: "iex" | "eod";
}

export function TickerTape({ quotes, source }: TickerTapeProps): JSX.Element {
  if (quotes.length === 0) {
    return <p className="text-sm text-muted">No quotes yet. Ingest prices first.</p>;
  }
  return (
    <div className="border border-border bg-surface px-4 py-2" aria-label="ETF last and daily change">
      <ul className="flex flex-wrap items-center gap-x-6 gap-y-2">
        {quotes.map((quote) => (
          <TickerItem key={quote.symbol} quote={quote} />
        ))}
        {source ? (
          <li className="text-xs font-medium tracking-wide text-muted uppercase">{source}</li>
        ) : null}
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
