# ruff: noqa: E501
"""Build the case-library search index (docs/v2/DESIGN.md section 1c, CC-5).

    python scripts/v2/build_case_index.py [--bm25-only]

Reads data/cases/*/text.txt (+ meta.json, or meta.draft.json for cases not yet reviewed) and writes
artifacts/case_index/:
  chunks.json     chunk spans (case_id, char_start, char_end, n_words) + BM25 terms
  dense.npy       float16 chunk vectors (bge-small-en-v1.5, CLS, L2-normalised) - if the encoder loads
  stripped.json   the page-number / header / footer lines skipped for chunk text (offsets into text.txt)
  MANIFEST.json   per-case sha256 of text.txt, status, chunk count; model name + licence; tau; memory

Chunk vectors are computed offline with sentence-transformers (allowed offline); the API embeds queries
with the ONNX export in artifacts/case_index/encoder/ (scripts/v2/export_case_encoder.py). If neither
loads, the index is BM25-only and MANIFEST.dense.available is false.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import psutil

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.v2.case_index import (  # noqa: E402
    CASES_DIR,
    INDEX_DIR,
    MAX_WORDS,
    MIN_WORDS,
    OVERLAP,
    chunk_text,
    load_case_library,
    terms,
)


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _rss_mb() -> float:
    return round(psutil.Process().memory_info().rss / 2**20, 1)


def _embed(texts: list[str], enc_dir: Path) -> tuple[np.ndarray, str]:
    info = json.loads((enc_dir / "ENCODER.json").read_text(encoding="utf-8"))
    try:
        from huggingface_hub import snapshot_download
        from sentence_transformers import SentenceTransformer

        snap = snapshot_download(info["model_id"], revision=info["revision"], local_files_only=True)
        model = SentenceTransformer(snap, device="cpu")
        vecs = model.encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vecs, dtype=np.float32), "sentence-transformers"
    except Exception as exc:  # noqa: BLE001
        print(f"sentence-transformers unavailable ({exc}); using the ONNX encoder")
        from backend.app.v2.case_index import OnnxEncoder

        return OnnxEncoder(enc_dir).encode(texts), "onnxruntime"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bm25-only", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    rss0 = _rss_mb()
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    old = INDEX_DIR / "MANIFEST.json"
    old_manifest = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}

    lib = load_case_library(CASES_DIR)
    chunks, stripped, cases = [], {}, {}
    for cid, entry in lib.items():
        text = entry["text"]
        cs, junk = chunk_text(text)
        for c in cs:
            assert text[c["char_start"]: c["char_end"]].split()[0] == c["text"].split()[0]
            chunks.append({"case_id": cid, "char_start": c["char_start"], "char_end": c["char_end"],
                           "n_words": c["n_words"], "terms": terms(c["text"]), "_text": c["text"]})
        stripped[cid] = [[s, e, line] for s, e, line in junk]
        meta = entry["meta"]
        cases[cid] = {
            "status": entry["status"], "meta_file": "meta.json" if entry["status"] != "draft" else "meta.draft.json",
            "text_sha256": _sha((CASES_DIR / cid / "text.txt").read_bytes()),
            "original_sha256": meta.get("sha256"), "chunks": len(cs), "chars": len(text),
            "stripped_lines": len(junk), "clause_types": meta.get("clause_types", []) if entry["status"] != "draft" else [],
        }
    print(f"{len(lib)} cases, {len(chunks)} chunks")

    enc_dir = INDEX_DIR / "encoder"
    dense = {"available": False, "reason": "--bm25-only"}
    if not args.bm25_only:
        if not (enc_dir / "model.onnx").exists():
            dense = {"available": False, "reason": "no ONNX encoder; run scripts/v2/export_case_encoder.py"}
        else:
            try:
                vecs, how = _embed([c["_text"] for c in chunks], enc_dir)
                np.save(INDEX_DIR / "dense.npy", vecs.astype(np.float16))
                info = json.loads((enc_dir / "ENCODER.json").read_text(encoding="utf-8"))
                dense = {"available": True, "model_id": info["model_id"], "revision": info["revision"],
                         "licence": info["licence"], "licence_source": info["licence_source"],
                         "onnx_sha256": info["onnx_sha256"], "dim": int(vecs.shape[1]), "dtype": "float16",
                         "serve_onnx_file": info.get("serve_onnx_file", "model.onnx"),
                         "serve_onnx_sha256": info.get("int8_sha256") if info.get("serve_onnx_file") == "model_int8.onnx" else info["onnx_sha256"],
                         "query_encoder_parity_vs_sentence_transformers": info.get("int8_parity_min_cosine_vs_sentence_transformers")
                         if info.get("serve_onnx_file") == "model_int8.onnx" else info["parity_min_cosine_vs_sentence_transformers"],
                         "chunk_vectors_built_with": how,
                         "dense_npy_sha256": _sha((INDEX_DIR / "dense.npy").read_bytes())}
            except Exception as exc:  # noqa: BLE001
                dense = {"available": False, "reason": f"encoder failed to load: {type(exc).__name__}: {exc}"}
    if not dense["available"] and (INDEX_DIR / "dense.npy").exists():
        (INDEX_DIR / "dense.npy").unlink()

    for c in chunks:
        del c["_text"]
    chunks_bytes = json.dumps({"chunks": chunks}, ensure_ascii=False).encode("utf-8")
    (INDEX_DIR / "chunks.json").write_bytes(chunks_bytes)
    (INDEX_DIR / "stripped.json").write_text(json.dumps(stripped, ensure_ascii=False, indent=0), encoding="utf-8")

    manifest = {
        "built_on": date.today().isoformat(),
        "builder": "scripts/v2/build_case_index.py",
        "chunking": {"min_words": MIN_WORDS, "max_words": MAX_WORDS, "overlap_words": OVERLAP,
                     "boundaries": "paragraph > sentence > any word, never inside an open quote",
                     "stripped": "page numbers, lone punctuation, header/footer lines repeated 3+ times (see stripped.json)"},
        "lexical": {"method": "Okapi BM25", "k1": 1.5, "b": 0.75},
        "fusion": {"method": "RRF", "k": 60, "top_n_each": 50, "clause_type_boost": "1/(k+1)"},
        "dense": dense,
        "tau_dense": old_manifest.get("tau_dense"),
        "tau_tuning": old_manifest.get("tau_tuning"),
        "n_cases": len(cases), "n_chunks": len(chunks),
        "status_counts": {s: sum(1 for c in cases.values() if c["status"] == s) for s in sorted({c["status"] for c in cases.values()})},
        "chunks_json_sha256": _sha(chunks_bytes),
        "cases": cases,
        "build_memory": {"rss_start_mb": rss0, "rss_end_mb": _rss_mb(), "seconds": round(time.time() - t0, 1),
                         "note": "build-time process (sentence-transformers + torch); serve-time memory is in reports/v2_api_rss.json"},
        "index_bytes": {"chunks_json": len(chunks_bytes),
                        "dense_npy": (INDEX_DIR / "dense.npy").stat().st_size if dense["available"] else 0},
    }
    (INDEX_DIR / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("n_cases", "n_chunks", "status_counts", "build_memory", "index_bytes")}, indent=2))
    print("dense:", dense.get("available"), dense.get("reason", dense.get("model_id")))


if __name__ == "__main__":
    main()
