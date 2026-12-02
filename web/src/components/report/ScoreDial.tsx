import { cn } from "@/lib/utils";

type Band = "looks_okay" | "read_carefully" | "think_twice";

const BAND_STROKE: Record<Band, string> = {
  looks_okay: "var(--risk-low-ink)",
  read_carefully: "var(--risk-medium-ink)",
  think_twice: "var(--risk-high-ink)",
};

export function ScoreDial({
  score,
  band,
  className,
}: {
  score: number;
  band: Band;
  className?: string;
}) {
  const clamped = Math.max(0, Math.min(100, score));
  const radius = 44;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - clamped / 100);

  return (
    <div
      className={cn("relative inline-flex h-28 w-28 items-center justify-center", className)}
      role="img"
      aria-label={`Risk score ${clamped} out of 100`}
    >
      <svg className="h-28 w-28 -rotate-90" viewBox="0 0 112 112">
        <circle
          cx="56"
          cy="56"
          r={radius}
          fill="none"
          stroke="var(--border)"
          strokeWidth="10"
        />
        <circle
          cx="56"
          cy="56"
          r={radius}
          fill="none"
          stroke={BAND_STROKE[band]}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-2xl font-bold text-ink">{clamped}</span>
        <span className="text-[11px] font-medium uppercase tracking-wider text-ink-muted">
          / 100 risk
        </span>
      </div>
    </div>
  );
}
