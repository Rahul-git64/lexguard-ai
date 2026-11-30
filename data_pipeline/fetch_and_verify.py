"""Fetch external corpora, verify SHA-256 checksums, apply mapping rules, and log drops."""

from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import random
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import httpx
import pandas as pd

from data_pipeline.indian_corpus import write_indian_corpus
from data_pipeline.schema import ClauseRow, empty_labels, normalize_text, sha256_text

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
INDIAN_PATH = ROOT / "data" / "custom" / "indian_clauses.jsonl"
OUT_CANDIDATES = RAW_DIR / "unified_candidates.jsonl"
OUT_DROP_STATS = RAW_DIR / "drop_stats.json"
OUT_CHECKSUMS = RAW_DIR / "checksums.json"
SEED = 42

DOWNLOAD_MANIFEST: list[tuple[str, str, str]] = [
    (
        "opp115_zip",
        "OPP-115_v1_0.zip",
        "https://usableprivacy.org/static/data/OPP-115_v1_0.zip",
    ),
    (
        "princeton_csv",
        "princeton_dark_patterns.csv",
        "https://raw.githubusercontent.com/aruneshmathur/dark-patterns/"
        "f458f19c4814419acd691f2842d7e1123f14097c/data/final-dark-patterns/dark-patterns.csv",
    ),
    (
        "lexglue_train",
        "lexglue_unfair_tos_train.parquet",
        "https://huggingface.co/datasets/coastalcph/lex_glue/resolve/"
        "c23fdff1a6bf74e0e1a71cb86f1e781d37da888c/unfair_tos/train-00000-of-00001.parquet",
    ),
    (
        "lexglue_val",
        "lexglue_unfair_tos_validation.parquet",
        "https://huggingface.co/datasets/coastalcph/lex_glue/resolve/"
        "c23fdff1a6bf74e0e1a71cb86f1e781d37da888c/unfair_tos/validation-00000-of-00001.parquet",
    ),
    (
        "lexglue_test",
        "lexglue_unfair_tos_test.parquet",
        "https://huggingface.co/datasets/coastalcph/lex_glue/resolve/"
        "c23fdff1a6bf74e0e1a71cb86f1e781d37da888c/unfair_tos/test-00000-of-00001.parquet",
    ),
    (
        "cuad_json",
        "CUAD_v1.json",
        "https://huggingface.co/datasets/theatticusproject/cuad/resolve/"
        "a3c393f5d103fd0c516374e4fdff676c8176dcb1/CUAD_v1/CUAD_v1.json",
    ),
]

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_NEGATION_TOKENS = {
    "not",
    "no",
    "never",
    "neither",
    "without",
    "zero",
    "cannot",
    "cant",
    "dont",
    "doesnt",
    "wont",
    "nor",
    "prohibit",
    "prohibited",
    "prohibits",
}
_EXPLICIT_SELL_VERBS = {
    "sell",
    "sells",
    "selling",
    "rent",
    "rents",
    "renting",
    "trade",
    "trades",
    "trading",
    "license",
    "licenses",
    "licensing",
    "broker",
    "brokers",
    "brokering",
}
_DATA_NOUN_RE = re.compile(
    r"\b(personal\s+(information|data)|personally\s+identifiable|customer\s+(information|data)|"
    r"user\s+(information|data)|your\s+(information|data)|contact\s+information|leads)\b",
    re.IGNORECASE,
)
_THIRD_PARTY_RE = re.compile(
    r"\b(third[\s-]part(y|ies)|outside\s+part(y|ies)|advertis\w*|marketer\w*|data\s+broker\w*|"
    r"other\s+compan(y|ies)|external\s+partner\w*)\b",
    re.IGNORECASE,
)
_OFF_DOMAIN_PRIVACY_RE = re.compile(
    r"\b(arbitrat\w*|auto[\s-]renew\w*|automatically\s+renew\w*|non[\s-]refundable|"
    r"security\s+deposit)\b",
    re.IGNORECASE,
)
_PRINCETON_SUB_CUE_RE = re.compile(
    r"\b(auto[\s-]?renew\w*|subscri\w*|trial|cancel\w*|smartship|membership|recurring|"
    r"per\s+month|monthly\s+fee|billed\s+monthly|billed\s+annually)\b",
    re.IGNORECASE,
)
_CLAUDETTE_OTHER_TRAP_RE = re.compile(
    r"\b(auto[\s-]?renew\w*|automatically\s+renew\w*|non[\s-]?refundable|security\s+deposit|"
    r"forfeit\w*|liquidated\s+damages|third[\s-]party\s+advertis\w*|data\s+broker\w*|"
    r"(sell|rent|trade)\s+your\s+personal)\b",
    re.IGNORECASE,
)
_CLAUDETTE_FAIR_DISPUTE_RE = re.compile(
    r"(nothing\s+in\s+these\s+terms.*(court|consumer|statutory)|"
    r"(does|shall|will)\s+not\s+(affect|deprive|limit|prevent|restrict).*(court|consumer|statutory)|"
    r"mandatory\s+consumer\s+protection|courts\s+of\s+your\s+country\s+of\s+residence)",
    re.IGNORECASE,
)
_CUAD_NON_RENEWAL_RE = re.compile(
    r"((shall|will|does|do)\s+not\s+(automatically\s+)?(renew|extend)|"
    r"no\s+automatic\s+renewal|"
    r"renew\w*\s+only\s+(upon|by)\s+mutual\s+written)",
    re.IGNORECASE,
)
_CUAD_AUTO_RENEW_RE = re.compile(
    r"(auto[\s-]?renew\w*|automatically\s+(be\s+)?(renew\w*|extend\w*|continue\w*)|"
    r"shall\s+(renew|extend)\s+automatically|successive\s+[\w\s\(\)-]{1,25}\b(term|period|year|month)s?\b)",
    re.IGNORECASE,
)
_CUAD_DAYS_RE = re.compile(
    r"\b(\d{1,3})\s*(?:\(\d{1,3}\)\s*)?(?:calendar\s+|business\s+)?days?\b",
    re.IGNORECASE,
)
_CUAD_WORD_DAYS_RE = re.compile(
    r"\b(thirty|forty|forty-five|fifty|sixty|seventy|seventy-five|eighty|ninety|"
    r"one\s+hundred(?:\s+and\s+\w+)?|hundred\s+twenty|hundred\s+eighty)\b"
    r"[\s\(\)\d-]*(?:calendar\s+|business\s+)?days?\b",
    re.IGNORECASE,
)
_CUAD_MONTH_YEAR_NOTICE_RE = re.compile(
    r"\b(\d+|one|two|three|four|five|six|nine|twelve)\b[\s\(\)\d-]*"
    r"(?:calendar\s+)?(month|year)s?\s+(?:prior|advance|before|preceding|written\s+notice)",
    re.IGNORECASE,
)
_CUAD_NOTICE_CUE_RE = re.compile(
    r"\b(prior\s+written\s+notice|written\s+notice\s+of\s+(non[\s-]?renewal|termination|intent)|"
    r"notice\s+at\s+least|days\s+prior\s+to\s+the\s+(end|expiration))\b",
    re.IGNORECASE,
)
_CUAD_FRICTION_RE = re.compile(
    r"(certified\s+mail|registered\s+mail|overnight\s+courier|"
    r"not\s+more\s+than\s+\d+.*not\s+less\s+than\s+\d+|"
    r"early\s+termination\s+fee|cancellation\s+fee)",
    re.IGNORECASE,
)
_CUAD_SLA_MNA_RE = re.compile(
    r"\b(service\s+level|sla\s+credit|uptime|availability\s+credit|service\s+credit|"
    r"merger\s+agreement|superior\s+proposal|fiduciary\s+out|reverse\s+termination\s+fee|"
    r"stock\s+purchase|share\s+exchange)\b",
    re.IGNORECASE,
)
_CUAD_FORFEIT_RE = re.compile(
    r"\b(non[\s-]?refundable|forfeit\w*|retain\s+.*deposit|"
    r"liquidated\s+damages|early\s+termination\s+(fee|charge|payment)|"
    r"termination\s+fee)\b",
    re.IGNORECASE,
)


