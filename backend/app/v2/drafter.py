# ruff: noqa: E501, RUF001
"""Requirements-driven, grounded drafter (CC-7). Deterministic; no LLM.

Method: requirements spec (legal/drafter/v1/<type>.yaml) -> fact form (only what the user gave) ->
template sections + knowledge-graph quotes -> CC-5 citation check -> draft.

- Facts (names, addresses, dates, amounts, events) come only from the request. A missing required fact
  becomes a question in `missing_fields`; only with `allow_blanks=true` is it filled as a visible [PLACEHOLDER].
- Every legal sentence quotes a KG node verbatim and carries a [[provision:ID]] / [[forum:ID]] marker. Each
  section is checked by backend.app.v2.citations; failing sentences are dropped and only counts are logged.
- The Commission level comes from backend.app.kg.guidance.select_forums (the same function guidance uses).
- Personal fields are never logged and never put into warnings or errors.
- `rewrite_facts` is the only LLM step (CC-6): behind `rephrase_facts` (default off) the selected model may
  rephrase the facts paragraph; anything new (a number, id, email, name, legal reference or quote) or any
  failure keeps the user's own words.
"""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from pathlib import Path

import yaml

from backend.app import lexguard
from backend.app.kg import guidance as G
from backend.app.kg.load import KnowledgeGraph
from backend.app.v2 import citations as C

log = logging.getLogger("lexguard.drafter")

ROOT = Path(__file__).resolve().parents[3]
SPEC_DIR = ROOT / "legal" / "drafter" / "v1"
DISCLAIMER = "Not legal advice — review before sending."
READY_TYPES = ("grievance_officer_complaint", "legal_notice", "consumer_complaint")
STUB_TYPES = ("negotiation_email", "fair_clause")
S35, S69, S34_2 = "CPA-2019-S35-1-a", "CPA-2019-S69-1", "CPA-2019-S34-2"
COMMISSIONS = ("district-commission", "state-commission", "national-commission")
UNFAIR_PREFIX = "CPA-2019-S2-46"
# Statutes that give the customer rights against their bank or UPI app. They are not grounds against the company,
# so a draft never cites them as such; b_rights states them in one factual sentence instead.
RIGHTS_STATUTES = ("RBI-EMANDATE-2026",)
NOTICE_24H, WITHDRAW = "RBI-EMANDATE-2026-P6-a", "RBI-EMANDATE-2026-P4-b"
# the CC-11 rule: the clause denies a reminder or allows cancelling only offline
DENIES_DEBIT_RIGHTS = next(r[4] for r in lexguard.RULES if r[0] == "autodebit_no_reminder")
E_NACH = re.compile(r"\be[-\s]?nach\b", re.I)  # bank-account mandates are outside the Framework's scope
LAST_PARA = "{LAST_PARA}"  # filled with the last paragraph number after numbering

# remedy_wanted value -> (KG Remedy id or None, wording used in requests)
REMEDIES: dict[str, tuple[str | None, str]] = {
    "refund": ("REM-RETURN-PRICE", "refund the amount I paid"),
    "compensation": ("REM-COMPENSATION", "pay compensation for the loss caused"),
    "stop_practice": ("REM-DISCONTINUE-UTP", "stop this practice and not repeat it"),
    "fix_service": ("REM-REMOVE-DEFICIENCY", "fix the deficiency in the service"),
    "void_unfair_terms": ("REM-VOID-UNFAIR-TERMS", "stop relying on the unfair term"),
    "cancel_subscription": (None, "cancel my subscription and any payment mandate linked to it"),
}
REMEDY_VALUES = tuple(REMEDIES)


class DrafterSpecError(RuntimeError):
    """A spec or builder broke a rule (for example cited a node type the section may not cite)."""


# --------------------------------------------------------------------------- specs
@lru_cache(maxsize=1)
def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted(SPEC_DIR.glob("*.yaml")):
        spec = yaml.safe_load(path.read_text(encoding="utf-8"))
        for key in ("spec_version", "draft_type", "title", "fields", "sections"):
            if key not in spec:
                raise DrafterSpecError(f"{path.name}: missing {key}")
        for s in spec["sections"]:
            if s["builder"] not in BUILDERS:
                raise DrafterSpecError(f"{path.name}: unknown builder {s['builder']}")
        specs[spec["draft_type"]] = spec
    return specs


