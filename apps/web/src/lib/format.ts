const percent = new Intl.NumberFormat("en-US", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

const percent2 = new Intl.NumberFormat("en-US", {
  style: "percent",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const number2 = new Intl.NumberFormat("en-US", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

export function formatPct(value: number, digits: 1 | 2 = 1): string {
  return (digits === 1 ? percent : percent2).format(value);
}

export function formatSignedPct(value: number): string {
  const formatted = percent.format(value);
  return value > 0 ? `+${formatted}` : formatted;
}

export function formatNumber(value: number): string {
  return number2.format(value);
}

export function formatMoney(value: number): string {
  return money.format(value);
}

export function vsBenchmarkLabel(excessCagr: number): string {
  if (excessCagr > 0.002) {
    return "ahead of SPY after costs";
  }
  if (excessCagr < -0.002) {
    return "behind SPY after costs";
  }
  return "in line with SPY after costs";
}
