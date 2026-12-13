# ruff: noqa: E501
"""LexGuard AI analysis pipeline: text/PDF/photo -> plain-English summary, verified findings, risk score.

Everything runs locally. The optional language model is served by Ollama on localhost; if it is not
running, the deterministic findings and score still work.
"""

from __future__ import annotations

import base64
import json
import os
import re
import urllib.request

from backend.app import legal

OLLAMA_URL = os.environ.get("UNTRAP_OLLAMA_URL", "http://127.0.0.1:11434")
PREFERRED = ["qwen3:4b", "qwen2.5:3b", "llama3.2:3b", "phi3.5", "gemma2:2b", "qwen2.5:7b", "llama3.1:8b", "mistral"]
LLM_CHAR_BUDGET = 3200

PLAIN = {
    "auto_renewal_trap": "You may be charged again automatically, and stopping it could be harder than signing up was.",
    "data_selling": "Your personal information may be passed to other companies, for example for advertising.",
    "forced_arbitration": "If something goes wrong, you may be pushed into a private dispute process instead of a consumer court.",
    "hidden_non_refundable_deposit": "Money you paid upfront may be kept, in part or in full, regardless of actual damage or loss.",
}
LABEL_NAMES = {
    "auto_renewal_trap": "Auto-renewal trap",
    "data_selling": "Data selling",
    "forced_arbitration": "Forced arbitration",
    "hidden_non_refundable_deposit": "Deposit forfeiture",
}

# CC-11: recurring charges with no reminder, or cancellable only offline (maps to auto_renewal_trap).
_NO_REMINDER = (
    r"\bno (pre-?debit |prior |advance )?(reminder|alert)s?\b"
    r"|\bwithout (any |a |prior |further |advance )*(reminder|alert)\b"
    r"|\b(will|shall) not (send|give|provide|issue) (you )?(a |any )?(prior |advance |pre-?debit )?(reminder|alert)"
    r"|\breminders? (will|shall) not be (sent|given|provided|issued)"
    r"|\b(debit|charge|renew|deduct)\w*\b[^.]{0,80}\bwithout (any |a |prior |further |advance )*(notice|intimation|notification)"
    r"|\bno (prior |advance )?(notice|intimation|notification)\b[^.]{0,40}\b(before|prior to)\b[^.]{0,30}\b(debit|charge|renew|deduct)"
)
_OFFLINE_WAY = r"(visit\w*|in person|branch|(registered |speed )?post\b|letter|phone|telephone|calling)"
_OFFLINE_ONLY = (
    r"(?<!un)\b(cancel\w*|unsubscri\w*|discontinu\w*)\b(?![^.]{0,160}\b(online|in[- ]the[- ]app|in[- ]app|e-?mail|website)\b)"
    r"[^.]{0,80}\b(only|solely)\b[^.]{0,60}\b" + _OFFLINE_WAY
)
RECURRING = re.compile(r"\b(subscri\w*|membership|renew\w*|auto[- ]?(debit|pay|renew\w*)|e-?nach|mandate|recurring|"
                       r"instal?ments?|standing instruction|(every|each) (month|year)|monthly|annual\w*|debit(s|ed)?)\b", re.I)
# rules that only count when the whole document is about a recurring charge
NEEDS_CONTEXT = {"autodebit_no_reminder": RECURRING}

