import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-[2px] text-sm font-medium transition-colors disabled:pointer-events-none disabled:border disabled:border-[var(--rule)] disabled:bg-[var(--paper-muted)] disabled:text-[var(--ink-faint)] min-h-10 px-4 py-2 cursor-pointer",
  {
    variants: {
      variant: {
        default:
          "bg-[var(--pen)] text-[var(--pen-fg)] font-semibold hover:bg-[var(--pen-hover)]",
        strong:
          "bg-[var(--ink)] text-[var(--paper)] font-semibold hover:opacity-90",
        secondary:
          "border border-[var(--ink)] bg-transparent text-[var(--ink)] hover:bg-[var(--paper-muted)]",
        outline:
          "border border-[var(--ink)] bg-transparent text-[var(--ink)] hover:bg-[var(--paper-muted)]",
        link:
          "bg-transparent text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] px-1.5",
        ghost:
          "text-[var(--ink)] hover:bg-[var(--paper-muted)]",
        destructive:
          "bg-[var(--pen)] text-[var(--pen-fg)] font-semibold hover:bg-[var(--pen-hover)]",
      },
      size: {
        default: "min-h-10 px-4 py-2",
        sm: "min-h-8 px-3 text-xs",
        lg: "min-h-11 px-5 text-base",
        icon: "h-9 w-9 p-0",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";
