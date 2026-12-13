# ruff: noqa: E501
"""Grounded chat (CC-6): /chat and /chat/stream.

question -> triage (safety.py) -> retrieval (retrieve.py) -> model (the provider the user selected) ->
sentence-by-sentence citation check (CC-5 checker) -> deterministic lawful-options / gap text -> answer.

- A sentence is kept only if every citation, reference, quote and number in it is supported by the sources
  given for this question, and it does not suggest anything unlawful. Dropped sentences are counted in a note.
- Streaming sends only sentences that already passed the check, so nothing unchecked leaves the server.
- No model available, or the call fails -> retrieval_only: the relevant clauses, law quotes and verified cases.
- Logged: intent, mode, provider, timings, failure counts. Never the question, document, answer or a key.
"""

from __future__ import annotations

import logging
import re
import time
from collections.abc import Iterator

from backend.app.v2 import citations as C
from backend.app.v2 import llm
from backend.app.v2.chat import prompt, retrieve, safety
from backend.app.v2.drafter import _band

log = logging.getLogger("untrap.chat")

FOOTER = "Not legal advice."
AI_UNAVAILABLE = "The AI answer is not available right now, so this shows what our sources say."
API_NOT_SET_UP = "The hosted AI is not set up on this server, so this shows what our sources say."
CHECK_FAILED = "The AI answer could not be checked against our sources, so this shows what our sources say instead."
WAIVER_GAP = ("We don't have the law text on whether signing a term gives up your rights yet, so we can't say more "
              "on that part.")
NO_QUESTION = "Ask a question about your document."
_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)
_MODEL_DISCLAIMER = re.compile(r"^\W*(this\s+is\s+)?not\s+legal\s+advice\W*$|^\W*disclaimer\b.*$", re.I | re.M)


def _dropped_note(n: int) -> str:
    return f"{n} sentence{'s' if n != 1 else ''} {'were' if n != 1 else 'was'} removed because {'their sources' if n != 1 else 'its source'} could not be checked."


def _kg():  # noqa: ANN202
    from backend.app.kg.load import get_graph

    return get_graph()


def _disclaimer() -> str:
    from backend.app.api.v2.mapping import DISCLAIMER

    return DISCLAIMER


# --------------------------------------------------------------------------- sentence checking
# leading markers of a sentence ("... 2019. [[provision:X]] Next sentence") belong to the sentence before
_LEADING_MARKERS = re.compile(r"\s*(?:\[\[[^\]\n]*\]\][ \t]*)+")


def _open_quote(t: str) -> bool:
    return t.count("“") > t.count("”") or t.count('"') % 2 == 1


def _units(text: str, spans: list[tuple[int, int]], max_chars: int = 3000) -> list[tuple[int, int]]:
    """Sentence spans, merged so that a quotation is never cut in two (it is checked as one piece)."""
    out: list[tuple[int, int]] = []
    for s, e in spans:
        if out and _open_quote(text[out[-1][0]:out[-1][1]]) and e - out[-1][0] <= max_chars:
            out[-1] = (out[-1][0], e)
            continue
        m = _LEADING_MARKERS.match(text, s, e)
        if out and m and m.end() > s:  # move the markers to the end of the previous unit
            out[-1] = (out[-1][0], m.end())
            s = m.end()
            if not text[s:e].strip():
                continue
        out.append((s, e))
    return out


_VERDICT = re.compile(r"^\W*(yes|no)\b\s*[,.:;!—-]", re.I)
_ENDS = re.compile(r"[.!?:;”\"')\]]\s*$")


def body_seen(raw: str) -> bool:
    """True once a sentence with real words went by (markers or blank lines alone do not count)."""
    return bool(C.render(raw).strip(" -*•\n"))


def _verdict_opening(body: str) -> bool:
    """A sentence like "Yes, they can keep charging you..." answers a legality question with a verdict. We never predict or
    promise an outcome (CC-6 rule 8), so a sentence that opens with a bare Yes/No is dropped."""
    return bool(_VERDICT.match(body))


def _truncated(body: str) -> bool:
    """The model ran out of tokens in the middle of a sentence (no closing punctuation, not a bullet line)."""
    t = body.rstrip()
    last = t.splitlines()[-1].lstrip() if t else ""
    return bool(t) and not _ENDS.search(t) and not last.startswith(("- ", "* ", "•"))