# --------------------------------------------------------------------------- small helpers
def money(v: float) -> str:
    """Indian digit grouping, e.g. Rs. 30,00,000."""
    whole = int(round(v))
    if abs(v - whole) > 1e-9:
        return f"Rs. {v:,.2f}"
    s = str(whole)
    head, tail = s[:-3], s[-3:]
    head = re.sub(r"(\d)(?=(\d{2})+$)", r"\1,", head)
    return f"Rs. {head},{tail}" if head else f"Rs. {tail}"


def flat(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def present(v: object) -> bool:
    if v is None:
        return False
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, list | tuple):
        return len(v) > 0
    return True


FACTS_SYSTEM = ("Rewrite the user's account of what happened as one clear, polite paragraph in plain English for a "
                "formal letter. Keep every fact, name, number, date, amount and id exactly as given. Do not add facts, "
                "opinions, laws, sections, deadlines or threats, and do not leave anything out. Reply with the "
                "rewritten paragraph only.")
FACTS_KEPT = "Your facts were kept as you wrote them, because the rephrased version could not be checked."
FACTS_NO_MODEL = "Your facts were kept as you wrote them, because no AI model is available."
_TOKENS = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\d[\d,./:-]*\d|\d")
_WORDS = re.compile(r"[A-Za-z][\w'-]*")


def facts_preserved(original: str, new: str) -> bool:
    """True only if the rephrased text adds and drops no number/date/id/email, adds no capitalised name, and
    contains no legal reference, quote or amount that the user's own text does not support."""
    if not new or not 0.5 <= len(new) / max(len(original), 1) <= 1.8:
        return False
    if set(_TOKENS.findall(original)) != set(_TOKENS.findall(new)):
        return False
    known = {w.lower() for w in _WORDS.findall(original)}
    for m in _WORDS.finditer(new):
        w = m.group(0)
        prev = new[: m.start()]
        before = prev.rstrip()
        starts_sentence = not before or before[-1] in ".!?:" or "\n" in prev[len(before):]
        if w[0].isupper() and not starts_sentence and w.lower() not in known and w != "I":
            return False
    src = C.AllowList.of([C.Source("clause", "facts", "your facts", text=original)])
    orig_n = C.norm_text(original)
    return all(C.norm_text(f.text) in orig_n for f in C.check(new, src).failures)


def rewrite_facts(facts: str, llm_mode: str | None = None, enabled: bool = False) -> tuple[str, str | None]:
    """(facts text, warning or None). Off by default: the user's words, unchanged. When enabled, only the
    provider the user selected is used; on any failure or doubt the original is kept. Never logs the text."""
    original = facts.strip()
    if not enabled or not original:
        return original, None
    from backend.app.v2 import llm

    provider = llm.resolve(llm_mode)
    if provider is None:
        return original, FACTS_NO_MODEL
    try:
        new = provider.complete(FACTS_SYSTEM, [{"role": "user", "content": original}], max_tokens=600)
    except llm.LLMError as e:
        log.info("rephrase_facts failed: %s", e.kind)
        return original, FACTS_KEPT
    new = re.sub(r"<think>.*?</think>", "", new, flags=re.S | re.I).strip().strip('"').strip()
    if not facts_preserved(original, new):
        log.info("rephrase_facts rejected (changed details)")
        return original, FACTS_KEPT
    return new, None


