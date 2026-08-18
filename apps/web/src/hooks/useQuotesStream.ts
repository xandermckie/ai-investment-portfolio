"use client";

import { useEffect, useState } from "react";

import { apiBase, getJson } from "@/lib/api";
import type { QuotesSnapshot } from "@/lib/types";

interface UseQuotesStreamResult {
  data: QuotesSnapshot | null;
  error: string | null;
  loading: boolean;
  connected: boolean;
}

function isQuotesSnapshot(value: unknown): value is QuotesSnapshot {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const record = value as Record<string, unknown>;
  return (record.source === "iex" || record.source === "eod") && Array.isArray(record.quotes);
}

export function useQuotesStream(): UseQuotesStreamResult {
  const [data, setData] = useState<QuotesSnapshot | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    getJson<QuotesSnapshot>("/quotes")
      .then((payload) => {
        if (!cancelled) {
          setData(payload);
          setError(null);
        }
      })
      .catch((caught: unknown) => {
        if (!cancelled) {
          setError(caught instanceof Error ? caught.message : "Quotes request failed");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    const source = new EventSource(`${apiBase()}/quotes/stream`);
    source.onopen = (): void => {
      if (!cancelled) {
        setConnected(true);
      }
    };
    source.onmessage = (event: MessageEvent<string>): void => {
      try {
        const payload: unknown = JSON.parse(event.data);
        if (!cancelled && isQuotesSnapshot(payload)) {
          setData(payload);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("Malformed quote stream payload");
        }
      }
    };
    source.onerror = (): void => {
      if (!cancelled) {
        setConnected(false);
      }
    };

    return () => {
      cancelled = true;
      source.close();
    };
  }, []);

  return { data, error, loading, connected };
}
