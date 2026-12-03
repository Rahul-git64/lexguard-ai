"""Measure the API process memory (RSS) after start-up, after one /api/v2/analyze, and after the case index
(BM25 + ONNX bge-small encoder) is loaded by one /api/v2/cases/search (CC-5).

Writes reports/v2_api_rss.json. Run from the repo root:  python scripts/v2_measure_rss.py
The result decides the hosting tier (design budget: 512 MB, docs/v2/DESIGN.md section 1c).
"""

from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parent.parent
PORT = 8021
DOC = ROOT / "demo_docs" / "3_predatory_bnpl_loan.txt"
OUT = ROOT / "reports" / "v2_api_rss.json"


def _rss_mb(proc: psutil.Process) -> float:
    total = proc.memory_info().rss + sum(c.memory_info().rss for c in proc.children(recursive=True))
    return round(total / 1024 / 1024, 1)


def main() -> None:
    cmd = [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(PORT),
           "--log-level", "warning"]
    server = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
    try:
        deadline = time.time() + 120
        while time.time() < deadline:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/v2/health", timeout=2).read()  # noqa: S310
                break
            except Exception:  # noqa: BLE001
                time.sleep(0.5)
        else:
            raise SystemExit("server did not start")
        proc = psutil.Process(server.pid)
        after_start = _rss_mb(proc)

        body = json.dumps({"text": DOC.read_text(encoding="utf-8"), "include_summary": False}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api/v2/analyze", data=body,
                                     headers={"Content-Type": "application/json"})
        t0 = time.perf_counter()
        urllib.request.urlopen(req, timeout=120).read()  # noqa: S310
        analyze_ms = round((time.perf_counter() - t0) * 1000, 1)
        after_analyze = _rss_mb(proc)

        finding = {"finding_id": "f1", "clause_type": "auto_renewal_trap", "title": "t", "severity": "high",
                   "weight": 25, "clause_id": "c1", "quote": "Annual memberships renew automatically.",
                   "why": "w", "source": "rule"}
        body = json.dumps({"finding": finding}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api/v2/cases/search", data=body,
                                     headers={"Content-Type": "application/json"})
        t0 = time.perf_counter()
        urllib.request.urlopen(req, timeout=120).read()  # noqa: S310
        first_search_ms = round((time.perf_counter() - t0) * 1000, 1)
        t0 = time.perf_counter()
        for _ in range(5):
            urllib.request.urlopen(req, timeout=120).read()  # noqa: S310
        warm_search_ms = round((time.perf_counter() - t0) * 1000 / 5, 1)
        after_case_index = _rss_mb(proc)
        health_url = f"http://127.0.0.1:{PORT}/api/v2/health"
        health = json.loads(urllib.request.urlopen(health_url, timeout=10).read())  # noqa: S310
        maps = [m.path.lower() for m in proc.memory_maps()]
        torch_loaded = any("torch" in m and m.endswith((".dll", ".so", ".pyd")) for m in maps)
        onnx_loaded = any("onnxruntime" in m for m in maps)
    finally:
        server.terminate()
        server.wait(timeout=20)

    report = {
        "rss_mb_after_startup": after_start,
        "rss_mb_after_one_analyze": after_analyze,
        "first_analyze_ms": analyze_ms,
        "rss_mb_after_case_index_loaded": after_case_index,
        "first_case_search_ms": first_search_ms,
        "warm_case_search_ms": warm_search_ms,
        "case_components": {k: health["components"].get(k) for k in ("case_library", "case_dense")},
        "torch_loaded_in_api_process": torch_loaded,
        "onnxruntime_loaded_in_api_process": onnx_loaded,
        "document": DOC.name,
        "model": "Track A (LightGBM + TreeSHAP); no transformer; Ollama not used (include_summary=false); "
                 "case search: BM25 + bge-small-en-v1.5 ONNX INT8 (per-channel QUInt8) via onnxruntime",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "design_budget_mb": 512,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