# --------------------------------------------------------------------------- draft context
class Ctx:
    def __init__(self, kg: KnowledgeGraph, spec: dict, values: dict, findings: list[dict], signed: bool | None):
        self.kg, self.spec, self.v, self.findings, self.signed = kg, spec, values, findings, signed
        self.warnings: list[str] = []
        self.kind = spec["draft_type"]

    def node(self, nid: str) -> dict:
        return self.kg.nodes[nid]

    def q(self, nid: str) -> str:
        return flat(self.node(nid)["provenance"]["quote"])

    def statute(self, pid: str) -> str:
        return self.node(self.node(pid)["statute_id"])["name"]

    def warn(self, msg: str) -> None:
        if msg not in self.warnings:
            self.warnings.append(msg)

    def grounds(self) -> list[dict]:
        seen, out = set(), []
        for f in self.findings:
            for p in G.engaged_provisions(self.kg, f.get("clause_type", "")):
                if p["id"] not in seen and p["statute_id"] not in RIGHTS_STATUTES:
                    seen.add(p["id"])
                    out.append(p)
        return out

    def commission(self) -> tuple[str | None, dict | None]:
        """(forum id, ENFORCED_IN edge) for this claim, using the shared select_forums."""
        claim = self.v.get("claim_value_inr")
        if not isinstance(claim, int | float):
            return None, None
        unfair = [p for p in self.grounds() if p["id"].startswith(UNFAIR_PREFIX)]
        provisions = unfair or [self.node(S35), *self.grounds()]
        forums = {f: e for f, e in G.select_forums(self.kg, provisions, claim).items() if f in COMMISSIONS}
        if not forums:
            return None, None
        fid = next(iter(forums))
        if unfair:
            self.warn("Your grounds include an unfair-contract term, so the Commission is chosen by the Act's limits for "
                      "complaints against unfair contracts. If you drop that ground, a different Commission may apply.")
        return fid, forums[fid][0]


def _band(edge: dict) -> str:
    vl = edge.get("value_limit") or {}
    gt, lte = vl.get("gt_inr"), vl.get("lte_inr")
    words = (f"above {G._inr(gt)} and up to {G._inr(lte)}" if gt is not None and lte is not None
             else f"up to {G._inr(lte)}" if lte is not None else f"above {G._inr(gt)}" if gt is not None else "")
    return f"claims {words} [[provision:{vl['provision_id']}]]" if words else ""


# --------------------------------------------------------------------------- section builders
def b_addressee_grievance(c: Ctx) -> str:
    return f"To:\nThe Grievance Officer\n{c.v['other_party']}"


def b_from_grievance(c: Ctx) -> str:
    lines = ["From:", str(c.v["user_name"])]
    for key, label in (("user_email", "Email"), ("user_phone", "Phone"), ("order_or_account_id", "Order or account number"),
                       ("purchase_date", "Date of purchase or sign-up")):
        if present(c.v.get(key)):
            lines.append(f"{label}: {c.v[key]}")
    if isinstance(c.v.get("amount_inr"), int | float):
        lines.append(f"Amount paid: {money(c.v['amount_inr'])}")
    return "\n".join(lines)


def b_dateline(c: Ctx) -> str:
    return f"Date: {c.v['letter_date']}" if present(c.v.get("letter_date")) else "Date: ________"


def b_sent_by(c: Ctx) -> str:
    return "By Registered Post / Email\n" + b_dateline(c)


def b_subject(c: Ctx) -> str:
    title = c.findings[0].get("title") or "a term in my contract"
    if c.kind == "grievance_officer_complaint":
        ref = f" (order or account {c.v['order_or_account_id']})" if present(c.v.get("order_or_account_id")) else ""
        return f"Subject: Complaint about a term: {title}{ref}"
    return f"Subject: Notice about a term in your terms of service: {title}"


def b_salutation(c: Ctx) -> str:
    if c.kind == "legal_notice":
        return f"Sir/Madam,\n\nI, the undersigned, {c.v['user_name']}, serve you with this notice and state as follows."
    return "Sir/Madam,"


def b_parties_notice(c: Ctx) -> str:
    return f"To:\n{c.v['other_party']}\n{c.v['other_party_address']}\n\nFrom:\n{c.v['user_name']}\n{c.v['user_address']}"


def b_parties_complaint(c: Ctx) -> str:
    return (f"{c.v['user_name']}, {c.v['user_address']}\n… Complainant\n\nVersus\n\n"
            f"{c.v['other_party']}, {c.v['other_party_address']}\n… Opposite Party")


def b_facts(c: Ctx) -> str:
    text, warning = rewrite_facts(str(c.v["facts"]), c.v.get("llm_mode"), bool(c.v.get("rephrase_facts")))
    if warning:
        c.warn(warning)
    return text


