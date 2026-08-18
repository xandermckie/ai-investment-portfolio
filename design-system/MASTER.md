# Aegis Design System — Master

Dark OLED financial research desk. Data-dense, high contrast, no decorative glass or AI-purple gradients.

## Product

- **Type:** Financial dashboard + comparative analytics
- **Audience:** One operator running paper strategies vs SPY
- **Tone:** Institutional, precise, skeptical of claims
- **Primary CTA:** Review portfolio / rebalance paper book
- **Anti-patterns:** Playful illustration, emoji-as-icons, unclear fees, purple/pink AI gradients, color-only P/L

## Color tokens

| Role | Hex | CSS variable |
|------|-----|----------------|
| Background | `#020617` | `--color-background` |
| Surface | `#0F172A` | `--color-surface` |
| Surface raised | `#1E293B` | `--color-surface-raised` |
| Foreground | `#F8FAFC` | `--color-foreground` |
| Muted | `#94A3B8` | `--color-muted` |
| Border | `#334155` | `--color-border` |
| Profit / accent | `#22C55E` | `--color-profit` |
| Loss / destructive | `#EF4444` | `--color-loss` |
| Info | `#38BDF8` | `--color-info` |
| Warning | `#F59E0B` | `--color-warning` |
| Focus ring | `#38BDF8` | `--color-ring` |

Color is never the only signal. Pair P/L with `+`/`−`, icons, and words (`ahead of SPY` / `behind SPY`).

## Typography

- **Family:** Inter (300–700), `font-display: swap`
- **Body:** 16px, line-height 1.5
- **Labels:** 12–14px, weight 500, slightly tracked
- **KPIs:** Inter 600–700 with `font-variant-numeric: tabular-nums`
- **Mono (optional):** for order IDs only

## Shape

- **Square chrome.** `border-radius: 0` on cards, buttons, inputs, chips, and charts. No pills, no squircles, no glow.
- Status chips: hairline 1px border, square corners — never `rounded-full`.
- Command tape: static wrapping row, not a marquee.

## Layout

- Sidebar navigation ≥1024px; compact top nav below
- 12-column grid, 8px spacing rhythm (8 / 16 / 24 / 32)
- Max content width ~1440px
- KPI row → primary chart → holdings + events → audit table
- KPI cards: tight padding (12px), hairline `#334155` borders
- Safe padding under sticky header; no nested scroll traps

## Charts

- Equity vs SPY: line chart, **solid vs dashed**, not color-only
- Drawdown: area, muted loss fill
- Holdings: horizontal bar + numeric table fallback
- Empty: “No data yet” + ingest action, never a blank axis
- Loading: skeleton, not an empty chart frame
- Tooltip on hover **and** keyboard focus

## Interaction

- Touch targets ≥44px
- Focus rings 2–4px (`--color-ring`)
- Pressed states via opacity/color, no layout shift
- Buttons disable + spinner during async work
- Toasts `aria-live="polite"`; errors `role="alert"`
- `prefers-reduced-motion`: disable chart entrance and count-up

## Icons

Lucide only. Outline, 1.5–2px stroke, 20–24px. Never emoji.

## Copy

Every screen includes: **Not financial advice. Paper trading only. Past backtests do not predict future results.**
Do not claim outperformance unless metrics after costs show it.
