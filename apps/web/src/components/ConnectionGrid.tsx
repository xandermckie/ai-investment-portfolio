import type { JSX } from "react";

import { StatusPill } from "@/components/StatusPill";
import type { Health } from "@/lib/types";

interface ConnectionRow {
  id: string;
  label: string;
  envName: string;
  connected: boolean;
  detail: string;
}

interface ConnectionGridProps {
  health: Health;
}

function rowsFromHealth(health: Health): ConnectionRow[] {
  return [
    {
      id: "alpaca",
      label: "Alpaca",
      envName: "ALPACA_API_KEY / ALPACA_SECRET_KEY",
      connected: health.has_alpaca,
      detail: health.has_alpaca
        ? `Paper keys present. Quote feed: ${health.quote_source.toUpperCase()}.`
        : "Missing. Tape stays EOD. No fake ticks.",
    },
    {
      id: "fred",
      label: "FRED",
      envName: "FRED_API_KEY",
      connected: health.has_fred,
      detail: health.has_fred
        ? `Connected. Macro as of ${health.macro_as_of ?? "—"}.`
        : "Missing. Ingest falls back to Yahoo ^VIX.",
    },
    {
      id: "finnhub",
      label: "Finnhub",
      envName: "FINNHUB_API_KEY",
      connected: health.has_finnhub,
      detail: health.has_finnhub ? "Connected. Extra headlines on Events." : "Missing. GDELT + Yahoo RSS still run.",
    },
    {
      id: "llm",
      label: "LLM",
      envName: "OPENAI_API_KEY",
      connected: health.has_llm,
      detail: health.has_llm ? "LLM on. Research uses the model memo." : "LLM off. Research uses the template brief.",
    },
  ];
}

export function ConnectionGrid({ health }: ConnectionGridProps): JSX.Element {
  const rows = rowsFromHealth(health);
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {rows.map((row) => (
        <li key={row.id} className="border border-border bg-surface p-3">
          <div className="flex items-center justify-between gap-2">
            <p className="font-medium">{row.label}</p>
            <StatusPill
              label={row.id === "llm" ? (row.connected ? "LLM on" : "LLM off") : row.connected ? "connected" : "missing"}
              tone={row.connected ? "profit" : "warning"}
            />
          </div>
          <p className="mt-2 text-xs text-muted">{row.envName}</p>
          <p className="mt-1 text-sm">{row.detail}</p>
        </li>
      ))}
    </ul>
  );
}
