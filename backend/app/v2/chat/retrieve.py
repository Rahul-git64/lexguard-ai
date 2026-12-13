# ruff: noqa: E501
"""Per-question retrieval for grounded chat (CC-6).

What the model may use, built fresh for every question:
- up to 3 clauses of the user's document (the focus finding's clause first, then the best keyword matches);
- KG nodes for the clause types in play: provisions (MAY_ENGAGE), forums (ENFORCED_IN, every level), their
  deadlines and remedies, the clause type's own steps, and related dark-pattern definitions (pending check);
- up to 3 VERIFIED cases from the CC-5 search (never collected, draft or withdrawn ones).
The same items form the citation allow-list, so the answer can cite only what the model was shown.
Instruction-like text inside the document is blanked before it is used (prompt injection).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from backend.app.guardrails.core import _INJECTION
from backend.app.kg import guidance as G
from backend.app.v2 import citations as C
from backend.app.v2.case_index import terms
from backend.app.v2.chat import safety

MAX_CLAUSES = 3
MAX_CLAUSE_CHARS = 1200
MAX_PROVISIONS = 8
MAX_CASES = 3
GRIEVANCE = "platform-grievance-officer"
INJECTION_NOTE = "Some text in your document looked like instructions to an AI. It was ignored."
REMOVED = "[instruction-like text removed]"
WAIVER_IDS = ("CPA-2019-S2-46", "REM-VOID-UNFAIR-TERMS")
REF = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9_.:-]+)\]")


@dataclass
class Context:
    clauses: list[dict] = field(default_factory=list)        # {clause_id, text, label}
    clause_types: list[str] = field(default_factory=list)
    kg_ids: list[str] = field(default_factory=list)
    steps: list[str] = field(default_factory=list)           # lawful steps with [[provision:ID]] markers
    dark_patterns: list[dict] = field(default_factory=list)
    filing: list[str] = field(default_factory=list)  # set for where-to-file / time-limit questions
    cases: list[dict] = field(default_factory=list)          # case search results (verified only)
    library: dict[str, dict] = field(default_factory=dict)   # case_id -> {meta, text, status}
    notes: list[str] = field(default_factory=list)
    allow: C.AllowList = field(default_factory=C.AllowList)
    known: C.AllowList = field(default_factory=C.AllowList)


# --------------------------------------------------------------------------- document clauses
def clean_clause(text: str) -> tuple[str, bool]:
    """Blank any sentence that reads like an instruction to an AI. Returns (text, removed_anything)."""
    text = text[:MAX_CLAUSE_CHARS]
    out, hit = [], False
    for s, e in C.sentence_spans(text):
        piece = text[s:e]
        if _INJECTION.search(piece):
            out.append(REMOVED + (" " if piece.endswith((" ", "\n")) else ""))
            hit = True
        else:
            out.append(piece)
    return "".join(out).strip(), hit


def doc_terms(clauses: list[dict]) -> set[str]:
    return {t for c in clauses for t in terms(str(c.get("text", "")))}


def _score(q_terms: set[str], text: str) -> float:
    t = terms(text)
    if not t:
        return 0.0
    hits = sum(1 for w in t if w in q_terms)
    return hits / (len(t) ** 0.5)


def pick_clauses(question: str, clauses: list[dict], findings: list[dict], focus: dict | None) -> list[dict]:
    by_id = {str(c.get("clause_id")): c for c in clauses if c.get("clause_id") is not None and c.get("text")}
    chosen: list[str] = []
    if focus and str(focus.get("clause_id")) in by_id:
        chosen.append(str(focus["clause_id"]))
    q = set(terms(question))
    m = re.search(r"\bclause\s+([A-Za-z]?\d+[A-Za-z]?)\b", question, re.I)  # "what does clause 4 mean?"
    if m:
        for cid in by_id:
            if cid.lower() in (m.group(1).lower(), "c" + m.group(1).lower()):
                chosen.append(cid)
    ranked = sorted(((_score(q, c["text"]), cid) for cid, c in by_id.items()), key=lambda x: (-x[0], x[1]))
    chosen += [cid for s, cid in ranked if s > 0]
    flagged = [str(f.get("clause_id")) for f in sorted(findings, key=lambda f: -float(f.get("weight") or 0))]
    if len(dict.fromkeys(chosen)) < 1:
        chosen += [cid for cid in flagged if cid in by_id]
    return [by_id[cid] for cid in list(dict.fromkeys(chosen))[:MAX_CLAUSES]]


# --------------------------------------------------------------------------- KG
def pick_clause_types(kg, question: str, findings: list[dict], focus: dict | None, clause_ids: set[str],  # noqa: ANN001
                      clause_texts: list[str] = ()) -> list[str]:
    cts: list[str] = []
    if focus and focus.get("clause_type"):
        cts.append(focus["clause_type"])
    cts += [f["clause_type"] for f in findings if str(f.get("clause_id")) in clause_ids and f.get("clause_type")]
    for text in (question, *clause_texts):  # the question first, then the clauses it is about
        tl = " ".join(text.lower().split())
        for n in kg.of_type("ClauseType"):
            if any(t.lower() in tl for t in n.get("search_terms") or []):
                cts.append(n["id"])
    if not cts:
        cts += [f["clause_type"] for f in sorted(findings, key=lambda f: -float(f.get("weight") or 0)) if f.get("clause_type")]
    return [c for c in dict.fromkeys(cts) if kg.nodes.get(c, {}).get("type") == "ClauseType"][:3]


def _template_lines(kg, ct: str, intent: str) -> list[str]:  # noqa: ANN001
    n = kg.nodes[ct]
    tpl = n if n.get("steps") else (kg.general_templates or {})
    sig = tpl.get("if_signed") or {}
    lines = list(tpl.get("negotiation_tips") or []) if intent == "way_around" else []
    lines += list(tpl.get("steps") or [])
    if intent == "waiver":
        lines += list(sig.get("immediate_steps") or [])
    return G._usable(kg, lines)


def _to_markers(kg, line: str) -> str:  # noqa: ANN001
    """Template refs "[ECOM-2020-R4-9]" -> citation markers the checker understands."""
    def sub(m: re.Match) -> str:
        n = kg.nodes.get(m.group(1))
        if n is None:
            return ""
        kind = {"Provision": "provision", "Statute": "statute", "Forum": "forum"}.get(n["type"])
        return f"[[{kind}:{n['id']}]]" if kind else ""
    return REF.sub(sub, line)


FILING_PROVISION, LIMITATION_PROVISION = "CPA-2019-S35-1-a", "CPA-2019-S69-1"


def filing_ids(kg) -> list[str]:  # noqa: ANN001
    """The consumer commissions, the provisions that set their value limits, and the two-year limitation rule."""
    ids = [LIMITATION_PROVISION]
    for forum, edges in G.select_forums(kg, [kg.nodes[FILING_PROVISION]]).items():
        ids.append(forum)
        ids += [e["value_limit"]["provision_id"] for e in edges if e.get("value_limit")]
    return [i for i in dict.fromkeys(ids) if i in kg.nodes]


def kg_context(kg, cts: list[str], intent: str, question: str) -> tuple[list[str], list[str], list[dict]]:  # noqa: ANN001
    ids: list[str] = []
    provisions: list[dict] = []
    for ct in cts:
        provisions += G.engaged_provisions(kg, ct)
    if intent == "waiver":
        provisions += [kg.nodes[i] for i in WAIVER_IDS if kg.nodes.get(i, {}).get("type") == "Provision"]
    if not provisions:  # no clause type: match the question against provision texts
        q = set(terms(question))
        scored = []
        for p in kg.of_type("Provision"):
            prov = p.get("provenance") or {}
            s = _score(q, " ".join(str(x) for x in (p.get("title"), p.get("plain_english"), prov.get("quote"))))
            if s > 0.35:
                scored.append((s, p["id"]))
        provisions = [kg.nodes[i] for _, i in sorted(scored, key=lambda x: (-x[0], x[1]))[:3]]
    provisions = list({p["id"]: p for p in provisions}.values())[:MAX_PROVISIONS]
    ids += [p["id"] for p in provisions]

    forums = list(G.select_forums(kg, provisions))
    if intent in ("way_around", "cancel") or "grievance" in question.lower():
        forums.append(GRIEVANCE)
    if intent in ("way_around", "cancel", "waiver") and "ccpa-complaint" in kg.nodes:
        forums.append("ccpa-complaint")
    forums = [f for f in dict.fromkeys(forums) if f in kg.nodes]
    for f in forums:
        ids.append(f)
        for _, d in kg.targets(f, "SUBJECT_TO"):
            if d.get("provision_id") in kg.nodes:
                ids += [d["id"], d["provision_id"]]
        ids += [r["id"] for _, r in kg.targets(f, "CAN_ORDER")]
        if f == GRIEVANCE:
            ids += [p["id"] for _, p in kg.sources(f, "ENFORCED_IN")]
    if intent == "waiver" and "REM-VOID-UNFAIR-TERMS" in kg.nodes:
        ids.append("REM-VOID-UNFAIR-TERMS")

    steps: list[str] = []
    for ct in cts or [None]:
        lines = _template_lines(kg, ct, intent) if ct else G._usable(kg, list((kg.general_templates or {}).get("steps") or []))
        for line in lines:
            ids += [m for m in REF.findall(line) if m in kg.nodes]
            steps.append(_to_markers(kg, line))
    steps = list(dict.fromkeys(steps))[:6]

    dps = []
    for ct in cts:
        for e, dp in kg.sources(ct, "RELATED_TO"):
            if e.get("status") == "rejected":
                continue
            dps.append(dp)
            ids.append(dp["id"])
            url = (dp.get("provenance") or {}).get("source_url")
            ids += [s["id"] for s in kg.of_type("Statute") if url and (s.get("provenance") or {}).get("source_url") == url]
    dps = list({d["id"]: d for d in dps}.values())[:3]
    return [i for i in dict.fromkeys(ids) if i in kg.nodes], steps, dps


# --------------------------------------------------------------------------- cases (verified only)
def verified_cases(question: str, focus: dict | None, findings: list[dict], cts: list[str],
                   clause_text: str = "") -> tuple[list[dict], dict[str, dict]]:
    from backend.app.v2 import case_search

    ix = case_search.index_or_none()
    if ix is None:
        return [], {}
    finding = focus
    if finding is None and cts:  # the clause type in play, with the clause the question is about
        finding = next((f for f in findings if f.get("clause_type") == cts[0]), None) or             {"clause_type": cts[0], "quote": clause_text or question}
    if finding is None:
        finding = next((f for f in sorted(findings, key=lambda f: -float(f.get("weight") or 0))), None)
    res = case_search.search(finding, None if finding else question, top_k=MAX_CASES, unverified_ok=False)["results"]
    lib = {cid: e for cid, e in ix.library.items() if e["status"] == "verified"}
    res = [r for r in res if r["case_id"] in lib][:MAX_CASES]  # belt and braces: verified only
    return res, lib


# --------------------------------------------------------------------------- build
def build(kg, question: str, clauses: list[dict], findings: list[dict], focus_id: str | None, intent: str) -> Context:  # noqa: ANN001
    ctx = Context()
    focus = next((f for f in findings if f.get("finding_id") == focus_id), None) if focus_id else None
    picked = pick_clauses(question, clauses, findings, focus)
    for c in picked:
        text, hit = clean_clause(str(c["text"]))
        if hit and INJECTION_NOTE not in ctx.notes:
            ctx.notes.append(INJECTION_NOTE)
        ctx.clauses.append({"clause_id": str(c["clause_id"]), "text": text, "label": f"clause {c['clause_id']}"})
    ctx.clause_types = pick_clause_types(kg, question, findings, focus, {c["clause_id"] for c in ctx.clauses},
                                         [c["text"] for c in ctx.clauses])
    ctx.kg_ids, ctx.steps, ctx.dark_patterns = kg_context(kg, ctx.clause_types, intent, question)
    if safety.WHERE_WHEN.search(question):
        ctx.filing = filing_ids(kg)
        ctx.kg_ids = list(dict.fromkeys([*ctx.kg_ids, *ctx.filing]))
    ctx.cases, library = verified_cases(question, focus, findings, ctx.clause_types,
                                        ctx.clauses[0]["text"] if ctx.clauses else "")
    ctx.library = {r["case_id"]: library[r["case_id"]] for r in ctx.cases}
    ctx.allow = C.allow_list(kg, ctx.kg_ids, ctx.clauses, ctx.library, list(ctx.library))
    ctx.known = C.known_list(kg, library)
    return ctx