# Deterministic detectors for common one-sided terms (each match is quoted from the document).
RULES: list[tuple[str, str, int, str, re.Pattern[str]]] = [
    ("autodebit_no_reminder", "Charged without a reminder, or hard to cancel", 18,
     "Money can be taken again without a warning first, or you can stop it only by going somewhere, posting a letter or phoning.",
     re.compile(f"{_NO_REMINDER}|{_OFFLINE_ONLY}", re.I)),
    ("unilateral_change", "They can change the rules", 12,
     "The company can change these terms whenever it wants, and you may be bound by the new version.",
     re.compile(r"\b(may|can|reserve[s]? the right to)\b[^.]{0,60}\b(change|modify|amend|update|revise)\b[^.]{0,60}\b(terms|agreement|policy|these)\b[^.]{0,60}\b(any time|anytime|sole discretion|without (prior )?notice)", re.I)),
    ("account_termination", "They can close your account", 12,
     "Your account or access can be suspended or closed at the company's discretion, possibly without warning.",
     re.compile(r"\b(suspend|terminate|disable|ban|close)\b[^.]{0,80}\b(account|access|membership|service)\b[^.]{0,80}\b(any time|anytime|sole discretion|without (prior )?(notice|warning)|immediately|for any reason)", re.I)),
    ("virtual_currency", "Virtual money is not refundable", 15,
     "Money spent on in-app coins, credits or virtual items is usually not refundable and may be lost if your account is closed.",
     re.compile(r"(\b(virtual (currency|items?|goods)|in-app (currency|purchases?)|credits|coins|tokens|robux|gems)\b[^.]{0,120}\b(non-?refundable|no refunds?|not refundable|no (cash|monetary) value|forfeit)|\b(non-?refundable|no refunds?)\b[^.]{0,120}\b(virtual|credits|coins|tokens|in-app))", re.I)),
    ("content_license", "They get rights over your content", 10,
     "Things you upload or create can be used by the company, often for free and permanently.",
     re.compile(r"\b(perpetual|irrevocable|royalty-free|worldwide)\b[^.]{0,120}\b(licen[cs]e|right)\b[^.]{0,120}\b(content|material|creations?|uploads?|submissions?)", re.I)),
    ("liability_limit", "Their responsibility is limited", 8,
     "If something goes wrong, the company limits how much it is responsible for, sometimes to very little.",
     re.compile(r"\b(in no event|(shall|will|is|are) not be liable|(shall|will) not be responsible for any (loss|damage)|limitation of liability|maximum (aggregate )?liability|liability shall (not exceed|be limited))", re.I)),
    ("agree_by_using", "Using it means you agreed", 6,
     "Simply using the service counts as accepting everything in this document.",
     re.compile(r"\bby (using|accessing|continuing|downloading|registering|clicking)\b[^.]{0,80}\b(you )?(agree|accept|consent)", re.I)),
    ("class_waiver", "You can't join group complaints", 12,
     "You give up the right to join other users in a group (class) case against the company.",
     re.compile(r"\b(class action|class-wide|representative action|collective action)\b[^.]{0,80}\b(waive\w*|not|no)\b|\b(waive\w*|give up)\b[^.]{0,80}\bclass", re.I)),
    ("deposit_forfeit", "You could lose your deposit", 18,
     "Your deposit can be kept in full or in part, whatever the actual damage or loss.",
     re.compile(r"\b(deposit|advance)\b[^.]{0,120}\b(forfeit\w*|shall not be (refunded|returned)|non-?refundable)|\b(forfeit\w*)\b[^.]{0,80}\b(deposit|advance)\b|\bdeduct\w*\b[^.]{0,120}\b(irrespective|regardless)\b", re.I)),
    ("one_sided_arbitrator", "The other side picks the judge", 18,
     "Disputes go to an arbitrator chosen by the company or landlord, not by both of you.",
     re.compile(r"\barbitrat\w*\b[^.]{0,120}\b(appointed|nominated|chosen|selected)\b[^.]{0,40}\b(by|of)\s+(the\s+)?(company|landlord|lender|licensor|owner|bank|us|we|its|platform|service provider)\b|\bunilaterally appointed\b", re.I)),
    ("price_increase", "Price can go up on renewal", 10,
     "When it renews, you may be charged a new, higher price instead of what you agreed to today.",
     re.compile(r"\brenew\w*\b[^.]{0,80}\b(then[- ]current|prevailing|current|revised|new)\s+(price|rate|fee|tariff)s?\b", re.I)),
    ("no_refunds", "Payments are final", 10,
     "Money you pay may not be refunded, and access or purchases can be taken away without compensation.",
     re.compile(r"\b(non-?refundable|not refundable|no refunds?)\b|\b(purchases?|payments?|fees?|subscriptions?)\b[^.]{0,80}\bfinal\b|\b(revoke|remove|forfeit)\w*\b[^.]{0,120}\bwithout\b[^.]{0,40}\b(refund|compensation)", re.I)),
    ("penalty_fee", "Penalties or extra charges", 8,
     "There are fees or penalties you may have to pay, for example for late payment or leaving early.",
     re.compile(r"\b(late fee|penalty|termination fee|cancellation (fee|charge)|processing fee|liquidated damages)\b", re.I)),
]

