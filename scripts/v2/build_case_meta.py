# ruff: noqa: E501
"""Turn `meta.draft.json` into `meta.json` for cases where the text supports it (CC-3).

Automatic first pass; status stays `collected` (a human marks `verified` after comparing with the
original). Nothing is invented:
- `meta.json` is written only when BOTH hold: the text has an operative sentence of the form
  "(is) directed to pay / shall pay (a|the) penalty of <amount>", and a STRONG clause-type pattern matches;
- `outcome_quote` is that sentence, a contiguous substring of the whitespace-flattened text.txt;
- `penalty` is the fragment from "penalty of" to the end of the amount, exactly as OCR read it (the rupee
  sign is often misread, e.g. "=" or "%"); a reviewer cleans it when marking the case `verified`;
- parties are taken from the title only when it names the respondent plainly.
Every other case keeps `meta.draft.json`, which lists LOOSE candidate clause types and candidate operative
sentences for a human reviewer. Candidates are suggestions, never facts.

OCR note: when extraction.json says `ocr_used`, quotes come from OCR text and may contain OCR errors.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.v2.ingest_manual import sha256_file

ROOT = Path(__file__).resolve().parent.parent.parent
CASES = ROOT / "data" / "cases"
MAX_ORIGINAL_IN_GIT = 0  # originals are git-ignored (see .gitignore); text.txt and hashes are tracked

STRONG_RULES: dict[str, re.Pattern[str]] = {
    "auto_renewal_trap": re.compile(
        r"(auto[- ]?renew\w*|automatic(ally)? renew\w*|auto[- ]?debit|auto[- ]?add\w*[^.]{0,60}subscription"
        r"|auto[- ]?subscription|subscription[^.]{0,60}(without|no)[^.]{0,20}(consent|permission)"
        r"|renewal[^.]{0,80}(accept risk|cancel))", re.I),
    "no_refunds": re.compile(r"(non-?refundable|no[- ]refunds?)", re.I),
    "class_action_waiver": re.compile(r"class action (waiver|wavier)|waive[^.]{0,40}class action", re.I),
    "forced_arbitration": re.compile(r"(mandatory|compulsory|binding|exclusive)[^.]{0,40}arbitrat", re.I),
}
LOOSE_RULES: dict[str, re.Pattern[str]] = {
    "auto_renewal_trap": re.compile(r"(auto|recurring|subscription|renew|free trial|e-?mandate)", re.I),
    "no_refunds": re.compile(r"refund", re.I),
    "data_selling": re.compile(r"(personal data|data (sharing|privacy)|share\w* (your |the )?data)", re.I),
    "forced_arbitration": re.compile(r"arbitrat", re.I),
    "unilateral_change": re.compile(r"(terms (and|&) conditions|change[^.]{0,30}terms)", re.I),
}
OPERATIVE_RE = re.compile(
    r"(?:is |are |be )?(?:directed to pay|shall pay|to pay)\s+(?:a |the )?(?:monetary )?penalty of"
    r"\s*\S{0,3}\s?\d[\d, ]{2,14}(?:/-)?", re.I)
PENALTY_FRAG_RE = re.compile(r"penalty of\s*\S{0,3}\s?\d[\d, ]{2,14}(?:/-)?", re.I)
CASE_NO_RE = re.compile(r"\b(?:Case|File)\s*No\.?\s*[:\-]?\s*(CCPA[A-Z0-9/\-\.]{5,40})")


def flat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def operative_quote(text_flat: str) -> tuple[str, str] | None:
    """(quote, penalty fragment) for the first 'directed to pay a penalty of <amount>' in the order."""
    m = OPERATIVE_RE.search(text_flat)
    if not m:
        return None
    start = max(text_flat.rfind(". ", 0, m.start()) + 2, m.start() - 260, 0)
    end = min(len(text_flat), m.end() + 140)
    nxt = text_flat.find(". ", m.end())
    if nxt != -1:
        end = min(end, nxt + 1)
    quote = text_flat[start:end].strip()
    frag = PENALTY_FRAG_RE.search(quote)
    return (quote, frag.group(0).strip()) if frag else None


def candidates(text_flat: str) -> dict[str, object]:
    tail = text_flat[int(len(text_flat) * 0.5):]
    sentences = re.split(r"(?<=[.;])\s+(?=[A-Z(\d])", tail)
    ops = [x[:300] for x in sentences if re.search(r"\b(directed to|shall pay|penalty of|direction)", x, re.I)][:6]
    return {"candidate_clause_types": [c for c, rx in LOOSE_RULES.items() if rx.search(text_flat)],
            "candidate_operative_sentences": ops}


def respondent_from_title(title: str) -> list[str]:
    t = re.sub(r"^In (the )?matter (Of|of)[: ]*", "", title).strip(" :.")
    m = re.search(r"\bby ([A-Z][\w&.,'’ -]{3,80}?)(?: \(|, | through |\.|$)", t)
    if m:
        return [m.group(1).strip()]
    if len(t) <= 80 and not re.search(r"misleading|violation|unfair|dark pattern", t, re.I):
        return [t]
    return []


def build_one(folder: Path) -> str:
    draft_path = folder / "meta.draft.json"
    if not draft_path.exists():
        return "no draft"
    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    text_flat = flat((folder / "text.txt").read_text(encoding="utf-8"))
    op = operative_quote(text_flat)
    types = [cid for cid, rx in STRONG_RULES.items() if rx.search(text_flat)]
    if not op or not types:
        draft.update(candidates(text_flat))
        draft["review_note"] = (
            f"operative sentence {'found' if op else 'NOT found'}; strong clause type "
            f"{'found' if types else 'NOT found'}. A reviewer reads text.txt, then writes meta.json "
            "(outcome, outcome_quote, parties, clause_types, statute_ids).")
        draft_path.write_text(json.dumps(draft, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return f"needs a human read (operative={'yes' if op else 'no'}, clause type={'yes' if types else 'no'})"
    quote, penalty = op
    original = folder / draft["original_file"]
    in_git = original.stat().st_size <= MAX_ORIGINAL_IN_GIT
    case_no = CASE_NO_RE.search(text_flat[:3000])
    meta = {
        "case_id": draft["case_id"], "title": draft["title"], "forum": draft["forum"],
        "forum_type": draft["forum_type"], "date": draft["date"],
        "case_number": case_no.group(1).rstrip(".") if case_no else None,
        "parties": {"complainant": ["Central Consumer Protection Authority"],
                    "respondent": respondent_from_title(draft["title"]), "individuals_initialised": False},
        "outcome": "The order directs the respondent to pay a penalty (amount as read from the order, see penalty).",
        "outcome_quote": quote, "penalty": penalty,
        "statute_ids": [], "clause_types": types,
        "original_file": draft["original_file"], "original_in_git": in_git,
        "source_url": draft["source_url"], "retrieved_on": draft["retrieved_on"],
        "sha256": sha256_file(original), "licence_note": draft["licence_note"],
        "language": "en", "status": "collected", "verified_by": "PENDING",
    }
    (folder / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return f"meta.json written ({', '.join(types)}; {penalty}; original_in_git={in_git})"


def main() -> None:
    folders = sorted(p for p in CASES.iterdir() if p.is_dir())
    for f in folders:
        print(f"{f.name}: {build_one(f)}")


if __name__ == "__main__":
    main()