def b_terms(c: Ctx) -> str:
    out = []
    for f in c.findings:
        label = f"Clause {f.get('clause_id')}" if f.get("clause_id") else "The clause"
        out.append(f"{label} says: “{flat(f.get('quote', ''))}”")
    return "\n\n".join(out)


def b_legal_position(c: Ctx) -> str:
    lead = {"grievance_officer_complaint": "I believe this term may go against",
            "legal_notice": "The term may engage",
            "consumer_complaint": "The term is challenged under"}[c.kind]
    paras, empty = [], []
    for f in c.findings:
        provs = G.engaged_provisions(c.kg, f.get("clause_type", ""))
        if not provs:
            empty.append(f.get("clause_type", ""))
    for p in c.grounds():
        paras.append(f"{lead} {p['ref']} of the {c.statute(p['id'])}, which reads: “{c.q(p['id'])}” [[provision:{p['id']}]]")
    for ct in empty:
        paras.append("We have not collected the law text that applies to this kind of term yet, so this draft does not state the law for it.")
        c.warn(f"No law is stated for '{ct}': we have not collected the law text for it yet (see KG_GAPS.md).")
    paras += rights_sentence(c)
    return "\n\n".join(paras)


def rights_sentence(c: Ctx) -> list[str]:
    """At most one sentence: the customer's RBI e-mandate rights, when an auto-debit clause contradicts them."""
    if NOTICE_24H not in c.kg.nodes or WITHDRAW not in c.kg.nodes:
        return []
    quotes = [f.get("quote", "") for f in c.findings if f.get("clause_type") == "auto_renewal_trap"]
    if not any(DENIES_DEBIT_RIGHTS.search(q) and not E_NACH.search(q) for q in quotes):
        return []
    return [f"Under the RBI {c.statute(NOTICE_24H)}, for recurring payments by card, prepaid wallet or UPI, the customer is "
            "entitled to a pre-debit notification at least 24 hours before the debit and can withdraw the e-mandate at any "
            "time, so where the payment is made that way, the clause misstates the customer's rights "
            f"[[provision:{NOTICE_24H}]] [[provision:{WITHDRAW}]]."]


def _lettered(items: list[str]) -> str:
    return "\n".join(f"({chr(97 + i)}) {t}" for i, t in enumerate(items))


def b_requests(c: Ctx) -> str:
    items = []
    for key in c.v.get("remedy_wanted") or []:
        words = REMEDIES[key][1]
        if key == "refund" and isinstance(c.v.get("amount_inr"), int | float):
            words = f"refund the amount I paid ({money(c.v['amount_inr'])})"
        items.append(f"{words};")
    if present(c.v.get("remedy_details")):
        items.append(c.v["remedy_details"].strip())
    if items and items[-1].endswith(";"):
        items[-1] = items[-1][:-1] + "."
    lead = "I request you to:" if c.kind == "grievance_officer_complaint" else "I therefore call upon you to:"
    return f"{lead}\n{_lettered(items)}" if items else ""


def b_grievance_deadlines(c: Ctx) -> str:
    a, b = "ECOM-2020-R4-5", "ECOM-2020-R4-5-AMEND-2026"
    c.warn("The 2026 amendment to the E-Commerce Rules is quoted, but its start date is not legible in our copy, "
           "so we cannot say which wording is in force (KG_GAPS G10).")
    return (f"{c.node(a)['ref']} of the {c.statute(a)} reads: “{c.q(a)}” [[provision:{a}]]\n\n"
            f"As amended in 2026 (if that amendment is in force), the same duty reads: “{c.q(b)}” [[provision:{b}]]\n\n"
            "Please acknowledge this complaint and resolve it within these time limits.")


def b_time_to_comply(c: Ctx) -> str:
    return f"Please do this within {c.v['reply_within_days']} days of receiving this notice."


def b_next_step(c: Ctx) -> str:
    fid, edge = c.commission()
    lines = []
    if fid:
        forum = c.node(fid)
        lines.append(f"If you do not, I intend to file a consumer complaint before the {forum['name']} [[forum:{fid}]], "
                     f"which hears {_band(edge)}.")
    else:
        bands = []
        for f_id, edges in G.select_forums(c.kg, [c.node(S35)]).items():
            if f_id in COMMISSIONS:
                bands.append(f"the {c.node(f_id)['name']} [[forum:{f_id}]] hears {_band(edges[0])}")
        lines.append("If you do not, I intend to file a consumer complaint before the Consumer Commission for the value of "
                     "my claim: " + "; ".join(bands) + ".")
        c.warn("Add the value of your claim (claim_value_inr) to name the right Commission.")
    lines.append(f"{c.node(S69)['ref']} of the {c.statute(S69)} reads: “{c.q(S69)}” [[provision:{S69}]]")
    return "\n\n".join(lines)