QUESTION_BANK = {
    "autodebit_no_reminder": "Will I get a reminder before every debit, and can I cancel online or in the app?",
    "auto_renewal_trap": "How do I cancel, and will I get a reminder before every automatic payment?",
    "data_selling": "Who exactly will you share my personal data with, and can I say no?",
    "forced_arbitration": "Can I still go to a consumer court if there's a dispute?",
    "hidden_non_refundable_deposit": "Exactly when and how will my deposit be returned, and what can be deducted?",
    "unilateral_change": "Will you notify me before changing these terms, and can I leave without penalty if I disagree?",
    "account_termination": "Under what conditions can my account be closed, and what happens to my money and data?",
    "virtual_currency": "What happens to coins or credits I've paid for if my account is closed?",
    "content_license": "Do I keep ownership of what I create or upload?",
    "liability_limit": "What happens if your service causes me a loss?",
    "class_waiver": "Can I join other customers in a complaint if many of us are affected?",
    "penalty_fee": "What are all the fees and penalties, in rupees?",
    "deposit_forfeit": "Exactly when can my deposit be kept, and will deductions be based on actual bills?",
    "one_sided_arbitrator": "Can we choose the arbitrator together, and can I still go to a consumer court or rent court?",
    "price_increase": "Will the price stay the same when it renews, and will you tell me before it changes?",
    "no_refunds": "In what situations can I get a refund, and what happens to what I paid if my account is closed?",
}


# ----------------------------------------------------------------------------- input
def extract_text(filename: str, b64: str) -> tuple[str, dict[str, object]]:
    data = base64.b64decode(b64.split(",", 1)[-1])
    name = filename.lower()
    if name.endswith(".pdf"):
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        pages = [p.get_text("text") for p in doc]
        text = "\n".join(pages)
        info: dict[str, object] = {"source": "pdf", "pages": len(pages), "ocr": False}
        if len(text.strip()) < 40:  # scanned PDF: OCR each page image
            imgs = [p.get_pixmap(dpi=200).tobytes("png") for p in doc]
            text = "\n".join(_ocr(i) for i in imgs)
            info["ocr"] = True
        return text, info
    if name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")):
        return _ocr(data), {"source": "image", "pages": 1, "ocr": True}
    return data.decode("utf-8", errors="ignore"), {"source": "text-file", "pages": 1, "ocr": False}


def _ocr(image_bytes: bytes) -> str:
    try:
        import io

        import pytesseract
        from PIL import Image, ImageOps

        import shutil

        if not shutil.which("tesseract"):
            for cand in (os.environ.get("TESSERACT_CMD", ""),
                         r"C:\Tesseract-OCR\tesseract.exe",
                         r"C:\Tesseract\tesseract.exe",
                         r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                         r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                         os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe")):
                if cand and os.path.exists(cand):
                    pytesseract.pytesseract.tesseract_cmd = cand
                    break
        img = ImageOps.grayscale(Image.open(io.BytesIO(image_bytes)))
        if max(img.size) < 1600:  # small phone screenshots read better when enlarged
            img = img.resize((img.width * 2, img.height * 2))
        return pytesseract.image_to_string(img)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            "Couldn't read text from the image. Tesseract OCR may not be installed on this laptop."
        ) from exc


# ----------------------------------------------------------------------------- analysis
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def rule_findings(clauses: list[str]) -> list[dict[str, object]]:
    found: dict[str, dict[str, object]] = {}
    for c in clauses:
        for key, title, weight, plain, rx in RULES:
            ctx = NEEDS_CONTEXT.get(key)
            if key not in found and rx.search(c) and (ctx is None or any(ctx.search(x) for x in clauses)):
                found[key] = {"id": key, "title": title, "plain": plain, "quote": c, "weight": weight,
                              "source": "rule", "laws": []}
    return list(found.values())


