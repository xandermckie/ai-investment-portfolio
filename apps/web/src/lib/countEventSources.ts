import type { MarketEvent } from "@/lib/types";

function bucketSource(source: string): string {
  if (source === "Yahoo" || source === "Finnhub") {
    return source;
  }
  return "GDELT";
}

export function countEventSources(events: MarketEvent[]): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const event of events) {
    const name = bucketSource(event.source);
    counts[name] = (counts[name] ?? 0) + 1;
  }
  return counts;
}
