import type { JSX } from "react";
import { SkeletonBlock } from "@/components/SkeletonBlock";

export default function Loading(): JSX.Element {
  return (
    <div className="flex flex-col gap-4">
      <SkeletonBlock className="h-10 w-64" />
      <SkeletonBlock className="h-16" />
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <SkeletonBlock className="h-24" />
        <SkeletonBlock className="h-24" />
        <SkeletonBlock className="h-24" />
        <SkeletonBlock className="h-24" />
      </div>
      <SkeletonBlock className="h-80" />
    </div>
  );
}
