"use client";

import * as React from "react";
import { Check, ExternalLink } from "lucide-react";
import {
  LLM_API_PROVIDERS,
  type Config,
  type LlmApiProvider,
} from "@/lib/api/types";
import type { ChatModeChoice } from "@/lib/storage";
import { cn } from "@/lib/utils";

export function ChatModeCard({
  config,
  selectedMode,
  onSelectMode,
}: {
  config: Config;
  selectedMode: ChatModeChoice;
  onSelectMode: (mode: ChatModeChoice) => void;
}) {
  const hasApi = config.llm_modes.includes("api");
  const hasLocal = config.llm_modes.includes("local");
  const providerKey = config.llm_api_provider as LlmApiProvider | null | undefined;
  const provider = providerKey ? LLM_API_PROVIDERS[providerKey] : null;

  const options: {
    id: ChatModeChoice;
    title: string;
    description: string;
    termsUrl?: string;
    termsLabel?: string;
  }[] = [];

  if (hasApi) {
    options.push({
      id: "api",
      title: `Fast answer — ${provider?.name ?? "Hosted AI"}`,
      description: `Fast answer — sent to ${provider?.name ?? "our hosted provider"} with zero data retention.`,
      termsUrl: provider?.termsUrl,
      termsLabel: provider?.termsLabel,
    });
  }

  if (hasLocal) {
    options.push({
      id: "local",
      title: "Private — local model",
      description:
        "Private — stays on this server's own model (can take 1–2 minutes on a laptop).",
    });
  }

  options.push({
    id: "sources_only",
    title: "Sources only — no AI, instant",
    description:
      "Shows matching clauses, law quotes, and team-checked cases directly — nothing leaves this server.",
  });

  return (
    <section
      aria-labelledby="chat-mode-heading"
      data-chat-mode-card
      className="paper-card relative border border-[var(--rule)] p-5 pt-6 space-y-3"
    >
      <span
        aria-hidden="true"
        className="absolute left-5 -top-2 h-3.5 w-10 rounded-[2px] bg-[var(--tape)]"
      />
      <div className="space-y-1">
        <span id="chat-mode-heading" className="label-caps block">
          HOW ANSWERS ARE GENERATED (PRIVACY FIRST)
        </span>
        <p className="text-xs text-[var(--ink-muted)]">
          Choose how this tab answers your questions. You can switch any time.
        </p>
      </div>

      <div
        role="radiogroup"
        aria-labelledby="chat-mode-heading"
        className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3"
      >
        {options.map((opt) => {
          const active = selectedMode === opt.id;
          return (
            <div
              key={opt.id}
              className={cn(
                "flex flex-col justify-between rounded-[2px] border p-3.5 transition-colors",
                active
                  ? "border-[var(--pen)] bg-[var(--paper-warm)] ring-1 ring-[var(--pen)]"
                  : "border-[var(--rule)] bg-[var(--paper)] hover:border-[var(--ink-muted)]"
              )}
            >
              <button
                type="button"
                role="radio"
                aria-checked={active}
                data-chat-mode={opt.id}
                onClick={() => onSelectMode(opt.id)}
                className="w-full text-left space-y-1.5 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--pen)]"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-serif text-sm font-bold text-[var(--ink)]">
                    {opt.title}
                  </span>
                  <span
                    aria-hidden="true"
                    className={cn(
                      "flex h-4 w-4 shrink-0 items-center justify-center rounded-full border",
                      active
                        ? "border-[var(--pen)] bg-[var(--pen)] text-white"
                        : "border-[var(--rule)]"
                    )}
                  >
                    {active && <Check className="h-2.5 w-2.5" />}
                  </span>
                </div>
                <p className="text-xs leading-relaxed text-[var(--ink-muted)]">
                  {opt.description}
                </p>
              </button>

              {opt.termsUrl && (
                <a
                  href={opt.termsUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-2 inline-flex items-center gap-1 text-[11px] font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
                >
                  {opt.termsLabel ?? "Data terms"}
                  <ExternalLink className="h-2.5 w-2.5" aria-hidden="true" />
                </a>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
