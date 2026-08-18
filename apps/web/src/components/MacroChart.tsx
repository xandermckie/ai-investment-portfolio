"use client";

import type { JSX } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { MacroPoint } from "@/lib/types";

interface MacroChartProps {
  seriesName: string;
  points: MacroPoint[];
}

export function MacroChart({ seriesName, points }: MacroChartProps): JSX.Element {
  return (
    <figure className="h-56 w-full border border-border bg-surface p-3">
      <figcaption className="sr-only">{seriesName} versus time</figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="#334155" strokeOpacity={0.45} />
          <XAxis dataKey="date" tick={{ fill: "#94A3B8", fontSize: 12 }} minTickGap={32} />
          <YAxis
            tick={{ fill: "#94A3B8", fontSize: 12 }}
            tickFormatter={(value: number) => value.toFixed(1)}
          />
          <Tooltip
            contentStyle={{ background: "#0F172A", border: "1px solid #334155", color: "#F8FAFC" }}
          />
          <Line
            type="monotone"
            dataKey="value"
            name={seriesName}
            stroke="#38BDF8"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </figure>
  );
}
