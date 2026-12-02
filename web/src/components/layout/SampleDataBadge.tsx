import { FlaskConical } from "lucide-react";
import { cn } from "@/lib/utils";

export function SampleDataBadge({
  className,
  label = "Sample data",
}: {
  className?: string;
  label?: string;
}) {
  return (
    <span
      title="This section is showing stub / fixture sample data because the live backend endpoint is offline or in fixture mode."
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border border-dashed border-[var(--risk-medium-border)] bg-[var(--risk-medium-bg)] px-2.5 py-0.5 text-xs font-medium text-[var(--risk-medium-ink)]",
        className
      )}
    >
      <FlaskConical className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
      {label}
    </span>
  );
}
