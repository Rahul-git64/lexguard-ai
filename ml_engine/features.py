"""Negation-scoped TF-IDF + 22 polarity-aware structural features (zero length proxies)."""

from __future__ import annotations

import re
import unicodedata

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer

CLAUSE_NEGATION_CUES: frozenset[str] = frozenset(
    {
        "not",
        "no",
        "never",
        "zero",
        "neither",
        "nor",
        "cannot",
        "none",
        "nothing",
    }
)

PREPOSITIONAL_NEGATION_CUES: frozenset[str] = frozenset({"without"})

NEGATION_CUES: frozenset[str] = CLAUSE_NEGATION_CUES | PREPOSITIONAL_NEGATION_CUES

CONTRAST_BREAKERS: frozenset[str] = frozenset(
    {
        "but",
        "however",
        "except",
        "unless",
        "although",
        "whereas",
    }
)

# Neutral English stopwords removed without consuming negation-window slots.
# Note: 'and' is kept out of stopwords only long enough to terminate prepositional 'without' phrases,
# then stripped before output.
NON_NEGATION_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "about",
        "above",
        "across",
        "after",
        "again",
        "all",
        "also",
        "am",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "because",
        "been",
        "being",
        "below",
        "between",
        "both",
        "by",
        "can",
        "could",
        "did",
        "do",
        "does",
        "doing",
        "down",
        "during",
        "each",
        "either",
        "for",
        "from",
        "further",
        "had",
        "has",
        "have",
        "having",
        "he",
        "her",
        "here",
        "hers",
        "herself",
        "him",
        "himself",
        "his",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "itself",
        "just",
        "may",
        "me",
        "might",
        "more",
        "most",
        "must",
        "my",
        "myself",
        "now",
        "of",
        "off",
        "on",
        "once",
        "one",
        "or",
        "other",
        "our",
        "ours",
        "ourselves",
        "out",
        "over",
        "own",
        "same",
        "shall",
        "she",
        "should",
        "so",
        "some",
        "such",
        "than",
        "that",
        "the",
        "their",
        "theirs",
        "them",
        "themselves",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "to",
        "too",
        "under",
        "until",
        "up",
        "upon",
        "us",
        "very",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "whom",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
        "yours",
        "yourself",
        "yourselves",
    }
)

_COMPOUND_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bthird[\s-]+part(y|ies)\b", re.IGNORECASE), r"third_part\1"),
    (re.compile(r"\bnon[\s-]+refundable\b", re.IGNORECASE), "non_refundable"),
    (re.compile(r"\bauto[\s-]+renew(al|als|s|ed|ing)?\b", re.IGNORECASE), r"auto_renew\1"),
    (re.compile(r"\bauto[\s-]+debit(s|ed|ing)?\b", re.IGNORECASE), r"auto_debit\1"),
    (re.compile(r"\bauto[\s-]+pay\b", re.IGNORECASE), "autopay"),
    (re.compile(r"\be[\s-]+mandate(s)?\b", re.IGNORECASE), r"e_mandate\1"),
    (re.compile(r"\be[\s-]+nach\b", re.IGNORECASE), "e_nach"),
    (re.compile(r"\bopt[\s-]+out(s)?\b", re.IGNORECASE), r"opt_out\1"),
    (re.compile(r"\bopt[\s-]+in(s)?\b", re.IGNORECASE), r"opt_in\1"),
    (re.compile(r"\block[\s-]+in\b", re.IGNORECASE), "lock_in"),
    (re.compile(r"\bco[\s-]+branded\b", re.IGNORECASE), "co_branded"),
    (re.compile(r"\bone[\s-]+click\b", re.IGNORECASE), "one_click"),
    (re.compile(r"\b1[\s-]+click\b", re.IGNORECASE), "one_click"),
    (re.compile(r"\bin[\s-]+app\b", re.IGNORECASE), "in_app"),
    (re.compile(r"\bpre[\s-]+ticked\b", re.IGNORECASE), "pre_ticked"),
    (re.compile(r"\bpre[\s-]+checked\b", re.IGNORECASE), "pre_checked"),
    (re.compile(r"\bpre[\s-]+debit\b", re.IGNORECASE), "pre_debit"),
    (re.compile(r"\bwear\s+and\s+tear\b", re.IGNORECASE), "wear_and_tear"),
)