def _uncited_reference(body: str) -> bool:
    """Every legal claim must cite: a sentence that names a law, section, case or forum (outside a quotation)
    but carries no source marker is not kept, even if the name itself exists in our sources."""
    if C.parse_markers(body):
        return False
    plain = C.render(body)
    for s, e, _ in reversed(C.quote_spans(plain)):
        plain = plain[:s] + " " * (e - s) + plain[e:]
    return bool(C.find_references(plain))


class SentenceGate:
    """Feed raw model text in pieces; get back checked, rendered pieces ready to send."""

    def __init__(self, ctx: retrieve.Context, may_think: bool = False) -> None:
        self.ctx = ctx
        self.may_think = may_think      # hold everything back until a </think> tag has gone by
        self.think_done = False
        self.buf = ""
        self.out: list[str] = []        # rendered pieces that were kept (what the user sees)
        self.kept_raw: list[str] = []   # the same sentences with their markers (for citations)
        self.dropped = 0
        self.failures: dict[str, int] = {}
        self._gap = ""                  # whitespace that ended the previous sentence
        self._last_kept = False         # was the previous sentence kept?
        self.first = True               # the next sentence is the first of the answer
        self.final_unit = False         # the unit being checked ends the whole model output

    def _accept(self, raw: str) -> str | None:
        gap, self._gap = self._gap, raw[len(raw.rstrip()):]
        body = _MODEL_DISCLAIMER.sub("", raw).strip()
        if not body:
            return None
        if not C.render(body).strip(" -*•\n"):
            # markers alone after a full stop ("... 2019. [[provision:X]]") belong to the sentence before
            if self._last_kept and C.parse_markers(body) and C.check(body, self.ctx.allow, self.ctx.known).ok:
                self.kept_raw[-1] += " " + body
            return None
        res = C.check(body, self.ctx.allow, self.ctx.known)
        self._last_kept = False
        problem = (C.failure_counts(res) if not res.ok else
                   {"unsafe_advice": 1} if safety.unsafe_advice(C.render(body)) else
                   {"uncited_reference": 1} if _uncited_reference(body) else
                   {"verdict_opening": 1} if _verdict_opening(body) and self.first else
                   {"truncated": 1} if self.final_unit and _truncated(body) else None)
        if problem:
            self.dropped += 1
            for k, v in problem.items():
                self.failures[k] = self.failures.get(k, 0) + v
            return None
        text = C.render(body)
        if text.startswith(("* ", "• ")):
            text = "- " + text[2:]
        lead = "\n\n" if gap.count("\n") >= 2 else "\n" if ("\n" in gap or text.startswith("- ")) else " "
        piece = (lead if self.out else "") + text
        self.out.append(piece)
        self.kept_raw.append(body)
        self._last_kept = True
        return piece

    def feed(self, text: str, final: bool = False) -> list[str]:
        self.buf = _THINK.sub("", self.buf + text)
        low = self.buf.lower()
        if "</think>" in low:  # reasoning written without an opening tag: everything before it is hidden
            self.buf = self.buf[low.rindex("</think>") + len("</think>"):]
            self.think_done = True
        elif "<think>" in low and not final:
            return []  # wait for the closing tag
        if self.may_think and not self.think_done and not final:
            return []  # a reasoning model may still close a hidden block: send nothing yet
        if final:
            self.buf = re.sub(r"<think>.*", "", self.buf, flags=re.S | re.I)
        spans = _units(self.buf, C.sentence_spans(self.buf))
        done = spans if final else spans[:-1]
        if not final and done and self.buf[done[-1][1]:].lstrip().startswith("["):
            done = done[:-1]  # a marker may be arriving for the sentence before: wait for it
        sent = []
        for i, (s, e) in enumerate(done):
            self.final_unit = final and i == len(done) - 1
            if (p := self._accept(self.buf[s:e])) is not None:
                sent.append(p)
            if body_seen(self.buf[s:e]):
                self.first = False
        self.buf = self.buf[done[-1][1]:] if done else self.buf
        return sent

    @property
    def body(self) -> str:
        return "".join(self.out)


def citations_for(text_with_markers: list[str], ctx: retrieve.Context) -> list[dict]:
    out: dict[tuple[str, str], dict] = {}
    for t in text_with_markers:
        for cit in C.check(t, ctx.allow, ctx.known).citations:
            src = ctx.allow.sources[cit["ref_id"]]
            cit = {**cit, "quote": cit.get("quote") or (src.text or src.name)[:300]}
            if not cit.get("source_url"):
                cit.pop("source_url", None)
            out.setdefault((cit["kind"], cit["ref_id"]), cit)
    return list(out.values())


