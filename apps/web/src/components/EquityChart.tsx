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

import type { EquityPoint } from "@/lib/types";

interface EquityChartProps {
  points: EquityPoint[];
}

export function EquityChart({ points }: EquityChartProps): JSX.Element {
  return (
    <figure className="h-80 w-full rounded-lg border border-border bg-surface p-3">
      <figcaption className="sr-only">
        Strategy equity versus SPY. Strategy is a solid line, SPY is dashed.
      </figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="#334155" strokeOpacity={0.45} />
          <XAxis dataKey="date" tick={{ fill: "#94A3B8", fontSize: 12 }} minTickGap={32} />
          <YAxis
            tick={{ fill: "#94A3B8", fontSize: 12 }}
            tickFormatter={(value: number) => value.toFixed(2)}
          />
          <Tooltip
            contentStyle={{ background: "#0F172A", border: "1px solid #334155", color: "#F8FAFC" }}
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
        </LineChart>
      </ResponsiveContainer>
    </figure>
  );
}