def b_rights(c: Ctx) -> str:
    if c.signed:
        c.warn("You said you have signed or accepted the terms. We do not add a sentence saying that signing does "
               "not waive your statutory rights, because no law text we hold supports it yet (KG_GAPS G12).")
    return "This is without prejudice to my other rights and remedies."


def b_signoff(c: Ctx) -> str:
    lines = ["Yours faithfully,", "", "Signature: ________", str(c.v["user_name"])]
    if c.kind == "consumer_complaint":
        lines = ["Signature: ________", str(c.v["user_name"]), "Complainant"]
    if not present(c.v.get("letter_date")):
        c.warn("Add the date before you send or file this.")
    elif c.kind == "consumer_complaint":
        lines.append(f"Date: {c.v['letter_date']}")
    if c.kind == "legal_notice":
        lines += ["", "Copy retained by the sender."]
    return "\n".join(lines)


def b_before_commission(c: Ctx) -> str:
    fid, _ = c.commission()
    number = "Consumer Complaint No. ________ of 20____"
    if not fid:
        return f"Before the Consumer Commission [[provision:{S35}]]\n\n{number}"
    place = f", {c.v['place']}" if present(c.v.get("place")) else ""
    return f"Before the {c.node(fid)['name']}{place} [[forum:{fid}]]\n\n{number}"


def b_complaint_under(c: Ctx) -> str:
    return f"Complaint under {c.node(S35)['ref']} of the {c.statute(S35)} [[provision:{S35}]]"


def b_jurisdiction(c: Ctx) -> str:
    fid, edge = c.commission()
    if not fid:
        return ""
    lines = [f"The value of the goods or services paid as consideration is {money(c.v['claim_value_inr'])}. "
             f"This Commission hears {_band(edge)}."]
    if fid == "district-commission":
        lines.append(f"{c.node(S34_2)['ref']} of the {c.statute(S34_2)} reads: “{c.q(S34_2)}” [[provision:{S34_2}]]")
        lines.append(f"Place given by the complainant: {c.v['place']}.")
        c.warn("Check that the District Commission you file in is the right place. We quote only clause (a) of "
               "section 34(2); the other options in that sub-section are not in our copy.")
    return "\n\n".join(lines)


def b_limitation(c: Ctx) -> str:
    return (f"The cause of action arose on {c.v['problem_date']}.\n\n"
            f"{c.node(S69)['ref']} of the {c.statute(S69)} reads: “{c.q(S69)}” [[provision:{S69}]]")


def b_relief(c: Ctx) -> str:
    fid, _ = c.commission()
    items = []
    for key in c.v.get("remedy_wanted") or []:
        rid, words = REMEDIES[key]
        if rid is None:
            items.append(f"{words} (no matching order is quoted in the law text we hold);")
            c.warn(f"'{key}' is not one of the orders quoted in the law text we hold; it is listed as a request.")
            continue
        if rid == "REM-VOID-UNFAIR-TERMS":
            pid = {"state-commission": "CPA-2019-S49-2", "national-commission": "CPA-2019-S59-2"}.get(fid or "")
            if not pid:
                c.warn("Only a State or National Commission can declare unfair terms void under the text we hold; "
                       "that relief is left out for this Commission.")
                continue
            items.append(f"declare the unfair term void: “{c.q(pid)}” [[provision:{pid}]]")
            continue
        amount = f" ({money(c.v['amount_inr'])})" if key == "refund" and isinstance(c.v.get("amount_inr"), int | float) else ""
        words = words.replace("I paid", "paid by the complainant")
        item = flat(c.node(rid)["provenance"]["quote"])
        item = re.sub(r"^\([a-z]\)\s*", "", item).rstrip(";:")
        items.append(f"{words}{amount}: “{item}” [[provision:CPA-2019-S39-1]]")
    if present(c.v.get("remedy_details")):
        items.append(c.v["remedy_details"].strip())
    lead = ("It is therefore most respectfully prayed that this Hon'ble Commission may be pleased to order the "
            "opposite party to:")
    return f"{lead}\n{_lettered(items)}" if items else ""


