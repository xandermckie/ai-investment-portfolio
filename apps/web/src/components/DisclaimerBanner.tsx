import type { JSX } from "react";
interface DisclaimerBannerProps {
  text?: string;
}

const DEFAULT_TEXT =
  "Not financial advice. Paper trading only. Past backtests do not predict future results.";

export function DisclaimerBanner({ text = DEFAULT_TEXT }: DisclaimerBannerProps): JSX.Element {
  return (
    <p className="rounded-md border border-border bg-surface px-3 py-2 text-xs leading-5 text-muted">
      {text}
    </p>
  );
}
