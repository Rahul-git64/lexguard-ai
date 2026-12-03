import * as React from "react";
import { ExternalLink } from "lucide-react";
import type { GuidanceReference, LawRef } from "@/lib/api/types";
import { cn } from "@/lib/utils";

const VERIFIED_SHORT: Record<
  NonNullable<GuidanceReference["verified"]>,
  { label: string; classes: string }
> = {
  checked_by_lawyer: {
    label: "checked",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)]",
  },
  checked_by_team: {
    label: "checked",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)]",
  },
  pending: {
    label: "pending",
    classes: "border-[var(--amber-ink)] text-[var(--amber-ink)]",
  },
};

/**
 * Renders plain guidance text while converting `[NODE-ID]` markers into compact
 * footnote links to the matching reference's official `source_url` with its
 * verified stamp. Unmatched brackets render cleanly as plain text.
 */
export function RichRefText({
  text,
  references = [],
  laws = [],
}: {
  text: string;
  references?: GuidanceReference[];
  laws?: LawRef[];
}) {
  const refMap = React.useMemo(() => {
    const map = new Map<
      string,
      { title?: string; source_url?: string; verified?: GuidanceReference["verified"] }
    >();
    for (const l of laws) {
      map.set(l.statute_id, {
        title: `${l.name} — ${l.provision}`,
        source_url: l.source_url,
        verified: l.verified,
      });
    }
    for (const r of references) {
      if (r.id) {
        map.set(r.id, {
          title: r.title,
          source_url: r.source_url,
          verified: r.verified,
        });
      }
    }
    return map;
  }, [references, laws]);

  const parts = text.split(/(\[[A-Za-z0-9._-]+\])/g);

  return (
    <>
      {parts.map((part, idx) => {
        const match = part.match(/^\[([A-Za-z0-9._-]+)\]$/);
        if (!match) {
          return <React.Fragment key={idx}>{part}</React.Fragment>;
        }
        const id = match[1];
        const info = refMap.get(id);
        if (!info) {
          return <React.Fragment key={idx}>{part}</React.Fragment>;
        }

        const badge = info.verified ? VERIFIED_SHORT[info.verified] : null;
        const tooltip = [
          info.title,
          info.verified ? `(${info.verified.replaceAll("_", " ")})` : null,
        ]
          .filter(Boolean)
          .join(" ");

        if (info.source_url) {
          return (
            <a
              key={idx}
              href={info.source_url}
              target="_blank"
              rel="noopener noreferrer"
              title={tooltip || id}
              className="mx-0.5 inline-flex items-center gap-1 rounded-[2px] border border-[var(--rule)] bg-[var(--paper-warm)] px-1.5 py-0.5 align-baseline font-mono text-[11px] text-[var(--pen)] hover:border-[var(--pen)] hover:underline underline-offset-2"
            >
              <span>{id}</span>
              {badge && (
                <span
                  className={cn(
                    "border px-1 text-[9px] font-sans font-semibold uppercase tracking-wider",
                    badge.classes
                  )}
                >
                  {badge.label}
                </span>
              )}
              <ExternalLink className="h-2.5 w-2.5 shrink-0" aria-hidden="true" />
            </a>
          );
        }

        return (
          <span
            key={idx}
            title={tooltip || id}
            className="mx-0.5 inline-flex items-center gap-1 rounded-[2px] border border-[var(--rule)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-mono text-[11px] text-[var(--ink-muted)]"
          >
            {id}
          </span>
        );
      })}
    </>
  );
}
