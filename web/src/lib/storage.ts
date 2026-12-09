import type {
  ChatMessage,
  ChatMetadata,
  ChatRefusedReason,
  DraftType,
  LlmMode,
  RemedyWanted,
  Report,
} from "./api/types";

const REPORT_PREFIX = "lexguard:report:";
const CHAT_PREFIX = "lexguard:chat:";
const DRAFT_PREFIX = "lexguard:draft:";
const LAST_REPORT_KEY = "lexguard:last_report_id";
const LLM_MODE_KEY = "lexguard:llm_mode";
const CHAT_MODE_KEY = "lexguard:chat_mode";
const THEME_KEY = "lexguard:theme";

export type ChatModeChoice = "api" | "local" | "sources_only";

function notifyStorageChange(): void {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event("lexguard-storage"));
  }
}

export function saveReport(report: Report): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(
      `${REPORT_PREFIX}${report.report_id}`,
      JSON.stringify(report)
    );
    window.sessionStorage.setItem(LAST_REPORT_KEY, report.report_id);
    notifyStorageChange();
  } catch {
    // Ignore storage quota errors in restricted browser modes.
  }
}

export function loadReport(reportId: string): Report | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.sessionStorage.getItem(`${REPORT_PREFIX}${reportId}`);
    if (!raw) return null;
    return JSON.parse(raw) as Report;
  } catch {
    return null;
  }
}

export function getLastReportId(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.sessionStorage.getItem(LAST_REPORT_KEY);
  } catch {
    return null;
  }
}

export interface StoredChatEntry {
  id: string;
  role: ChatMessage["role"];
  content: string;
  citations?: {
    kind: "clause" | "statute" | "case" | "forum";
    ref_id: string;
    quote: string;
    source_url?: string;
  }[];
  grounded?: boolean;
  refused_reason?: ChatRefusedReason;
  suggested_questions?: string[];
  notes?: string[];
  metadata?: ChatMetadata;
  disclaimer?: string;
  stub?: boolean;
}

export function clearChatHistory(reportId: string): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.removeItem(`${CHAT_PREFIX}${reportId}`);
  } catch {
    // Ignore storage errors.
  }
}

export function saveChatModeChoice(mode: ChatModeChoice): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(CHAT_MODE_KEY, mode);
  } catch {
    // Ignore
  }
}

export function loadChatModeChoice(): ChatModeChoice | null {
  if (typeof window === "undefined") return null;
  try {
    const val = window.sessionStorage.getItem(CHAT_MODE_KEY);
    if (val === "api" || val === "local" || val === "sources_only") {
      return val;
    }
    return null;
  } catch {
    return null;
  }
}

export function saveChatHistory(
  reportId: string,
  entries: StoredChatEntry[]
): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(
      `${CHAT_PREFIX}${reportId}`,
      JSON.stringify(entries)
    );
  } catch {
    // Ignore storage errors.
  }
}

export function loadChatHistory(reportId: string): StoredChatEntry[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.sessionStorage.getItem(`${CHAT_PREFIX}${reportId}`);
    if (!raw) return [];
    return JSON.parse(raw) as StoredChatEntry[];
  } catch {
    return [];
  }
}

export function saveLlmMode(mode: LlmMode): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(LLM_MODE_KEY, mode);
    notifyStorageChange();
  } catch {
    // Ignore
  }
}

export function loadLlmMode(): LlmMode {
  if (typeof window === "undefined") return "api";
  try {
    const val = window.sessionStorage.getItem(LLM_MODE_KEY);
    return val === "local" ? "local" : "api";
  } catch {
    return "api";
  }
}

export function saveThemePreference(theme: "light" | "dark"): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(THEME_KEY, theme);
  } catch {
    // Ignore
  }
}

export function loadThemePreference(): "light" | "dark" | null {
  if (typeof window === "undefined") return null;
  try {
    const val = window.localStorage.getItem(THEME_KEY);
    return val === "light" || val === "dark" ? val : null;
  } catch {
    return null;
  }
}

export interface StoredDraftDetails {
  draft_type?: DraftType;
  fields: Record<string, string>;
  signed?: boolean;
  claim_value_inr?: string;
  remedy_wanted?: RemedyWanted[];
  allow_blanks?: boolean;
  rephrase_facts?: boolean;
}

export function saveDraftDetails(
  reportId: string,
  data: StoredDraftDetails
): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(
      `${DRAFT_PREFIX}${reportId}`,
      JSON.stringify(data)
    );
  } catch {
    // Ignore storage quota errors
  }
}

export function loadDraftDetails(reportId: string): StoredDraftDetails | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.sessionStorage.getItem(`${DRAFT_PREFIX}${reportId}`);
    if (!raw) return null;
    return JSON.parse(raw) as StoredDraftDetails;
  } catch {
    return null;
  }
}

export function clearDraftDetails(reportId: string): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.removeItem(`${DRAFT_PREFIX}${reportId}`);
  } catch {
    // Ignore storage errors
  }
}
