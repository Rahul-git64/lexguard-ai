import * as React from "react";
import { ExternalLink } from "lucide-react";
import type { GuidanceReference, LawRef } from "@/lib/api/types";
import { cn } from "@/lib/utils";

export interface ResolvedFootnote {
  num: number;
  id: string;
  title: string;
  source_url?: string;
  verified?: GuidanceReference["verified"];
}

const VERIFIED_STAMP: Record<
  NonNullable<GuidanceReference["verified"]>,
  { label: string; classes: string }
> = {
  checked_by_lawyer: {
    label: "VERIFIED BY LAWYER",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)]",
  },
  checked_by_team: {
    label: "CHECKED BY TEAM",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)]",
  },
  pending: {
    label: "PENDING CHECK",
    classes: "border-[var(--amber-ink)] text-[var(--amber-ink)]",
  },
};

export function collectCardFootnotes(
  texts: (string | undefined | null)[],
  references: GuidanceReference[] = [],
  laws: LawRef[] = []
): {
  numberById: Map<string, number>;
  footnotes: ResolvedFootnote[];
} {
  const lookup = new Map<
    string,
    {
      title: string;
      source_url?: string;
      verified?: GuidanceReference["verified"];
    }
  >();

  for (const l of laws) {
    lookup.set(l.statute_id, {
      title: `${l.name} — ${l.provision}`,
      source_url: l.source_url,
      verified: l.verified,
    });
  }
  for (const r of references) {
    if (r.id) {
      lookup.set(r.id, {
        title: r.title || r.id,
        source_url: r.source_url,
        verified: r.verified,
      });
    }
  }

  const numberById = new Map<string, number>();
  const footnotes: ResolvedFootnote[] = [];

  for (const raw of texts) {
    if (!raw) continue;
    const matches = raw.matchAll(/\[([A-Za-z0-9._-]+)\]/g);
    for (const m of matches) {
      const id = m[1];
      if (numberById.has(id)) continue;
      const info = lookup.get(id);
      if (!info) continue;
      const num = footnotes.length + 1;
      numberById.set(id, num);
      footnotes.push({
        num,
        id,
        title: info.title,
        source_url: info.source_url,
        verified: info.verified,
      });
    }
  }

  return { numberById, footnotes };
}

/**
 * Renders plain guidance text while replacing `[NODE-ID]` markers with clean
 * numbered superscript footnotes (1, 2, 3...) — never showing raw node IDs inline.
 */
export function RichRefText({
  text,
  numberById,
  footnotes = [],
}: {
  text: string;
  numberById: Map<string, number>;
  footnotes?: ResolvedFootnote[];
}) {
  const footnoteByNum = React.useMemo(() => {
    const map = new Map<number, ResolvedFootnote>();
    for (const fn of footnotes) map.set(fn.num, fn);
    return map;
  }, [footnotes]);

  const parts = text.split(/(\s*\[[A-Za-z0-9._-]+\])/g);

  return (
    <>
      {parts.map((part, idx) => {
        const match = part.match(/^\s*\[([A-Za-z0-9._-]+)\]$/);
        if (!match) {
          return <React.Fragment key={idx}>{part}</React.Fragment>;
        }
        const id = match[1];
        const num = numberById.get(id);
        if (!num) {
          return null;
        }
        const fn = footnoteByNum.get(num);
        if (fn?.source_url) {
          return (
            <sup
              key={idx}
              className="ml-0.5 font-sans text-[11px] font-semibold text-[var(--pen)]"
            >
              <a
                href={fn.source_url}
                target="_blank"
                rel="noopener noreferrer"
                title={fn.title}
                aria-label={`Source ${num}: ${fn.title}`}
                className="hover:underline px-0.5"
              >
                {num}
              </a>
            </sup>
          );
        }
        return (
          <sup
            key={idx}
            title={fn?.title}
            className="ml-0.5 font-sans text-[11px] font-semibold text-[var(--pen)]"
          >
            {num}
          </sup>
        );
      })}
    </>
  );
}

export function CardFootnotes({
  footnotes,
}: {
  footnotes: ResolvedFootnote[];
}) {
  if (footnotes.length === 0) return null;

  return (
    <ol className="space-y-1.5 border-t border-dashed border-[var(--rule)] pt-3 text-xs text-[var(--ink-faint)]">
      {footnotes.map((fn) => {
        const stamp = fn.verified ? VERIFIED_STAMP[fn.verified] : null;
        return (
          <li
            key={fn.id}
            className="flex flex-wrap items-center gap-x-2 gap-y-1 leading-snug"
          >
            <span className="font-semibold text-[var(--pen)]">{fn.num}.</span>
            <span className="text-[var(--ink-muted)]">{fn.title}</span>
            {stamp && (
              <span
                className={cn(
                  "rounded-[2px] border px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-[0.1em]",
                  stamp.classes
                )}
              >
                {stamp.label}
              </span>
            )}
            {fn.source_url && (
              <a
                href={fn.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-0.5 font-medium text-[var(--pen)] underline underline-offset-2 hover:text-[var(--pen-hover)]"
              >
                Source
                <ExternalLink className="h-2.5 w-2.5" aria-hidden="true" />
              </a>
            )}
          </li>
        );
      })}
    </ol>
  );
}
