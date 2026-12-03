# ruff: noqa: E501
"""Export the case-library sentence encoder (BAAI/bge-small-en-v1.5) to ONNX, once, offline (CC-5).

At serve time the API loads only onnxruntime + the `tokenizers` tokenizer.json, never torch
(memory budget: docs/v2/DESIGN.md section 1c). Torch / transformers are needed only here.

    python scripts/v2/export_case_encoder.py            # -> artifacts/case_index/encoder/

Output: model.onnx (fp32, CLS output = last_hidden_state[:, 0]), model_int8.onnx (dynamic INT8, served when
its parity check passes), tokenizer.json, ENCODER.json (model id, revision, licence as read from the model card,
sha256 of both files, parity checks against sentence-transformers, serve_onnx_file).
Needs torch, transformers, sentence-transformers and onnx (build-time only; see requirements-dev.txt).
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "case_index" / "encoder"
MODEL_ID = "BAAI/bge-small-en-v1.5"
PARITY_TEXTS = [
    "The subscription renews automatically and the amount is debited every month.",
    "Represent this sentence for searching relevant passages: no refund after cancellation",
    "The Central Authority directs the company to discontinue the dark pattern.",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _card_licence(snapshot: Path) -> str:
    readme = (snapshot / "README.md").read_text(encoding="utf-8")
    m = re.search(r"^license:\s*(\S+)\s*$", readme, re.M)
    if not m:
        raise SystemExit("model card has no 'license:' field - check it by hand before using the model")
    return m.group(1)


def main() -> None:
    import torch
    from huggingface_hub import snapshot_download
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModel

    snapshot = Path(snapshot_download(MODEL_ID, allow_patterns=[
        "*.json", "*.txt", "README.md", "model.safetensors", "1_Pooling/*"]))
    licence = _card_licence(snapshot)
    pooling = json.loads((snapshot / "1_Pooling" / "config.json").read_text(encoding="utf-8"))
    if not pooling.get("pooling_mode_cls_token"):
        raise SystemExit("expected CLS pooling for bge-small-en-v1.5")

    OUT.mkdir(parents=True, exist_ok=True)
    model = AutoModel.from_pretrained(str(snapshot)).eval()

    class ClsEncoder(torch.nn.Module):
        def __init__(self, m: torch.nn.Module) -> None:
            super().__init__()
            self.m = m

        def forward(self, input_ids, attention_mask, token_type_ids):  # noqa: ANN001, ANN202
            return self.m(input_ids=input_ids, attention_mask=attention_mask,
                          token_type_ids=token_type_ids).last_hidden_state[:, 0]

    dummy = {k: torch.ones(2, 16, dtype=torch.long) for k in ("input_ids", "attention_mask", "token_type_ids")}
    onnx_path = OUT / "model.onnx"
    torch.onnx.export(
        ClsEncoder(model), (dummy["input_ids"], dummy["attention_mask"], dummy["token_type_ids"]),
        str(onnx_path), input_names=["input_ids", "attention_mask", "token_type_ids"], output_names=["cls"],
        dynamic_axes={n: {0: "batch", 1: "seq"} for n in ("input_ids", "attention_mask", "token_type_ids")}
        | {"cls": {0: "batch"}},
        opset_version=17, dynamo=False,
    )
    (OUT / "tokenizer.json").write_bytes((snapshot / "tokenizer.json").read_bytes())

    # parity: the ONNX encoder (as the API runs it) vs sentence-transformers
    sys.path.insert(0, str(ROOT))
    from backend.app.v2.case_index import OnnxEncoder

    b = SentenceTransformer(str(snapshot), device="cpu").encode(PARITY_TEXTS, normalize_embeddings=True)
    a = OnnxEncoder(OUT, onnx_file="model.onnx").encode(PARITY_TEXTS)
    cos = (a * b).sum(axis=1)
    if float(cos.min()) < 0.999:
        raise SystemExit(f"ONNX output differs from sentence-transformers: cos {cos}")

    # INT8 dynamic quantisation for serving (about 93 MB less resident memory than fp32, measured in CC-5).
    # Per-channel QUInt8 keeps parity ~0.997; per-tensor QInt8 dropped to ~0.96 on this model.
    # Chunk vectors stay fp32-built (sentence-transformers); only the query is embedded with this file.
    from onnxruntime.quantization import QuantType, quantize_dynamic

    int8_path = OUT / "model_int8.onnx"
    quantize_dynamic(str(onnx_path), str(int8_path), per_channel=True, weight_type=QuantType.QUInt8)
    cos8 = (OnnxEncoder(OUT, onnx_file="model_int8.onnx").encode(PARITY_TEXTS) * b).sum(axis=1)
    serve = "model_int8.onnx" if float(cos8.min()) >= 0.98 else "model.onnx"

    info = {
        "model_id": MODEL_ID,
        "revision": snapshot.name,
        "licence": licence,
        "licence_source": f"https://huggingface.co/{MODEL_ID} (model card front matter 'license: {licence}', "
                          "README section 'License': FlagEmbedding is MIT; models free for commercial use)",
        "pooling": "cls, L2-normalised",
        "query_instruction": "Represent this sentence for searching relevant passages: ",
        "dim": int(a.shape[1]),
        "onnx_file": "model.onnx",
        "onnx_sha256": _sha256(onnx_path),
        "onnx_bytes": onnx_path.stat().st_size,
        "parity_min_cosine_vs_sentence_transformers": round(float(cos.min()), 6),
        "int8_file": "model_int8.onnx",
        "int8_sha256": _sha256(int8_path),
        "int8_bytes": int8_path.stat().st_size,
        "int8_parity_min_cosine_vs_sentence_transformers": round(float(cos8.min()), 6),
        "serve_onnx_file": serve,
        "exported_on": date.today().isoformat(),
        "exporter": f"torch {torch.__version__} torch.onnx.export(dynamo=False, opset 17)",
    }
    (OUT / "ENCODER.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
