import Link from "next/link";

export function Footer() {
  return (
    <footer className="mt-16 border-t border-[var(--rule)] bg-[var(--desk)]">
      <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-6 text-xs sm:text-sm text-[var(--ink-muted)] sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-10">
        <p>
          <strong className="font-semibold text-[var(--ink)]">
            Information, not legal advice.
          </strong>{" "}
          Your documents are not stored on our servers.
        </p>
        <div className="flex items-center gap-5">
          <Link
            href="/"
            className="text-[var(--ink)] hover:text-[var(--pen)] underline-offset-4 hover:underline"
          >
            Analyse document
          </Link>
          <Link
            href="/about"
            className="text-[var(--ink)] hover:text-[var(--pen)] underline-offset-4 hover:underline"
          >
            How it works &amp; disclaimer
          </Link>
        </div>
      </div>
    </footer>
  );
}
