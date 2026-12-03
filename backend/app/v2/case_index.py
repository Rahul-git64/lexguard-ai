# ruff: noqa: E501
"""Case library index and hybrid retrieval (docs/v2/DESIGN.md section 1c, CC-5).

Shared by the offline builder (scripts/v2/build_case_index.py) and the API, so chunk offsets are
computed by exactly one piece of code.

- Chunks: ~120-220 words, 30-word overlap, ending on a paragraph or sentence boundary and never inside
  an open quotation. Page numbers and repeated header/footer lines are skipped for the chunk *text*,
  but every chunk keeps (char_start, char_end) into the untouched text.txt, so the passage shown to a
  user is always text.txt[char_start:char_end].
- Lexical: Okapi BM25 (own implementation, k1=1.5, b=0.75).
- Dense: BAAI/bge-small-en-v1.5 run with onnxruntime + `tokenizers` only (no torch at serve time); queries
  use the INT8 export when its parity check passed (ENCODER.json serve_onnx_file), chunk vectors are fp32-built.
  If the encoder cannot load, search runs BM25-only and /health reports case_dense: unavailable.
- Fusion: RRF (k=60) over BM25 top-50 and dense top-50, +1/(k+1) boost for chunks of cases linked
  to the finding's clause type (directly or via a RELATED_TO dark pattern); grouped by case.
- Threshold: a case is returned only if its best chunk's cosine >= tau_dense, or its best BM25 score
  is in the top decile for the query and the case is linked to the clause type. Never padded.
- Only cases with status "verified" are returned, unless LEXGUARD_INCLUDE_UNVERIFIED=1 (local
  testing only): then "collected" cases are included with "[UNVERIFIED] " before the title.
"""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CASES_DIR = ROOT / "data" / "cases"
INDEX_DIR = ROOT / "artifacts" / "case_index"

MIN_WORDS, MAX_WORDS, OVERLAP = 120, 220, 30
RRF_K, TOP_N = 60, 50
NO_MATCH_NOTE = "No close matches in our library for this clause."
UNVERIFIED_PREFIX = "[UNVERIFIED] "
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


def include_unverified() -> bool:
    """Dev aid only. Off by default; never set in deploy config."""
    return os.environ.get("LEXGUARD_INCLUDE_UNVERIFIED", "").strip() == "1"


# --------------------------------------------------------------------------- text cleaning + chunking
_PAGE_NO = re.compile(r"(page\s*)?[-–(]?\s*\d{1,3}\s*[-–)]?(\s*(of|/)\s*\d{1,3})?", re.I)
_LIST_MARK = re.compile(r"[(\[]?([ivxlc]+|\d+|[a-z])[.)\]]", re.I)
_SENT_END = re.compile(r"[.?!;:][\"'”’)]*$")


def junk_lines(text: str) -> list[tuple[int, int, str]]:
    """(start, end, line) of lines skipped for chunk text: page numbers, lone punctuation, and
    header/footer lines repeated 3+ times in the document. Offsets are into `text`."""
    lines: list[tuple[int, int, str]] = []
    pos = 0
    for raw in text.splitlines(keepends=True):
        body = raw.rstrip("\r\n")
        lines.append((pos, pos + len(body), body.strip()))
        pos += len(raw)
    repeats = Counter(s for _, _, s in lines if s)
    out = []
    for start, end, s in lines:
        if not s:
            continue
        if _PAGE_NO.fullmatch(s) or (len(s) <= 3 and not any(ch.isalnum() for ch in s)):
            out.append((start, end, s))
        elif repeats[s] >= 3 and 4 <= len(s) <= 80 and any(ch.isalpha() for ch in s) and not _LIST_MARK.fullmatch(s):
            out.append((start, end, s))
    return out


def _words(text: str, junk: list[tuple[int, int, str]]) -> list[tuple[int, int]]:
    mask = bytearray(len(text))
    for s, e, _ in junk:
        mask[s:e] = b"\x01" * (e - s)
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text) if not mask[m.start()]]


