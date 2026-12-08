import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatINR(amount: number): string {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatDate(isoDate: string): string {
  const parsed = new Date(isoDate);
  if (Number.isNaN(parsed.getTime())) return isoDate;
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(parsed);
}

export function formatValidCaseDate(isoDate?: string | null): string | null {
  if (!isoDate || !isoDate.trim()) return null;
  const parsed = new Date(isoDate);
  if (Number.isNaN(parsed.getTime())) return null;
  if (parsed.getUTCFullYear() < 1990) return null;
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(parsed);
}

export function parseCaseTitle(rawTitle: string): {
  title: string;
  unverified: boolean;
  sample: boolean;
} {
  const trimmed = rawTitle.trim();
  const unverified = /^\[UNVERIFIED\]\s*/i.test(trimmed);
  const stripped = trimmed.replace(/^\[UNVERIFIED\]\s*/i, "");
  const sample = /^SAMPLE CASE/i.test(stripped);
  return {
    title: stripped || trimmed,
    unverified,
    sample,
  };
}
