import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
if "/api/v1/analyze" not in s:
    add = '''

class AnalyzeRequest(BaseModel):
    text: str | None = Field(default=None, max_length=200_000)
    filename: str | None = None
    file_b64: str | None = None
    use_llm: bool = True


@app.get("/api/v1/llm-status")
def llm_status() -> dict[str, object]:
    from backend.app import lexguard

    model = lexguard.pick_model()
    return {"available": model is not None, "model": model}


@app.post("/api/v1/analyze")
def analyze(req: AnalyzeRequest) -> dict[str, object]:
    from backend.app import lexguard

    t0 = time.perf_counter()
    source: dict[str, object] = {"source": "pasted text", "pages": 1, "ocr": False}
    text = req.text or ""
    if req.file_b64 and req.filename:
        try:
            text, source = lexguard.extract_text(req.filename, req.file_b64)
        except Exception as exc:  # noqa: BLE001
            return {"status": "ERROR", "message": str(exc)}
    text = text.strip()
    if len(text) < 20:
        return {"status": "ERROR", "message": "No readable text was found. Try pasting the text instead."}
    gate = guardrails.check(text)
    if not gate["passed"]:
        return {"status": "REFUSED", "guardrail": gate, "source": source}
    out = lexguard.analyze(text, _predictor(), split_clauses, use_llm=req.use_llm)
    out.update({"source": source, "chars": len(text), "model": _predictor().description,
                "total_ms": round((time.perf_counter() - t0) * 1000, 1),
                "disclaimer": "Informational only, not legal advice."})
    return out
'''
    s = s.replace("\n\n@app.on_event(\"startup\")", add + "\n\n@app.on_event(\"startup\")", 1)
    s = s.replace('''        return FileResponse(STATIC_DIR / "index.html")''', '''        return FileResponse(STATIC_DIR / "lexguard.html")

    @app.get("/classic", include_in_schema=False)
    def classic() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")''')
open(p, "w", encoding="utf-8").write(s)
print("patched" if "/api/v1/analyze" in s and "lexguard.html" in s else "FAILED")
