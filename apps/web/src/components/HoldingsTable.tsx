import type { JSX } from "react";
import { formatPct } from "@/lib/format";
import type { Holding } from "@/lib/types";

interface HoldingsTableProps {
  holdings: Holding[];
  cashWeight: number;
}

export function HoldingsTable({ holdings, cashWeight }: HoldingsTableProps): JSX.Element {
  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="min-w-full text-left text-sm">
        <caption className="sr-only">Target portfolio holdings</caption>
        <thead className="bg-surface-raised text-xs tracking-wide text-muted uppercase">
          <tr>
            <th className="px-3 py-2 font-medium">Symbol</th>
            <th className="px-3 py-2 font-medium">Weight</th>
            <th className="px-3 py-2 font-medium">12-1 mom</th>
            <th className="px-3 py-2 font-medium">Vol</th>
            <th className="px-3 py-2 font-medium">Cluster</th>
          </tr>
        </thead>
        <tbody>
          {holdings.map((row) => (
            <tr key={row.symbol} className="border-t border-border">
              <td className="px-3 py-2 font-medium">{row.symbol}</td>
              <td className="px-3 py-2 tabular-nums">{formatPct(row.weight, 2)}</td>
              <td className="px-3 py-2 tabular-nums">
                {row.momentum_12_1 === null ? "—" : formatPct(row.momentum_12_1)}
              </td>
              <td className="px-3 py-2 tabular-nums">
                {row.trailing_vol === null ? "—" : formatPct(row.trailing_vol)}
              </td>
              <td className="px-3 py-2 text-muted">{row.cluster}</td>
            </tr>
          ))}
          <tr className="border-t border-border">
            <td className="px-3 py-2 font-medium">Cash</td>
            <td className="px-3 py-2 tabular-nums">{formatPct(cashWeight, 2)}</td>
            <td className="px-3 py-2">—</td>
            <td className="px-3 py-2">—</td>
            <td className="px-3 py-2 text-muted">uninvested</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}
