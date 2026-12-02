import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-[2px] px-2 py-0.5 text-xs font-medium border",
  {
    variants: {
      variant: {
        default:
          "border-[var(--ink)] bg-[var(--paper-warm)] text-[var(--ink)]",
        secondary:
          "border-[var(--rule)] bg-[var(--paper-muted)] text-[var(--ink-muted)]",
        outline:
          "border-[var(--rule)] bg-transparent text-[var(--ink-muted)]",
        beta:
          "border-2 border-[var(--pen)] bg-[var(--paper)] text-[var(--pen)] font-semibold uppercase tracking-[0.12em]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}