def chunk_text(text: str) -> tuple[list[dict], list[tuple[int, int, str]]]:
    """Split one case text into chunks. Returns (chunks, junk_lines). Each chunk:
    {char_start, char_end, n_words, text} where text is the cleaned chunk text used for BM25/dense."""
    junk = junk_lines(text)
    words = _words(text, junk)
    n = len(words)
    if n == 0:
        return [], junk
    para_end = [False] * n
    sent_end = [False] * n
    in_quote = [False] * n
    depth, straight = 0, False
    for i, (s, e) in enumerate(words):
        w = text[s:e]
        depth = max(depth + w.count("“") - w.count("”"), 0)
        if w.count('"') % 2:
            straight = not straight
        gap = text[e: words[i + 1][0]] if i + 1 < n else "\n\n"
        para_end[i] = bool(re.search(r"\n[ \t]*\r?\n", gap)) or i + 1 == n
        sent_end[i] = bool(_SENT_END.search(w))
        in_quote[i] = depth > 0 or straight
        if para_end[i]:
            depth, straight = 0, False  # an unbalanced (OCR) quote does not leak into the next paragraph

    def pick_end(s: int) -> int:
        lo, hi = s + MIN_WORDS - 1, min(s + MAX_WORDS - 1, n - 1)
        rng = range(hi, lo - 1, -1)
        for ok in (lambda j: para_end[j] and not in_quote[j], lambda j: sent_end[j] and not in_quote[j],
                   lambda j: not in_quote[j], lambda j: para_end[j], lambda j: sent_end[j]):
            for j in rng:
                if ok(j):
                    return j
        return hi

    chunks, s = [], 0
    while s < n:
        e = n - 1 if n - s <= MAX_WORDS else pick_end(s)
        chunks.append({
            "char_start": words[s][0], "char_end": words[e][1], "n_words": e - s + 1,
            "text": " ".join(text[a:b] for a, b in words[s: e + 1]),
        })
        if e == n - 1:
            break
        s = max(e + 1 - OVERLAP, s + 1)
    return chunks, junk


# --------------------------------------------------------------------------- BM25
_STOP = set("""a an the and or of to in on for by with as at from is are was were be been being it its this that these
those which who whom whose shall will may can not no nor but if then than so such any all each other into upon
under over has have had do does did their they them he she his her we our you your i also there here""".split())


def terms(text: str) -> list[str]:
    out = []
    for t in re.findall(r"[a-z0-9]+", text.lower()):
        if t in _STOP or len(t) < 2:
            continue
        if len(t) > 4 and t.endswith("ies"):
            t = t[:-3] + "y"
        elif len(t) > 5 and t.endswith("ing"):
            t = t[:-3]
        elif len(t) > 4 and t.endswith("ed"):
            t = t[:-2]
        elif len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]
        out.append(t)
    return out


