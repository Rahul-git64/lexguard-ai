"use client";

import * as React from "react";
import Link from "next/link";
import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { getClauseTypes, getConfig } from "@/lib/api/client";
import {
  LLM_API_PROVIDERS,
  type ClauseType,
  type Config,
  type LlmApiProvider,
} from "@/lib/api/types";

export default function AboutPage() {
  const [clauseTypes, setClauseTypes] = React.useState<ClauseType[]>([]);
  const [config, setConfig] = React.useState<Config | null>(null);

  React.useEffect(() => {
    getClauseTypes().then(setClauseTypes).catch(() => {});
    getConfig().then(setConfig).catch(() => {});
  }, []);

  const providerKey = config?.llm_api_provider as
    | LlmApiProvider
    | null
    | undefined;
  const provider = providerKey ? LLM_API_PROVIDERS[providerKey] : null;

  const isStub =
    clauseTypes.length > 0 &&
    clauseTypes.every((c) => c.name.startsWith("SAMPLE"));

  return (
    <article className="mx-auto max-w-3xl">
      {/* Single long floating paper sheet per brief */}
      <div className="paper-sheet border border-[var(--rule)] p-6 sm:p-12 space-y-8">
        <header className="space-y-3 border-b border-[var(--rule)] pb-6">
          <span className="label-caps block">ABOUT LEXGUARD AI</span>
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="font-serif text-3xl font-bold text-[var(--ink)]">
              How LexGuard AI Works
            </h1>
            {isStub && <SampleDataBadge />}
          </div>
          <p className="text-base leading-relaxed text-[var(--ink-muted)]">
            LexGuard AI helps people in India read fine print before accepting
            online terms, subscriptions, and app policies — showing which
            Indian laws apply, where to complain, and real consumer precedents.
          </p>
        </header>

        <section className="space-y-3">
          <span className="label-caps block">THE PIPELINE</span>
          <div className="space-y-3 text-sm leading-relaxed text-[var(--ink-muted)]">
            <p>
              <strong className="font-semibold text-[var(--ink)]">
                1. Clause extraction &amp; scoring:
              </strong>{" "}
              Your pasted text, PDF, or photo is split into clauses and checked
              by local classifiers and rule checks with SHAP feature
              attribution, producing a 0–100 risk score and exact quotes.
            </p>
            <p>
              <strong className="font-semibold text-[var(--ink)]">
                2. Indian Legal Knowledge Graph:
              </strong>{" "}
              Each flagged clause category links to Indian statutes and
              regulator guidelines, relevant Consumer Commissions or Ombudsman
              portals, and filing deadlines.
            </p>
            <p>
              <strong className="font-semibold text-[var(--ink)]">
                3. Case Library &amp; Grounded Q&amp;A:
              </strong>{" "}
              Hybrid search retrieves matching consumer commission judgments and
              regulator orders with verbatim passages. Follow-up chat answers
              are checked against our sources so citations are never invented.
            </p>
          </div>
        </section>

        {clauseTypes.length > 0 && (
          <section className="space-y-4 border-t border-dashed border-[var(--rule)] pt-6">
            <span className="label-caps block">
              CLAUSE RISKS COVERED ({clauseTypes.length})
            </span>
            <div className="grid gap-4 sm:grid-cols-2">
              {clauseTypes.map((ct) => (
                <div
                  key={ct.id}
                  className="border-b border-dashed border-[var(--rule)] pb-3 space-y-1"
                >
                  <Badge variant="outline" className="font-mono text-[11px]">
                    {ct.id}
                  </Badge>
                  <h2 className="font-serif text-sm font-bold text-[var(--ink)]">
                    {ct.name}
                  </h2>
                  <p className="text-xs leading-relaxed text-[var(--ink-muted)]">
                    {ct.description}
                  </p>
                </div>
              ))}
            </div>
          </section>
        )}

        <section className="grid gap-6 border-t border-dashed border-[var(--rule)] pt-6 sm:grid-cols-2">
          <div className="space-y-2.5">
            <span className="label-caps block">PRIVACY &amp; AI MODES</span>
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              The backend stores <strong>nothing</strong> — no uploaded
              contracts, no reports, and no chat logs. Reports and chat history
              live only in your browser&apos;s{" "}
              <code className="font-mono text-xs">sessionStorage</code> for this
              tab.
            </p>
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              {provider ? (
                <>
                  When hosted AI mode is selected, questions are sent only to{" "}
                  <strong className="text-[var(--ink)]">{provider.name}</strong>{" "}
                  with zero data retention enabled ({" "}
                  <a
                    href={provider.termsUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-0.5 font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
                  >
                    {provider.termsLabel}
                    <ExternalLink className="h-3 w-3" aria-hidden="true" />
                  </a>
                  ).
                </>
              ) : (
                <>
                  Hosted AI is not switched on for this server — chat runs in
                  Sources-only mode (or Private local mode if enabled).
                </>
              )}
            </p>
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              In Private (local) mode, your text stays on this server&apos;s own
              model with zero external calls. Every chat answer is checked
              against your document and our legal sources — sentences that
              cannot be verified are removed, so answers may be shortened.
            </p>
          </div>

          <div className="space-y-2">
            <span className="label-caps block">WHAT IT CANNOT DO</span>
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              LexGuard AI is not a lawyer and cannot represent you in court or
              guarantee the outcome of a dispute.
            </p>
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              Current v2 focus is{" "}
              <code className="font-mono text-xs">consumer_online</code>{" "}
              agreements (apps, subscriptions, e-commerce in India). Always
              verify cited sections on official government portals.
            </p>
          </div>
        </section>

        <section className="border border-dashed border-[var(--amber-ink)] bg-[var(--amber-bg)] p-4 text-sm">
          <span className="label-caps block text-[var(--amber-text)]">
            LEGAL DISCLAIMER
          </span>
          <p className="mt-1.5 leading-relaxed text-[var(--ink)]">
            Information, not legal advice. Every generated notice, complaint
            outline, or negotiation email is an informational template. Review
            all blanks and consult a qualified advocate for complex or
            high-value disputes.
          </p>
        </section>

        <div className="pt-2">
          <Button asChild>
            <Link href="/">Check a document now</Link>
          </Button>
        </div>
      </div>
    </article>
  );
}