def model_findings(doc: dict[str, object]) -> list[dict[str, object]]:
    out = []
    seen: set[str] = set()
    for fc in doc.get("flagged_clauses", []):  # type: ignore[union-attr]
        for lbl in fc["labels"]:
            if lbl in seen:
                continue
            seen.add(lbl)
            p = float(fc["probabilities"][lbl])
            out.append({"id": lbl, "title": LABEL_NAMES[lbl], "plain": PLAIN[lbl], "quote": fc["text"],
                        "weight": round(10 + 20 * p), "source": "model", "probability": round(p, 2),
                        "evidence": [t["token"] for t in fc.get("shap_tokens", [])[:4]],
                        "shap_tokens": [{"token": t["token"], "weight": t["weight"]} for t in fc.get("shap_tokens", [])[:5]],
                        "laws": [{"id": s["id"], "title": s["title"], "url": s["source_url"]}
                                 for s in legal.ground([lbl], fc["text"])]})
    return out


SAFEGUARDS: dict[str, tuple[list[re.Pattern[str]], re.Pattern[str], str]] = {
    "auto_renewal_trap": (
        [re.compile(r"\b(24|twenty-four)\s*hours?\b[^.]{0,100}\b(before|prior to)\b", re.I),
         re.compile(r"\bcancel\w*\b[^.]{0,80}\b(any ?time|in the app|in-app|from (the )?(account|settings|app)|one tap|two taps|online)", re.I)],
        re.compile(r"\b(no reminder|without (any )?(reminder|notice)|only by (visiting|post|letter)|branch|in person|registered post)\b", re.I),
        "an alert before each payment and an easy way to cancel"),
    "hidden_non_refundable_deposit": (
        [re.compile(r"\b(refund|return)\w*\b[^.]{0,60}\bwithin\s+\d+\s+(days|working days)", re.I),
         re.compile(r"\b(only|solely)\b[^.]{0,80}\b(damage|repairs?)\b", re.I)],
        re.compile(r"\b(irrespective|regardless|forfeit\w*|non-?refundable|fixed (amount|deduction))\b", re.I),
        "a refund deadline and deductions only for real damage"),
    "forced_arbitration": (
        [re.compile(r"\b(may|can|free to|right to)\b[^.]{0,80}\bconsumer (commission|forum|court)", re.I)],
        re.compile(r"\b(appointed by (the )?(company|landlord|lender)|not (to )?approach|waive\w*)\b", re.I),
        "your right to go to a consumer court"),
}


# CC-12: the clause itself says the opposite (an explicit "never sell", a full refund). Each entry:
# (explicit protective wording, wording that cancels it, phrase to remove before looking for the latter, label)
CLAUSE_NEGATIONS: dict[str, tuple[re.Pattern[str], re.Pattern[str], re.Pattern[str] | None, str]] = {
    "data_selling": (
        re.compile(r"\b(never|do not|don't|does not|will not|won't|shall not)\s+(ever\s+)?(sell|rent|trade)\b"
                   r"|\bonly (if|when|after) you (give|provide)\s+(us )?(your )?(separate |explicit |express |prior )?consent\b"
                   r"|\bonly with your (separate|explicit|express|prior) consent\b", re.I),
        re.compile(r"\b(may|might|can|reserve the right to)\s+(\w+\s+){0,3}?(sell|rent|share|disclose|transfer)\b"
                   r"|\b(except|unless|however|but|other than)\b|\b(advertis\w*|data brokers?)\b"
                   r"|\b(deemed|by (using|accessing|continuing|registering|clicking|signing)|you (hereby )?(agree|consent))\b", re.I),
        None,
        "that your data is not sold, or is shared only if you separately agree",
    ),
    "hidden_non_refundable_deposit": (
        re.compile(r"\b(fully refundable|refund(ed)? in full|full refund)\b|\bwithout (any )?(deduction|forfeiture)s?\b", re.I),
        re.compile(r"\b(non-?refundable|forfeit\w*|deducts?|deducted|except|unless|however|but|subject to|less)\b"
                   r"|\bnot\s+(be\s+)?(refund|return)\w*", re.I),
        re.compile(r"\bwithout (any )?(deduction|forfeiture)s?\b", re.I),
        "that the money is refunded in full",
    ),
}


def clause_negated(label: str, clause: str) -> bool:
    """True when the flagged clause itself plainly rules out what it was flagged for."""
    rule = CLAUSE_NEGATIONS.get(label)
    if not rule:
        return False
    protective, cancels, strip, _ = rule
    return bool(protective.search(clause)) and not cancels.search(strip.sub(" ", clause) if strip else clause)