@dataclass
class BM25:
    docs: list[Counter]
    k1: float = 1.5
    b: float = 0.75
    idf: dict[str, float] = field(default_factory=dict)
    lens: np.ndarray = field(default_factory=lambda: np.zeros(0))
    postings: dict[str, list[tuple[int, int]]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        n = len(self.docs)
        self.lens = np.array([sum(d.values()) for d in self.docs], dtype=np.float32)
        df: Counter = Counter()
        post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for i, d in enumerate(self.docs):
            for t, c in d.items():
                df[t] += 1
                post[t].append((i, c))
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.postings = dict(post)

    def scores(self, query_terms: list[str]) -> np.ndarray:
        out = np.zeros(len(self.docs), dtype=np.float32)
        avg = float(self.lens.mean()) if len(self.lens) else 1.0
        for t in set(query_terms):
            for i, c in self.postings.get(t, []):
                out[i] += self.idf[t] * c * (self.k1 + 1) / (c + self.k1 * (1 - self.b + self.b * self.lens[i] / avg))
        return out


# --------------------------------------------------------------------------- dense encoder (onnxruntime only)
class OnnxEncoder:
    """bge-small-en-v1.5 as exported by scripts/v2/export_case_encoder.py. No torch import."""

    def __init__(self, enc_dir: Path, max_len: int = 512, onnx_file: str | None = None) -> None:
        import onnxruntime as ort
        from tokenizers import Tokenizer

        if onnx_file is None:  # the file ENCODER.json names for serving (INT8 when its parity check passed)
            info_path = enc_dir / "ENCODER.json"
            info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.exists() else {}
            onnx_file = info.get("serve_onnx_file", "model.onnx")
        self.onnx_file = onnx_file

        self.tok = Tokenizer.from_file(str(enc_dir / "tokenizer.json"))
        self.tok.enable_truncation(max_length=max_len)
        self.tok.enable_padding(pad_id=0, pad_token="[PAD]")  # noqa: S106
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        opts.enable_cpu_mem_arena = False  # keeps resident memory close to the model size
        self.sess = ort.InferenceSession(str(enc_dir / onnx_file), sess_options=opts, providers=["CPUExecutionProvider"])

    def encode(self, texts: list[str], batch_size: int = 16) -> np.ndarray:
        outs = []
        for i in range(0, len(texts), batch_size):
            encs = self.tok.encode_batch(texts[i: i + batch_size])
            feed = {
                "input_ids": np.array([e.ids for e in encs], dtype=np.int64),
                "attention_mask": np.array([e.attention_mask for e in encs], dtype=np.int64),
                "token_type_ids": np.array([e.type_ids for e in encs], dtype=np.int64),
            }
            v = self.sess.run(["cls"], feed)[0]
            outs.append(v / np.linalg.norm(v, axis=1, keepdims=True).clip(min=1e-12))
        return np.vstack(outs).astype(np.float32)


# --------------------------------------------------------------------------- case library (meta + text)
def load_case_library(cases_dir: Path = CASES_DIR) -> dict[str, dict]:
    """case_id -> {meta, status, text}. meta.json wins; a case with only meta.draft.json has status
    "draft" (never shown as verified; listed as unverified under the dev flag)."""
    lib: dict[str, dict] = {}
    for d in sorted(p for p in cases_dir.iterdir() if p.is_dir()) if cases_dir.exists() else []:
        text_path = d / "text.txt"
        if not text_path.exists():
            continue
        if (d / "meta.json").exists():
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            status = meta.get("status", "collected")
        elif (d / "meta.draft.json").exists():
            meta = json.loads((d / "meta.draft.json").read_text(encoding="utf-8"))
            status = "draft"
        else:
            continue
        lib[meta.get("case_id", d.name)] = {"meta": meta, "status": status,
                                            "text": text_path.read_text(encoding="utf-8")}
    return lib


def visible(status: str, unverified_ok: bool | None = None) -> bool:
    if status == "verified":
        return True
    ok = include_unverified() if unverified_ok is None else unverified_ok
    return ok and status in ("collected", "draft")


def linked_case(meta: dict, status: str, clause_type: str | None, dp_ids: set[str]) -> bool:
    """Case concerns the clause type (meta.clause_types, reviewed metas only) or a related dark pattern."""
    if status == "draft" or not clause_type:
        return False
    return clause_type in (meta.get("clause_types") or []) or bool(dp_ids & set(meta.get("dark_patterns") or []))


def summary(case_id: str, entry: dict, relevance: float, passage: str) -> dict:
    m = entry["meta"]
    title = m.get("title", case_id)
    if entry["status"] != "verified":
        title = UNVERIFIED_PREFIX + title
    out = {"case_id": case_id, "title": title, "forum": m.get("forum", ""), "forum_type": m.get("forum_type"),
           "date": m.get("date", ""), "citation": m.get("citation"),
           "outcome": m.get("outcome") if entry["status"] != "draft" else None,
           "penalty": m.get("penalty") if entry["status"] != "draft" else None,
           "relevance": round(float(min(max(relevance, 0.0), 1.0)), 4), "matched_passage": passage,
           "source_url": m.get("source_url", "")}
    return {k: v for k, v in out.items() if v is not None}


# --------------------------------------------------------------------------- the index
class CaseIndex:
    def __init__(self, index_dir: Path = INDEX_DIR, cases_dir: Path = CASES_DIR, dense: bool | None = None) -> None:
        self.manifest = json.loads((index_dir / "MANIFEST.json").read_text(encoding="utf-8"))
        data = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
        self.chunks: list[dict] = data["chunks"]
        self.library = load_case_library(cases_dir)
        self.bm25 = BM25([Counter(c["terms"]) for c in self.chunks])
        self.case_of = np.array([c["case_id"] for c in self.chunks])
        self.tau_dense = float(self.manifest.get("tau_dense") or 1.0)  # untuned: dense never passes alone
        self.encoder: OnnxEncoder | None = None
        self.vectors: np.ndarray | None = None
        self.dense_error: str | None = None
        want_dense = dense if dense is not None else os.environ.get("LEXGUARD_CASE_DENSE", "1") != "0"
        if want_dense and self.manifest.get("dense", {}).get("available"):
            try:
                self.vectors = np.load(index_dir / "dense.npy").astype(np.float32)
                self.encoder = OnnxEncoder(index_dir / "encoder")
            except Exception as exc:  # noqa: BLE001
                self.encoder, self.vectors, self.dense_error = None, None, f"{type(exc).__name__}: {exc}"
        for c in self.chunks:  # stale index guard: offsets must still point into the same text
            entry = self.library.get(c["case_id"])
            if entry is None or len(entry["text"]) < c["char_end"]:
                raise ValueError(f"case index is stale for {c['case_id']}: rebuild with scripts/v2/build_case_index.py")

    @property
    def dense_ok(self) -> bool:
        return self.encoder is not None and self.vectors is not None

    def passage(self, i: int) -> str:
        c = self.chunks[i]
        return self.library[c["case_id"]]["text"][c["char_start"]: c["char_end"]]

    def rank(self, query: str, clause_type: str | None = None, dp_ids: set[str] | None = None) -> dict:
        """Raw ranking over all chunks (no status filter, no threshold). Used by search and by tuning."""
        dp_ids = dp_ids or set()
        bm = self.bm25.scores(terms(query))
        cos = None
        if self.dense_ok:
            q = self.encoder.encode([QUERY_INSTRUCTION + query])[0]  # type: ignore[union-attr]
            cos = self.vectors @ q  # type: ignore[operator]
        rrf = np.zeros(len(self.chunks), dtype=np.float64)
        for rank, i in enumerate([i for i in np.argsort(-bm)[:TOP_N] if bm[i] > 0]):
            rrf[i] += 1.0 / (RRF_K + rank + 1)
        if cos is not None:
            for rank, i in enumerate(np.argsort(-cos)[:TOP_N]):
                rrf[i] += 1.0 / (RRF_K + rank + 1)
        linked = {cid for cid, e in self.library.items() if linked_case(e["meta"], e["status"], clause_type, dp_ids)}
        for i in np.flatnonzero(rrf):
            if self.chunks[i]["case_id"] in linked:
                rrf[i] += 1.0 / (RRF_K + 1)
        positive = bm[bm > 0]
        decile = float(np.quantile(positive, 0.9)) if len(positive) else math.inf
        cases: dict[str, dict] = {}
        for i in np.flatnonzero(rrf):
            cid = self.chunks[i]["case_id"]
            cur = cases.get(cid)
            if cur is None or rrf[i] > cur["rrf"]:
                cases[cid] = {"case_id": cid, "chunk": int(i), "rrf": float(rrf[i]),
                              "cos": float(cos[i]) if cos is not None else None,
                              "linked": cid in linked, "best_bm25": cur["best_bm25"] if cur else 0.0}
            cases[cid]["best_bm25"] = max(cases[cid]["best_bm25"], float(bm[i]))
        ranked = sorted(cases.values(), key=lambda c: -c["rrf"])
        for c in ranked:
            c["bm25_top_decile"] = c["best_bm25"] >= decile
        return {"cases": ranked, "bm25_max": float(bm.max()) if len(bm) else 0.0}

    def passes(self, c: dict, tau: float | None = None) -> bool:
        tau = self.tau_dense if tau is None else tau
        if c["cos"] is not None and c["cos"] >= tau:
            return True
        return bool(c["bm25_top_decile"] and c["linked"])

    def search(self, query: str, clause_type: str | None = None, dp_ids: set[str] | None = None, top_k: int = 5,
               forum_type: str | None = None, year_from: int | None = None, unverified_ok: bool | None = None) -> list[dict]:
        out = []
        ranked = self.rank(query, clause_type, dp_ids)
        for c in ranked["cases"]:
            entry = self.library[c["case_id"]]
            meta = entry["meta"]
            if not visible(entry["status"], unverified_ok) or entry["status"] == "withdrawn":
                continue
            if forum_type and meta.get("forum_type") != forum_type:
                continue
            if year_from and int(str(meta.get("date", "0"))[:4] or 0) < year_from:
                continue
            if not self.passes(c):
                continue
            # dense: cosine of the best chunk; BM25-only fallback: best BM25 / top BM25 for this query
            rel = c["cos"] if c["cos"] is not None else c["best_bm25"] / max(ranked["bm25_max"], 1e-9)
            out.append(summary(c["case_id"], entry, rel, self.passage(c["chunk"])))
            if len(out) >= top_k:
                break
        return out

    def detail(self, case_id: str, unverified_ok: bool | None = None) -> dict | None:
        entry = self.library.get(case_id)
        if entry is None or not visible(entry["status"], unverified_ok):
            return None
        return case_detail(case_id, entry)


def case_detail(case_id: str, entry: dict) -> dict:
    """CaseDetail from meta + text. Passages are verbatim spans of text.txt only."""
    m, text = entry["meta"], entry["text"]
    passages = []
    for kp in m.get("key_passages") or []:
        s, e = kp.get("char_start"), kp.get("char_end")
        if isinstance(s, int) and isinstance(e, int) and text[s:e] == kp.get("text"):
            passages.append(text[s:e])
    oq = m.get("outcome_quote") if entry["status"] != "draft" else None
    if oq and oq in text and oq not in passages:
        passages.append(oq)
    lead = passages[0] if passages else text[: chunk_text(text)[0][0]["char_end"]] if text.strip() else ""
    out = summary(case_id, entry, 0.0, lead)
    if m.get("summary") and m.get("summary_author") and entry["status"] != "draft":
        out["summary"] = m["summary"]
    out["key_passages"] = passages
    out["statute_ids"] = list(m.get("statute_ids") or []) if entry["status"] != "draft" else []
    out["clause_types"] = list(m.get("clause_types") or []) if entry["status"] != "draft" else []
    return out


# --------------------------------------------------------------------------- finding -> query
def finding_query(kg, finding: dict) -> tuple[str, str | None, set[str]]:  # noqa: ANN001
    """DESIGN 1c: clause-type search terms + quote (first 300 chars) + linked provision names, plus the
    names of dark patterns RELATED_TO the clause type. Returns (query, clause_type, dark_pattern_ids)."""
    ct_id = finding.get("clause_type") or None
    ct = kg.nodes.get(ct_id) if ct_id else None
    parts: list[str] = []
    dp_ids: set[str] = set()
    if ct and ct.get("type") == "ClauseType":
        parts += ct.get("search_terms") or []
        for _, p in kg.targets(ct_id, "MAY_ENGAGE"):
            parts.append(re.sub(r"\s*\(.*?\)", "", p.get("title", "")))
        for _, dp in kg.sources(ct_id, "RELATED_TO"):
            dp_ids.add(dp["id"])
            parts.append(dp.get("name", ""))
    else:
        ct_id = None
    parts.append((finding.get("quote") or "")[:300])
    return " ".join(p for p in parts if p).strip(), ct_id, dp_ids


@lru_cache(maxsize=1)
def get_index() -> CaseIndex:
    return CaseIndex()
