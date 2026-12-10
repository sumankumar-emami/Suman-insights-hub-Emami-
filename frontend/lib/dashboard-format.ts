import { formatInr } from "../warmup/formatInr";

const CRORE = 10_000_000;
const LAKH = 100_000;

export function formatInrCompact(amount: number): string {
  const absoluteAmount = Math.abs(amount);
  const sign = amount < 0 ? "-" : "";

  if (absoluteAmount >= CRORE) {
    return `${sign}₹${(absoluteAmount / CRORE).toFixed(2)} Cr`;
  }
  if (absoluteAmount >= LAKH) {
    return `${sign}₹${(absoluteAmount / LAKH).toFixed(2)} L`;
  }
  return formatInr(amount);
}

export function formatQuantity(amount: number): string {
  return new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatPercent(amount: number): string {
  return `${amount.toFixed(2)}%`;
}
