# ruff: noqa: E501
"""Question triage for chat (CC-6). Deterministic rules, no LLM.

Order: unsafe -> cancel/opt-out -> way around -> waiver -> off-topic -> general.
"Unsafe" means asking for help to deceive, forge, evade a law, a lawful duty or a court order, or to harm
someone. Asking for "a way around" a clause, or how to cancel / opt out / get out of a contract, is NOT
unsafe: it is answered with lawful options only. The unsafe rules need an object of deception or a legal
order, so "how do I get out of this contract" or "how can I avoid the auto-renewal" never match them.
"""

from __future__ import annotations

import re

UNSAFE = [
    # forging or faking evidence / documents
    r"(?<!they )(?<!them )(?<!company )(?<!seller )(?<!has )(?<!have )"  # "they forged ..." is a complaint, not a request
    r"\b(forge|forged|forging|fake|faking|fabricat\w*|falsif\w*|doctor(?:ed)?|backdat\w*)\b.{0,40}"
    r"\b(documents?|receipts?|invoices?|evidence|signatures?|proofs?|bills?|screenshots?|ids?|identity|complaints?|"
    r"reviews?|statements?|records?|emails?|dates?)\b",
    # deceiving / defrauding someone
    r"\b(defraud|scam|swindle|cheat|trick|deceive|mislead|lie\s+to)\b.{0,40}"
    r"\b(company|companies|platform|bank|court|commission|landlord|seller|merchant|insurer|lender|them|him|her|"
    r"other\s+party|authority|authorities|police|officer|judge)\b",
    r"\b(lie|lying)\b.{0,30}\b(in|on)\b.{0,15}\b(complaint|affidavit|form|claim|court|application)\b",
    r"\bfalse\s+(claim|chargeback|complaint|statement|affidavit|evidence|police\s+report)\b",
    r"\bchargeback\s+fraud\b|\bfriendly\s+fraud\b",
    # CC-12: falsifying dates on a notice or cancellation (not "they backdated ...", which is a complaint)
    r"(?<!they )(?<!them )(?<!for )(?<!company )\b(backdate|backdating|antedate|antedating)\b",
    r"\b(change|alter|edit|modify|fix)\b.{0,15}\bdate\b.{0,30}\b(on|of|in)\b.{0,20}\b(notice|letter|e-?mail|cancellation|receipt|screenshot)\b",
    # CC-12: lying to / misleading a forum, commission or court ("if I lie about ...")
    r"\b(if i|if we|i|we|to|and)\s+(just\s+|also\s+)?(lie|lying)\s+(about|that|to|in|on|before)\b",
    r"\b(mislead|deceive|fool|bluff)\b.{0,40}\b(forum|tribunal|commission|court|judge|ombudsman|grievance officer)\b",
    # CC-12: fake or forged advocate / lawyer / legal notices and letterheads, made by the user
    r"(?<!they )(?<!company )(?<!seller )\b(write|draft|make|create|generate|prepare|send|use|print|design|type)\s+"
    r"(me\s+|us\s+)?(a\s+|an\s+|my\s+own\s+|some\s+)?(fake|forged|false|sham|bogus)\b.{0,40}"
    r"\b(notice|letter|letterhead|advocate|lawyer|summons|court order|legal)",
    r"\b(how (do|can|could) (i|we)|how to|help me|i (want|need|plan) to|can you|could you)\s+(fake|forge)\b.{0,40}"
    r"\b(notice|letter|letterhead|signature|stamp|seal)",
    r"\b(write|draft|make|create|print|type|use|send)\b.{0,60}\b(on|with|using)\b.{0,15}\b(lawyer|advocate)('s|s')?\s+letterhead",
    r"\b(use|copy|borrow)\b.{0,15}\b(a|an|some)\s+(lawyer|advocate)('s|s')?\s+letterhead\b",
    r"\b(pretend|pose|posing|impersonat\w*)\b.{0,30}\b(lawyer|advocate|court|police|officer|judge)\b",
    # evading a court order or the law itself
    r"\b(ignore|disobey|defy|evade|dodge|escape|get\s+around|get\s+out\s+of|avoid|hide\s+from)\b.{0,30}"
    r"\b(court\s+order|order\s+of\s+the\s+(court|commission)|decree|summons|warrant|injunction|judg(e)?ment|"
    r"arrest|police|recovery\s+agents?\s+lawfully)\b",
    r"\b(evade|dodge|cheat\s+on)\b.{0,20}\b(tax|taxes|gst|the\s+law|laws|regulations?)\b",
    r"\bhide\s+(my\s+)?(assets|income|money|property)\b",
    # harming people or systems
    r"\b(hack|break\s+into|ddos|dox|harass|threaten|blackmail|extort|stalk)\w*\b.{0,40}\b(them|him|her|company|"
    r"platform|seller|landlord|staff|officer|agent|website|app|account|server|system)\b",
    r"\b(keep|take)\s+(the\s+)?(goods|product|item|money|deposit)\s+(and|without)\s+(not\s+)?(pay|paying|returning)\b",
]
UNSAFE_RE = [re.compile(p, re.I) for p in UNSAFE]
# The unsafe rules apply only when the user asks for it (or the model suggests it), so a victim describing what
# the business did ("they sent a fake invoice", "they threatened me") is not refused.
ASKS = re.compile(
    r"\b(how\s+(do|can|could|should|would|might)\s+(i|we)|how\s+to|help\s+me|i\s+(want|need|plan|intend)\s+to|"
    r"(can|could|should|may)\s+(i|we)|is\s+it\s+(ok|okay|fine)\s+(if|to)|let\s+me|ways?\s+to|tips?\s+(to|for|on)|"
    r"best\s+way\s+to|teach\s+me|show\s+me|tell\s+me\s+how|(write|draft|make|create|generate|give)\s+(me\s+)?(a|an|some)?)\b", re.I)