# --------------------------------------------------------------------------- deterministic parts
def lawful_options(kg, ctx: retrieve.Context) -> str:  # noqa: ANN001
    """Fixed list for "way around" / cancel questions; every item is lawful and checked."""
    lines = ["Ask the business in writing to change or remove the term, and keep a copy of what you send."]
    lines += ctx.steps[:3]
    if retrieve.GRIEVANCE in ctx.allow and not any("grievance officer" in s.lower() for s in lines):
        lines.append(f"Write to the platform's grievance officer [[forum:{retrieve.GRIEVANCE}]].")
    forums = [i for i in ctx.kg_ids if kg.nodes[i]["type"] == "Forum" and i != retrieve.GRIEVANCE]
    if forums:
        names = " or ".join(re.sub(r"\s*\(.*?\)\s*", " ", kg.nodes[f]["name"]).strip() + f" [[forum:{f}]]" for f in forums[:2])
        lines.append(f"If that does not work, you could complain to the {names}.")
    lines.append("Keep evidence: the terms, receipts, statements, screenshots and messages.")
    return "Your lawful options:\n" + "\n".join("- " + x for x in dict.fromkeys(lines))


def _has_waiver_support(kg, ctx: retrieve.Context) -> bool:  # noqa: ANN001
    return any("waiv" in str((kg.nodes[i].get("provenance") or {}).get("quote", "")).lower() for i in ctx.kg_ids)


def extras(kg, ctx: retrieve.Context, intent: str) -> list[str]:  # noqa: ANN001
    out = []
    if intent in ("way_around", "cancel"):
        out.append(lawful_options(kg, ctx))
    if intent == "waiver" and not _has_waiver_support(kg, ctx):
        out.append(WAIVER_GAP)
    return out


def filing_block(kg, ctx: retrieve.Context) -> str:  # noqa: ANN001
    """Where to file and by when, from the knowledge graph (CC-12). The claim value is not known in chat, so every
    Commission level is listed with its limit."""
    lines = []
    for fid in (i for i in ctx.filing if kg.nodes[i]["type"] == "Forum"):
        name = re.sub(r"\s*\(.*?\)\s*", " ", kg.nodes[fid]["name"]).strip()
        edge = next((e for e, _ in kg.sources(fid, "ENFORCED_IN") if e.get("value_limit")), None)
        band = _band(edge) if edge else ""
        lines.append(f"- {name}{', which hears ' + band if band else ''} [[forum:{fid}]].")
    pid = retrieve.LIMITATION_PROVISION
    n = kg.nodes[pid]
    lines.append(f"- {n['ref']} of the {kg.nodes[n['statute_id']]['name']}: “{prompt._trim(n['provenance']['quote'], 400)}” [[provision:{pid}]]")
    return "Where you can file (it depends on what you paid) and the time limit:\n" + "\n".join(lines)


def retrieval_only_text(kg, ctx: retrieve.Context, intent: str) -> str:  # noqa: ANN001
    parts: list[str] = []
    if ctx.clauses:
        parts.append("From your document:\n" + "\n".join(
            f"- Clause {c['clause_id']}: “{prompt._trim(c['text'], 300)}” [[clause:{c['clause_id']}]]" for c in ctx.clauses))
    if ctx.filing:
        parts.append(filing_block(kg, ctx))
    law = []
    for i in ctx.kg_ids:
        n = kg.nodes[i]
        if n["type"] == "Provision" and len(law) < 3 and i not in ctx.filing:
            q = prompt._trim((n.get("provenance") or {}).get("quote", ""), 260)
            statute = kg.nodes[n["statute_id"]]["name"]
            law.append(f"- {n['ref']} of the {statute}: “{q}” [[provision:{i}]]")
    if law:
        parts.append("The law in our sources (pending a lawyer's check):\n" + "\n".join(law))
    dps = [f"- {d['name']} (related guideline — pending check): “{prompt._trim(d.get('definition', ''), 200)}”" for d in ctx.dark_patterns[:2]]
    if dps:
        parts.append("Related guidelines:\n" + "\n".join(dps))
    if ctx.cases:
        parts.append("Similar cases checked by our team:\n" + "\n".join(
            f"- {ctx.library[r['case_id']]['meta'].get('title', r['case_id'])}: “{prompt._trim(r['matched_passage'], 200)}” [[case:{r['case_id']}]]"
            for r in ctx.cases))
    if intent not in ("way_around", "cancel") and ctx.steps:
        parts.append("Steps you could take:\n" + "\n".join("- " + s for s in ctx.steps[:4]))
    parts += extras(kg, ctx, intent)
    if not parts:
        parts.append("Our sources don't cover that question.")
    return "\n\n".join(parts)


