"use client";

import type { JSX } from "react";

import { ConnectionGrid } from "@/components/ConnectionGrid";
import { DeskActions } from "@/components/DeskActions";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { StatusPill } from "@/components/StatusPill";
import { useJson } from "@/hooks/useJson";
import type { Health } from "@/lib/types";

export default function SettingsPage(): JSX.Element {
  const { data, error, loading, reload } = useJson<Health>("/health");

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Settings</h1>
          <p className="mt-1 text-sm text-muted">
            Connection status only. Keys live in repo-root <code className="text-foreground">.env</code>. Secrets are
            never printed.
          </p>
        </div>
        {data ? (
          <div className="flex flex-wrap gap-2">
            <StatusPill label={data.has_llm ? "LLM on" : "LLM off"} tone={data.has_llm ? "info" : "warning"} />
            <StatusPill label={`quotes ${data.quote_source.toUpperCase()}`} />
          </div>
        ) : null}
      </header>
      <DisclaimerBanner />
      {loading && !data ? <SkeletonBlock className="h-48" /> : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data ? <ConnectionGrid health={data} /> : null}
      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Desk controls</h2>
        <DeskActions health={data} onChanged={reload} />
      </section>
      <p className="text-sm text-muted">
        Field names match <code className="text-foreground">.env.example</code>: ALPACA_API_KEY, ALPACA_SECRET_KEY,
        FRED_API_KEY, FINNHUB_API_KEY, OPENAI_API_KEY.
      </p>
    </div>
  );
}
