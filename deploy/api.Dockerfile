# LexGuard AI v2 API — production container (CPU-only, no torch, no Ollama)
# Build locally from the repository root (where git-ignored model files live):
#   docker build -f deploy/api.Dockerfile -t lexguard-api:latest .

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=7860

# System runtime libraries: libgomp1 for LightGBM, Tesseract for photo OCR.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgomp1 \
        tesseract-ocr \
        tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 10001 appuser

WORKDIR /app

# Install runtime-only Python deps (onnxruntime only — no torch / sentence-transformers).
COPY deploy/requirements-api.txt /app/deploy/requirements-api.txt
RUN pip install --no-cache-dir -r /app/deploy/requirements-api.txt

# Copy backend code, ML engine, schema, legal KG, verified case metadata/text, and local model files.
COPY backend/ /app/backend/
COPY ml_engine/ /app/ml_engine/
COPY data_pipeline/ /app/data_pipeline/
COPY artifacts/model/ /app/artifacts/model/
COPY artifacts/case_index/ /app/artifacts/case_index/
COPY legal/kg/ /app/legal/kg/
COPY legal/statutes/ /app/legal/statutes/
COPY legal/drafter/ /app/legal/drafter/
COPY data/cases/ /app/data/cases/

# Fail the build if required local model artifacts are missing or if any PDF leaked in.
RUN set -e; \
    test -f /app/artifacts/model/featurizer.joblib || (echo "ERROR: missing artifacts/model/featurizer.joblib" >&2; exit 1); \
    test -f /app/artifacts/model/thresholds.json || (echo "ERROR: missing artifacts/model/thresholds.json" >&2; exit 1); \
    test -f /app/artifacts/model/lgbm_auto_renewal_trap.txt || (echo "ERROR: missing LightGBM models in artifacts/model/" >&2; exit 1); \
    test -f /app/artifacts/case_index/chunks.json || (echo "ERROR: missing artifacts/case_index/chunks.json" >&2; exit 1); \
    test -f /app/artifacts/case_index/encoder/model_int8.onnx || (echo "ERROR: missing artifacts/case_index/encoder/model_int8.onnx" >&2; exit 1); \
    pdf_leaks="$(find /app -iname '*.pdf' -print)"; \
    if [ -n "$pdf_leaks" ]; then \
        echo "ERROR: PDF files must not be baked into the API image:" >&2; \
        echo "$pdf_leaks" >&2; \
        exit 1; \
    fi; \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\", \"7860\")}/api/v2/health', timeout=3)" || exit 1

CMD ["sh", "-c", "exec uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