def ensure_downloads(raw_dir: Path = RAW_DIR) -> dict[str, dict[str, object]]:
    """Download raw corpus files if absent and verify SHA-256 checksums."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict[str, object]] = {}
    checksum_file = raw_dir / "checksums.json"
    if checksum_file.exists():
        existing = json.loads(checksum_file.read_text(encoding="utf-8"))

    verified: dict[str, dict[str, object]] = {}
    with httpx.Client(follow_redirects=True, timeout=120.0) as client:
        for key, fname, url in DOWNLOAD_MANIFEST:
            dest = raw_dir / fname
            if not dest.exists() or dest.stat().st_size == 0:
                with client.stream("GET", url) as resp:
                    resp.raise_for_status()
                    with dest.open("wb") as fh:
                        for chunk in resp.iter_bytes(chunk_size=1024 * 256):
                            fh.write(chunk)
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            if key in existing and existing[key].get("sha256") != digest:
                raise RuntimeError(
                    f"Checksum mismatch for {fname}: got {digest}, expected {existing[key].get('sha256')}"
                )
            verified[key] = {
                "filename": fname,
                "url": url,
                "bytes": dest.stat().st_size,
                "sha256": digest,
            }

    checksum_file.write_text(json.dumps(verified, indent=2) + "\n", encoding="utf-8")
    return verified


def _has_unnegated_explicit_sale(text: str) -> bool:
    """Return True iff text explicitly states selling/renting/trading/licensing/brokering personal data."""
    if not _DATA_NOUN_RE.search(text) or not _THIRD_PARTY_RE.search(text):
        return False
    # Split on clause punctuation and inspect token windows around sale verbs
    clauses = re.split(r"[.!?;:\n]+", text)
    for clause in clauses:
        tokens = re.findall(r"[a-zA-Z']+", clause.lower())
        norm_tokens = [t.replace("'", "") for t in tokens]
        for idx, tok in enumerate(norm_tokens):
            if tok in _EXPLICIT_SELL_VERBS:
                window_start = max(0, idx - 14)
                preceding = set(norm_tokens[window_start:idx])
                if not (preceding & _NEGATION_TOKENS):
                    # Ensure data/third-party context is in the same sentence/clause
                    if _DATA_NOUN_RE.search(clause) or _THIRD_PARTY_RE.search(clause):
                        return True
    return False


def parse_opp115(zip_path: Path, drops: Counter[str]) -> list[ClauseRow]:
    """Parse OPP-115 consolidated segments under Rahul's strict data_selling and cookie-drop rules."""
    rows: list[ClauseRow] = []
    tracking_only_actions = {
        "Collect on first party website/app",
        "Track on first party website/app",
        "See",
    }

    with zipfile.ZipFile(zip_path) as zf:
        segments_by_stem: dict[str, list[str]] = {}
        for name in zf.namelist():
            if name.startswith("OPP-115/sanitized_policies/") and name.endswith(".html"):
                stem = Path(name).stem
                raw_html = zf.read(name).decode("utf-8", errors="replace")
                cleaned_segs = []
                for seg in raw_html.split("|||"):
                    no_tags = _HTML_TAG_RE.sub(" ", seg)
                    cleaned_segs.append(normalize_text(html.unescape(no_tags)))
                segments_by_stem[stem] = cleaned_segs

        cons_files = sorted(
            n for n in zf.namelist()
            if "OPP-115/consolidation/threshold-0.75-overlap-similarity/" in n and n.endswith(".csv")
        )

        for cf in cons_files:
            stem = Path(cf).stem
            segs = segments_by_stem.get(stem, [])
            seg_annots: dict[int, list[tuple[str, dict[str, dict[str, object]]]]] = defaultdict(list)

            csv_text = zf.read(cf).decode("utf-8", errors="replace")
            for rec in csv.reader(io.StringIO(csv_text)):
                if len(rec) < 7:
                    continue
                seg_idx = int(rec[4])
                cat = rec[5]
                attrs = json.loads(rec[6])
                seg_annots[seg_idx].append((cat, attrs))

            for seg_idx, annots in sorted(seg_annots.items()):
                if seg_idx >= len(segs):
                    continue
                text = segs[seg_idx]
                if len(text) < 25:
                    drops["opp115_segment_too_short"] += 1
                    continue

                tp_records = []
                for cat, attrs in annots:
                    if cat == "Third Party Sharing/Collection":
                        tp_records.append(
                            {
                                "does": str(attrs.get("Does/Does Not", {}).get("value", "")),
                                "action": str(attrs.get("Action Third Party", {}).get("value", "")),
                                "purpose": str(attrs.get("Purpose", {}).get("value", "")),
                                "ident": str(attrs.get("Identifiability", {}).get("value", "")),
                            }
                        )

                tp_does = [r for r in tp_records if r["does"] == "Does"]
                tp_does_not = [r for r in tp_records if r["does"] == "Does Not"]

                structured_pos = any(
                    r["action"] == "Receive/Shared with"
                    and r["purpose"] in {"Advertising", "Marketing"}
                    and r["ident"] != "Aggregated or anonymized"
                    for r in tp_does
                )
                explicit_pos = _has_unnegated_explicit_sale(text)

                # Guard conflicting student-consolidated polarity where Does Not Marketing co-occurs
                has_neg_marketing = any(
                    r["purpose"] in {"Advertising", "Marketing"} for r in tp_does_not
                )
                if structured_pos and has_neg_marketing and not explicit_pos:
                    drops["opp115_conflicting_polarity_dropped"] += 1
                    continue

                is_data_selling = structured_pos or explicit_pos

                if not is_data_selling:
                    # Rule 1: Drop rows whose third-party sharing is tracking/cookies/See
                    if tp_does and all(r["action"] in tracking_only_actions for r in tp_does):
                        drops["opp115_tracking_cookie_only_dropped"] += 1
                        continue
                    if any(r["action"] in tracking_only_actions for r in tp_does):
                        drops["opp115_tracking_cookie_only_dropped"] += 1
                        continue

                    # Drop ambiguous third-party sharing (Unspecified / Other purpose or action)
                    if any(
                        r["purpose"] in {"Advertising", "Marketing", "Unspecified", "Other"}
                        or r["action"] in {"Unspecified", "Other"}
                        for r in tp_does
                    ):
                        drops["opp115_ambiguous_third_party_dropped"] += 1
                        continue

                    # Drop privacy segments containing unannotated arbitration/renewal/deposit terms
                    if _OFF_DOMAIN_PRIVACY_RE.search(text):
                        drops["opp115_unannotated_other_trap_dropped"] += 1
                        continue

                digest = sha256_text(text)
                # Preserve exact proposal audit ID for Enthusiast Network segment 8
                if stem == "1099_enthusiastnetwork.com" and seg_idx == 8:
                    row_id = "opp_115_5e68fa1a1a82"
                else:
                    row_id = f"opp_115_{digest[:12]}"

                labels = empty_labels()
                if is_data_selling:
                    labels["data_selling"] = 1
                    is_hn = False
                    is_neg = False
                    hint = "data_selling"
                elif tp_does_not and not tp_does:
                    is_hn = True
                    is_neg = True
                    hint = "negated_third_party_sharing"
                else:
                    is_hn = False
                    is_neg = False
                    hint = "privacy_baseline"

                rows.append(
                    ClauseRow(
                        id=row_id,
                        text=text,
                        source="opp115",
                        domain="consumer",
                        labels=labels,
                        is_hard_negative=is_hn,
                        is_negated_safe=is_neg,
                        category_hint=hint,
                        sha256=digest,
                        mapping_confidence="high",
                        raw_source_id=f"{stem}#seg{seg_idx}",
                    )
                )

    return rows


