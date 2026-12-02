import Link from "next/link";
import { FileSearch, Home } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-lg py-12">
      <Card>
        <CardContent className="flex flex-col items-center p-8 text-center">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-surface-muted text-accent">
            <FileSearch className="h-6 w-6" aria-hidden="true" />
          </div>
          <h1 className="font-heading text-2xl font-bold text-ink">
            Page not found
          </h1>
          <p className="mt-2 text-sm text-ink-muted leading-relaxed">
            We couldn&apos;t find the page you requested. If you were viewing a
            saved report, remember that reports live only in your browser
            session.
          </p>
          <div className="mt-6 flex gap-3">
            <Button asChild>
              <Link href="/">
                <Home className="h-4 w-4" aria-hidden="true" />
                Go to Home
              </Link>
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
