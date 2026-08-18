"use client";

import type { FormEvent, JSX } from "react";
import { useState } from "react";

import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { KpiCard } from "@/components/KpiCard";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { WealthChart } from "@/components/WealthChart";
import { getJson } from "@/lib/api";
import { formatMoney, formatSignedPct } from "@/lib/format";
import type { Frequency, Projection } from "@/lib/types";

interface ProjectForm {
  principal: string;
  contribution: string;
  frequency: Frequency;
  years: string;
}

export default function ProjectPage(): JSX.Element {
  const [form, setForm] = useState<ProjectForm>({
    principal: "10000",
    contribution: "500",
    frequency: "monthly",
    years: "10",
  });
  const [data, setData] = useState<Projection | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    setLoading(true);
    setError(null);
    const params = new URLSearchParams({
      principal: form.principal,
      contribution: form.contribution,
      frequency: form.frequency,
      years: form.years,
    });
    try {
      const payload = await getJson<Projection>(`/project?${params.toString()}`);
      setData(payload);
    } catch (caught: unknown) {
      setData(null);
      setError(caught instanceof Error ? caught.message : "Projection failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Projector</h1>
        <p className="mt-1 text-sm text-muted">
          Compounds your cashflows at the backtest CAGR versus SPY. Historical replay, not a forecast.
        </p>
      </header>
      <DisclaimerBanner text={data?.disclaimer} />
      <form onSubmit={onSubmit} className="grid gap-4 rounded-lg border border-border bg-surface p-4 sm:grid-cols-2 lg:grid-cols-5">
        <label className="flex flex-col gap-1 text-sm">
          Starting amount
          <input
            className="min-h-11 rounded-md border border-border bg-background px-3 tabular-nums"
            inputMode="decimal"
            name="principal"
            required
            type="number"
            min={0}
            step="100"
            value={form.principal}
            onChange={(event) => setForm({ ...form, principal: event.target.value })}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Contribution
          <input
            className="min-h-11 rounded-md border border-border bg-background px-3 tabular-nums"
            inputMode="decimal"
            name="contribution"
            required
            type="number"
            min={0}
            step="50"
            value={form.contribution}
            onChange={(event) => setForm({ ...form, contribution: event.target.value })}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Frequency
          <select
            className="min-h-11 rounded-md border border-border bg-background px-3"
            name="frequency"
            value={form.frequency}
            onChange={(event) => setForm({ ...form, frequency: event.target.value as Frequency })}
          >
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            <option value="yearly">Yearly</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Years
          <input
            className="min-h-11 rounded-md border border-border bg-background px-3 tabular-nums"
            name="years"
            required
            type="number"
            min={1}
            max={40}
            value={form.years}
            onChange={(event) => setForm({ ...form, years: event.target.value })}
          />
        </label>
        <div className="flex items-end">
          <button
            type="submit"
            className="inline-flex min-h-11 w-full cursor-pointer items-center justify-center rounded-md bg-info px-4 text-sm font-medium text-background disabled:cursor-not-allowed disabled:opacity-50"
            disabled={loading}
          >
            {loading ? "Projecting…" : "Project"}
          </button>
        </div>
      </form>
      {error ? <ErrorAlert message={error} /> : null}
      {loading ? <SkeletonBlock className="h-80" /> : null}
      {data ? (
        <>
          <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4" aria-label="Projected outcome">
            <KpiCard label="Strategy end" value={formatMoney(data.strategy_end)} hint={`at ${formatSignedPct(data.strategy_cagr)} CAGR`} />
            <KpiCard label="SPY end" value={formatMoney(data.spy_end)} hint={`at ${formatSignedPct(data.spy_cagr)} CAGR`} />
            <KpiCard
              label="Profit vs contributions"
              value={formatMoney(data.profit)}
              tone={data.profit >= 0 ? "profit" : "loss"}
              hint={`put in ${formatMoney(data.contributed)}`}
            />
            <KpiCard
              label="vs SPY"
              value={formatMoney(data.vs_spy)}
              tone={data.vs_spy >= 0 ? "profit" : "loss"}
            />
          </section>
          <WealthChart points={data.series} />
        </>
      ) : null}
    </div>
  );
}