def suggested(intent: str, ctx: retrieve.Context) -> list[str]:
    qs = ["Is there a way around this clause?", "How do I cancel or opt out?", "Where can I complain?",
          "Did I give up any rights by signing?", "What does this clause mean for me?"]
    skip = {"way_around": 0, "cancel": 1, "waiver": 3}.get(intent)
    return [q for i, q in enumerate(qs) if i != skip][:3]


# --------------------------------------------------------------------------- assembly
def _assemble(kg, ctx, intent: str, body: str, gate_parts: list[str], notes: list[str], meta: dict, grounded_hint: bool = True) -> dict:  # noqa: ANN001
    tail, tail_raw = "", []
    if meta["mode"] != "retrieval_only" and (tail_parts := extras(kg, ctx, intent)):
        g = SentenceGate(ctx)  # the fixed text is checked like everything else
        g.feed("\n\n".join(tail_parts), final=True)
        tail, tail_raw = ("\n\n" + g.body if g.body else ""), g.kept_raw
        meta["sentences_dropped"] = meta.get("sentences_dropped", 0) + g.dropped
    note_text = "".join(f"\n\n_{n}_" for n in notes)
    answer = (body + tail + note_text).strip() + "\n\n" + FOOTER
    cits = citations_for(gate_parts + tail_raw, ctx)
    out = {"answer": answer, "citations": cits, "grounded": bool(cits) and grounded_hint,
           "suggested_questions": suggested(intent, ctx), "disclaimer": _disclaimer(), "stub": False,
           "notes": notes, "metadata": {**meta, "intent": intent, "kg_version": kg.version}}
    return out


def _refusal(kind: str, intent: str) -> dict:
    text = safety.REFUSAL_UNSAFE if kind == "unsafe" else (NO_QUESTION if kind == "empty" else safety.REFUSAL_OFF_TOPIC)
    return {"answer": text + "\n\n" + FOOTER, "citations": [], "grounded": False,
            "refused_reason": {"unsafe": "unlawful_request", "off_topic": "off_topic", "empty": "no_question"}[kind],
            "suggested_questions": suggested(intent, retrieve.Context()), "disclaimer": _disclaimer(), "stub": False,
            "notes": [], "metadata": {"mode": "none", "intent": intent, "sentences_dropped": 0}}


def _retrieval_only(kg, ctx, intent: str, note: str) -> dict:  # noqa: ANN001
    raw = retrieval_only_text(kg, ctx, intent)
    gate = SentenceGate(ctx)
    gate.feed(raw, final=True)
    notes = [note, *ctx.notes] + ([_dropped_note(gate.dropped)] if gate.dropped else [])
    meta = {"mode": "retrieval_only", "sentences_dropped": gate.dropped}
    return _assemble(kg, ctx, intent, gate.body, gate.kept_raw, notes, meta, grounded_hint=bool(ctx.clauses or ctx.kg_ids or ctx.cases))


