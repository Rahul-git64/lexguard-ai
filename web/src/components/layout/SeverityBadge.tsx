import { cn } from "@/lib/utils";

type Severity = "low" | "medium" | "high";
type Band = "looks_okay" | "read_carefully" | "think_twice";

const SEVERITY_MAP: Record<
  Severity,
  { shape: string; label: string; classes: string }
> = {
  low: {
    shape: "✓",
    label: "LOOKS OKAY",
    classes:
      "border-[var(--green-ink)] text-[var(--green-ink)] -rotate-1",
  },
  medium: {
    shape: "▲",
    label: "READ CAREFULLY",
    classes:
      "border-[var(--amber-ink)] text-[var(--amber-ink)] rotate-[1.5deg]",
  },
  high: {
    shape: "●",
    label: "HIGH RISK",
    classes:
      "border-[var(--pen)] text-[var(--pen)] -rotate-2",
  },
};

const BAND_MAP: Record<
  Band,
  { shape: string; label: string; classes: string }
> = {
  looks_okay: {
    shape: "✓",
    label: "LOOKS OKAY",
    classes:
      "border-[var(--green-ink)] text-[var(--green-ink)] -rotate-1",
  },
  read_carefully: {
    shape: "▲",
    label: "READ CAREFULLY",
    classes:
      "border-[var(--amber-ink)] text-[var(--amber-ink)] rotate-[1.5deg]",
  },
  think_twice: {
    shape: "●",
    label: "THINK TWICE",
    classes:
      "border-[var(--pen)] text-[var(--pen)] -rotate-2",
  },
};

export function SeverityBadge({
  severity,
  className,
}: {
  severity: Severity;
  className?: string;
}) {
  const cfg = SEVERITY_MAP[severity];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-[2px] border-2 bg-[var(--paper)] px-2 py-0.5 text-[11px] font-semibold uppercase tracking-[0.12em]",
        cfg.classes,
        className
      )}
    >
      <span aria-hidden="true">{cfg.shape}</span>
      {cfg.label}
    </span>
  );
}

export function BandBadge({
  band,
  label,
  className,
}: {
  band: Band;
  label?: string;
  className?: string;
}) {
  const cfg = BAND_MAP[band];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-[2px] border-2 bg-[var(--paper)] px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-[0.12em]",
        cfg.classes,
        className
      )}
    >
      <span aria-hidden="true">{cfg.shape}</span>
      {label ?? cfg.label}
    </span>
  );
}
