"use client";
import type { JSX } from "react";

import { BriefPanel } from "@/components/BriefPanel";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { SkeletonBlock } from "@/components/SkeletonBlock";
import { useJson } from "@/hooks/useJson";
import type { Brief } from "@/lib/types";

export default function ResearchPage(): JSX.Element {
  const { data, error, loading } = useJson<Brief>("/research");

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Research</h1>
        <p className="mt-1 text-sm text-muted">
          A memo over already-computed weights. If no LLM key is set, you get a template brief.
        </p>
      </header>
      <DisclaimerBanner />
      {loading ? <SkeletonBlock className="h-64" /> : null}
      {error ? <ErrorAlert message={error} /> : null}
      {data ? <BriefPanel brief={data} /> : null}
    </div>
  );
}
