import type { JSX } from "react";
interface ErrorAlertProps {
  message: string;
}

export function ErrorAlert({ message }: ErrorAlertProps): JSX.Element {
  return (
    <p role="alert" className="rounded-md border border-loss/40 bg-surface px-3 py-2 text-sm text-loss">
      {message}
    </p>
  );
}