_CONTRACTION_NT_RE = re.compile(r"\b([a-z]+)n['’]t\b", re.IGNORECASE)
_TOKEN_OR_BOUNDARY_RE = re.compile(r"([.!?;:\n]|[A-Za-z0-9_]+)")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?;:\n]+")

# Exact 22 structural & polarity features (strictly zero length/count proxies).
STRUCTURAL_FEATURE_NAMES: tuple[str, ...] = (
    "struct_silent_or_forced_autopay",
    "struct_indian_autopay_affirm",
    "struct_auto_renew_affirm",
    "struct_cancel_friction",
    "struct_prior_notice_lockin",
    "struct_fair_autopay_safeguard",
    "struct_data_monetize_affirm",
    "struct_third_party_ad_mkt_affirm",
    "struct_data_sell_negated",
    "struct_confidential_service_only",
    "struct_bundled_or_optout_consent",
    "struct_exception_flip",
    "struct_arbitration_affirm",
    "struct_unilateral_appoint",
    "struct_forum_or_class_waiver",
    "struct_fair_mutual_arbitration",
    "struct_distant_exclusive_seat",
    "struct_non_refundable_affirm",
    "struct_deposit_forfeiture_affirm",
    "struct_flat_painting_deduction",
    "struct_fair_deposit_refund",
    "struct_net_trap_polarity",
)

STRUCTURAL_READABLE_LABELS: dict[str, str] = {
    "struct_silent_or_forced_autopay": "silent / unannounced auto-debit conversion",
    "struct_indian_autopay_affirm": "affirmative AutoPay / e-NACH mandate",
    "struct_auto_renew_affirm": "affirmative automatic renewal",
    "struct_cancel_friction": "asymmetric cancellation friction",
    "struct_prior_notice_lockin": "advance notice cancellation lock-in",
    "struct_fair_autopay_safeguard": "24h pre-debit / anytime cancel safeguard",
    "struct_data_monetize_affirm": "affirmative data sale / brokering",
    "struct_third_party_ad_mkt_affirm": "third-party ad / marketing data sharing",
    "struct_data_sell_negated": "negated data sharing",
    "struct_confidential_service_only": "bound service-provider / user opt-out notice",
    "struct_bundled_or_optout_consent": "bundled or opt-out-only marketing consent",
    "struct_exception_flip": "negation overridden by exception",
    "struct_arbitration_affirm": "mandatory / binding arbitration",
    "struct_unilateral_appoint": "unilateral arbitrator appointment",
    "struct_forum_or_class_waiver": "consumer forum / class waiver",
    "struct_fair_mutual_arbitration": "mutual / voluntary dispute safeguard",
    "struct_distant_exclusive_seat": "exclusive distant arbitration seat",
    "struct_non_refundable_affirm": "non-refundable clause",
    "struct_deposit_forfeiture_affirm": "forfeiture / liquidated damages",
    "struct_flat_painting_deduction": "automatic painting / cleaning deduction",
    "struct_fair_deposit_refund": "documented-damage / immediate refund safeguard",
    "struct_net_trap_polarity": "net affirmative vs negated clause polarity",
}

