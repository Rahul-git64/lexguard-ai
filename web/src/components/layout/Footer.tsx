import Link from "next/link";
import { Info } from "lucide-react";

export function Footer() {
  return (
    <footer className="mt-16 border-t border-border bg-surface">
      <div className="mx-auto flex max-w-5xl flex-col gap-3 px-4 py-6 text-sm text-ink-muted sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <div className="flex items-start gap-2 sm:items-center">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-accent sm:mt-0" aria-hidden="true" />
          <p>
            <strong className="font-semibold text-ink">
              Information, not legal advice.
            </strong>{" "}
            Your documents are not stored on our servers.
          </p>
        </div>
        <div className="flex items-center gap-4 text-xs sm:text-sm">
          <Link href="/" className="hover:text-ink hover:underline">
            Analyse document
          </Link>
          <Link href="/about" className="hover:text-ink hover:underline">
            How it works &amp; disclaimer
          </Link>
        </div>
      </div>
    </footer>
  );
}
