import type { JSX } from "react";

import { cn } from "@/lib/cn";
import { formatNumber, formatSignedPct } from "@/lib/format";
import type { Quote } from "@/lib/types";

interface QuotesTableProps {
  quotes: Quote[];
  source: "iex" | "eod";
}

function formatTickTime(ts: string | null): string {
  if (!ts) {
    return "—";
  }
  const parsed = new Date(ts);
  if (Number.isNaN(parsed.getTime())) {
    return ts;
  }
  return parsed.toLocaleTimeString();
}

export function QuotesTable({ quotes, source }: QuotesTableProps): JSX.Element {
  return (
    <div className="overflow-x-auto border border-border">
      <table className="min-w-full text-left text-sm">
        <caption className="sr-only">Live or end-of-day quotes</caption>
        <thead className="bg-surface-raised text-xs tracking-wide text-muted uppercase">
          <tr>
            <th className="px-3 py-2 font-medium">Symbol</th>
            <th className="px-3 py-2 font-medium">Last</th>
            <th className="px-3 py-2 font-medium">Change</th>
            <th className="px-3 py-2 font-medium">Last tick</th>
            <th className="px-3 py-2 font-medium">Feed</th>
          </tr>
        </thead>
        <tbody>
          {quotes.map((quote) => {
            const change = quote.change_pct;
            const up = change !== null && change >= 0;
            const feed = quote.ts ? "IEX" : source.toUpperCase();
            return (
              <tr key={quote.symbol} className="border-t border-border">
                <td className="px-3 py-2 font-medium">{quote.symbol}</td>
                <td className="px-3 py-2 tabular-nums">{formatNumber(quote.last)}</td>
                <td
                  className={cn(
                    "px-3 py-2 tabular-nums",
                    change === null ? "text-muted" : up ? "text-profit" : "text-loss",
                  )}
                >
                  {change === null ? "—" : formatSignedPct(change)}
                </td>
                <td className="px-3 py-2 tabular-nums text-muted">{formatTickTime(quote.ts)}</td>
                <td className="px-3 py-2 text-xs tracking-wide uppercase">{feed}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