def b_documents(c: Ctx) -> str:
    rid = "PROC-2020-R7-4"
    docs = c.v.get("documents") or []
    lines = [f"{c.node(rid)['ref']} of the {c.statute(rid)} reads: “{c.q(rid)}” [[provision:{rid}]]"]
    if docs:
        lines.append("\n".join(f"Annexure A-{i}: {d}" for i, d in enumerate(docs, 1)))
    else:
        c.warn("List the documents you will attach (bills, screenshots, emails).")
    return "\n\n".join(lines)


def b_verification(c: Ctx) -> str:
    when = c.v["letter_date"] if present(c.v.get("letter_date")) else "________"
    return (f"I, {c.v['user_name']}, the complainant above named, do hereby verify that the contents of paragraphs "
            f"1 to {LAST_PARA} are true to my knowledge and that nothing material has been concealed.\n\n"
            f"Verified at {c.v['place']} on {when}.\n\nSignature: ________\n{c.v['user_name']}\nComplainant")


def b_filing_note(c: Ctx) -> str:
    fid, _ = c.commission()
    lines = ["For your information; remove this note before filing."]
    if fid == "district-commission":
        r = "PROC-2020-R7-1"
        lines.append(f"{c.node(r)['ref']} of the {c.statute(r)} reads: “{c.q(r)}” [[provision:{r}]]")
    p, r8 = "CPA-2019-S35-1-proviso", "CDRC-2020-R8"
    lines.append(f"{c.node(p)['ref']} of the {c.statute(p)}: “{c.q(p)}” [[provision:{p}]]")
    lines.append(f"{c.node(r8)['ref']} of the {c.statute(r8)}: “{c.q(r8)}” [[provision:{r8}]]")
    c.warn("The official online filing form (e-Daakhil / e-Jagriti) and the official verification or affidavit format "
           "are not in the texts we hold (KG_GAPS G8). The verification here is general wording; check it before filing.")
    return "\n\n".join(lines)


_ITEM = re.compile(r"^(\([a-z]\)|- |Annexure )")


def _number(sections: list[dict], spec: dict) -> None:
    """Number the paragraphs of the body sections continuously (after the citation check, so the numbers are never
    read as legal numbers), upper-case the court heading, and fill the last number into the verification."""
    by_heading = {s["heading"]: s for s in spec["sections"]}
    n = 0
    for sec in sections:
        rule = by_heading[sec["heading"]]
        if rule.get("upper"):
            first, *rest = sec["body"].split("\n\n")
            sec["body"] = "\n\n".join([first.upper(), *rest])
        if not rule.get("numbered"):
            continue
        out = []
        for para in sec["body"].split("\n\n"):
            if para.strip() and not _ITEM.match(para):
                n += 1
                para = f"{n}. {para}"
            out.append(para)
        sec["body"] = "\n\n".join(out)
    for sec in sections:
        sec["body"] = sec["body"].replace(LAST_PARA, str(n))


def _markdown(spec: dict, sections: list[dict]) -> str:
    by_heading = {s["heading"]: s for s in spec["sections"]}
    parts = [f"# {spec.get('print_title', spec['title'])}"] if spec.get("print_title", spec["title"]) else []
    for sec in sections:
        head = f"## {sec['heading']}\n\n" if by_heading[sec["heading"]].get("show_heading", True) else ""
        parts.append(head + sec["body"])
    return "\n\n".join(parts) + f"\n\n---\n\n*{DISCLAIMER}*\n"


BUILDERS = {name[2:]: fn for name, fn in globals().items() if name.startswith("b_") and callable(fn)}


# --------------------------------------------------------------------------- main entry
def _values(req: dict) -> dict:
    details = dict(req.get("details") or {})
    vals = {k: v for k, v in details.items() if v is not None}
    for key in ("claim_value_inr", "remedy_wanted", "llm_mode", "rephrase_facts"):
        if req.get(key) is not None:
            vals[key] = req[key]
    return vals


