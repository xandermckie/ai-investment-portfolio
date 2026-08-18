import type { JSX } from "react";
import { formatMoney, formatNumber } from "@/lib/format";
import type { Trade } from "@/lib/types";

interface TradesTableProps {
  trades: Trade[];
}

export function TradesTable({ trades }: TradesTableProps): JSX.Element {
  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="min-w-full text-left text-sm">
        <caption className="sr-only">Paper trade ledger</caption>
        <thead className="bg-surface-raised text-xs tracking-wide text-muted uppercase">
          <tr>
            <th className="px-3 py-2 font-medium">Time</th>
            <th className="px-3 py-2 font-medium">Symbol</th>
            <th className="px-3 py-2 font-medium">Side</th>
            <th className="px-3 py-2 font-medium">Qty</th>
            <th className="px-3 py-2 font-medium">Notional</th>
            <th className="px-3 py-2 font-medium">Status</th>
            <th className="px-3 py-2 font-medium">Source</th>
          </tr>
        </thead>
        <tbody>
          {trades.map((trade) => (
            <tr key={trade.id} className="border-t border-border">
              <td className="px-3 py-2 tabular-nums text-muted">
                {new Date(trade.ts).toLocaleString()}
              </td>
              <td className="px-3 py-2 font-medium">{trade.symbol}</td>
              <td className="px-3 py-2">{trade.side}</td>
              <td className="px-3 py-2 tabular-nums">{formatNumber(trade.qty)}</td>
              <td className="px-3 py-2 tabular-nums">{formatMoney(trade.notional)}</td>
              <td className="px-3 py-2">{trade.status}</td>
              <td className="px-3 py-2 text-muted">{trade.source}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
