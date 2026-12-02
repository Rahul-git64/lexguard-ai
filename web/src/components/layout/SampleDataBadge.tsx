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
      title="This section is showing stub / fixture sample data because the live backend endpoint is offline or returns stub: true."
      className={cn(
        "inline-flex items-center gap-1.5 rounded-[2px] border border-dashed border-[var(--amber-ink)] bg-[var(--amber-bg)] px-2.5 py-0.5 text-xs font-medium text-[var(--amber-text)]",
        className
      )}
    >
      {label}
    </span>
  );
}