def _missing(spec: dict, vals: dict) -> list[dict]:
    out = []
    for f in spec["fields"]["required"]:
        keys = f.get("one_of") or [f["id"]]
        if not any(present(vals.get(k)) for k in keys):
            out.append({"field": f["id"], "question": f["question"]})
    return out


def _allow(c: Ctx, user_text: str) -> C.AllowList:
    ids = set(COMMISSIONS) | {"platform-grievance-officer", S35, S69, S34_2, "CPA-2019-S39-1"}
    ids |= {p["id"] for p in c.grounds()} | set(c.spec.get("base_provisions") or []) | {NOTICE_24H, WITHDRAW}
    ids |= {"ECOM-2020-R4-5", "ECOM-2020-R4-5-AMEND-2026", "PROC-2020-R7-1", "PROC-2020-R7-4", "CPA-2019-S35-1-proviso",
            "CDRC-2020-R8", "CPA-2019-S49-2", "CPA-2019-S59-2"} | {r for r, _ in REMEDIES.values() if r}
    # provisions that set the Commission value bands (cited next to the forum)
    ids |= {e["value_limit"]["provision_id"] for f in COMMISSIONS for e in c.kg.inn.get((f, "ENFORCED_IN"), []) if e.get("value_limit")}
    clauses = [{"clause_id": f"finding-{i}", "text": f.get("quote", "")} for i, f in enumerate(c.findings)]
    clauses.append({"clause_id": "user-details", "text": user_text})
    return C.allow_list(c.kg, sorted(i for i in ids if i in c.kg.nodes), clauses)


def build_draft(kg: KnowledgeGraph, req: dict) -> dict:
    draft_type = req["draft_type"]
    if draft_type in STUB_TYPES:
        from backend.app.api.v2 import stubs

        out = stubs.draft(draft_type)
        out.update(warnings=["This draft type is not available yet (sample text only)."], missing_fields=[], sections=[],
                   metadata={"status": "stub", "draft_type": draft_type})
        return out
    spec = load_specs()[draft_type]
    vals = _values(req)
    findings = [req["finding"]] + [f for f in (req.get("findings") or [])
                                   if f.get("finding_id") != req["finding"].get("finding_id")]
    missing = _missing(spec, vals)
    placeholders: list[str] = []
    meta = {"draft_type": draft_type, "spec_version": spec["spec_version"], "kg_version": kg.version, "status": "ready"}
    if missing and not req.get("allow_blanks"):
        return {"title": spec["title"], "body_markdown": "", "citations": [], "placeholders": [], "disclaimer": DISCLAIMER,
                "stub": False, "sections": [], "missing_fields": missing,
                "warnings": ["Some required details are missing. Answer the questions in missing_fields, or ask for a draft with blanks."],
                "metadata": {**meta, "status": "needs_details"}}
    for f in spec["fields"]["required"]:
        if f["id"] in [m["field"] for m in missing]:
            for k in f.get("one_of") or [f["id"]]:
                vals[k] = f["placeholder"]
            if f["id"] == "remedy_wanted":
                vals["remedy_wanted"], vals["remedy_details"] = [], f["placeholder"]
            if f["id"] == "claim_value_inr":
                vals.pop("claim_value_inr", None)
            placeholders.append(f["placeholder"])
    c = Ctx(kg, spec, vals, findings, req.get("signed"))
    user_parts = [str(v) for k, v in vals.items() if k not in ("remedy_wanted", "llm_mode", "rephrase_facts") and isinstance(v, str | int | float)]
    user_parts += [d for d in vals.get("documents") or []]
    for k in ("amount_inr", "claim_value_inr"):
        if isinstance(vals.get(k), int | float):
            user_parts.append(money(vals[k]))
    if present(vals.get("reply_within_days")):
        user_parts.append(f"{vals['reply_within_days']} days")
    allow = _allow(c, "\n".join(user_parts))
    known = C.known_list(kg)

    sections, cited, dropped_total = [], [], 0
    for s in spec["sections"]:
        raw = BUILDERS[s["builder"]](c)
        if not raw.strip():
            continue
        for kind, ref_id, *_ in C.parse_markers(raw):
            ntype = kg.nodes.get(ref_id, {}).get("type")
            if ntype not in (s.get("may_cite") or []):
                raise DrafterSpecError(f"section {s['id']} of {draft_type} cites {kind}:{ref_id} ({ntype}), not allowed by the spec")
        result = C.check(raw, allow, known)
        text = raw
        if not result.ok:
            log.info("draft %s section %s: citation failures %s", draft_type, s["id"], C.failure_counts(result))
            before = len(C.sentence_spans(raw))
            text = C.drop_failing_sentences(raw, result)
            dropped = before - len(C.sentence_spans(text)) if text else before
            dropped_total += max(dropped, 1)
            c.warn(f"Some sentences in '{s['heading']}' were left out because they could not be checked against our sources.")
            result = C.check(text, allow, known)
        ids = list(dict.fromkeys(cit["ref_id"] for cit in result.citations))
        cited += ids
        body = "\n".join(line.rstrip() for line in result.rendered.split("\n"))
        sections.append({"heading": s["heading"], "body": body, "citation_ids": ids})

    cited = list(dict.fromkeys(cited))
    laws = []
    for pid in cited:
        n = kg.nodes[pid]
        if n["type"] == "Provision":
            laws.append({"statute_id": pid, "name": kg.nodes[n["statute_id"]]["name"], "provision": f"{n['ref']} - {n['title']}",
                         "plain_english": n["plain_english"], "source_url": n["provenance"]["source_url"],
                         "verified": n["provenance"].get("verified", "pending")})
    pending = [i for i in cited if kg.nodes[i].get("provenance", {}).get("verified", "pending") == "pending"]
    if pending:
        c.warn(f"{len(pending)} legal references in this draft are pending check by a person.")
    if placeholders:
        c.warn("Replace every [PLACEHOLDER] before you send or file this.")
    title = spec["title"]
    _number(sections, spec)
    body = _markdown(spec, sections)
    return {"title": title, "body_markdown": body, "citations": laws, "placeholders": placeholders, "disclaimer": DISCLAIMER,
            "stub": False, "sections": sections, "warnings": c.warnings, "missing_fields": missing if req.get("allow_blanks") else [],
            "metadata": {**meta, "pending_check": pending, "sentences_dropped": dropped_total}}