def apply_safeguards(findings: list[dict[str, object]], text: str) -> None:
    """Down-weight a model finding when the same document also contains the matching consumer safeguards."""
    for f in findings:
        if f["source"] == "model" and clause_negated(str(f["id"]), str(f["quote"])):
            f["weight"] = 4
            f["title"] = f"{f['title']} (safeguards found)"
            f["plain"] = f"This clause itself says {CLAUSE_NEGATIONS[str(f['id'])][3]}. Worth a quick check."
            f["mitigated"] = True
            continue
        sg = SAFEGUARDS.get(str(f["id"]))
        if not sg or f["source"] != "model":
            continue
        needed, damning, label = sg
        if all(rx.search(text) for rx in needed) and not damning.search(text):
            f["weight"] = 4
            f["title"] = f"{f['title']} (safeguards found)"
            f["plain"] = f"This looks like a standard, fair version: the document also promises {label}. Worth a quick check."
            f["mitigated"] = True


def score(findings: list[dict[str, object]]) -> tuple[int, str, str]:
    remaining = 1.0
    for f in findings:
        remaining *= 1 - min(0.9, float(f["weight"]) / 100)
    s = round(100 * (1 - remaining))
    if s < 25:
        return s, "Looks okay", "proceed"
    if s < 55:
        return s, "Read carefully before you agree", "caution"
    return s, "Think twice before signing", "stop"


# ----------------------------------------------------------------------------- language model
def _ollama(path: str, payload: dict | None = None, timeout: float = 5.0) -> dict:
    req = urllib.request.Request(OLLAMA_URL + path, data=json.dumps(payload).encode() if payload else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (localhost only)
        return json.loads(r.read().decode())


def pick_model() -> str | None:
    forced = os.environ.get("UNTRAP_LLM")
    if forced:
        return forced
    try:
        names = [m["name"] for m in _ollama("/api/tags").get("models", [])]
    except Exception:  # noqa: BLE001
        return None
    for p in PREFERRED:
        for n in names:
            if n == p or n.startswith(p + ":") or (":" in p and n.startswith(p)):
                return n
    return names[0] if names else None


def _excerpt(text: str, findings: list[dict[str, object]]) -> str:
    head = text[:1400]
    extra = "\n".join(str(f["quote"]) for f in findings if str(f["quote"]) not in head)
    return (head + "\n...\n" + extra)[:LLM_CHAR_BUDGET]


def _parse_llm_json(raw: str) -> dict:
    """Parse the model's JSON; if it was cut off, salvage the fields that are complete."""
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    start, end = raw.find("{"), raw.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(raw[start : end + 1])
        except json.JSONDecodeError:
            pass
    out: dict[str, object] = {}
    for key in ("what_it_is", "summary"):
        m = re.search(r'"%s"\s*:\s*"((?:[^"\\]|\\.)*)"' % key, raw)
        if m:
            out[key] = m.group(1).replace('\\"', '"')
    for key in ("key_points", "questions"):
        m = re.search(r'"%s"\s*:\s*\[(.*?)(\]|$)' % key, raw, re.S)
        if m:
            out[key] = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    if not out:
        raise ValueError("unreadable model output")
    return out


def llm_explain(text: str, findings: list[dict[str, object]]) -> dict[str, object]:
    model = pick_model()
    if not model:
        return {"available": False, "reason": "No local language model is running (Ollama)."}
    prompt = (
        "You explain legal documents to people with no legal knowledge, in very simple English "
        "(short sentences, no jargon). Read the document below and reply with JSON only, with keys:\n"
        '"what_it_is": one sentence saying what kind of document this is and between whom;\n'
        '"summary": ONE paragraph (a single string) of 3 to 4 short sentences on what the person is agreeing to;\n'
        '"key_points": up to 5 short bullet strings about money, time limits, cancellation, data and rights;\n'
        '"concerns": up to 3 objects {"issue": short title, "why": one plain sentence, '
        '"quote": an EXACT sentence copied word for word from the document};\n'
        '"questions": up to 3 questions the person should ask before signing.\n'
        "Do not invent facts that are not in the document. Do not give legal advice.\n\n"
        "DOCUMENT:\n" + _excerpt(text, findings)
    )
    try:
        r = _ollama("/api/generate", {"model": model, "prompt": prompt, "format": "json", "stream": False, "think": False,
                                      "options": {"temperature": 0, "num_ctx": 3072, "num_predict": 560}},
                    timeout=240)
        out = _parse_llm_json(str(r.get("response", "")))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "reason": f"The local language model did not respond ({type(exc).__name__})."}
    # Verifier: keep only concerns whose quote really appears in the document.
    norm_doc = _norm(text)
    kept, dropped = [], 0
    for c in out.get("concerns", []) or []:
        q = str(c.get("quote", "")).strip().strip('"')
        if len(q) >= 15 and _norm(q)[:200] in norm_doc:
            kept.append({"issue": str(c.get("issue", ""))[:80], "why": str(c.get("why", ""))[:240], "quote": q})
        else:
            dropped += 1
    return {
        "available": True,
        "model": model,
        "what_it_is": str(out.get("what_it_is", ""))[:300],
        "summary": str(out.get("summary", ""))[:1200],
        "key_points": [str(x)[:200] for x in (out.get("key_points") or [])][:6],
        "concerns": kept,
        "concerns_dropped_unverified": dropped,
        "questions": [str(x)[:200] for x in (out.get("questions") or [])][:4],
    }


