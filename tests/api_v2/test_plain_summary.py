# ruff: noqa: E501
"""CC-14: the deterministic plain-English summary, in every mode where no local model writes one."""

from __future__ import annotations

import urllib.request
from pathlib import Path

import pytest

from backend.app import lexguard
from backend.app.v2.plain_summary import MAX_WORDS, NO_FINDINGS, build_summary

SAMPLES = Path(__file__).resolve().parent.parent.parent / "web" / "public" / "samples"
BANNED = ("is violated", "is illegal", "breaks the law")


def _sample(name: str) -> str:
    return (SAMPLES / f"{name}.txt").read_text(encoding="utf-8")


def _analyze(client, text: str, **extra) -> dict:
    r = client.post("/api/v2/analyze", json={"text": text, **extra})
    assert r.status_code == 200, r.text[:300]
    return r.json()


@pytest.fixture(autouse=True)
def _no_local_model(monkeypatch):
    monkeypatch.setattr(lexguard, "pick_model", lambda: None)  # Ollama down


@pytest.mark.parametrize("name", ["1_fair_streaming_terms", "2_moderate_gym_membership", "3_predatory_bnpl_loan"])
def test_ready_short_deterministic_and_careful(client, name: str) -> None:
    a = _analyze(client, _sample(name))["summary"]
    assert a == _analyze(client, _sample(name))["summary"]
    assert a["status"] == "ready" and len(a["text"].split()) <= MAX_WORDS
    assert not [w for w in BANNED if w in a["text"].lower()]


def test_bnpl_names_the_band_and_the_top_findings(client) -> None:
    rep = _analyze(client, _sample("3_predatory_bnpl_loan"))
    text = rep["summary"]["text"]
    assert f"scores {rep['score']} out of 100: think twice" in text
    assert f"{len(rep['findings'])} clauses were flagged" in text
    for title in ("Data selling", "Auto-renewal trap", "Forced arbitration"):
        assert title in text
    assert "may violate" in text


def test_fair_document_invents_no_risk(client) -> None:
    text = _analyze(client, _sample("1_fair_streaming_terms"))["summary"]["text"]
    assert "it looks okay" in text and NO_FINDINGS in text and "safeguards" in text
    assert "Auto-renewal" not in text and "flagged clauses" not in text


def test_no_findings_sentence() -> None:
    assert build_summary({"score": 0, "band": "looks_okay", "findings": []}) == f"{NO_FINDINGS} This is not legal advice."


def test_very_long_titles_still_fit() -> None:
    findings = [{"clause_type": f"x{i}", "title": "a very long finding title " * 3, "why": "word " * 40,
                 "severity": "high", "weight": 30} for i in range(3)]
    assert len(build_summary({"score": 90, "band": "think_twice", "findings": findings}).split()) <= MAX_WORDS


@pytest.mark.parametrize("mode", ["api", "local"])
def test_both_modes_are_ready_without_any_network_call(client, monkeypatch, mode: str) -> None:
    calls = []

    def refuse(*args, **kwargs):
        calls.append(args)
        raise AssertionError("no hosted provider may be called for the summary")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    monkeypatch.setenv("GROQ_API_KEY", "test-only-not-a-key")
    rep = _analyze(client, _sample("3_predatory_bnpl_loan"), llm_mode=mode)
    assert rep["summary"]["status"] == "ready" and rep["summary"]["text"].startswith("This document scores")
    assert not calls


def test_local_model_error_falls_back(client, monkeypatch) -> None:
    def timeout(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(lexguard, "pick_model", lambda: "some-model")
    monkeypatch.setattr(lexguard, "_ollama", timeout)
    summary = _analyze(client, _sample("2_moderate_gym_membership"))["summary"]
    assert summary["status"] == "ready" and summary["text"].startswith("This document scores")


def test_local_model_text_is_kept(client, monkeypatch) -> None:
    monkeypatch.setattr(lexguard, "llm_explain",
                        lambda *a: {"available": True, "what_it_is": "A gym contract.", "summary": "You pay monthly.",
                                    "concerns": [], "questions": []})
    assert _analyze(client, _sample("2_moderate_gym_membership"))["summary"] == {
        "status": "ready", "text": "A gym contract. You pay monthly."}


def test_skipped_when_not_asked_for(client) -> None:
    assert _analyze(client, _sample("2_moderate_gym_membership"), include_summary=False)["summary"] == {"status": "skipped"}
