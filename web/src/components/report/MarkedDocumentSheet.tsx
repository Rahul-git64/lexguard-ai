import Link from "next/link";
import type { Finding, ReportClause } from "@/lib/api/types";
import { cn } from "@/lib/utils";

/**
 * Finds the verbatim quote inside clauseText using exact, case-insensitive,
 * or whitespace-collapsed matching. Falls back to the full clause range if
 * no match can be located — never modifies or invents document text.
 */
function locateQuoteRange(
  clauseText: string,
  quote: string
): { start: number; end: number } {
  const trimmed = quote.trim();
  if (!trimmed) return { start: 0, end: clauseText.length };

  const exactIdx = clauseText.indexOf(trimmed);
  if (exactIdx !== -1) {
    return { start: exactIdx, end: exactIdx + trimmed.length };
  }

  const lowerClause = clauseText.toLowerCase();
  const lowerQuote = trimmed.toLowerCase();
  const ciIdx = lowerClause.indexOf(lowerQuote);
  if (ciIdx !== -1) {
    return { start: ciIdx, end: ciIdx + trimmed.length };
  }

  // Collapse whitespace while tracking original character indices
  let norm = "";
  const indexMap: number[] = [];
  let inSpace = false;
  for (let i = 0; i < clauseText.length; i++) {
    const ch = clauseText[i];
    if (/\s/.test(ch)) {
      if (!inSpace && norm.length > 0) {
        norm += " ";
        indexMap.push(i);
      }
      inSpace = true;
    } else {
      norm += ch.toLowerCase();
      indexMap.push(i);
      inSpace = false;
    }
  }

  const normQuote = lowerQuote.replace(/\s+/g, " ").trim();
  const normIdx = norm.indexOf(normQuote);
  if (normIdx !== -1 && normQuote.length > 0) {
    const start = indexMap[normIdx];
    const lastNormIdx = Math.min(indexMap.length - 1, normIdx + normQuote.length - 1);
    const end = indexMap[lastNormIdx] + 1;
    if (start !== undefined && end !== undefined && end > start) {
      return { start, end };
    }
  }

  return { start: 0, end: clauseText.length };
}

function MarkedSpan({
  text,
  finding,
  markNumber,
  animate,
}: {
  text: string;
  finding: Finding;
  markNumber: number;
  animate: boolean;
}) {
  if (finding.mitigated) {
    return (
      <span className="underline decoration-dotted decoration-[var(--green-ink)] decoration-2 underline-offset-4 text-[var(--ink)]">
        {text}
      </span>
    );
  }

  if (finding.severity === "low") {
    return (
      <span className="underline decoration-dotted decoration-[var(--ink-faint)] decoration-2 underline-offset-4 text-[var(--ink)]">
        {text}
      </span>
    );
  }

  if (finding.severity === "medium") {
    return (
      <span className="bg-[linear-gradient(transparent_56%,var(--highlight)_56%)] px-0.5 text-[var(--ink)]">
        {text}
      </span>
    );
  }

  // High risk: alternate red-pen oval (even) and red-pen underline (odd)
  if (markNumber % 2 === 0) {
    return (
      <span className="box-decoration-clone rounded-[12px] border-2 border-[var(--pen)] px-1.5 py-0.5 text-[var(--ink)]">
        {text}
      </span>
    );
  }

  // Single short line gets the animated SVG red-pen curve; multi-line quotes use a full-span underline
  if (text.length <= 44) {
    return (
      <span className="relative inline-block text-[var(--ink)]">
        {text}
        <svg
          viewBox="0 0 380 12"
          preserveAspectRatio="none"
          aria-hidden="true"
          className="pointer-events-none absolute left-0 -bottom-1.5 h-3 w-full"
        >
          <path
            d="M2 8 C120 2, 240 11, 378 4"
            fill="none"
            stroke="var(--pen)"
            strokeWidth="2.5"
            className={animate ? "animate-draw" : undefined}
          />
        </svg>
      </span>
    );
  }

  return (
    <span className="underline decoration-[var(--pen)] decoration-[2.5px] underline-offset-[5px] text-[var(--ink)]">
      {text}
    </span>
  );
}

