import type { JSX } from "react";
import { cn } from "@/lib/cn";

interface StatusPillProps {
  label: string;
  tone?: "neutral" | "profit" | "loss" | "warning" | "info";
}

export function StatusPill({ label, tone = "neutral" }: StatusPillProps): JSX.Element {
  return (
    <span
      className={cn(
        "inline-flex min-h-8 items-center rounded-full border px-3 text-xs font-medium",
        tone === "profit" && "border-profit/40 text-profit",
        tone === "loss" && "border-loss/40 text-loss",
        tone === "warning" && "border-warning/40 text-warning",
        tone === "info" && "border-info/40 text-info",
        tone === "neutral" && "border-border text-muted",
      )}
    >
      {label}
    </span>
  );
}
