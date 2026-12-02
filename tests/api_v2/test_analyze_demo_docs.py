"""/analyze keeps the docs/DEMO_SPECTRUM.md order on the demo documents (fair < moderate < predatory)."""

from __future__ import annotations


def _analyze(client, text: str) -> dict:
    r = client.post("/api/v2/analyze", json={"text": text, "include_summary": False})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_scores_keep_spectrum_order(client, demo_texts) -> None:
    names = ("fair", "moderate", "predatory")
    fair, moderate, predatory = (_analyze(client, demo_texts[k]) for k in names)
    assert fair["score"] < moderate["score"] < predatory["score"]
    bands = (fair["band"], moderate["band"], predatory["band"])
    assert bands == ("looks_okay", "read_carefully", "think_twice")


def test_fair_document_is_mitigated(client, demo_texts) -> None:
    rep = _analyze(client, demo_texts["fair"])
    assert any(f.get("mitigated") for f in rep["findings"])


def test_predatory_model_findings(client, demo_texts) -> None:
    rep = _analyze(client, demo_texts["predatory"])
    got = {f["clause_type"] for f in rep["findings"] if f["source"] == "model"}
    assert {"data_selling", "auto_renewal_trap", "forced_arbitration"} <= got
    for f in rep["findings"]:
        if f["source"] == "model":
            assert f["reasons"] and 0 <= f["confidence"] <= 1


def test_v1_still_works(client, demo_texts) -> None:
    r = client.post("/api/v1/analyze", json={"text": demo_texts["predatory"], "use_llm": False})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ANALYZED" and body["score"] >= 55
    assert client.get("/api/v1/health").json()["status"] == "ok"
    assert client.get("/").status_code == 200
