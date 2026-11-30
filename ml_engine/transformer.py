"""Offline CPU inference for the Colab-trained transformer (ONNX INT8), verified against its MANIFEST."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from data_pipeline.schema import LABELS

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "artifacts" / "transformer"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def available(model_dir: Path = DEFAULT_DIR) -> bool:
    return (model_dir / "MANIFEST.json").exists() and (model_dir / "model_int8.onnx").exists()


class OnnxClauseTransformer:
    """Loads model_int8.onnx + tokenizer from artifacts/transformer/ (no GPU, no internet)."""

    def __init__(self, model_dir: Path = DEFAULT_DIR, verify: bool = True) -> None:
        import onnxruntime as ort
        from transformers import AutoTokenizer

        self.dir = Path(model_dir)
        self.manifest = json.loads((self.dir / "MANIFEST.json").read_text(encoding="utf-8"))
        onnx_name = self.manifest.get("active_onnx_file", "model_int8.onnx")
        onnx_path = self.dir / onnx_name
        if verify:
            for name, meta in self.manifest.get("files", {}).items():
                fp = self.dir / name
                if not fp.exists() or _sha256(fp) != meta["sha256"]:
                    raise RuntimeError(f"Transformer artifact {name} is missing or does not match MANIFEST.json")
        if list(self.manifest.get("labels", LABELS)) != list(LABELS):
            raise RuntimeError("Label order in transformer MANIFEST.json differs from data_pipeline.schema.LABELS")
        self.max_length = int(self.manifest.get("max_length", 256))
        self.model_id = str(self.manifest.get("model_id", "unknown"))
        self.tokenizer = AutoTokenizer.from_pretrained(str(self.dir), local_files_only=True)
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        opts.intra_op_num_threads = 4
        self.session = ort.InferenceSession(str(onnx_path), sess_options=opts, providers=["CPUExecutionProvider"])
        thr_path = self.dir / "thresholds.json"
        self.thresholds = json.loads(thr_path.read_text(encoding="utf-8"))["thresholds"] if thr_path.exists() else {}

    def predict_proba(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        out: list[np.ndarray] = []
        for i in range(0, len(texts), batch_size):
            enc = self.tokenizer(texts[i : i + batch_size], padding=True, truncation=True,
                                 max_length=self.max_length, return_tensors="np")
            logits = self.session.run(["logits"], {"input_ids": enc["input_ids"].astype(np.int64),
                                                   "attention_mask": enc["attention_mask"].astype(np.int64)})[0]
            out.append(1.0 / (1.0 + np.exp(-np.clip(np.asarray(logits, dtype=np.float64), -50, 50))))
        return np.vstack(out) if out else np.zeros((0, len(LABELS)))
