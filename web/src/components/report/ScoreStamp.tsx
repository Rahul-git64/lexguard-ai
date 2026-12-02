import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { cn } from "@/lib/utils";

type Band = "looks_okay" | "read_carefully" | "think_twice";

const BAND_STAMP: Record<
  Band,
  { word: string; colorClasses: string }
> = {
  looks_okay: {
    word: "LOOKS OKAY",
    colorClasses: "border-[var(--green-ink)] text-[var(--green-ink)]",
  },
  read_carefully: {
    word: "READ CAREFULLY",
    colorClasses: "border-[var(--amber-ink)] text-[var(--amber-ink)]",
  },
  think_twice: {
    word: "THINK TWICE",
    colorClasses: "border-[var(--pen)] text-[var(--pen)]",
  },
};

export function ScoreStamp({
  score,
  band,
  bandLabel,
  summaryLine,
  isStub,
  animate,
}: {
  score: number;
  band: Band;
  bandLabel?: string;
  summaryLine: string;
  isStub?: boolean;
  animate?: boolean;
}) {
  const clamped = Math.max(0, Math.min(100, score));
  const cfg = BAND_STAMP[band];

  return (
    <div className="paper-sheet relative border border-[var(--rule)] p-6">
      <div className="flex items-center justify-between gap-2">
        <span className="label-caps">OVERALL</span>
        {isStub && <SampleDataBadge />}
      </div>

      <div className="mt-4 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="space-y-1.5 sm:max-w-[165px]">
          <p className="text-sm font-medium text-[var(--ink)]">
            {bandLabel ?? cfg.word}
          </p>
          <p className="text-xs leading-relaxed text-[var(--ink-muted)]">
            {summaryLine}
          </p>
        </div>

        <div
          role="img"
          aria-label={`Risk score ${clamped} out of 100`}
          className={cn(
            "w-fit shrink-0 rounded-[6px] border-4 px-3.5 py-2 text-center font-sans font-semibold -rotate-8 opacity-92",
            cfg.colorClasses,
            animate && "animate-stamp"
          )}
        >
          <div className="text-[30px] leading-none">{clamped} / 100</div>
          <div className="mt-1 text-[11px] tracking-[0.16em]">{cfg.word}</div>
        </div>
      </div>
    </div>
  );
}