def reflow(text: str) -> str:
    """Re-join lines that PDFs/OCR break mid-sentence, so each clause is a whole sentence."""
    t = text.replace("\r", "")
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\b\d{1,2}/\d{1,2}/\d{2,4},?\s+\d{1,2}:\d{2}\s*(AM|PM)?", " ", t)
    t = re.sub(r"(?m)^\s*\d{1,3}\s*/\s*\d{1,3}\s*$", " ", t)
    t = re.sub(r"(?m)^([^a-z\n]{6,80})$", r"\1.", t)  # headings (no lowercase) stand alone
    t = re.sub(r"(?<![.:;!?])\n\s*\n(?=[a-z0-9])", " ", t)  # OCR: blank line inside a sentence
    t = re.sub(r"-\n(?=[a-z])", "", t)
    t = re.sub(r"(?<![.:;!?])\n(?!\n)", " ", t)
    return re.sub(r"[ \t]+", " ", t)


def analyze(text: str, predictor, split_clauses, use_llm: bool = True, from_file: bool = False) -> dict[str, object]:
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if from_file or (len(lines) > 40 and sum(map(len, lines)) / len(lines) < 100):
        text = reflow(text)
    clauses = split_clauses(text) or [text.strip()]
    doc = predictor.predict_document(clauses, include_shap=True)
    findings = model_findings(doc)
    renewal = {_norm(str(f["quote"])) for f in findings if f["id"] == "auto_renewal_trap"}
    findings += [f for f in rule_findings(clauses)  # do not list the same clause twice as the same kind of trap
                 if not (f["id"] == "autodebit_no_reminder" and _norm(str(f["quote"])) in renewal)]
    apply_safeguards(findings, text)
    llm = llm_explain(text, findings) if use_llm else {"available": False, "reason": "Summary turned off."}
    if llm.get("available"):
        have = [_norm(str(f["quote"])) for f in findings]
        for c in llm["concerns"]:  # type: ignore[union-attr]
            q = _norm(c["quote"])
            if not any(q in h or h in q for h in have):
                have.append(q)
                findings.append({"id": "llm", "title": c["issue"] or "Worth checking", "plain": c["why"],
                                 "quote": c["quote"], "weight": 6, "source": "language model (quote verified)",
                                 "laws": []})
    s, verdict, level = score(findings)
    qs = [QUESTION_BANK[f["id"]] for f in findings if f["id"] in QUESTION_BANK and not f.get("mitigated")]
    if llm.get("available"):
        qs += [q for q in llm.get("questions", []) if q not in qs]  # type: ignore[union-attr]
    findings.sort(key=lambda f: -float(f["weight"]))
    return {
        "status": "ANALYZED",
        "n_clauses": len(clauses),
        "clauses": clauses,
        "score": s,
        "verdict": verdict,
        "level": level,
        "findings": findings,
        "agreeing_to_fallback": [PLAIN[f["id"]] for f in findings if f["id"] in PLAIN and not f.get("mitigated")],
        "questions": qs[:6],
        "llm": llm,
        "score_explained": "Each finding adds risk according to its weight (model findings weigh more when the "
        "model is more confident). The score is 100 x (1 - product of (1 - weight/100)).",
    }