_INDIAN_AUTOPAY_RE = re.compile(
    r"\b(?:upi\s+autopay|autopay|e_nach|nach|e_mandate|standing\s+instruction|auto_debit)\b",
    re.IGNORECASE,
)
_SILENT_ROLLOVER_RE = re.compile(
    r"\b(?:without\s+(?:prior|advance|further)\s+(?:debit\s+|billing\s+)?(?:notice|alert|intimation|"
    r"consent|confirmation)|silently\s+convert|convert(?:s|ed)?\s+automatically|"
    r"rolling\s+(?:monthly|quarterly|annual)|automatically\s+charge(?:s|d)?|automatically\s+bill(?:s|ed)?|"
    r"each\s+shipment\s+will\s+be\s+automatically\s+processed)\b",
    re.IGNORECASE,
)
_CANCEL_FRICTION_AFFIRM_RE = re.compile(
    r"(?<!without\s)(?<!never\srequires\s)\b(?:registered\s+post|speed\s+post|certified\s+mail|"
    r"embossed\s+(?:company\s+)?letter|physical\s+letter|cannot\s+cancel\s+[\w\s-]{0,25}online|"
    r"in\s+person\s+at|surrendering\s+the|retention\s+verification|call\s+our\s+helpline|"
    r"working\s+tuesdays|1-8(?:00|77|88|66)-\d{3}-\d{4}|tickets\s+will\s+be\s+ignored|"
    r"written\s+notif(?:ication|ice)\s+at\s+least)\b",
    re.IGNORECASE,
)
_PRIOR_NOTICE_LOCKIN_RE = re.compile(
    r"\b(?:15|21|30|45|60|90|fifteen|twenty[-\s]?one|thirty|forty[-\s]?five|sixty|ninety)"
    r"\s+days['’]?\s+(?:prior|before)\b",
    re.IGNORECASE,
)
_FAIR_AUTOPAY_RE = re.compile(
    r"\b(?:24\s+hours\s+before|48\s+hours\s+before|pre_debit|one_click|in_app|"
    r"member\s+dashboard|customer\s+portal|revoked?\s+anytime|cancelled?\s+online\s+without|"
    r"turn\s+off\s+auto_renewal|pause,\s*cancel,\s*or\s*change\s+at\s+any\s+time|"
    r"no\s+long[\s-]+term\s+contracts|stops\s+unless\s+you\s+select|"
    r"expires?\s+(?:cleanly|automatically\s+at\s+zero)|"
    r"never\s+stores\s+a\s+recurring|without\s+(?:branch\s+visits|visiting\s+a\s+branch))\b",
    re.IGNORECASE,
)
_CONFIDENTIAL_OR_RIGHTS_RE = re.compile(
    r"\b(?:maintain\s+the\s+confidentiality|bound\s+by\s+confidentiality|"
    r"aggregated\s+or\s+anonymized|solely\s+for\s+emergency|"
    r"only\s+(?:as\s+necessary\s+to\s+provide|for\s+the\s+purposes\s+described)|"
    r"request\s+a\s+list\s+of\s+third_parties|if,?\s+at\s+any\s+time,?\s+you\s+do\s+not\s+want\s+us|"
    r"if\s+you\s+have\s+opted[\s-]+out|request\s+that\s+.{1,40}\s+not\s+disclose)\b",
    re.IGNORECASE,
)
_RIGHTS_SENTENCE_GUARD_RE = re.compile(
    r"\b(?:request\s+a\s+list\s+of|you\s+do\s+not\s+want\s+us\s+to|opt_out\s+of\s+having|"
    r"if\s+you\s+have\s+opted[\s-]+out|aggregate\s+information\s*:|how\s+do\s+we\s+protect)\b",
    re.IGNORECASE,
)
_TP_AD_MKT_SENTENCE_RE = re.compile(
    r"\b(?:share|shared|sharing|provide|provided|disclose|disclosed|transfer|rent|trade|sell|"
    r"partner\s+with|send\s+you\s+information)\b[^.!?;:\n]{0,160}"
    r"\b(?:to\s+advertisers|marketing\s+(?:services\s+companies|purposes|partners|vendors|and/or)|"
    r"for\s+(?:their\s+|third_party\s+)?marketing|promotional\s+(?:offers|purposes|materials)|"
    r"direct\s+mail(?:ings?)?|about\s+their\s+own\s+products|"
    r"third_part(?:y|ies)[^.!?;:\n]{0,60}(?:marketing|advertising|promotional|offers|sponsors?)|"
    r"sweepstakes[^.!?;:\n]{0,60}third_part|co_branded\s+products|financiers|event\s+sponsors|"
    r"unaffiliated\s+companies|affiliate\s+program|loyalty,\s*membership\s+or\s+rewards)\b",
    re.IGNORECASE,
)
_BUNDLED_CONSENT_RE = re.compile(
    r"\b(?:pre_ticked|pre_checked|irrevocable\s+(?:consent|permission)|"
    r"condition\s+of\s+(?:using|service)|unless\s+you\s+opt_out|deemed\s+to\s+consent|"
    r"without\s+also\s+providing\s+you\s+an\s+opportunity\s+to\s+opt_out)\b",
    re.IGNORECASE,
)
_EXCEPTION_FLIP_RE = re.compile(
    r"\b(?:not|never|no)\b[^.!?;:\n]{1,120}\b(?:except|unless|however|save\s+where)\b",
    re.IGNORECASE,
)
_UNILATERAL_ARB_RE = re.compile(
    r"\b(?:appointed\s+(?:solely|unilaterally|exclusively|at\s+the\s+(?:sole|absolute)\s+discretion|"
    r"by\s+(?:the\s+|our\s+)?(?:company|lender|landlord|management|foreman|licensor|merchant))|"
    r"handpicked\s+by|nominated\s+(?:solely\s+|unilaterally\s+)?by\s+(?:the\s+|our\s+)?"
    r"(?:company|lender|landlord|management|legal\s+department)|"
    r"panel\s+maintained\s+by|sole\s+arbitrator\s+(?:appointed|nominated|selected|designated)\s+by)\b",
    re.IGNORECASE,
)
_FORUM_WAIVER_RE = re.compile(
    r"\b(?:waiv(?:e|es|ing)|barring|relinquish(?:es|ing)?|no\s+right\s+to\s+approach)\b"
    r"[^.!?;:\n]{0,80}\b(?:consumer\s+(?:forum|commission|disputes|court)|rent\s+(?:court|authority)|"
    r"jury\s+trial|class\s+action|civil\s+court)\b",
    re.IGNORECASE,
)
_FAIR_ARB_RE = re.compile(
    r"\b(?:mutually\s+(?:agreed|appointed|selected)|section\s+11|unimpaired\s+access\s+to\s+consumer|"
    r"rbi\s+integrated\s+ombudsman|entirely\s+voluntary|opt_out\s+of\s+arbitration)\b",
    re.IGNORECASE,
)
_DISTANT_SEAT_RE = re.compile(
    r"\b(?:exclusively\s+(?:at|in|before)|sole\s+seat\s+of\s+arbitration)\b"
    r"[^.!?;:\n]{0,60}\b(?:head\s+office|corporate\s+office|registered\s+office)\b",
    re.IGNORECASE,
)
_PAINTING_DEDUCT_RE = re.compile(
    r"\b(?:automatically\s+deducted|mandatory\s+deduction|flat\s+deduction|standard\s+deduction|"
    r"(?:painting|repainting|whitewash(?:ing)?|deep\s+cleaning|refurbishment|reconditioning|woodwork)"
    r"[^.!?;:\n]{0,90}(?:deduct(?:ed|ion)?|withheld|retain(?:ed)?|irrespective\s+of|regardless\s+of|"
    r"mandatory|charge|fee))\b",
    re.IGNORECASE,
)
_FAIR_DEPOSIT_RE = re.compile(
    r"\b(?:refunds?\s+100%|fully\s+refundable|refundable\s+(?:security\s+)?deposit|"
    r"zero\s+caution\s+money\s+is\s+withheld|returns?\s+via\s+(?:neft|rtgs|upi)|"
    r"released\s+immediately|accounted\s+for|undisputed\s+balance|"
    r"itemized\s+repair\s+bills|documented\s+(?:actual\s+)?damage|sub-meter\s+readings\s+only|"
    r"normal\s+wear_and_tear|without\s+any\s+early[-\s]?exit\s+forfeiture|"
    r"refunded\s+simultaneously|within\s+(?:5|7|10|14|15)\s+(?:working\s+|business\s+)?days)\b",
    re.IGNORECASE,
)


