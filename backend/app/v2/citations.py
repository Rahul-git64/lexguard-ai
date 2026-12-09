# ruff: noqa: E501, RUF001
"""Citation checker for LLM-produced text (docs/v2/DESIGN.md section 1d, CC-5). Used by chat (CC-6) and drafts (CC-7).

Pure functions. The caller builds a per-request `AllowList` from the things it put in the prompt (document
clauses, KG node ids, case ids) and calls `check(text, allow, known)`.

1. Markers: `[[clause:C12]]`, `[[statute:CPA-2019]]`, `[[provision:CPA-2019-S2-46]]`, `[[case:<id>]]`,
   `[[forum:district-commission]]`. An id outside the allow-list fails, even if it exists in the KG.
2. Free-text legal references: statute names ("... Act, 2019"), "Section N" / "s. N" / "Rule N" / "Clause N" /
   "Article N", case names ("A v. B", "In re X", "In the matter of X"), reporter citations ("(2019) 5 SCC 123",
   "AIR 2019 SC 1"), forum names (Commission / Authority / Court / Tribunal / Ombudsman, NCDRC ...). Each must
   resolve to an allowed source. `known` (built from the whole KG + case library) only sharpens the failure
   detail: "exists but was not given to you" vs "unknown".
3. Quotes: text in quotation marks (4+ words) must be an exact substring, after whitespace / quote-mark / case
   normalisation, of an allowed source text (a clause, a provision quote, a case text.txt). "..." may join
   pieces that appear in order in one source. References and numbers inside such a verified quotation are
   the source's own words and are not checked again (CC-6).
4. Numbers: rupee amounts (₹ / Rs. / INR / "N lakh") and periods ("30 days", "within two years") must appear in
   an allowed source text.
Never repairs anything. The caller drops failing sentences (`drop_failing_sentences`) and retries, or falls
back to a template with grounded=false (DESIGN 1d.4). Log `failure_counts(result)` only, never the text.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

# --------------------------------------------------------------------------- data types
MARKER_KINDS = ("clause", "statute", "provision", "case", "forum")
# contract citation kinds: clause | statute | case | forum (a provision is cited as kind "statute" with the provision id)
CONTRACT_KIND = {"clause": "clause", "statute": "statute", "provision": "statute", "case": "case", "forum": "forum",
                 "regulator": "forum"}


@dataclass(frozen=True)
class Source:
    kind: str                     # clause | statute | provision | case | forum | regulator | dark_pattern | deadline | remedy
    ref_id: str
    name: str                     # readable name used when a marker is rendered
    text: str = ""                # text that quotes and numbers may come from
    source_url: str = ""
    aliases: tuple[str, ...] = ()
    statute_id: str | None = None  # provisions
    ref: str | None = None         # provisions: "Section 2(47)"
    year: int | None = None        # statutes
    quote: str | None = None       # short verbatim excerpt for the citation entry


@dataclass
class AllowList:
    sources: dict[str, Source] = field(default_factory=dict)

    @classmethod
    def of(cls, sources: Iterable[Source]) -> AllowList:
        return cls({s.ref_id: s for s in sources})

    def __contains__(self, ref_id: str) -> bool:
        return ref_id in self.sources

    def of_kind(self, *kinds: str) -> list[Source]:
        return [s for s in self.sources.values() if s.kind in kinds]


@dataclass(frozen=True)
class Failure:
    kind: str      # marker_malformed | marker_not_allowed | reference_not_allowed | reference_unknown | quote_not_found | number_not_supported
    text: str
    start: int
    end: int
    detail: str = ""


@dataclass
class CheckResult:
    ok: bool
    failures: list[Failure]
    citations: list[dict]
    rendered: str  # markers replaced by readable names; failing markers removed


# --------------------------------------------------------------------------- normalisation helpers
_QUOTES = str.maketrans({"“": '"', "”": '"', "„": '"', "‟": '"', "‘": "'", "’": "'", "‚": "'", "–": "-", "—": "-", " ": " "})


def norm_text(s: str) -> str:
    """Whitespace, quote-mark, dash and case normalisation for verbatim comparisons."""
    return " ".join(s.translate(_QUOTES).split()).lower()


def norm_name(s: str) -> str:
    """Letters and digits only, for name/alias comparisons."""
    return " ".join(re.findall(r"[a-z0-9]+", s.translate(_QUOTES).lower()))


_NUM_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                         "fifteen sixteen seventeen eighteen nineteen twenty".split())}
_NUM_WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
                   "hundred": 100, "a": 1, "an": 1})
_MULT = {"lakh": 10**5, "lakhs": 10**5, "lac": 10**5, "lacs": 10**5, "crore": 10**7, "crores": 10**7,
         "thousand": 1000, "million": 10**6}


def word_number(s: str) -> float | None:
    s = s.strip().lower().replace(",", "").replace(" ", "")
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    parts = re.split(r"[-\s]+", s) if s else []
    if parts and all(p in _NUM_WORDS for p in parts):
        return float(sum(_NUM_WORDS[p] for p in parts))
    return None


# --------------------------------------------------------------------------- 1. markers
MARKER = re.compile(r"\[\[\s*([A-Za-z_]+)\s*:\s*([^\]\s]+)\s*\]\]")
MARKER_ANY = re.compile(r"\[\[[^\]]*\]\]")


def parse_markers(text: str) -> list[tuple[str, str, int, int]]:
    return [(m.group(1).lower(), m.group(2), m.start(), m.end()) for m in MARKER.finditer(text)]


def _marker_ok(kind: str, ref_id: str, allow: AllowList) -> bool:
    s = allow.sources.get(ref_id)
    if s is None:
        return False
    if kind == "statute":
        return s.kind in ("statute", "provision")
    if kind == "forum":
        return s.kind in ("forum", "regulator")
    return s.kind == kind


# --------------------------------------------------------------------------- 2. free-text references
_LEAD_STOP = {"the", "this", "that", "such", "said", "under", "our", "your", "its", "a", "an", "of", "and", "in", "to",
              "for", "on", "per", "as", "by", "any", "these", "those", "every", "relevant", "same", "new"}
_GENERIC_WORDS = {"act", "rules", "rule", "regulations", "guidelines", "code", "commission", "authority", "court",
                  "tribunal", "ombudsman", "forum"}
STATUTE_RE = re.compile(
    r"((?:(?:[A-Z][\w\-]*|\((?:[^()]|\([^()]*\))*\)|of|the|and|for|on|in|to|&),?\s+){0,15}?"
    r"(?:Act|Rules|Regulations|Guidelines|Code))\b(?:,?\s*(?:of\s+)?(\d{4})\b)?")
PROV_RE = re.compile(
    r"\b(Section|Sec\.|Secs?\b|S\.|s\.|ss\.|Rule|Clause|Article|Art\.|Regulation)\s*"
    r"(\d+[A-Z]?(?:\s*\(\s*[0-9A-Za-z]{1,6}\s*\))*)")
CASE_V_RE = re.compile(
    r"\b([A-Z][\w.&'\-]*(?:\s+(?:[A-Z][\w.&'\-]*|of|and|&|the))*)\s+(?:v\.|vs\.?|versus)\s+"
    r"([A-Z][\w.&'\-]*(?:\s+(?:[A-Z][\w.&'\-]*|of|and|&|the))*)")
CASE_INRE_RE = re.compile(r"\bIn\s+(?:re|the\s+matter\s+of|matter\s+of)\s*:?\s+([A-Z][^.;:\n]{2,90})", re.I)
REPORTER_RE = re.compile(
    r"(\(\d{4}\)\s*\d+\s*(?:SCC|SCR|CPJ|CPR|CLT|Bom\s?CR|DLT|MLJ)\s*(?:\(\w+\)\s*)?\d+"
    r"|\bAIR\s+\d{4}\s+[A-Z][A-Za-z]*\s+\d+"
    r"|\[\d{4}\]\s*\d+\s*[A-Z]{2,5}\s*\d+"
    r"|\b\d{4}\s+SCC\s+OnLine\s+[A-Z][A-Za-z]*\s+\d+)")
FORUM_RE = re.compile(
    r"((?:[A-Z][\w\-]*\s+){0,6}(?:Commission|Authority|Court|Tribunal|Ombudsman|Forum)\b|\b(?:NCDRC|SCDRC|DCDRC|CCPA|NCLAT|NCLT)\b)")

_PROV_KIND = {"section": "section", "sec.": "section", "sec": "section", "secs": "section", "s.": "section",
              "ss.": "section", "rule": "rule", "clause": "clause", "article": "article", "art.": "article",
              "regulation": "regulation"}


def prov_key(kind_word: str, number: str) -> str:
    return _PROV_KIND[kind_word.lower()] + ":" + re.sub(r"\s+", "", number).lower()


def _strip_lead(span: str) -> str:
    words = span.split()
    while words and words[0].lower().strip(",") in _LEAD_STOP:
        words = words[1:]
    return " ".join(words)


@dataclass
class _Ref:
    kind: str     # statute | provision | case | forum
    text: str
    start: int
    end: int
    extra: dict = field(default_factory=dict)


def find_references(text: str) -> list[_Ref]:
    refs: list[_Ref] = []
    for m in STATUTE_RE.finditer(text):
        name = _strip_lead(m.group(1))
        if not name or all(w.lower().strip(",()") in _GENERIC_WORDS for w in name.split()):
            continue  # "the Act", "these Rules"
        start = m.start(1) + m.group(1).find(name.split()[0])
        refs.append(_Ref("statute", text[start:m.end()], start, m.end(), {"name": name, "year": int(m.group(2)) if m.group(2) else None}))
    for m in PROV_RE.finditer(text):
        if m.group(1) in ("S.", "s.") and m.start() > 0 and text[m.start() - 1].isalpha():
            continue
        refs.append(_Ref("provision", m.group(0), m.start(), m.end(), {"key": prov_key(m.group(1), m.group(2))}))
    for m in REPORTER_RE.finditer(text):
        refs.append(_Ref("case", m.group(0), m.start(), m.end(), {"reporter": True}))
    for m in CASE_V_RE.finditer(text):
        refs.append(_Ref("case", m.group(0), m.start(), m.end(), {"parties": [_strip_lead(m.group(1)), _strip_lead(m.group(2))]}))
    for m in CASE_INRE_RE.finditer(text):
        refs.append(_Ref("case", m.group(0), m.start(), m.end(), {"parties": [m.group(1).strip()]}))
    for m in FORUM_RE.finditer(text):
        name = _strip_lead(m.group(1))
        if not name or all(w.lower() in _GENERIC_WORDS for w in name.split()) and name not in ("CCPA",):
            if name.upper() not in ("NCDRC", "SCDRC", "DCDRC", "CCPA", "NCLAT", "NCLT"):
                continue
        start = m.start(1) + m.group(1).find(name.split()[0])
        refs.append(_Ref("forum", name, start, start + len(name)))
    return refs


def _statute_matches(ref: _Ref, s: Source) -> bool:
    hit = norm_name(ref.extra["name"])
    if ref.extra["year"] is not None and s.year is not None and ref.extra["year"] != s.year:
        return False
    for alias in (s.name, *s.aliases):
        base = norm_name(re.sub(r",?\s*\d{4}\s*$", "", alias))
        if base and (base == hit or (len(base.split()) > 1 and base in hit)):
            return True
    return False


def _sentence_statutes(text: str, start: int, end: int, pool: list[Source], refs: list[_Ref]) -> set[str]:
    """Statute ids named in the same sentence as a provision reference."""
    s0, s1 = _sentence_bounds(text, start)
    out = set()
    for r in refs:
        if r.kind == "statute" and s0 <= r.start < s1:
            out |= {s.ref_id for s in pool if s.kind == "statute" and _statute_matches(r, s)}
    return out


def _prov_supported(key: str, statutes: set[str], pool: Iterable[Source]) -> bool:
    for s in pool:
        if s.kind == "provision" and s.ref:
            for m in PROV_RE.finditer(s.ref):
                k = prov_key(m.group(1), m.group(2))
                if (k == key or k.startswith(key + "(")) and (not statutes or s.statute_id in statutes):
                    return True
        if s.kind == "clause" and key.startswith("clause:"):
            n = key.split(":", 1)[1]
            if re.sub(r"\D", "", s.ref_id).lstrip("0") == n.lstrip("0") and n.isdigit():
                return True
    return False


def _party_match(party: str, s: Source) -> bool:
    p = norm_name(re.sub(r"\b(pvt|private|ltd|limited|llp|inc|co|company|the)\b\.?", " ", party, flags=re.I))
    if len(p) < 4:
        return False
    for alias in (s.name, *s.aliases):
        a = norm_name(re.sub(r"\b(pvt|private|ltd|limited|llp|inc|co|company|the)\b\.?", " ", alias, flags=re.I))
        if a and (p in a or (len(a) >= 4 and a in p)):
            return True
    return False


_AUTHORITY_PARTIES = {"ccpa", "central consumer protection authority", "central authority", "union of india"}


def _case_supported(ref: _Ref, pool: Iterable[Source]) -> bool:
    """A case reference is supported only by an allowed case: reporter citation equal to its citation, or
    every party named matches that case (a regulator side such as "CCPA" matches a CCPA order)."""
    cases = [s for s in pool if s.kind == "case"]
    if ref.extra.get("reporter"):
        hit = norm_name(ref.text)
        return any(hit == norm_name(a) for s in cases for a in (s.name, *s.aliases))
    parties = ref.extra["parties"]
    for s in cases:
        names = [norm_name(a) for a in (s.name, *s.aliases)]
        is_ccpa = any("central consumer protection authority" in a or a == "ccpa" for a in names)
        sides = [_party_match(p, s) or (is_ccpa and norm_name(p) in _AUTHORITY_PARTIES) for p in parties]
        if all(sides) and any(_party_match(p, s) for p in parties):
            return True
    return False


def _forum_supported(ref: _Ref, pool: Iterable[Source]) -> bool:
    hit = norm_name(ref.text)
    for s in pool:
        if s.kind in ("forum", "regulator"):
            for alias in (s.name, *s.aliases):
                a = norm_name(alias)
                if a and (hit == a or (len(a.split()) > 1 and a in hit)):
                    return True
    return False


def _resolve(ref: _Ref, text: str, refs: list[_Ref], pool: list[Source], all_sources: list[Source]) -> bool:
    if ref.kind == "statute":
        return any(s.kind == "statute" and _statute_matches(ref, s) for s in pool)
    if ref.kind == "provision":
        # statute context is resolved against every statute we know, so "Section 2(47) of the E-Commerce Rules"
        # is checked against the E-Commerce Rules even when only CPA provisions were allowed
        ctx = _sentence_statutes(text, ref.start, ref.end, all_sources, refs)
        return _prov_supported(ref.extra["key"], ctx, pool)
    if ref.kind == "case":
        return _case_supported(ref, pool)
    return _forum_supported(ref, pool)


# --------------------------------------------------------------------------- 3. quotes
_SINGLE_RE = re.compile(r"‘([^’]{3,1500})’")


def quote_spans(text: str) -> list[tuple[int, int, str]]:
    """(start, end, inner text) of each outermost quotation. Curly double quotes nest, so a quoted passage that
    itself quotes a term (“... “Confirm Shaming” ...”) is one quotation; straight double quotes pair up outside
    curly ones; single curly quotes are used only where no double quotation covers them."""
    out: list[tuple[int, int, str]] = []
    depth, start, straight = 0, -1, -1
    for i, ch in enumerate(text):
        if ch == "“":
            if depth == 0 and straight < 0:
                start = i
            depth += 1
        elif ch == "”" and depth > 0:
            depth -= 1
            if depth == 0 and straight < 0:
                out.append((start, i + 1, text[start + 1:i]))
        elif ch == '"' and depth == 0:
            if straight < 0:
                straight = i
            else:
                out.append((straight, i + 1, text[straight + 1:i]))
                straight = -1
    for m in _SINGLE_RE.finditer(text):
        if not any(a <= m.start() < b for a, b, _ in out):
            out.append((m.start(), m.end(), m.group(1)))
    return sorted(o for o in out if 3 <= len(o[2]) <= 3000)


def _quote_supported(q: str, texts: list[str]) -> bool:
    pieces = [norm_text(p).strip(" ,;") for p in re.split(r"\.\.\.|…|\[\.\.\.\]", q)]
    pieces = [p for p in pieces if p]
    for t in texts:
        pos = 0
        for p in pieces:
            i = t.find(p, pos)
            if i < 0:
                break
            pos = i + len(p)
        else:
            return True
    return False


# --------------------------------------------------------------------------- 4. numbers
_NUMWORD = (r"(?:(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?"
            r"|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|hundred)")
AMOUNT_RE = re.compile(
    r"(?:₹|\bRs\.?|\bINR|\bRupees)\s*([\d][\d,]*(?:\.\d+)?)\s*(lakhs?|lacs?|crores?|thousand|million)?"
    r"|\b([\d][\d,]*(?:\.\d+)?|" + _NUMWORD + r")\s+(lakhs?|lacs?|crores?)(?:\s+rupees)?\b"
    r"|\b([\d][\d,]*(?:\.\d+)?)\s+rupees\b", re.I)
PERIOD_RE = re.compile(
    r"\b(\d+|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?"
    r"|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|a|an)"
    r"(?:\s*\(\s*\d+\s*\))?\s*(?:working\s+|business\s+|calendar\s+)?(days?|weeks?|months?|years?|hours?)\b", re.I)
_SRC_NUM_RE = re.compile(r"\d[\d, ]*\d|\d")


def _amount_value(m: re.Match) -> float | None:
    if m.group(1):
        base, mult = word_number(m.group(1)), m.group(2)
    elif m.group(3):
        base, mult = word_number(m.group(3)), m.group(4)
    else:
        base, mult = word_number(m.group(5)), None
    if base is None:
        return None
    return base * _MULT.get((mult or "").lower(), 1)


def _period_value(m: re.Match) -> tuple[float, str] | None:
    v = word_number(m.group(1))
    if v is None:
        return None
    unit = m.group(2).lower().rstrip("s")
    return v, unit


def _source_numbers(texts: list[str]) -> tuple[set[float], set[tuple[float, str]]]:
    amounts: set[float] = set()
    periods: set[tuple[float, str]] = set()
    for t in texts:
        for m in AMOUNT_RE.finditer(t):
            v = _amount_value(m)
            if v is not None:
                amounts.add(v)
        for m in _SRC_NUM_RE.finditer(t):  # bare numbers too (OCR: "penalty of = 2, 00,000")
            v = word_number(re.sub(r"[ ,]", "", m.group(0)))
            if v is not None:
                amounts.add(v)
        for m in PERIOD_RE.finditer(t):
            pv = _period_value(m)
            if pv:
                periods.add(pv)
    return amounts, periods


# --------------------------------------------------------------------------- sentences
_ABBREV = re.compile(r"(?:\b(?:s|ss|sec|secs|rs|v|vs|no|nos|pvt|ltd|co|inc|dr|mr|mrs|ms|cl|art|viz|i\.e|e\.g|etc|govt|dept|st|sr|jr|u/s)\.|\.\.\.)$", re.I)


def sentence_spans(text: str) -> list[tuple[int, int]]:
    spans, start = [], 0
    for m in re.finditer(r"[.!?]+[\"'”’)]*\s+|\n\s*\n", text):
        head = text[start:m.start() + 1]
        if m.group(0).startswith(".") and _ABBREV.search(head.rstrip()):
            continue
        if re.search(r"\d\.$", head.rstrip()) and m.end() < len(text) and text[m.end()].isdigit():
            continue
        spans.append((start, m.end()))
        start = m.end()
    if start < len(text):
        spans.append((start, len(text)))
    return spans


def _sentence_bounds(text: str, pos: int) -> tuple[int, int]:
    for s, e in sentence_spans(text):
        if s <= pos < e:
            return s, e
    return 0, len(text)


# --------------------------------------------------------------------------- the check
def check(text: str, allow: AllowList, known: AllowList | None = None) -> CheckResult:
    """Check one LLM answer. `allow` = what this request gave the model; `known` = everything in the KG and
    case library (optional, only used to label failures)."""
    known = known or AllowList()
    pool = list(allow.sources.values())
    every = pool + [s for k, s in known.sources.items() if k not in allow.sources]
    failures: list[Failure] = []
    citations: list[dict] = []
    seen: set[tuple[str, str]] = set()

    # 1. markers
    marked = [(m.start(), m.end()) for m in MARKER_ANY.finditer(text)]
    for kind, ref_id, s, e in parse_markers(text):
        if kind not in MARKER_KINDS:
            failures.append(Failure("marker_malformed", text[s:e], s, e, f"unknown marker kind '{kind}'"))
        elif not _marker_ok(kind, ref_id, allow):
            detail = "exists but was not given for this request" if ref_id in known else "unknown id"
            failures.append(Failure("marker_not_allowed", text[s:e], s, e, detail))
        else:
            src = allow.sources[ref_id]
            if (src.kind, ref_id) not in seen:
                seen.add((src.kind, ref_id))
                cit = {"kind": CONTRACT_KIND[src.kind], "ref_id": ref_id, "source_url": src.source_url}
                if src.quote:
                    cit["quote"] = src.quote
                citations.append(cit)
    for s, e in marked:
        if not any(s == ms and e == me for _, _, ms, me in parse_markers(text)):
            failures.append(Failure("marker_malformed", text[s:e], s, e, "not of the form [[kind:id]]"))

    # text without markers, same length (so offsets stay valid)
    plain = text
    for s, e in marked:
        plain = plain[:s] + " " * (e - s) + plain[e:]

    # 3a. quotes first: a quotation that is verbatim in an allowed source is checked as a whole, so the
    # references and numbers inside it (the source's own words) are not checked again one by one
    texts = [norm_text(s.text) for s in pool if s.text]
    quoted_ok: list[tuple[int, int]] = []
    quote_failures: list[Failure] = []
    for qs, qe, q in quote_spans(plain):
        if len(q.split()) < 4:
            continue  # a quoted term, not a quotation
        if _quote_supported(q, texts):
            quoted_ok.append((qs, qe))
        else:
            quote_failures.append(Failure("quote_not_found", plain[qs:qe], qs, qe, "not verbatim in any allowed source"))

    def in_ok_quote(a: int, b: int) -> bool:
        return any(qs <= a and b <= qe for qs, qe in quoted_ok)

    # 2. free-text references
    refs = find_references(plain)
    for r in refs:
        if in_ok_quote(r.start, r.end) or _resolve(r, plain, refs, pool, every):
            continue
        k = known.sources and _resolve(r, plain, refs, every, every)
        failures.append(Failure("reference_not_allowed" if k else "reference_unknown", r.text, r.start, r.end,
                                f"{r.kind} reference not in the sources for this request"))

    # 3b. quotes that are not verbatim
    failures += quote_failures

    # 4. numbers
    # a whole case text supports numbers only when the answer cites that case with a marker (orders quote
    # many statutory amounts and periods; mere presence in the prompt is not enough)
    cited = {c["ref_id"] for c in citations}
    raw_texts = [s.text for s in pool if s.text and (s.kind != "case" or s.ref_id in cited)] + [s.name for s in pool]
    amounts, periods = _source_numbers(raw_texts)
    for m in AMOUNT_RE.finditer(plain):
        if in_ok_quote(m.start(), m.end()):
            continue
        v = _amount_value(m)
        if v is not None and v not in amounts:
            failures.append(Failure("number_not_supported", m.group(0), m.start(), m.end(), "amount not found in the sources"))
    for m in PERIOD_RE.finditer(plain):
        if in_ok_quote(m.start(), m.end()):
            continue
        if m.group(1).lower() in ("a", "an") and not re.search(r"\bwithin\s+$", plain[max(0, m.start() - 12):m.start()], re.I):
            continue  # "a year" / "a month" as a frequency, not a period
        pv = _period_value(m)
        if pv and pv not in periods:
            failures.append(Failure("number_not_supported", m.group(0), m.start(), m.end(), "period not found in the sources"))

    failures.sort(key=lambda f: f.start)
    return CheckResult(ok=not failures, failures=failures, citations=citations, rendered=render(text))


def render(text: str) -> str:
    """Remove every [[...]] marker: allowed ones are in citations[], and the text keeps the readable names."""
    out = MARKER_ANY.sub("", text)
    return re.sub(r"[ \t]+([.,;:)])", r"\1", re.sub(r"[ \t]{2,}", " ", out)).strip()


def drop_failing_sentences(text: str, result: CheckResult) -> str:
    """DESIGN 1d.4(a): remove every sentence that contains a failure."""
    bad = [(f.start, f.end) for f in result.failures]
    keep = [text[s:e] for s, e in sentence_spans(text) if not any(fs < e and fe > s for fs, fe in bad)]
    return "".join(keep).strip()


def failure_counts(result: CheckResult) -> dict[str, int]:
    """What may be logged (DESIGN 1d.4(c)): failure types and counts, never the text."""
    return dict(Counter(f.kind for f in result.failures))


# --------------------------------------------------------------------------- allow-list builders
def _forum_aliases(n: dict) -> tuple[str, ...]:
    name = n.get("name", "")
    al = [re.sub(r"\s*\(.*?\)\s*", " ", name).strip()]
    al += re.findall(r"\(([^)]*)\)", name)
    lvl = {"district-commission": ("DCDRC", "District Forum"), "state-commission": ("SCDRC",),
           "national-commission": ("NCDRC",), "ccpa-complaint": ("CCPA", "Central Authority")}.get(n["id"], ())
    if n.get("forum_type") == "consumer_commission":
        lvl = (*lvl, "Consumer Commission", "Consumer Disputes Redressal Commission")
    return tuple(a for a in (*al, *lvl) if a and len(a) < 80)


def source_from_kg_node(n: dict, kg=None) -> Source:  # noqa: ANN001
    prov = n.get("provenance") or {}
    t, url = n["type"], prov.get("source_url", "")
    if t == "Statute":
        return Source("statute", n["id"], n["name"], text=prov.get("quote", ""), source_url=url,
                      aliases=tuple(a for a in (n.get("short_name"),) if a), year=n.get("year"))
    if t == "Provision":
        statute = kg.nodes.get(n["statute_id"], {}) if kg is not None else {}
        short = statute.get("short_name") or statute.get("name", "")
        return Source("provision", n["id"], f"{n['ref']} of the {statute.get('name', short)}".strip(),
                      text="\n".join(x for x in (prov.get("quote", ""), n.get("plain_english", ""), n.get("title", "")) if x),
                      source_url=url, statute_id=n["statute_id"], ref=n["ref"], quote=prov.get("quote"))
    if t == "Forum":
        return Source("forum", n["id"], re.sub(r"\s*\(.*?\)\s*", " ", n["name"]).strip(),
                      text="\n".join(x for x in (prov.get("quote", ""), n.get("how_to_file", ""), n.get("cost_note", "")) if x),
                      source_url=n.get("link") or url, aliases=(n["name"], *_forum_aliases(n)))
    if t == "Regulator":
        return Source("regulator", n["id"], n["name"], text=prov.get("quote", ""), source_url=n.get("site_url") or url,
                      aliases=(n["id"], "Central Authority") if n["id"] == "CCPA" else (n["id"],))
    if t == "Deadline":
        return Source("deadline", n["id"], n.get("description") or n["id"],
                      text="\n".join(x for x in (prov.get("quote", ""), n.get("description") or "", str(n.get("period") or "")) if x),
                      source_url=url)
    if t == "DarkPattern":
        return Source("dark_pattern", n["id"], n["name"], text="\n".join(x for x in (prov.get("quote", ""), n.get("definition", "")) if x),
                      source_url=url, aliases=(n["name"],))
    return Source(t.lower(), n["id"], n.get("name") or n.get("title") or n["id"],
                  text="\n".join(x for x in (prov.get("quote", ""), n.get("plain_english", "")) if x), source_url=url)


def source_from_clause(clause_id: str, text: str, label: str | None = None) -> Source:
    return Source("clause", clause_id, label or f"clause {clause_id}", text=text, quote=text[:300])


def source_from_case(case_id: str, meta: dict, text: str) -> Source:
    title = meta.get("title", case_id)
    aliases = [title, re.sub(r"^\s*In\s+(?:the\s+)?matter\s+of\s*:?\s*", "", title, flags=re.I)]
    aliases += [a for a in (meta.get("citation"), meta.get("case_number")) if a]
    parties = meta.get("parties") or {}
    aliases += list(parties.get("respondent") or []) + list(parties.get("complainant") or [])
    return Source("case", case_id, title, text=text, source_url=meta.get("source_url", ""),
                  aliases=tuple(dict.fromkeys(a for a in aliases if a)))


def allow_list(kg=None, kg_ids: Iterable[str] = (), clauses: Iterable[dict] = (), cases: dict[str, dict] | None = None,  # noqa: ANN001
               case_ids: Iterable[str] = ()) -> AllowList:
    """Per-request allow-list: document clauses + the KG node ids and case ids that were put in the prompt.
    A provision brings in its statute's name (so "the Consumer Protection Act, 2019" may be named next to it)."""
    srcs: list[Source] = [source_from_clause(c["clause_id"], c["text"], c.get("label")) for c in clauses]
    ids = list(dict.fromkeys(kg_ids))
    if kg is not None:
        for i in list(ids):
            n = kg.nodes.get(i)
            if n is not None and n["type"] == "Provision" and n["statute_id"] not in ids:
                ids.append(n["statute_id"])
        srcs += [source_from_kg_node(kg.nodes[i], kg) for i in ids if i in kg.nodes]
    for cid in case_ids:
        if cases and cid in cases:
            meta = cases[cid]["meta"]
            srcs.append(source_from_case(cid, meta, cases[cid]["text"]))
            if meta.get("forum"):  # the body that decided an allowed case may be named with it
                ccpa = "central consumer protection authority" in meta["forum"].lower()
                srcs.append(Source("regulator", f"{cid}#forum", meta["forum"],
                                   aliases=("CCPA", "Central Authority") if ccpa else ()))
    return AllowList.of(srcs)


def known_list(kg=None, cases: dict[str, dict] | None = None) -> AllowList:  # noqa: ANN001
    """Everything we hold (KG + case library), for labelling failures only."""
    ids = list(kg.nodes) if kg is not None else []
    ids = [i for i in ids if kg.nodes[i]["type"] in ("Statute", "Provision", "Forum", "Regulator", "Deadline", "DarkPattern", "Remedy")]
    return allow_list(kg, ids, (), cases, list(cases or {}))
