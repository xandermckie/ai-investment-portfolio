"use client";
import type { JSX } from "react";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatPct } from "@/lib/format";
import type { Holding } from "@/lib/types";

interface HoldingsBarChartProps {
  holdings: Holding[];
}

export function HoldingsBarChart({ holdings }: HoldingsBarChartProps): JSX.Element {
  const data = holdings.map((row) => ({ symbol: row.symbol, weight: row.weight }));
  return (
    <figure className="h-72 w-full rounded-lg border border-border bg-surface p-3">
      <figcaption className="sr-only">Horizontal bar chart of target weights</figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 8, right: 12, left: 16, bottom: 0 }}>
          <CartesianGrid stroke="#334155" strokeOpacity={0.35} />
          <XAxis type="number" tickFormatter={(value: number) => formatPct(value)} tick={{ fill: "#94A3B8", fontSize: 12 }} />
          <YAxis type="category" dataKey="symbol" tick={{ fill: "#F8FAFC", fontSize: 12 }} width={48} />
          <Tooltip
            contentStyle={{ background: "#0F172A", border: "1px solid #334155", color: "#F8FAFC" }}
            formatter={(value) => formatPct(Number(value), 2)}
          />
          <Bar dataKey="weight" fill="#38BDF8" isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </figure>
  );
}