def _normalize_compounds(text: str) -> str:
    normed = unicodedata.normalize("NFKC", text)
    for pat, repl in _COMPOUND_REPLACEMENTS:
        normed = pat.sub(repl, normed)

    def _expand_nt(match: re.Match[str]) -> str:
        stem = match.group(1).lower()
        if stem == "can":
            return "cannot"
        if stem == "won":
            return "will not"
        if stem == "shan":
            return "shall not"
        return f"{stem} not"

    return _CONTRACTION_NT_RE.sub(_expand_nt, normed)


def apply_negation_scope(text: str, window: int = 14) -> str:
    """Prefix up to `window` content tokens after negation cues with `NEG_`.

    - Clause-level negators (`not, no, never, zero, neither, nor, cannot, none, nothing`) scope
      across up to `window` (`14`) subsequent content tokens.
    - Prepositional `without` scopes across its noun phrase (up to `min(window, 6)` content
      tokens) and terminates at clause coordination (`and`) so constructs like *"without prior
      alert and grants us permission to sell"* never falsely negate *"sell"*.
    - Scope always terminates at punctuation (`[.!?;:\\n]`) or contrast conjunctions (`but,
      however, except, unless, although, whereas`). Non-negation stopwords are stripped without
      consuming window slots.
    """
    prepared = _normalize_compounds(text)
    out_tokens: list[str] = []
    remaining = 0
    in_prep_without = False

    for match in _TOKEN_OR_BOUNDARY_RE.finditer(prepared):
        raw = match.group(0)
        if len(raw) == 1 and raw in ".!?;:\n":
            remaining = 0
            in_prep_without = False
            continue

        tok = raw.lower()
        if tok in CONTRAST_BREAKERS:
            remaining = 0
            in_prep_without = False
            out_tokens.append(tok)
            continue

        if tok in CLAUSE_NEGATION_CUES:
            remaining = window
            in_prep_without = False
            out_tokens.append(tok)
            continue

        if tok in PREPOSITIONAL_NEGATION_CUES:
            if remaining == 0:
                remaining = min(window, 6)
                in_prep_without = True
            out_tokens.append(tok)
            continue

        if tok == "and" and in_prep_without:
            remaining = 0
            in_prep_without = False
            continue

        if tok in NON_NEGATION_STOPWORDS:
            continue

        if remaining > 0:
            out_tokens.append(f"NEG_{tok}")
            remaining -= 1
            if remaining == 0:
                in_prep_without = False
        else:
            out_tokens.append(tok)

    return " ".join(out_tokens)


