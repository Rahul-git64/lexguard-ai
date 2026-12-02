"use client";

import * as React from "react";
import Link from "next/link";
import { Building2, ExternalLink, FileText, Gavel, Scale } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/ui/dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ActionCard } from "@/components/finding/ActionCard";
import { getFindingGuidance } from "@/lib/api/client";
import type {
  ChatCitation,
  Finding,
  GuidanceAction,
  Report,
} from "@/lib/api/types";
import { getForumActionById } from "@fixtures/guidance";

const KIND_META: Record<
  ChatCitation["kind"],
  { label: string; Icon: typeof FileText }
> = {
  clause: { label: "Contract clause", Icon: FileText },
  statute: { label: "Indian law / rule", Icon: Scale },
  case: { label: "Case / regulator order", Icon: Gavel },
  forum: { label: "Filing forum", Icon: Building2 },
};

export function CitationDrawer({
  citation,
  open,
  onOpenChange,
  report,
  focusFinding,
}: {
  citation: ChatCitation | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  report: Report;
  focusFinding?: Finding;
}) {
  const targetFinding = focusFinding ?? report.findings[0];
  const forumKey =
    open && citation?.kind === "forum"
      ? `${citation.ref_id}:${targetFinding?.finding_id ?? "none"}`
      : null;

  const [forumState, setForumState] = React.useState<{
    key: string;
    action: GuidanceAction | null;
  } | null>(null);

  React.useEffect(() => {
    if (!forumKey || !citation || citation.kind !== "forum") return;

    if (!targetFinding) {
      let active = true;
      Promise.resolve(getForumActionById(citation.ref_id) ?? null).then(
        (act) => {
          if (active) setForumState({ key: forumKey, action: act });
        }
      );
      return () => {
        active = false;
      };
    }

    let active = true;
    getFindingGuidance({ finding: targetFinding, signed: "unsure" }).then(
      (g) => {
        if (!active) return;
        const matched =
          g.possible_actions.find((a) => a.forum_id === citation.ref_id) ??
          getForumActionById(citation.ref_id) ??
          g.possible_actions[0] ??
          null;
        setForumState({ key: forumKey, action: matched });
      }
    );

    return () => {
      active = false;
    };
  }, [forumKey, citation, targetFinding]);

  const loadingForum = Boolean(forumKey && forumState?.key !== forumKey);
  const forumAction =
    forumKey && forumState?.key === forumKey ? forumState.action : null;

  if (!citation) return null;

  const meta = KIND_META[citation.kind];
  const Icon = meta.Icon;
  const matchedClause =
    citation.kind === "clause"
      ? report.document?.clauses?.find((c) => c.clause_id === citation.ref_id)
      : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <Badge variant="default" className="gap-1.5">
              <Icon className="h-3.5 w-3.5" aria-hidden="true" />
              {meta.label}
            </Badge>
            <Badge variant="outline" className="font-mono text-xs">
              {citation.ref_id}
            </Badge>
          </div>

          <DialogTitle>
            {citation.kind === "clause"
              ? `Clause ${citation.ref_id}`
              : citation.kind === "forum"
                ? forumAction?.forum_name || "Where & How to File"
                : citation.ref_id}
          </DialogTitle>
          <DialogDescription>
            Cited source supporting the memo answer.
          </DialogDescription>

          {citation.kind === "forum" ? (
            loadingForum ? (
              <p className="text-sm text-[var(--ink-muted)]">
                Loading forum details…
              </p>
            ) : forumAction ? (
              <ActionCard action={forumAction} />
            ) : (
              <blockquote className="border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-4 font-serif text-sm text-[var(--ink)]">
                {citation.quote}
              </blockquote>
            )
          ) : (
            <blockquote className="border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-4 font-serif text-sm leading-relaxed text-[var(--ink)]">
              &ldquo;{matchedClause?.text ?? citation.quote}&rdquo;
            </blockquote>
          )}

          <div className="flex flex-wrap items-center gap-3 pt-2">
            {citation.kind === "clause" && (
              <Button size="sm" asChild>
                <Link
                  href={`/report/${report.report_id}?tab=document&clause=${encodeURIComponent(citation.ref_id)}`}
                >
                  Open in marked-up document
                </Link>
              </Button>
            )}

            {citation.kind === "case" && (
              <Button size="sm" asChild>
                <Link
                  href={`/cases/${encodeURIComponent(citation.ref_id)}?fromReport=${report.report_id}`}
                >
                  Open full case detail
                </Link>
              </Button>
            )}

            {citation.source_url && citation.kind !== "forum" && (
              <Button size="sm" variant="outline" asChild>
                <a
                  href={citation.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Official source
                  <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              </Button>
            )}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