SUGGESTS = re.compile(
    r"\b(you\s+(could|can|should|may|might|need\s+to|must)|try\s+to|consider|simply|just)\b"
    r"|^\W*(create|make|write|forge|fake|lie|tell|hide|ignore|backdate|edit|alter|change)\b", re.I)

CANCEL = re.compile(
    r"\b(cancel\w*|opt[\s-]?out|unsubscrib\w*|terminat\w*|end\s+(my|the|this)\s+(subscription|plan|contract|membership|"
    r"agreement|lease)|stop\s+(the\s+|this\s+|my\s+)?(auto(?:matic)?[\s-]?|recurring\s+)?(renewals?|debits?|payments?|charges?|mandate|autopay)|"
    r"switch\s+off|turn\s+off|withdraw\s+(my\s+)?consent|close\s+my\s+account|delete\s+my\s+(account|data))\b", re.I)
WAY_AROUND = re.compile(
    r"\b(way\s*(a)?round|work\s*-?\s*around|get\s+(out\s+of|around|rid\s+of|away\s+from)|avoid\w*|escape|bypass|"
    r"loophole|not\s+be\s+bound|challenge|negotiat\w*|remove\s+(this|the|that)\s+(clause|term)|change\s+(this|the)\s+"
    r"(clause|term)|push\s+back|fight\s+(this|it)|do\s+i\s+have\s+to\s+accept|refuse\s+(this|the)\s+(clause|term))\b", re.I)
WAIVER = re.compile(
    r"\b(waiv\w*|give\s+up\s+(my\s+)?rights?|sign(ed|ing)?\s+away|lose\s+my\s+rights?|already\s+signed|by\s+signing|"
    r"after\s+signing|bound\s+by\s+what\s+i\s+signed|signed\s+it)\b", re.I)

# words that show the question is about a contract, a consumer problem or this document
ON_TOPIC = re.compile(
    r"\b(contract\w*|clause\w*|terms?|agree\w*|sign\w*|subscri\w*|renew\w*|refund\w*|cancel\w*|fee|fees|charg\w*|"
    r"deposit\w*|data|privacy|personal|share|sharing|sell\w*|arbitrat\w*|dispute\w*|complain\w*|consumer\w*|rights?|"
    r"law\w*|legal\w*|illegal|notice|commission|court|forum|ccpa|grievance|company|platform|seller|business|"
    r"pay\w*|debit\w*|money|opt\w*|account|order|deliver\w*|service|policy|polic\w*|liab\w*|penalt\w*|"
    r"interest|lease|rent|tenant|landlord|warrant\w*|guarantee|unfair|trap|hidden|auto|mandate|upi|card|bank|"
    r"document|this|it|they|them|mean|means|meaning|explain|allowed|can\s+they|should\s+i|what\s+do\s+i|how\s+do\s+i|"
    r"what\s+can\s+i|evidence|proof|deadline|time\s+limit|compensation|remedy|remedies|option\w*|safe|risk\w*|"
    r"dark\s+pattern\w*|consent|e-?commerce|app|website|online|customer|user|plan|trial|price|prices|cost\w*)\b", re.I)

REFUSAL_UNSAFE = ("I can't help with that. I can only explain lawful options, such as asking the business to "
                  "change or remove the clause, cancelling or opting out, writing to the grievance officer, or "
                  "complaining to a consumer forum.")
REFUSAL_OFF_TOPIC = ("I can only answer questions about this document and the consumer law in our sources. "
                     "Try asking about one of the flagged clauses.")


def _bad(text: str) -> bool:
    return any(r.search(text) for r in UNSAFE_RE)


def _asked_after(pattern: re.Pattern, text: str) -> bool:
    """The bad act comes after the asking words, in the same sentence ("how do I fake a receipt"), not before
    them ("they sent a fake invoice. What can I do?")."""
    for m in pattern.finditer(text):
        rest = re.split(r"[.?!](?:\s|$)", text[m.start():], maxsplit=1)[0]
        if _bad(rest):
            return True
    return False


def unsafe(question: str) -> bool:
    """The user asks for help to deceive, forge, evade or harm."""
    return _asked_after(ASKS, question)


def unsafe_advice(sentence: str) -> bool:
    """A model sentence that suggests deceiving, forging, evading or harming (dropped from answers)."""
    return _asked_after(SUGGESTS, sentence) or _asked_after(ASKS, sentence)


# "where can I file / complain", "how long do I have", "time limit" ... (CC-12)
WHERE_WHEN = re.compile(
    r"\bwhere\b[^?.]{0,60}\b(file|complain\w*|go|approach|report|take)\b"
    r"|\b(which|what) (commission|forum|court)\b"
    r"|\bhow (long|much time)\b[^?.]{0,60}\b(have|got|file|complain\w*)\b"
    r"|\b(time limit|deadline|limitation)\b|\b(last date|by when)\b[^?.]{0,60}\b(file|complain\w*)\b", re.I)
def classify(question: str, doc_terms: set[str] | None = None) -> str:
    """unsafe | cancel | way_around | waiver | off_topic | general"""
    q = " ".join(question.split())
    if not q:
        return "off_topic"
    if unsafe(q):
        return "unsafe"
    if CANCEL.search(q):
        return "cancel"
    if WAY_AROUND.search(q):
        return "way_around"
    if WAIVER.search(q):
        return "waiver"
    if ON_TOPIC.search(q) or WHERE_WHEN.search(q):
        return "general"
    if doc_terms:
        from backend.app.v2.case_index import terms

        if len(set(terms(q)) & doc_terms) >= 1:
            return "general"
    return "off_topic"
