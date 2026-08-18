import type { JSX } from "react";
import { cn } from "@/lib/cn";

interface SkeletonBlockProps {
  className?: string;
}

export function SkeletonBlock({ className }: SkeletonBlockProps): JSX.Element {
  return (
    <div
      className={cn("animate-pulse rounded-md bg-surface-raised", className)}
      aria-hidden="true"
    />
  );
}
