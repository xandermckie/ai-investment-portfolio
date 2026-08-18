import type { JSX } from "react";
import { StatusPill } from "@/components/StatusPill";
import type { Brief } from "@/lib/types";

interface BriefPanelProps {
  brief: Brief;
}

export function BriefPanel({ brief }: BriefPanelProps): JSX.Element {
  return (
    <article className="rounded-lg border border-border bg-surface p-5">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="text-lg font-semibold">Daily brief</h2>
        <StatusPill label={brief.source === "llm" ? "LLM memo" : "Template memo"} tone="info" />
        <StatusPill
          label={brief.overlay_applied ? "overlay on" : "overlay off"}
          tone={brief.overlay_applied ? "warning" : "neutral"}
        />
      </div>
      <p className="mt-4 max-w-3xl whitespace-pre-wrap text-sm leading-6">{brief.memo}</p>
      {brief.overlay_blocked_reason ? (
        <p className="mt-3 text-sm text-warning">Overlay blocked: {brief.overlay_blocked_reason}</p>
      ) : null}
    </article>
  );
}
