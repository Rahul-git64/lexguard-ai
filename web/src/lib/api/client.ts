import { STUB_CLAUSE_TYPES } from "@fixtures/clauseTypes";
import { getStubCaseDetail, searchStubCases } from "@fixtures/cases";
import { getStubChatResponse } from "@fixtures/chat";
import { STUB_CONFIG } from "@fixtures/config";
import { getStubDraft } from "@fixtures/drafts";
import { getStubGuidance } from "@fixtures/guidance";
import { SAMPLE_CONTRACT_TEXT, STUB_REPORT } from "@fixtures/report";
import type {
  AnalyzeRequest,
  CaseDetail,
  CaseSearchRequest,
  CaseSearchResponse,
  ChatRequest,
  ChatResponse,
  ClauseType,
  Config,
  DraftRequest,
  DraftResponse,
  Guidance,
  GuidanceRequest,
  Health,
  MissingField,
  Refusal,
  Report,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE?.replace(/\/$/, "") ||
  "http://localhost:8000";

const FORCE_FIXTURES = process.env.NEXT_PUBLIC_USE_FIXTURES === "1";

export class ApiRefusalError extends Error {
  refusal: Refusal;

  constructor(refusal: Refusal) {
    super(refusal.message);
    this.name = "ApiRefusalError";
    this.refusal = refusal;
  }
}

async function fetchJson<T>(
  path: string,
  init: RequestInit | undefined,
  fallback: () => T | Promise<T>
): Promise<T> {
  if (FORCE_FIXTURES) {
    return fallback();
  }

  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
      },
    });

    if (res.status === 422) {
      const refusal = (await res.json()) as Refusal;
      throw new ApiRefusalError(refusal);
    }

    if (!res.ok) {
      if (res.status === 404) {
        throw new Error(`NOT_FOUND:${path}`);
      }
      throw new Error(`HTTP_${res.status}`);
    }

    return (await res.json()) as T;
  } catch (err) {
    if (err instanceof ApiRefusalError) {
      throw err;
    }
    if (err instanceof Error && err.message.startsWith("NOT_FOUND:")) {
      throw err;
    }
    // Backend unreachable -> fall back cleanly to stub fixtures
    return fallback();
  }
}

export async function getHealth(): Promise<Health> {
  return fetchJson<Health>("/api/v2/health", { method: "GET" }, () => ({
    status: "degraded",
    components: {
      ml_engine: "stub",
      knowledge_graph: "stub",
      case_library: "stub",
      llm: "stub",
    },
  }));
}

export async function getConfig(): Promise<Config> {
  return fetchJson<Config>(
    "/api/v2/config",
    { method: "GET" },
    () => STUB_CONFIG
  );
}

export async function getClauseTypes(): Promise<ClauseType[]> {
  return fetchJson<ClauseType[]>(
    "/api/v2/knowledge/clause-types",
    { method: "GET" },
    () => STUB_CLAUSE_TYPES
  );
}

function buildStubReportForRequest(req: AnalyzeRequest): Report {
  const isSampleText =
    !req.text || req.text.trim() === SAMPLE_CONTRACT_TEXT.trim();
  const inputKind: "text" | "pdf" | "image" = req.file_b64
    ? req.filename?.toLowerCase().endsWith(".pdf")
      ? "pdf"
      : "image"
    : "text";

  if (isSampleText && inputKind === "text") {
    return {
      ...STUB_REPORT,
      summary: req.include_summary
        ? STUB_REPORT.summary
        : { status: "skipped" },
    };
  }

  return {
    ...STUB_REPORT,
    report_id: `sample-${Date.now().toString(36)}`,
    summary: req.include_summary
      ? {
          status: "ready",
          text:
            req.filename
              ? `Sample analysis preview for "${req.filename}" (backend offline — displaying sample findings for Example Streaming Pvt Ltd).`
              : STUB_REPORT.summary?.text,
        }
      : { status: "skipped" },
    document: {
      title: req.filename
        ? `${req.filename} (Sample preview)`
        : STUB_REPORT.document.title,
      clauses: STUB_REPORT.document.clauses,
    },
    meta: {
      ...STUB_REPORT.meta,
      input_kind: inputKind,
      stub: true,
    },
  };
}

