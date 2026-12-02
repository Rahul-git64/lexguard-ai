import { BookOpenCheck, FileCheck2, Scale, ShieldCheck } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { DocumentInputCard } from "@/components/home/DocumentInputCard";

const STEPS = [
  {
    icon: FileCheck2,
    title: "1. Spot risky clauses",
    body: "Detects subscription traps, data-selling consent, forced arbitration, and hidden forfeiture clauses with exact quotes.",
  },
  {
    icon: Scale,
    title: "2. Ground in Indian law",
    body: "Maps each clause to Indian statutes (CPA 2019, DPDP Act, RBI e-mandate rules), filing forums, and deadlines.",
  },
  {
    icon: BookOpenCheck,
    title: "3. Know what to do next",
    body: "See similar consumer cases, tailored steps if you already signed, grounded Q&A chat, and ready-to-edit drafts.",
  },
];

export default function HomePage() {
  return (
    <div className="space-y-10">
      <section className="max-w-3xl space-y-3">
        <div className="inline-flex items-center gap-2 rounded-full border border-border bg-surface px-3 py-1 text-xs font-medium text-ink-muted">
          <ShieldCheck
            className="h-3.5 w-3.5 text-[var(--risk-low-ink)]"
            aria-hidden="true"
          />
          Stateless &amp; private — server stores nothing
        </div>
        <h1 className="font-heading text-3xl font-bold tracking-tight text-ink sm:text-4xl">
          Understand online terms before you click &ldquo;I Agree&rdquo;.
        </h1>
        <p className="text-base text-ink-muted leading-relaxed sm:text-lg">
          Paste app terms, upload a PDF, or snap a photo to see hidden risks,
          the Indian laws involved, where you can file, and what to do if you
          already signed.
        </p>
      </section>

      <DocumentInputCard />

      <section aria-labelledby="how-it-works-heading" className="space-y-4">
        <h2
          id="how-it-works-heading"
          className="font-heading text-xl font-semibold text-ink"
        >
          How LexGuard AI works
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {STEPS.map((step) => {
            const Icon = step.icon;
            return (
              <Card key={step.title} className="bg-surface">
                <CardContent className="p-5">
                  <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-accent-soft text-accent">
                    <Icon className="h-4 w-4" aria-hidden="true" />
                  </div>
                  <h3 className="text-sm font-semibold text-ink">
                    {step.title}
                  </h3>
                  <p className="mt-1.5 text-sm text-ink-muted leading-relaxed">
                    {step.body}
                  </p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </section>
    </div>
  );
}
