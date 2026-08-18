import type { JSX } from "react";
interface EmptyStateProps {
  title: string;
  detail: string;
}

export function EmptyState({ title, detail }: EmptyStateProps): JSX.Element {
  return (
    <div className="rounded-lg border border-dashed border-border bg-surface px-4 py-10 text-center">
      <p className="font-medium">{title}</p>
      <p className="mt-2 text-sm text-muted">{detail}</p>
    </div>
  );
}
