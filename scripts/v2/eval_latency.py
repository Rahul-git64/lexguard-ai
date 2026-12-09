# ruff: noqa: E501
"""CC-8 evaluation 1e: latency per endpoint -> reports/v2_eval/latency.json.

In-process (FastAPI TestClient, so no network hop) on THIS machine, CPU only, no LLM (llm_mode unset, summary off).
Each call is repeated N times (default 5; the first is reported separately as 'cold'). Photo = a PNG rendered from
the fictional gym text with Pillow, read through the OCR path; skipped if OCR is not installed.
Local-LLM chat latency is measured only if Ollama answers on 127.0.0.1:11434 (see --local-chat).
"""

from __future__ import annotations

import argparse
import base64
import importlib
import io
import json
import platform
import statistics
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from backend.app.main import app  # noqa: E402

OUT = ROOT / "reports" / "v2_eval" / "latency.json"
P = "/api/v2"


def timed(fn, n: int) -> dict:
    ms = []
    for _ in range(n):
        t = time.perf_counter()
        r = fn()
        ms.append((time.perf_counter() - t) * 1000)
        if r.status_code != 200:
            return {"error": f"HTTP {r.status_code}", "detail": r.text[:200]}
    warm = ms[1:] or ms
    return {"n": n, "cold_ms": round(ms[0]), "median_ms": round(statistics.median(warm)), "max_ms": round(max(ms)),
            "min_ms": round(min(ms))}


def png_of(text: str) -> bytes | None:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    lines = [text[i:i + 80] for i in range(0, min(len(text), 1600), 80)]
    img = Image.new("RGB", (900, 26 * len(lines) + 20), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, ln in enumerate(lines):
        d.text((10, 10 + 26 * i), ln, fill="black", font=font)
    b = io.BytesIO()
    img.save(b, "PNG")
    return b.getvalue()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=5)
    args = ap.parse_args()
    c = TestClient(app)
    text = (ROOT / "demo_docs" / "2_moderate_gym_membership.txt").read_text(encoding="utf-8")
    pdf = (ROOT / "demo_docs" / "2_moderate_gym_membership.pdf").read_bytes()
    report: dict = {"machine": f"{platform.processor() or platform.machine()} / {platform.system()} {platform.release()}",
                    "python": platform.python_version(), "runs_per_call": args.n, "llm": "none (rule + classifier path)",
                    "calls": {}}
    calls = report["calls"]
    body = {"text": text, "include_summary": False}
    calls["analyze_text"] = {"input_chars": len(text), **timed(lambda: c.post(f"{P}/analyze", json=body), args.n)}
    calls["analyze_pdf"] = {"input_bytes": len(pdf), **timed(lambda: c.post(f"{P}/analyze", json={
        "file_b64": base64.b64encode(pdf).decode(), "filename": "gym.pdf", "include_summary": False}), args.n)}
    png = png_of(text)
    if png:
        calls["analyze_photo"] = {"input_bytes": len(png), **timed(lambda: c.post(f"{P}/analyze", json={
            "file_b64": base64.b64encode(png).decode(), "filename": "gym.png", "include_summary": False}), min(args.n, 3))}
    rep = c.post(f"{P}/analyze", json=body).json()
    f = rep["findings"][0]
    calls["guidance"] = timed(lambda: c.post(f"{P}/findings/guidance", json={"finding": f}), args.n)
    calls["case_search"] = timed(lambda: c.post(f"{P}/cases/search", json={"finding": f, "top_k": 3}), args.n)
    from tests.drafter_v2.fixtures import request as draft_req
    calls["draft"] = timed(lambda: c.post(f"{P}/draft", json=draft_req("legal_notice")), args.n)
    chat = importlib.import_module("scripts.v2.eval_chat")
    cb = chat.request_body("Can they keep charging my card?", None)
    chat.A.llm.resolve = lambda _m: None
    calls["chat_retrieval_only"] = timed(lambda: c.post(f"{P}/chat", json=cb), args.n)
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=2):
            report["ollama_up"] = True
    except Exception:  # noqa: BLE001
        report["ollama_up"] = False
        calls["chat_local"] = {"skipped": "Ollama not running during this measurement"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for k, v in calls.items():
        print(k, v)


if __name__ == "__main__":
    main()