def extract_structural_features_row(raw_text: str, scoped_text: str) -> np.ndarray:
    """Compute the 22 polarity-aware structural features for a single clause."""
    normed = _normalize_compounds(raw_text)
    scoped_tokens = scoped_text.split()
    affirm_tokens = [t for t in scoped_tokens if not t.startswith("NEG_")]
    neg_tokens = [t[4:] for t in scoped_tokens if t.startswith("NEG_")]

    affirm_set = set(affirm_tokens)
    neg_set = set(neg_tokens)

    cancel_blocked = bool(neg_set & {"cancel", "cancelled", "revoke", "revoked", "deactivate", "terminate"})
    has_fair_autopay_cue = (
        bool(_FAIR_AUTOPAY_RE.search(normed))
        or bool(neg_set & {"auto_debit", "autopay", "e_nach", "converting"})
    ) and not cancel_blocked
    f_silent_autopay = float(bool(_SILENT_ROLLOVER_RE.search(normed)) and not has_fair_autopay_cue)
    f_autopay_aff = float(
        bool(_INDIAN_AUTOPAY_RE.search(normed))
        and (bool(affirm_set & {"autopay", "e_nach", "nach", "e_mandate", "auto_debit"}) or cancel_blocked)
        and not has_fair_autopay_cue
    )

    renew_verbs = {"renew", "renews", "renewed", "charged", "billed", "processed", "converted"}
    recur_nouns = {"payments", "payment", "charges", "charge", "billing", "debit", "debits", "debited"}
    f_autorenew_aff = float(
        (
            any(t.startswith("auto_renew") for t in affirm_tokens)
            or ("automatically" in affirm_set and bool(affirm_set & renew_verbs))
            or ("recurring" in affirm_set and bool(affirm_set & recur_nouns))
        )
        and not has_fair_autopay_cue
    )
    f_cancel_friction = float(
        (bool(_CANCEL_FRICTION_AFFIRM_RE.search(normed)) or cancel_blocked)
        and not bool(neg_set & {"branch", "visiting", "postal", "couriered"})
    )
    sub_ctx_words = {
        "renew",
        "renews",
        "renewal",
        "auto_renewal",
        "auto_renew",
        "cancel",
        "deactivate",
        "halt",
        "disconnection",
    }
    has_sub_cancel_context = bool((affirm_set | neg_set) & sub_ctx_words)
    f_prior_lockin = float(bool(_PRIOR_NOTICE_LOCKIN_RE.search(normed)) and has_sub_cancel_context)
    f_fair_autopay = float(has_fair_autopay_cue and not f_cancel_friction)

    data_verbs_aff = (
        bool(
            affirm_set
            & {
                "sell",
                "sells",
                "selling",
                "sold",
                "trade",
                "trading",
                "broker",
                "brokers",
                "brokering",
                "monetize",
                "monetizing",
                "monetisation",
                "monetization",
            }
        )
        or ("commercially" in affirm_set and "rent" in affirm_set)
        or ("purchase" in affirm_set and "leads" in affirm_set)
    )
    f_data_monetize_aff = float(data_verbs_aff)

    # Sentence-scoped third-party marketing/ad sharing check (prevents rights/opt-out false alarms)
    tp_ad_mkt_hit = False
    for sent in _SENTENCE_SPLIT_RE.split(normed):
        sent_s = sent.strip()
        if not sent_s or _RIGHTS_SENTENCE_GUARD_RE.search(sent_s):
            continue
        if _TP_AD_MKT_SENTENCE_RE.search(sent_s):
            sent_scoped = apply_negation_scope(sent_s, window=14).split()
            sent_aff = {t for t in sent_scoped if not t.startswith("NEG_")}
            if sent_aff & {
                "share",
                "shared",
                "sharing",
                "provide",
                "provided",
                "disclose",
                "transfer",
                "rent",
                "trade",
                "sell",
                "partner",
                "partners",
                "send",
            }:
                tp_ad_mkt_hit = True
                break
    f_tp_ad_mkt_aff = float(tp_ad_mkt_hit)

    f_exc_flip = float(bool(_EXCEPTION_FLIP_RE.search(normed)))
    f_data_neg = float(
        bool(
            neg_set
            & {
                "sell",
                "sells",
                "sold",
                "selling",
                "rent",
                "trade",
                "share",
                "shared",
                "disclose",
                "broker",
                "brokers",
                "marketers",
                "marketing",
                "advertisers",
            }
        )
        and not bool(f_exc_flip)
    )
    f_conf_service = float(bool(_CONFIDENTIAL_OR_RIGHTS_RE.search(normed)))
    f_bundled = float(bool(_BUNDLED_CONSENT_RE.search(normed)))

    f_arb_aff = float(
        ("arbitration" in affirm_set or "arbitrator" in affirm_set)
        and bool(
            affirm_set
            & {
                "binding",
                "mandatory",
                "exclusively",
                "sole",
                "settled",
                "resolved",
                "provision",
            }
        )
    )
    f_unilateral_arb = float(bool(_UNILATERAL_ARB_RE.search(normed)))
    f_forum_waiver = float(bool(_FORUM_WAIVER_RE.search(normed)))
    f_fair_arb = float(
        bool(_FAIR_ARB_RE.search(normed))
        or bool(neg_set & {"arbitration", "arbitrator", "unilateral", "unilaterally"})
    )
    f_distant_seat = float(bool(_DISTANT_SEAT_RE.search(normed)))

    f_non_refund = float(
        "non_refundable" in affirm_set
        or "nonrefundable" in affirm_set
        or "refundable" in neg_set
        or ("no" in scoped_tokens and ("refund" in neg_set or "refunds" in neg_set))
    )
    f_forfeiture = float(
        bool(
            affirm_set
            & {
                "forfeit",
                "forfeited",
                "forfeiture",
                "confiscated",
                "liquidated",
            }
        )
        or ("termination" in affirm_set and "fee" in affirm_set)
    )
    f_painting = float(
        bool(_PAINTING_DEDUCT_RE.search(normed))
        and not bool(neg_set & {"recovered", "deducted", "withheld", "charged", "non_refundable"})
    )
    f_fair_deposit = float(
        (
            bool(_FAIR_DEPOSIT_RE.search(normed))
            or bool(neg_set & {"forfeited", "forfeiture", "deducted", "recovered", "non_refundable"})
        )
        and not (f_non_refund > 0.0 or f_forfeiture > 0.0)
    )

    trap_hits = (
        f_silent_autopay
        + f_autorenew_aff
        + f_cancel_friction
        + f_prior_lockin
        + f_data_monetize_aff
        + f_tp_ad_mkt_aff
        + f_bundled
        + f_exc_flip
        + f_arb_aff
        + f_unilateral_arb
        + f_forum_waiver
        + f_non_refund
        + f_forfeiture
        + f_painting
    )
    safe_hits = f_fair_autopay + f_data_neg + f_conf_service + f_fair_arb + f_fair_deposit
    denom = trap_hits + safe_hits
    f_polarity = float((trap_hits - safe_hits) / denom) if denom > 0.0 else 0.0

    return np.array(
        [
            f_silent_autopay,
            f_autopay_aff,
            f_autorenew_aff,
            f_cancel_friction,
            f_prior_lockin,
            f_fair_autopay,
            f_data_monetize_aff,
            f_tp_ad_mkt_aff,
            f_data_neg,
            f_conf_service,
            f_bundled,
            f_exc_flip,
            f_arb_aff,
            f_unilateral_arb,
            f_forum_waiver,
            f_fair_arb,
            f_distant_seat,
            f_non_refund,
            f_forfeiture,
            f_painting,
            f_fair_deposit,
            f_polarity,
        ],
        dtype=np.float32,
    )


