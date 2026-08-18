import type { JSX } from "react";
import { cn } from "@/lib/cn";

interface KpiCardProps {
  label: string;
  value: string;
  hint?: string;
  tone?: "neutral" | "profit" | "loss";
}

export function KpiCard({
  label,
  value,
  hint,
  tone = "neutral",
}: KpiCardProps): JSX.Element {
  return (
    <article className="rounded-lg border border-border bg-surface p-4">
      <p className="text-xs font-medium tracking-wide text-muted uppercase">{label}</p>
      <p
        className={cn(
          "mt-2 text-2xl font-semibold tabular-nums",
          tone === "profit" && "text-profit",
          tone === "loss" && "text-loss",
        )}
      >
        {value}
      </p>
      {hint ? <p className="mt-1 text-xs text-muted">{hint}</p> : null}
    </article>
  );
}
