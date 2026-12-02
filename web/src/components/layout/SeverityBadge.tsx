import { AlertTriangle, CheckCircle2, ShieldAlert } from "lucide-react";
import { cn } from "@/lib/utils";

type Severity = "low" | "medium" | "high";
type Band = "looks_okay" | "read_carefully" | "think_twice";

const SEVERITY_MAP: Record<
  Severity,
  { label: string; Icon: typeof CheckCircle2; classes: string }
> = {
  low: {
    label: "Low risk",
    Icon: CheckCircle2,
    classes:
      "bg-[var(--risk-low-bg)] text-[var(--risk-low-ink)] border-[var(--risk-low-border)]",
  },
  medium: {
    label: "Medium risk",
    Icon: AlertTriangle,
    classes:
      "bg-[var(--risk-medium-bg)] text-[var(--risk-medium-ink)] border-[var(--risk-medium-border)]",
  },
  high: {
    label: "High risk",
    Icon: ShieldAlert,
    classes:
      "bg-[var(--risk-high-bg)] text-[var(--risk-high-ink)] border-[var(--risk-high-border)]",
  },
};

const BAND_TO_SEVERITY: Record<Band, Severity> = {
  looks_okay: "low",
  read_carefully: "medium",
  think_twice: "high",
};

const BAND_DEFAULT_LABEL: Record<Band, string> = {
  looks_okay: "Looks okay",
  read_carefully: "Read carefully",
  think_twice: "Think twice",
};

export function SeverityBadge({
  severity,
  className,
}: {
  severity: Severity;
  className?: string;
}) {
  const cfg = SEVERITY_MAP[severity];
  const Icon = cfg.Icon;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold",
        cfg.classes,
        className
      )}
    >
      <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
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
  const sev = BAND_TO_SEVERITY[band];
  const cfg = SEVERITY_MAP[sev];
  const Icon = cfg.Icon;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold",
        cfg.classes,
        className
      )}
    >
      <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
      {label ?? BAND_DEFAULT_LABEL[band]}
    </span>
  );
}
