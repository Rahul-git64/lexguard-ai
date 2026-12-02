"use client";

import * as React from "react";
import Link from "next/link";
import {
  AlertCircle,
  Cpu,
  Lock,
  Scale,
  ShieldCheck,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { getClauseTypes, getHealth } from "@/lib/api/client";
import type { ClauseType, Health } from "@/lib/api/types";

export default function AboutPage() {
  const [clauseTypes, setClauseTypes] = React.useState<ClauseType[]>([]);
  const [health, setHealth] = React.useState<Health | null>(null);

  React.useEffect(() => {
    getClauseTypes().then(setClauseTypes).catch(() => {});
    getHealth().then(setHealth).catch(() => {});
  }, []);

  const isStub =
    health?.status === "degraded" ||
    Object.values(health?.components ?? {}).some((v) => v === "stub");

  return (
    <div className="space-y-8 max-w-3xl">
      <div className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="font-heading text-3xl font-bold text-ink">
            About LexGuard AI
          </h1>
          {isStub && <SampleDataBadge />}
        </div>
        <p className="text-base text-ink-muted leading-relaxed">
          LexGuard AI helps people in India read fine print before accepting
          online terms, subscriptions, and app policies — showing which Indian
          laws apply, where to complain, and real consumer precedents.
        </p>
      </div>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2 font-heading text-xl">
            <Cpu className="h-5 w-5 text-accent" aria-hidden="true" />
            How the pipeline works
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm text-ink-muted leading-relaxed">
          <p>
            <strong className="text-ink">1. Clause extraction &amp; scoring:</strong>{" "}
            Your pasted text, PDF, or photo is split into clauses and checked
            by local classifiers and rule checks with SHAP feature attribution,
            producing a 0–100 risk score and exact quotes.
          </p>
          <p>
            <strong className="text-ink">2. Indian Legal Knowledge Graph:</strong>{" "}
            Each flagged clause category links to verified provisions in Indian
            statutes and regulator guidelines, relevant Consumer Commissions or
            Ombudsman portals, and filing deadlines.
          </p>
          <p>
            <strong className="text-ink">3. Case Library &amp; Grounded Q&amp;A:</strong>{" "}
            Hybrid search retrieves matching consumer commission judgments and
            regulator orders with verbatim passages. Follow-up chat answers are
            checked against our sources so citations are never invented.
          </p>
        </CardContent>
      </Card>

      {clauseTypes.length > 0 && (
        <section aria-labelledby="clause-types-heading" className="space-y-3">
          <h2
            id="clause-types-heading"
            className="font-heading text-xl font-semibold text-ink"
          >
            Clause Risks Covered ({clauseTypes.length})
          </h2>
          <div className="grid gap-3 sm:grid-cols-2">
            {clauseTypes.map((ct) => (
              <Card key={ct.id}>
                <CardContent className="p-4 space-y-2">
                  <Badge variant="secondary" className="font-mono text-[11px]">
                    {ct.id}
                  </Badge>
                  <h3 className="text-sm font-semibold text-ink">{ct.name}</h3>
                  <p className="text-xs text-ink-muted leading-relaxed">
                    {ct.description}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </section>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 font-heading text-lg">
              <Lock className="h-4 w-4 text-accent" aria-hidden="true" />
              Privacy &amp; Private Mode
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm text-ink-muted leading-relaxed">
            <p>
              The backend stores <strong>nothing</strong> — no uploaded
              contracts, no reports, and no chat logs. Reports stay in your
              browser&apos;s <code className="font-mono text-xs">sessionStorage</code>{" "}
              for this tab only.
            </p>
            <p>
              In <strong>Private mode</strong>, summaries and chat run on a
              local Ollama model on your own machine (30–100 s) with zero
              external model calls.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 font-heading text-lg">
              <AlertCircle className="h-4 w-4 text-accent" aria-hidden="true" />
              What LexGuard AI cannot do
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm text-ink-muted leading-relaxed">
            <p>
              LexGuard AI is not a lawyer and cannot represent you in court or
              guarantee the outcome of a dispute.
            </p>
            <p>
              Current v2 focus is <code className="font-mono text-xs">consumer_online</code>{" "}
              agreements (apps, subscriptions, e-commerce in India). Always
              verify cited sections on official government portals.
            </p>
          </CardContent>
        </Card>
      </div>

      <Card className="border-[var(--risk-medium-border)] bg-[var(--risk-medium-bg)]/40">
        <CardContent className="flex items-start gap-3 p-5 text-sm text-ink">
          <Scale className="mt-0.5 h-5 w-5 shrink-0 text-[var(--risk-medium-ink)]" aria-hidden="true" />
          <div className="space-y-1">
            <p className="font-semibold">Legal Disclaimer</p>
            <p className="text-ink-muted leading-relaxed">
              Information, not legal advice. Every generated notice, complaint
              outline, or negotiation email is an informational template. Review
              all bracketed placeholders and consult a qualified advocate for
              complex or high-value disputes.
            </p>
          </div>
        </CardContent>
      </Card>

      <div>
        <Button asChild>
          <Link href="/">
            <ShieldCheck className="h-4 w-4" aria-hidden="true" />
            Check a document now
          </Link>
        </Button>
      </div>
    </div>
  );
}
