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

/**
 * Extracts a short company/brand heading from long official Indian order titles.
 * Never invents a name: returns null if no explicit pattern matches.
 */
export function extractShortCaseHeading(officialTitle: string): string | null {
  const clean = officialTitle.trim();
  if (!clean) return null;

  let candidate: string | null = null;

  // 1. "... (operating under the brand name '<Brand>')"
  const brandMatch = clean.match(
    /\(operating under the brand name\s*['"“]([^'"”]+)['"”]\)/i
  );
  if (brandMatch?.[1]) {
    candidate = brandMatch[1].trim();
  }

  // 2. "In the matter of: ... by <Company>."
  if (!candidate && /^in\s+(?:the\s+)?matter\b/i.test(clean)) {
    const byMatch = clean.match(/\bby\s+([^.(]+?)(?:\s*\(|\.?$)/i);
    if (byMatch?.[1]) {
      candidate = byMatch[1].trim();
    }
  }

  // 3. "In matter Of <Company>" (skip long descriptive subjects)
  if (!candidate) {
    const matterMatch = clean.match(/^in\s+(?:the\s+)?matter\s+of:?\s+(.+?)\.?$/i);
    if (matterMatch?.[1]) {
      const rest = matterMatch[1].trim();
      const looksDescriptive =
        /dark pattern|unfair trade|misleading|violation of consumer/i.test(rest);
      if (!looksDescriptive) {
        candidate = rest;
      }
    }
  }

  if (!candidate) return null;

  // Clean trailing punctuation and avoid repeating the exact same title
  candidate = candidate.replace(/[.,;:\s]+$/, "").trim();
  if (!candidate) return null;
  if (candidate.toLowerCase() === clean.replace(/\.$/, "").toLowerCase()) {
    return null;
  }
  return candidate;
}