export async function analyzeDocument(req: AnalyzeRequest): Promise<Report> {
  if (req.text !== undefined && req.text.trim().length === 0 && !req.file_b64) {
    throw new ApiRefusalError({
      reason: "empty",
      message: "Please paste contract text or upload a PDF or photo first.",
    });
  }

  return fetchJson<Report>(
    "/api/v2/analyze",
    {
      method: "POST",
      body: JSON.stringify(req),
    },
    () => buildStubReportForRequest(req)
  );
}

export async function getFindingGuidance(
  req: GuidanceRequest
): Promise<Guidance> {
  return fetchJson<Guidance>(
    "/api/v2/findings/guidance",
    {
      method: "POST",
      body: JSON.stringify(req),
    },
    () => getStubGuidance(req)
  );
}

export async function searchCases(
  req: CaseSearchRequest
): Promise<CaseSearchResponse> {
  return fetchJson<CaseSearchResponse>(
    "/api/v2/cases/search",
    {
      method: "POST",
      body: JSON.stringify(req),
    },
    () => searchStubCases(req)
  );
}

export async function getCaseDetail(caseId: string): Promise<CaseDetail | null> {
  if (FORCE_FIXTURES) {
    return getStubCaseDetail(caseId);
  }

  try {
    const res = await fetch(`${API_BASE}/api/v2/cases/${encodeURIComponent(caseId)}`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(`HTTP_${res.status}`);
    return (await res.json()) as CaseDetail;
  } catch {
    return getStubCaseDetail(caseId);
  }
}

export async function chatDocument(req: ChatRequest): Promise<ChatResponse> {
  return fetchJson<ChatResponse>(
    "/api/v2/chat",
    {
      method: "POST",
      body: JSON.stringify(req),
    },
    () => getStubChatResponse(req)
  );
}

export interface StreamChatCallbacks {
  onToken: (chunk: string) => void;
  onFinal: (response: ChatResponse) => void;
  onError: (message: string) => void;
  signal?: AbortSignal;
}

export async function streamChatDocument(
  req: ChatRequest,
  callbacks: StreamChatCallbacks
): Promise<void> {
  if (FORCE_FIXTURES) {
    await runStubStream(req, callbacks);
    return;
  }

  let gotFinal = false;

  const fallbackOnce = async () => {
    if (callbacks.signal?.aborted || gotFinal) return;
    try {
      const res = await fetch(`${API_BASE}/api/v2/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(req),
        signal: callbacks.signal,
      });
      if (res.status === 429) {
        callbacks.onError("Too many questions in a minute — wait a moment.");
        return;
      }
      if (!res.ok) {
        callbacks.onError(
          `Could not get an answer right now (HTTP ${res.status}). Please try again.`
        );
        return;
      }
      const data = (await res.json()) as ChatResponse;
      gotFinal = true;
      callbacks.onFinal(data);
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      callbacks.onError(
        "Could not reach the server to answer your question. Please try again."
      );
    }
  };

  try {
    const res = await fetch(`${API_BASE}/api/v2/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
      signal: callbacks.signal,
    });

    if (res.status === 429) {
      callbacks.onError("Too many questions in a minute — wait a moment.");
      return;
    }

    if (!res.ok || !res.body) {
      await fallbackOnce();
      return;
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let currentEvent = "message";
    let dataLines: string[] = [];

    const dispatchEvent = (): "continue" | "done" | "error" => {
      if (dataLines.length === 0) {
        currentEvent = "message";
        return "continue";
      }
      // Standard SSE: join multiple `data:` lines within one event with `\n`
      const payload = dataLines.join("\n");
      const ev = currentEvent;
      dataLines = [];
      currentEvent = "message";

      if (ev === "token") {
        callbacks.onToken(payload);
        return "continue";
      }
      if (ev === "final") {
        const parsed = JSON.parse(payload) as ChatResponse;
        gotFinal = true;
        callbacks.onFinal(parsed);
        return "done";
      }
      if (ev === "error") {
        return "error";
      }
      return "continue";
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const lines = buffer.split(/\r?\n/);
      buffer = lines.pop() ?? "";

      for (const line of lines) {
        if (line === "") {
          const outcome = dispatchEvent();
          if (outcome === "done") return;
          if (outcome === "error") {
            await fallbackOnce();
            return;
          }
        } else if (line.startsWith("event:")) {
          currentEvent = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          const raw = line.slice(5);
          dataLines.push(raw.startsWith(" ") ? raw.slice(1) : raw);
        }
      }
    }

    // Flush trailing event if stream closed without final blank line
    if (buffer.startsWith("data:")) {
      const raw = buffer.slice(5);
      dataLines.push(raw.startsWith(" ") ? raw.slice(1) : raw);
    }
    const finalOutcome = dispatchEvent();
    if (finalOutcome === "done" || gotFinal) return;
    await fallbackOnce();
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      return;
    }
    await fallbackOnce();
  }
}

async function runStubStream(
  req: ChatRequest,
  callbacks: StreamChatCallbacks
): Promise<void> {
  const response = getStubChatResponse(req);
  const words = response.answer.split(/(\s+)/);
  for (let i = 0; i < words.length; i += 3) {
    if (callbacks.signal?.aborted) return;
    const chunk = words.slice(i, i + 3).join("");
    callbacks.onToken(chunk);
    await new Promise((resolve) => setTimeout(resolve, 18));
  }
  if (!callbacks.signal?.aborted) {
    callbacks.onFinal(response);
  }
}

export async function generateDraft(req: DraftRequest): Promise<DraftResponse> {
  return fetchJson<DraftResponse>(
    "/api/v2/draft",
    {
      method: "POST",
      body: JSON.stringify(req),
    },
    () => getStubDraft(req)
  );
}

export type DocxDownloadResult =
  | { ok: true; blob: Blob; filename: string }
  | {
      ok: false;
      status: 422;
      message: string;
      missing_fields: MissingField[];
    }
  | { ok: false; status: 501; message: string }
  | { ok: false; status: number; message: string };

export async function downloadDraftDocx(
  req: DraftRequest
): Promise<DocxDownloadResult> {
  try {
    const res = await fetch(`${API_BASE}/api/v2/draft/docx`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
    });

    if (res.status === 200) {
      const blob = await res.blob();
      const cd = res.headers.get("content-disposition") || "";
      const m = cd.match(/filename="?([^";]+)"?/i);
      const filename = m?.[1] || `${req.draft_type}.docx`;
      return { ok: true, blob, filename };
    }

    if (res.status === 422) {
      let message = "Some required details are missing before we can build the Word file.";
      let missing_fields: MissingField[] = [];
      try {
        const body = (await res.json()) as {
          message?: string;
          missing_fields?: MissingField[];
          detail?: { message?: string; missing_fields?: MissingField[] };
        };
        const payload = body.missing_fields ? body : body.detail ?? body;
        if (payload.message) message = payload.message;
        if (Array.isArray(payload.missing_fields)) {
          missing_fields = payload.missing_fields;
        }
      } catch {
        // Use default message
      }
      return { ok: false, status: 422, message, missing_fields };
    }

    if (res.status === 501) {
      return {
        ok: false,
        status: 501,
        message:
          "Word download isn't available on this server — copy the text instead",
      };
    }

    return {
      ok: false,
      status: res.status,
      message: `Could not download Word file (HTTP ${res.status}). Copy the text instead.`,
    };
  } catch {
    return {
      ok: false,
      status: 0,
      message:
        "Could not reach the server to build the Word file. Copy the text instead.",
    };
  }
}