function circleClasses(finding: Finding): string {
  if (finding.mitigated) {
    return "border-[var(--green-ink)] text-[var(--green-ink)]";
  }
  if (finding.severity === "low") {
    return "border-[var(--ink-faint)] text-[var(--ink-faint)]";
  }
  if (finding.severity === "medium") {
    return "border-[var(--amber-ink)] text-[var(--amber-ink)]";
  }
  return "border-[var(--pen)] text-[var(--pen)]";
}

export function MarkedDocumentSheet({
  reportId,
  clauses,
  findings,
  highlightClauseId,
  animate,
}: {
  reportId: string;
  clauses: ReportClause[];
  findings: Finding[];
  highlightClauseId?: string | null;
  animate: boolean;
}) {
  // Map each finding to a sequential 1-based mark number
  const markOrder = new Map<string, number>();
  findings.forEach((f, idx) => {
    markOrder.set(f.finding_id, idx + 1);
  });

  const findingByClause = new Map<string, Finding>();
  for (const f of findings) {
    if (!findingByClause.has(f.clause_id)) {
      findingByClause.set(f.clause_id, f);
    }
  }

  if (clauses.length === 0) {
    return (
      <p className="py-6 text-sm text-[var(--ink-muted)]">
        No clause text was returned for this document.
      </p>
    );
  }

  return (
    <div className="space-y-4">
      <div className="space-y-4 font-serif text-[14px] leading-[1.95] text-[var(--ink-muted)]">
        {clauses.map((clause) => {
          const finding = findingByClause.get(clause.clause_id);
          const markNum = finding ? markOrder.get(finding.finding_id) : undefined;
          const isFocused = highlightClauseId === clause.clause_id;

          if (!finding || !markNum) {
            return (
              <p
                key={clause.clause_id}
                id={`clause-${clause.clause_id}`}
                className={cn(
                  "relative sm:pl-12",
                  isFocused && "ring-2 ring-[var(--ink)] p-2"
                )}
              >
                <span className="mr-2 font-sans text-xs text-[var(--ink-faint)] sm:absolute sm:left-0 sm:top-1 sm:mr-0">
                  §{clause.clause_id}
                </span>
                {clause.text}
              </p>
            );
          }

          const { start, end } = locateQuoteRange(clause.text, finding.quote);
          const before = clause.text.slice(0, start);
          const matched = clause.text.slice(start, end);
          const after = clause.text.slice(end);
          const circleCls = circleClasses(finding);

          return (
            <p
              key={clause.clause_id}
              id={`clause-${clause.clause_id}`}
              className={cn(
                "relative sm:pl-12",
                isFocused && "ring-2 ring-[var(--ink)] p-2"
              )}
            >
              <Link
                href={`/report/${reportId}/finding/${finding.finding_id}`}
                aria-label={`Mark ${markNum}: ${finding.title}`}
                className={cn(
                  "mr-2 inline-flex h-6 w-6 items-center justify-center rounded-full border-2 font-sans text-xs font-bold hover:opacity-80 sm:absolute sm:left-0 sm:top-0.5 sm:mr-0",
                  circleCls
                )}
              >
                {markNum}
              </Link>
              {before}
              <Link
                href={`/report/${reportId}/finding/${finding.finding_id}`}
                className="hover:opacity-90"
              >
                <MarkedSpan
                  text={matched}
                  finding={finding}
                  markNumber={markNum}
                  animate={animate}
                />
              </Link>
              {after}
            </p>
          );
        })}
      </div>

      <div className="border-t border-dashed border-[var(--rule)] pt-3 font-sans text-xs text-[var(--ink-faint)]">
        red = high risk · amber = read carefully · grey dotted = low risk ·
        green dotted = safeguard found · plain = no concern found. Every mark
        quotes your document word for word.
      </div>
    </div>
  );
}