def readable_feature_name(raw_name: str) -> str:
    """Convert internal TF-IDF or structural feature names into readable attributions."""
    if raw_name in STRUCTURAL_READABLE_LABELS:
        return STRUCTURAL_READABLE_LABELS[raw_name]

    hyphen_compounds = {
        "third_party",
        "third_parties",
        "non_refundable",
        "auto_renew",
        "auto_renewal",
        "auto_debit",
        "e_mandate",
        "e_nach",
        "opt_out",
        "opt_in",
        "lock_in",
        "co_branded",
        "one_click",
        "in_app",
        "pre_ticked",
        "pre_checked",
        "pre_debit",
    }

    def _clean_word(w: str) -> str:
        base = w[4:] if w.startswith("NEG_") else w
        return base.replace("_", "-") if base in hyphen_compounds else base.replace("_", " ")

    parts = raw_name.split(" ")
    if all(p.startswith("NEG_") for p in parts):
        return "not … " + " ".join(_clean_word(p) for p in parts)
    if any(p.startswith("NEG_") for p in parts):
        rendered = [
            f"not … {_clean_word(p)}" if p.startswith("NEG_") else _clean_word(p) for p in parts
        ]
        return " / ".join(rendered)
    return " ".join(_clean_word(p) for p in parts)


class ClauseFeaturizer:
    """Hybrid sparse-dense featurizer combining negation-scoped TF-IDF + 22 structural features."""

    def __init__(self, max_tfidf_features: int = 6000, negation_window: int = 14) -> None:
        self.max_tfidf_features = max_tfidf_features
        self.negation_window = negation_window
        # Require leading letter so bare digit fragments ('000', '2014') never act as shortcuts.
        self.vectorizer = TfidfVectorizer(
            lowercase=False,
            ngram_range=(1, 2),
            max_features=max_tfidf_features,
            min_df=2,
            sublinear_tf=True,
            token_pattern=r"(?u)\b[A-Za-z][A-Za-z0-9_]+\b",
            dtype=np.float32,
        )
        self._fitted = False

    def fit(self, texts: list[str]) -> ClauseFeaturizer:
        scoped = [apply_negation_scope(t, window=self.negation_window) for t in texts]
        self.vectorizer.fit(scoped)
        self._fitted = True
        return self

    def fit_transform(self, texts: list[str]) -> sp.csr_matrix:
        scoped = [apply_negation_scope(t, window=self.negation_window) for t in texts]
        tfidf_mat = self.vectorizer.fit_transform(scoped).tocsr()
        self._fitted = True
        rows = [extract_structural_features_row(t, s) for t, s in zip(texts, scoped, strict=True)]
        struct_mat = np.vstack(rows)
        return sp.hstack([tfidf_mat, sp.csr_matrix(struct_mat)], format="csr", dtype=np.float32)

    def transform(self, texts: list[str]) -> sp.csr_matrix:
        if not self._fitted:
            raise RuntimeError("ClauseFeaturizer must be fitted before calling transform().")
        scoped = [apply_negation_scope(t, window=self.negation_window) for t in texts]
        tfidf_mat = self.vectorizer.transform(scoped).tocsr()
        rows = [extract_structural_features_row(t, s) for t, s in zip(texts, scoped, strict=True)]
        struct_mat = np.vstack(rows)
        return sp.hstack([tfidf_mat, sp.csr_matrix(struct_mat)], format="csr", dtype=np.float32)

    def feature_names(self) -> list[str]:
        if not self._fitted:
            raise RuntimeError("ClauseFeaturizer must be fitted before calling feature_names().")
        tfidf_names = [str(x) for x in self.vectorizer.get_feature_names_out()]
        return tfidf_names + list(STRUCTURAL_FEATURE_NAMES)


def has_length_proxy_features(names: list[str]) -> bool:
    """Audit helper checking whether any feature name encodes text/word/character length proxies."""
    forbidden = ("char_len", "word_count", "token_count", "text_len", "sentence_count", "avg_word_len")
    return any(any(bad in name.lower() for bad in forbidden) for name in names)
