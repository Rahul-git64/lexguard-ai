"""CC-14: a plain-English summary built from the report itself, when no local model writes one.

Deterministic and offline: it uses only the score, the band, the findings and the clause-type
descriptions in the knowledge graph. Nothing is sent to any model or service.
"""

from __future__ import annotations

import re

from backend.app.kg.load import get_graph

MAX_WORDS = 90
NO_FINDINGS = "No risky clauses were flagged in this document."
REMINDER = "This is not legal advice."
VERDICT = {
    "looks_okay": "it looks okay",
    "read_carefully": "read it carefully before you agree",
    "think_twice": "think twice before agreeing",
}
NEXT_STEP = {
    "looks_okay": "Open each finding to check it before you agree.",
    "read_carefully": "Open each finding to see the clause and what you can do before you agree.",
    "think_twice": "Before agreeing, open each finding to see the law it may violate and what you can do.",
}
RANK = {"high": 0, "medium": 1, "low": 2}
# where a clause-type description can be cut and still read as a whole sentence
CUT = re.compile(r",\s+(?:and|for example|often|possibly|without|in part)\b|\s+instead of\b|\.")


def _gist(finding: dict) -> str:
    """A few words on what the clause does: the clause type's description, else the finding's own `why`."""
    node = get_graph().nodes.get(finding.get("clause_type", ""), {})
    text = (node.get("description") or finding.get("why") or "").strip()
    text = CUT.split(text, maxsplit=1)[0].strip()
    text = " ".join(text.split()[:18])
    return text[:1].lower() + text[1:]


def _sentences(score: int, band: str, total: int, top: list[tuple[str, str]]) -> str:
    named = [f"{title} ({gist})" if gist else title for title, gist in top]
    listed = named[0] if len(named) == 1 else f"{'; '.join(named[:-1])}; and {named[-1]}"
    count = "1 clause was flagged" if total == 1 else f"{total} clauses were flagged"
    lead = "It is" if total == 1 else ("The main ones are" if total > len(top) else "They are")
    return (f"This document scores {score} out of 100: {VERDICT[band]}. {count}. "
            f"{lead}: {listed}. {NEXT_STEP[band]}")


def build_summary(report_parts: dict) -> str:
    """`report_parts`: score (int), band (str) and findings (the report's Finding dicts)."""
    findings = report_parts.get("findings") or []
    if not findings:
        return f"{NO_FINDINGS} {REMINDER}"
    score, band = int(report_parts["score"]), str(report_parts["band"])
    flagged = [f for f in findings if not f.get("mitigated")]
    if not flagged:
        noted = ("The one marked clause has safeguards." if len(findings) == 1
                 else f"The {len(findings)} marked clauses have safeguards.")
        return f"This document scores {score} out of 100: {VERDICT[band]}. {NO_FINDINGS} {noted}"
    ordered = sorted(flagged, key=lambda f: (-float(f.get("weight", 0)), RANK.get(f.get("severity"), 3)))
    top: list[tuple[str, str]] = []
    seen: set[str] = set()
    for f in ordered:
        key = f.get("clause_type", "")
        if key not in seen and len(top) < 3:
            seen.add(key)
            top.append((str(f.get("title", "")).strip().rstrip("."), _gist(f)))
    text = _sentences(score, band, len(flagged), top)
    for i in reversed(range(len(top))):  # too long: drop the explanations from the last one up
        if len(text.split()) <= MAX_WORDS:
            break
        top[i] = (top[i][0], "")
        text = _sentences(score, band, len(flagged), top)
    return text