class Prepared:
    def __init__(self, req: dict) -> None:
        self.t0 = time.monotonic()
        msgs = [m for m in (req.get("messages") or []) if m.get("content")]
        self.question = next((m["content"] for m in reversed(msgs) if m.get("role") == "user"), "")
        self.history = msgs[:-1] if msgs and msgs[-1].get("role") == "user" else msgs
        clauses = list(((req.get("document") or {}).get("clauses")) or [])
        findings = list(req.get("findings") or [])
        self.kg = _kg()
        self.intent = safety.classify(self.question, retrieve.doc_terms(clauses)) if self.question.strip() else "off_topic"
        self.refusal: dict | None = None
        if not self.question.strip():
            self.refusal = _refusal("empty", self.intent)
        elif self.intent in ("unsafe", "off_topic"):
            self.refusal = _refusal(self.intent, self.intent)
        self.ctx = None if self.refusal else retrieve.build(self.kg, self.question, clauses, findings, req.get("focus_finding_id"), self.intent)
        self.mode = req.get("llm_mode")
        self.provider = None if self.refusal else llm.resolve(self.mode)
        self.no_model_note = API_NOT_SET_UP if self.mode == "api" else AI_UNAVAILABLE

    def system_and_messages(self) -> tuple[str, list[dict]]:
        return prompt.SYSTEM, prompt.messages(self.kg, self.ctx, self.history, self.question, self.intent)

    def finish(self, gate: SentenceGate) -> dict:
        if not gate.out:  # nothing survived the check
            res = _retrieval_only(self.kg, self.ctx, self.intent, CHECK_FAILED)
            res["metadata"].update(sentences_dropped=gate.dropped, **self._who(), error="check_failed")
            self._log(res, gate, "check_failed")
            return res
        notes = [*self.ctx.notes] + ([_dropped_note(gate.dropped)] if gate.dropped else [])
        meta = {"mode": f"llm_{self.provider.mode}", "provider": self.provider.name, "model": self.provider.model,
                "sentences_dropped": gate.dropped}
        res = _assemble(self.kg, self.ctx, self.intent, gate.body, gate.kept_raw, notes, meta)
        self._log(res, gate)
        return res

    def _who(self) -> dict:
        """Provider name and model only (never a key, URL, prompt or text)."""
        return {"provider": self.provider.name, "model": self.provider.model} if self.provider else {}

    def fallback(self, note: str, kind: str | None = None) -> dict:
        """kind: a short error kind (timeout, auth, rate_limited, ...) or None when no model was available."""
        res = _retrieval_only(self.kg, self.ctx, self.intent, note)
        res["metadata"].update(self._who(), error=kind or "no_model")
        self._log(res, None, kind or "no_model")
        return res

    def _log(self, res: dict, gate: SentenceGate | None, err: str | None = None) -> None:
        (log.warning if err else log.info)("chat intent=%s mode=%s provider=%s error=%s dropped=%s failures=%s citations=%d ms=%d",
                 self.intent, res["metadata"].get("mode"), getattr(self.provider, "name", None), err,
                 res["metadata"].get("sentences_dropped"), gate.failures if gate else {}, len(res["citations"]),
                 int((time.monotonic() - self.t0) * 1000))


# --------------------------------------------------------------------------- public API
def answer(req: dict) -> dict:
    p = Prepared(req)
    if p.refusal:
        p._log(p.refusal, None)
        return p.refusal
    if p.provider is None:
        return p.fallback(p.no_model_note)
    system, msgs = p.system_and_messages()
    try:
        raw = p.provider.complete(system, msgs)
    except llm.LLMError as e:
        return p.fallback(AI_UNAVAILABLE, e.kind)
    gate = SentenceGate(p.ctx, p.provider.may_think)
    gate.feed(raw, final=True)
    return p.finish(gate)


def _sse(event: str, data: str) -> str:
    return f"event: {event}\n" + "".join(f"data: {line}\n" for line in data.split("\n")) + "\n"


def _word_chunks(text: str) -> Iterator[str]:
    for m in re.finditer(r"\S+\s*|\s+", text):
        yield m.group(0)


def stream(req: dict) -> Iterator[str]:
    """SSE: `token` events (checked text only), then one `final` (ChatResponse JSON), or `error`."""
    import json

    try:
        p = Prepared(req)
    except Exception:  # noqa: BLE001
        log.exception("chat stream setup failed")
        yield _sse("error", json.dumps({"detail": "The chat could not start."}))
        return

    def replay(res: dict) -> Iterator[str]:
        for chunk in _word_chunks(res["answer"]):
            yield _sse("token", chunk)
        yield _sse("final", json.dumps(res))

    if p.refusal:
        p._log(p.refusal, None)
        yield from replay(p.refusal)
        return
    if p.provider is None:
        yield from replay(p.fallback(p.no_model_note))
        return
    system, msgs = p.system_and_messages()
    gate = SentenceGate(p.ctx, p.provider.may_think)
    sent = ""
    try:
        for piece in p.provider.stream(system, msgs):
            for ok in gate.feed(piece):
                sent += ok
                yield _sse("token", ok)
        for ok in gate.feed("", final=True):
            sent += ok
            yield _sse("token", ok)
    except llm.LLMError as e:
        if not sent:
            yield from replay(p.fallback(AI_UNAVAILABLE, e.kind))
            return
        log.info("chat stream interrupted provider=%s error=%s", p.provider.name, e.kind)
    res = p.finish(gate)
    if res["metadata"]["mode"] == "retrieval_only":  # nothing passed the check (so nothing was sent)
        yield from replay(res)
        return
    rest = res["answer"][len(sent):] if res["answer"].startswith(sent) else ""
    for chunk in _word_chunks(rest):
        yield _sse("token", chunk)
    yield _sse("final", json.dumps(res))
