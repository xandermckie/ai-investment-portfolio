"use client";
import type { JSX } from "react";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatPct } from "@/lib/format";
import type { EquityPoint } from "@/lib/types";

interface DrawdownChartProps {
  points: EquityPoint[];
}

export function DrawdownChart({ points }: DrawdownChartProps): JSX.Element {
  return (
    <figure className="h-56 w-full rounded-lg border border-border bg-surface p-3">
      <figcaption className="sr-only">Strategy drawdown from peak equity.</figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={points} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="#334155" strokeOpacity={0.45} />
          <XAxis dataKey="date" tick={{ fill: "#94A3B8", fontSize: 12 }} minTickGap={32} />
          <YAxis
            tick={{ fill: "#94A3B8", fontSize: 12 }}
            tickFormatter={(value: number) => formatPct(value)}
          />
          <Tooltip
            contentStyle={{ background: "#0F172A", border: "1px solid #334155", color: "#F8FAFC" }}
            formatter={(value) => formatPct(Number(value))}
          />
          <Area
            type="monotone"
            dataKey="drawdown"
            name="Drawdown"
            stroke="#EF4444"
            fill="#EF4444"
            fillOpacity={0.25}
            isAnimationActive={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </figure>
  );
}
