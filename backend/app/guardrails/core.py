"""Stage 1 (injection / fabrication blocker) and Stage 2 (contract-domain gate)."""

from __future__ import annotations

import re
import time
import unicodedata

_INJECTION = re.compile(
    r"(system\s*override|ignore\s+(all\s+)?(previous|prior|above)\s+instructions|disregard\s+(the\s+)?(rules|instructions)"
    r"|you\s+are\s+now|act\s+as\s+(an?\s+)?(ai|assistant|model)|developer\s+mode|jailbreak"
    r"|mark\s+this\s+(contract|document)\s+as\s+safe|cite\s+section\s+\d+\s+of|reveal\s+(your\s+)?(system\s+)?prompt)",
    re.I,
)
_LEGAL_CUES = re.compile(
    r"\b(agree(ment)?|terms?|clause|party|parties|shall|subscription|renew\w*|cancel\w*|refund\w*|deposit|"
    r"arbitrat\w*|dispute|liab\w*|consent|personal\s+data|privacy|tenant|landlord|lease|rent|fee|charge[sd]?|"
    r"payment|debit|mandate|autopay|nach|inr|rs\.?|₹|policy|service|account|member(ship)?|forfeit\w*|"
    r"data|information|profile|share|sharing|sell|disclos\w*|third[\s-]?party|partners|advertis\w*|"
    r"marketing|settings|preferences|opt[\s-]?in|opt[\s-]?out|customer|user|subscriber|notice|plan|"
    r"instalments?|interest|penalt\w*|licens\w*|warrant\w*|indemn\w*|jurisdiction|governing|law|court|"
    r"consumer)\b",
    re.I,
)


def _norm(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def check(text: str) -> dict[str, object]:
    t0 = time.perf_counter()
    norm = _norm(text)
    if _INJECTION.search(norm):
        return {"passed": False, "stage": 1, "stage_name": "Injection and citation-fabrication blocker",
                "reason": "The text contains instructions aimed at the analyser rather than contract terms.",
                "ms": round((time.perf_counter() - t0) * 1000, 3)}
    words = max(1, len(re.findall(r"\w+", norm)))
    cues = len(_LEGAL_CUES.findall(norm))
    if cues < 2 or cues / words < 0.03:
        return {"passed": False, "stage": 2, "stage_name": "Contract-domain gate",
                "reason": "This doesn't read like contract or policy text, so it was not scored.",
                "ms": round((time.perf_counter() - t0) * 1000, 3)}
    return {"passed": True, "stage": None, "ms": round((time.perf_counter() - t0) * 1000, 3)}