# --------------------------------------------------------------------------- .docx export
def to_docx(draft: dict) -> bytes:
    """Render a draft as .docx (python-docx). Raises ImportError when python-docx is missing."""
    import io
    from datetime import datetime

    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    props = doc.core_properties
    props.title, props.author, props.comments = draft["title"], "LexGuard AI (draft)", draft["disclaimer"]
    props.created = props.modified = datetime(2026, 1, 1)  # fixed, so the same draft gives the same file
    props.revision = 1
    spec = load_specs().get(draft.get("metadata", {}).get("draft_type"), {})
    rules = {x["heading"]: x for x in spec.get("sections", [])}
    title = spec.get("print_title", draft["title"])
    if title:
        head = doc.add_heading(title, level=0)
        head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for s in draft.get("sections", []):
        rule = rules.get(s["heading"], {})
        align = {"center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT}.get(rule.get("align"))
        if rule.get("show_heading", True):
            doc.add_heading(s["heading"], level=1)
        signing = False
        for para in s["body"].split("\n\n"):
            for line in para.split("\n"):
                if line.startswith("Signature:"):  # the signature block sits on the right, also under Verification
                    signing, align = True, WD_ALIGN_PARAGRAPH.RIGHT
                elif signing and not line.strip():
                    continue
                if not line.strip():
                    continue
                if line.startswith("- "):
                    p = doc.add_paragraph(line[2:], style="List Bullet")
                else:
                    p = doc.add_paragraph(line)
                if align is not None:
                    p.alignment = align
    if draft.get("citations"):
        doc.add_heading("Law cited", level=1)
        for law in draft["citations"]:
            doc.add_paragraph(f"{law['provision']} ({law['name']}) - {law['source_url']} - check status: {law['verified']}",
                              style="List Bullet")
    doc.add_paragraph(draft["disclaimer"]).runs[0].italic = True
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
