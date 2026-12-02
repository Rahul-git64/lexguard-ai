"use client";

import * as React from "react";
import Link from "next/link";
import { RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="mx-auto max-w-lg py-12">
      <Card className="shadow-[var(--sheet-shadow)]">
        <CardContent className="p-8 space-y-4">
          <span className="label-caps block text-[var(--pen)]">ERROR</span>
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)]">
            Something went wrong
          </h1>
          <p className="text-sm text-[var(--ink-muted)] leading-relaxed">
            {error.message ||
              "An unexpected error occurred while displaying this page."}
          </p>
          <div className="pt-2 flex flex-wrap gap-3">
            <Button type="button" onClick={reset}>
              <RotateCcw className="h-4 w-4" aria-hidden="true" />
              Try again
            </Button>
            <Button variant="outline" asChild>
              <Link href="/">Back to Home</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
