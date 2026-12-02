import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-lg py-12">
      <Card className="shadow-[var(--sheet-shadow)]">
        <CardContent className="p-8 space-y-4">
          <span className="label-caps block">404</span>
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)]">
            Page not found
          </h1>
          <p className="text-sm text-[var(--ink-muted)] leading-relaxed">
            We couldn&apos;t find the page you requested. If you were viewing a
            saved report, remember that reports live only in your browser
            session.
          </p>
          <div className="pt-2 flex flex-wrap gap-3">
            <Button asChild>
              <Link href="/">Go to Home</Link>
            </Button>
            <Button variant="outline" asChild>
              <Link href="/about">About LexGuard AI</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
