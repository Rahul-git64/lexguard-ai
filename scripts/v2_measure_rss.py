"""Measure the API process memory (RSS) after start-up and after one /api/v2/analyze.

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
    finally:
        server.terminate()
        server.wait(timeout=20)

    report = {
        "rss_mb_after_startup": after_start,
        "rss_mb_after_one_analyze": after_analyze,
        "first_analyze_ms": analyze_ms,
        "document": DOC.name,
        "model": "Track A (LightGBM + TreeSHAP); no transformer; Ollama not used (include_summary=false)",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "design_budget_mb": 512,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