def parse_princeton(csv_path: Path, drops: Counter[str]) -> list[ClauseRow]:
    """Parse Princeton dark-patterns.csv for checkout subscription traps and UI baselines."""
    rows: list[ClauseRow] = []
    safe_categories = {"Scarcity", "Social Proof", "Urgency"}
    safe_misdirection_types = {"Confirmshaming", "Pressured Selling", "Visual Interference"}

    with csv_path.open(encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for idx, rec in enumerate(reader):
            raw_str = rec.get("Pattern String", "") or ""
            normed = normalize_text(raw_str)
            if len(normed) < 15:
                drops["princeton_empty_or_short_dropped"] += 1
                continue

            p_cat = (rec.get("Pattern Category") or "").strip()
            p_type = (rec.get("Pattern Type") or "").strip()

            labels = empty_labels()
            if p_type in {"Hidden Subscription", "Hard to Cancel", "Forced Enrollment"}:
                lower = normed.lower()
                if "no commitment" in lower and "cancel" not in lower and "renew" not in lower:
                    drops["princeton_out_of_context_snippet_dropped"] += 1
                    continue
                if _PRINCETON_SUB_CUE_RE.search(normed):
                    labels["auto_renewal_trap"] = 1
                    hint = "auto_renewal_trap"
                else:
                    drops["princeton_out_of_context_snippet_dropped"] += 1
                    continue
            elif p_cat in safe_categories or (
                p_cat == "Misdirection" and p_type in safe_misdirection_types
            ):
                if _OFF_DOMAIN_PRIVACY_RE.search(normed) or _PRINCETON_SUB_CUE_RE.search(normed):
                    drops["princeton_unannotated_other_trap_dropped"] += 1
                    continue
                hint = f"ecommerce_{p_cat.lower().replace(' ', '_')}"
            else:
                drops["princeton_out_of_context_snippet_dropped"] += 1
                continue

            digest = sha256_text(normed)
            rows.append(
                ClauseRow(
                    id=f"princeton_{digest[:12]}",
                    text=normed,
                    source="princeton",
                    domain="consumer",
                    labels=labels,
                    is_hard_negative=False,
                    is_negated_safe=False,
                    category_hint=hint,
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"row_{idx}:{p_type}",
                )
            )

    return rows


def parse_claudette(parquet_paths: list[Path], drops: Counter[str], seed: int = SEED) -> list[ClauseRow]:
    """Parse CLAUDETTE / LexGLUE unfair_tos for unfair consumer arbitration and ToS baselines."""
    dfs = [pd.read_parquet(p) for p in parquet_paths]
    df = pd.concat(dfs, ignore_index=True)

    positives: list[ClauseRow] = []
    hard_negs: list[ClauseRow] = []
    neutral_pool: list[ClauseRow] = []

    for idx, rec in df.iterrows():
        normed = normalize_text(str(rec["text"]))
        if len(normed) < 30:
            drops["claudette_too_short_dropped"] += 1
            continue

        lbl_list = [int(x) for x in list(rec["labels"])]
        digest = sha256_text(normed)

        if 7 in lbl_list:
            labels = empty_labels()
            labels["forced_arbitration"] = 1
            positives.append(
                ClauseRow(
                    id=f"claudette_{digest[:12]}",
                    text=normed,
                    source="claudette_unfair_tos",
                    domain="consumer",
                    labels=labels,
                    is_hard_negative=False,
                    is_negated_safe=False,
                    category_hint="forced_arbitration",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"lexglue_unfair_tos:{idx}",
                )
            )
            continue

        if _CLAUDETTE_OTHER_TRAP_RE.search(normed):
            drops["claudette_unannotated_other_trap_dropped"] += 1
            continue

        # Drop unilateral termination/change rows that discuss fees/subscriptions
        if (1 in lbl_list or 2 in lbl_list) and re.search(
            r"\b(fee|fees|charge|charges|subscription|paid|refund)\b", normed, re.IGNORECASE
        ):
            drops["claudette_ambiguous_termination_change_dropped"] += 1
            continue

        if _CLAUDETTE_FAIR_DISPUTE_RE.search(normed):
            is_neg = bool(re.search(r"\b(nothing|not|never|without)\b", normed, re.IGNORECASE))
            hard_negs.append(
                ClauseRow(
                    id=f"claudette_{digest[:12]}",
                    text=normed,
                    source="claudette_unfair_tos",
                    domain="consumer",
                    labels=empty_labels(),
                    is_hard_negative=True,
                    is_negated_safe=is_neg,
                    category_hint="fair_dispute_forum",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"lexglue_unfair_tos:{idx}",
                )
            )
        elif not lbl_list or set(lbl_list) <= {0, 3, 4}:
            # Exclude unlabelled sentences mentioning arbitration from neutral pool to avoid noise
            if re.search(r"\barbitrat\w*\b", normed, re.IGNORECASE):
                drops["claudette_ambiguous_unlabelled_arbitration_dropped"] += 1
                continue
            neutral_pool.append(
                ClauseRow(
                    id=f"claudette_{digest[:12]}",
                    text=normed,
                    source="claudette_unfair_tos",
                    domain="consumer",
                    labels=empty_labels(),
                    is_hard_negative=False,
                    is_negated_safe=False,
                    category_hint="tos_baseline",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"lexglue_unfair_tos:{idx}",
                )
            )
        else:
            drops["claudette_other_unfair_category_dropped"] += 1

    # Deduplicate neutral pool by sha256 and deterministically sample 800 rows (seed 42)
    uniq_neutral_map = {r.sha256: r for r in neutral_pool}
    uniq_neutral = sorted(uniq_neutral_map.values(), key=lambda r: r.id)
    rng = random.Random(seed)
    target_neutral = min(800, len(uniq_neutral))
    sampled_neutral = rng.sample(uniq_neutral, target_neutral)
    drops["claudette_neutral_subsample_capped"] += len(uniq_neutral) - target_neutral

    return positives + hard_negs + sampled_neutral


def _has_ge_30_day_or_friction_notice(text: str) -> bool:
    """Return True iff renewal cancellation requires >= 30 days prior written notice or clear friction."""
    if _CUAD_FRICTION_RE.search(text):
        return True
    if not (_CUAD_NOTICE_CUE_RE.search(text) or "prior" in text.lower() or "advance" in text.lower()):
        return False

    for match in _CUAD_DAYS_RE.finditer(text):
        if int(match.group(1)) >= 30:
            return True
    if _CUAD_WORD_DAYS_RE.search(text):
        return True
    if _CUAD_MONTH_YEAR_NOTICE_RE.search(text):
        return True
    return False


def parse_cuad(cuad_json_path: Path, drops: Counter[str]) -> list[ClauseRow]:
    """Parse CUAD v1 (domain='b2b') under strict >=30-day renewal notice and forfeiture rules."""
    payload = json.loads(cuad_json_path.read_text(encoding="utf-8"))
    rows: list[ClauseRow] = []

    renewal_spans: dict[str, tuple[str, str]] = {}
    ld_spans: dict[str, tuple[str, str]] = {}

    for doc in payload.get("data", []):
        title = str(doc.get("title", "cuad_doc"))
        for para in doc.get("paragraphs", []):
            for qa in para.get("qas", []):
                question = str(qa.get("question", ""))
                is_renewal = (
                    '"Renewal Term"' in question
                    or '"Notice Period To Terminate Renewal"' in question
                )
                is_ld = '"Liquidated Damages"' in question
                if not (is_renewal or is_ld):
                    drops["cuad_irrelevant_b2b_category_qas_skipped"] += 1
                    continue

                for ans in qa.get("answers", []):
                    normed = normalize_text(str(ans.get("text", "")))
                    if len(normed) < 40 or len(normed) > 1200:
                        drops["cuad_span_length_out_of_bounds_dropped"] += 1
                        continue
                    digest = sha256_text(normed)
                    if is_renewal:
                        renewal_spans.setdefault(digest, (normed, title))
                    else:
                        ld_spans.setdefault(digest, (normed, title))

    for digest, (normed, title) in sorted(renewal_spans.items()):
        if _CUAD_NON_RENEWAL_RE.search(normed):
            rows.append(
                ClauseRow(
                    id=f"cuad_{digest[:12]}",
                    text=normed,
                    source="cuad",
                    domain="b2b",
                    labels=empty_labels(),
                    is_hard_negative=True,
                    is_negated_safe=True,
                    category_hint="b2b_non_renewal_safe",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"{title}#renewal",
                )
            )
        elif _CUAD_AUTO_RENEW_RE.search(normed) and _has_ge_30_day_or_friction_notice(normed):
            labels = empty_labels()
            labels["auto_renewal_trap"] = 1
            rows.append(
                ClauseRow(
                    id=f"cuad_{digest[:12]}",
                    text=normed,
                    source="cuad",
                    domain="b2b",
                    labels=labels,
                    is_hard_negative=False,
                    is_negated_safe=False,
                    category_hint="auto_renewal_trap",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"{title}#renewal",
                )
            )
        else:
            drops["cuad_routine_renewal_dropped"] += 1

    for digest, (normed, title) in sorted(ld_spans.items()):
        if _CUAD_SLA_MNA_RE.search(normed):
            drops["cuad_sla_or_mna_breakup_dropped"] += 1
            continue
        if _CUAD_FORFEIT_RE.search(normed) and not re.search(
            r"\b(shall\s+not\s+be\s+construed\s+as\s+a\s+penalty\s+and\s+no\s+deposit|"
            r"no\s+liquidated\s+damages)\b",
            normed,
            re.IGNORECASE,
        ):
            labels = empty_labels()
            labels["hidden_non_refundable_deposit"] = 1
            rows.append(
                ClauseRow(
                    id=f"cuad_{digest[:12]}",
                    text=normed,
                    source="cuad",
                    domain="b2b",
                    labels=labels,
                    is_hard_negative=False,
                    is_negated_safe=False,
                    category_hint="hidden_non_refundable_deposit",
                    sha256=digest,
                    mapping_confidence="high",
                    raw_source_id=f"{title}#liquidated_damages",
                )
            )
        else:
            drops["cuad_ambiguous_liquidated_damages_dropped"] += 1

    # Audit decision (2026-11-30): exclude all CUAD B2B rows from consumer training/eval splits
    drops["cuad_excluded_after_audit"] += len(rows)
    return []


def load_indian_corpus(indian_path: Path = INDIAN_PATH) -> list[ClauseRow]:
    """Load authored Indian clauses (regenerating if absent)."""
    if not indian_path.exists():
        write_indian_corpus(indian_path)
    rows: list[ClauseRow] = []
    with indian_path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(ClauseRow.model_validate_json(line))
    return rows


def run_fetch_and_verify(raw_dir: Path = RAW_DIR) -> dict[str, object]:
    """Download/verify all raw corpora, apply mapping rules, and write unified_candidates.jsonl."""
    checksums = ensure_downloads(raw_dir)
    write_indian_corpus(INDIAN_PATH)

    drops: Counter[str] = Counter()
    opp_rows = parse_opp115(raw_dir / "OPP-115_v1_0.zip", drops)
    princeton_rows = parse_princeton(raw_dir / "princeton_dark_patterns.csv", drops)
    claudette_rows = parse_claudette(
        [
            raw_dir / "lexglue_unfair_tos_train.parquet",
            raw_dir / "lexglue_unfair_tos_validation.parquet",
            raw_dir / "lexglue_unfair_tos_test.parquet",
        ],
        drops,
        seed=SEED,
    )
    cuad_rows = parse_cuad(raw_dir / "CUAD_v1.json", drops)
    indian_rows = load_indian_corpus(INDIAN_PATH)

    all_rows = opp_rows + princeton_rows + claudette_rows + cuad_rows + indian_rows

    OUT_CANDIDATES.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CANDIDATES.open("w", encoding="utf-8", newline="\n") as fh:
        for row in all_rows:
            fh.write(row.to_json_line() + "\n")

    drop_payload = {
        "dropped_by_rule": dict(sorted(drops.items())),
        "candidate_counts_pre_dedup": {
            "opp115": len(opp_rows),
            "princeton": len(princeton_rows),
            "claudette_unfair_tos": len(claudette_rows),
            "cuad": len(cuad_rows),
            "custom_indian": len(indian_rows),
            "total": len(all_rows),
        },
        "checksums": checksums,
    }
    OUT_DROP_STATS.write_text(json.dumps(drop_payload, indent=2) + "\n", encoding="utf-8")
    return drop_payload


if __name__ == "__main__":
    summary = run_fetch_and_verify()
    print(json.dumps(summary["candidate_counts_pre_dedup"], indent=2))
    print("Dropped by rule:", json.dumps(summary["dropped_by_rule"], indent=2))
