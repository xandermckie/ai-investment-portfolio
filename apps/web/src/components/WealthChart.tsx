"use client";

import type { JSX } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatMoney } from "@/lib/format";
import type { ProjectPoint } from "@/lib/types";

interface WealthChartProps {
  points: ProjectPoint[];
}

export function WealthChart({ points }: WealthChartProps): JSX.Element {
  return (
    <figure className="h-80 w-full rounded-lg border border-border bg-surface p-3">
      <figcaption className="sr-only">
        Compounded wealth. Strategy is solid, SPY is dashed, contributions are dotted.
      </figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 8, right: 12, left: 8, bottom: 0 }}>
          <CartesianGrid stroke="#334155" strokeOpacity={0.45} />
          <XAxis dataKey="year" tick={{ fill: "#94A3B8", fontSize: 12 }} />
          <YAxis
            tick={{ fill: "#94A3B8", fontSize: 12 }}
            tickFormatter={(value: number) => formatMoney(value)}
          />
          <Tooltip
            contentStyle={{ background: "#0F172A", border: "1px solid #334155", color: "#F8FAFC" }}
            formatter={(value) => formatMoney(Number(value))}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="strategy"
            name="Strategy (solid)"
            stroke="#38BDF8"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
          <Line
            type="monotone"
            dataKey="spy"
            name="SPY (dashed)"
            stroke="#F8FAFC"
            strokeWidth={2}
            strokeDasharray="6 4"
            dot={false}
            isAnimationActive={false}
          />
          <Line
            type="monotone"
            dataKey="contributions"
            name="Contributions (dotted)"
            stroke="#94A3B8"
            strokeWidth={2}
            strokeDasharray="2 4"
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </figure>
  );
}
