"use client";
import type { JSX } from "react";

import { useState } from "react";

import { postJson } from "@/lib/api";
import type { Health } from "@/lib/types";

interface DeskActionsProps {
  health: Health | null;
  onChanged: () => void;
}

export function DeskActions({ health, onChanged }: DeskActionsProps): JSX.Element {
  const [busy, setBusy] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run(label: string, work: () => Promise<void>): Promise<void> {
    setBusy(label);
    setError(null);
    setMessage(null);
    try {
      await work();
      setMessage(`${label} complete`);
      onChanged();
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : "Action failed");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="inline-flex min-h-11 cursor-pointer items-center rounded-md bg-info px-4 text-sm font-medium text-background disabled:cursor-not-allowed disabled:opacity-50"
          disabled={busy !== null}
          onClick={() => {
            void run("Ingest", async () => {
              await postJson("/ingest");
            });
          }}
        >
          {busy === "Ingest" ? "Ingesting…" : "Ingest data"}
        </button>
        <button
          type="button"
          className="inline-flex min-h-11 cursor-pointer items-center rounded-md border border-border bg-surface px-4 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-50"
          disabled={busy !== null || !health?.has_prices}
          onClick={() => {
            void run("Rebalance", async () => {
              await postJson("/rebalance");
            });
          }}
        >
          {busy === "Rebalance" ? "Rebalancing…" : "Rebalance paper book"}
        </button>
        <button
          type="button"
          className="inline-flex min-h-11 cursor-pointer items-center rounded-md border border-loss/50 px-4 text-sm font-medium text-loss disabled:cursor-not-allowed disabled:opacity-50"
          disabled={busy !== null}
          onClick={() => {
            void run("Kill switch", async () => {
              await postJson("/kill-switch", { enabled: !health?.kill_switch });
            });
          }}
        >
          {health?.kill_switch ? "Lift kill switch" : "Engage kill switch"}
        </button>
      </div>
      {message ? (
        <p className="text-sm text-profit" aria-live="polite">
          {message}
        </p>
      ) : null}
      {error ? (
        <p className="text-sm text-loss" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}
