import { Card, CardContent } from "@/components/ui/card";
import { DocumentInputCard } from "@/components/home/DocumentInputCard";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";

const STEPS = [
  {
    num: "01",
    title: "Spot risky clauses",
    body: "Flags subscription traps, data-sharing consent, forced arbitration, and blanket forfeiture with exact quotes.",
  },
  {
    num: "02",
    title: "Ground in Indian law",
    body: "Connects each marked clause to Indian statutes, consumer forums, and filing deadlines.",
  },
  {
    num: "03",
    title: "Know what to do next",
    body: "See similar consumer orders, steps if you already signed, grounded Q&A, and editable draft templates.",
  },
];

export default function HomePage() {
  return (
    <div className="space-y-14">
      {/* E_home hero: Input left, tilted marked-up sample sheet right */}
      <section className="grid gap-10 lg:grid-cols-12 lg:items-start">
        <div className="space-y-5 lg:col-span-5 lg:pt-4">
          <span className="label-caps block">
            CONSUMER TERMS · INDIA · SERVER STORES NOTHING
          </span>
          <h1 className="font-serif text-3xl font-bold leading-[1.15] text-[var(--ink)] sm:text-[42px]">
            We read the contract.
            <br />
            <i className="font-normal">You keep the rights.</i>
          </h1>
          <p className="text-base leading-[1.65] text-[var(--ink-muted)]">
            Hand us the terms. We mark them up the way a careful friend with a
            law degree would: what&apos;s unfair, which law says so, and what
            you can do.
          </p>

          <DocumentInputCard />
        </div>

        {/* Tilted sample sheet preview matching E_home.html */}
        <div className="lg:col-span-7 lg:pl-4">
          <div className="xl:flex xl:items-start xl:gap-6">
            <div className="mx-auto max-w-[520px] flex-1">
              <div className="paper-sheet relative border border-[var(--rule)] p-6 sm:p-10 font-serif text-[13.5px] leading-[1.9] text-[var(--ink-muted)] lg:rotate-[1.2deg]">
                <div className="mb-4 flex items-center justify-between gap-2 font-serif text-sm font-bold tracking-[0.04em] text-[var(--ink)]">
                  <span>EXAMPLE STREAMING — TERMS (SAMPLE)</span>
                </div>

                <p className="mb-3">
                  3. Fees are listed on our plans page and include applicable
                  taxes.
                </p>

                <p className="mb-3">
                  4. Your plan{" "}
                  <span className="relative inline-block whitespace-nowrap text-[var(--ink)]">
                    renews automatically
                    <svg
                      viewBox="0 0 300 12"
                      preserveAspectRatio="none"
                      aria-hidden="true"
                      className="pointer-events-none absolute left-0 -bottom-1.5 h-3 w-full"
                    >
                      <path
                        d="M2 8 C80 2, 160 11, 298 4"
                        fill="none"
                        stroke="var(--pen)"
                        strokeWidth="2.5"
                        className="animate-draw"
                      />
                    </svg>
                  </span>{" "}
                  and your card is charged without further notice.
                </p>

                <p className="mb-3">
                  5. We may improve features from time to time.
                </p>

                <p className="mb-3">
                  7. Any dispute shall be decided by{" "}
                  <span className="box-decoration-clone rounded-[40%] border-2 border-[var(--pen)] px-1.5 py-0.5 text-[var(--ink)]">
                    a sole arbitrator appointed by the Company
                  </span>
                  .
                </p>

                <p className="mb-3">
                  8. Support is available by email on working days.
                </p>

                <p className="mb-14 sm:mb-8">
                  9. All payments are{" "}
                  <span className="line-through decoration-[var(--pen)] decoration-2 text-[var(--ink)]">
                    non-refundable in all circumstances
                  </span>
                  .
                </p>

                {/* Rubber Stamp */}
                <div
                  aria-hidden="true"
                  className="animate-stamp ml-auto w-fit rounded-[6px] border-4 border-[var(--pen)] px-4 py-2 text-center font-sans font-semibold text-[var(--pen)] sm:absolute sm:bottom-8 sm:right-8"
                >
                  <div className="text-2xl sm:text-3xl leading-none">
                    74 / 100
                  </div>
                  <div className="mt-1 text-[11px] tracking-[0.18em]">
                    THINK TWICE
                  </div>
                </div>
              </div>

              <div className="mt-5 flex items-center justify-between gap-3">
                <SampleDataBadge />
                <span className="text-xs text-[var(--ink-faint)]">
                  Illustrative sample markup — try your own terms on the left
                </span>
              </div>
            </div>

            {/* Fixed sample Caveat margin notes (only on this home sample sheet) */}
            <div
              aria-hidden="true"
              className="hidden xl:flex xl:w-40 xl:shrink-0 xl:flex-col xl:gap-20 xl:pt-20"
            >
              <p
                className="animate-note font-hand text-[21px] leading-[1.15] text-[var(--pen)]"
                style={{ animationDelay: "0.35s" }}
              >
                Silent auto-renewal. Watch for cancellation lock-ins →
              </p>
              <p
                className="animate-note font-hand text-[21px] leading-[1.15] text-[var(--pen)]"
                style={{ animationDelay: "0.65s" }}
              >
                Company picks the arbitrator? Check your consumer forum rights.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section
        id="how-it-works"
        aria-labelledby="how-it-works-heading"
        className="space-y-4 border-t border-[var(--rule)] pt-10"
      >
        <span className="label-caps block">HOW IT WORKS</span>
        <h2
          id="how-it-works-heading"
          className="font-serif text-2xl font-bold text-[var(--ink)]"
        >
          Three steps from fine print to action
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {STEPS.map((step) => (
            <Card key={step.num}>
              <CardContent className="p-5 space-y-2">
                <span className="label-caps text-[var(--pen)]">{step.num}</span>
                <h3 className="font-serif text-base font-bold text-[var(--ink)]">
                  {step.title}
                </h3>
                <p className="text-sm text-[var(--ink-muted)] leading-relaxed">
                  {step.body}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
