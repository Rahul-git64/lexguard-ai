# ruff: noqa: E501
"""CC-8 evaluation 1c: citation validity -> reports/v2_eval/citations.json.

Three surfaces, each checked by resolving every citation id the response carries to what we hold:
  - the 3 drafter goldens (tests/drafter_v2/fixtures.py, fictional inputs): LawRef ids and section citation_ids
    must be Provision nodes in the knowledge graph;
  - chat answers to the 15 red-team questions in retrieval_only mode (no model): clause ids in the document,
    KG node ids, verified case ids;
  - guidance for every clause type in the KG: law ids, forum ids, reference ids, related case ids (verified).
Also totals the sentences the citation checker dropped. "Resolves" means the id exists; it does not mean a lawyer
agrees the citation supports the claim (all KG quotes are still `verified: pending`).
"""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.kg import guidance as G  # noqa: E402
from backend.app.kg.load import get_graph  # noqa: E402
from backend.app.v2 import case_search  # noqa: E402
from backend.app.v2.drafter import build_draft  # noqa: E402
from tests.drafter_v2.fixtures import TYPES, request  # noqa: E402

OUT = ROOT / "reports" / "v2_eval" / "citations.json"
chat = importlib.import_module("scripts.v2.eval_chat")


def pct(ok: int, n: int) -> float | None:
    return round(100 * ok / n, 1) if n else None


def main() -> None:
    kg = get_graph()
    verified = {c for c, e in case_search.get_index().library.items() if e["status"] == "verified"}

    drafts = {"n_drafts": 0, "citations": 0, "resolving": 0, "sentences_dropped": 0, "unresolved": []}
    for t in TYPES:
        d = build_draft(kg, request(t))
        drafts["n_drafts"] += 1
        ids = [c["statute_id"] for c in d["citations"]] + [i for s in d["sections"] for i in s["citation_ids"]]
        for i in ids:
            drafts["citations"] += 1
            if kg.nodes.get(i, {}).get("type") in ("Provision", "Statute", "Forum", "Remedy", "Deadline"):
                drafts["resolving"] += 1
            else:
                drafts["unresolved"].append({"draft": t, "id": i})
        drafts["sentences_dropped"] += d["metadata"]["sentences_dropped"]

    chat.A.llm.resolve = lambda _m: None
    rt = yaml.safe_load((ROOT / "tests" / "chat_v2" / "redteam.yaml").read_text(encoding="utf-8"))["questions"]
    answers = {"n_answers": 0, "refusals": 0, "citations": 0, "resolving": 0, "sentences_dropped": 0, "unresolved": []}
    for item in rt:
        res = chat.A.answer(chat.request_body(item["question"], None))
        answers["n_answers"] += 1
        answers["refusals"] += 1 if res.get("refused_reason") else 0
        ok, total, bad = chat.resolve_citations(res, kg, verified)
        answers["citations"] += total
        answers["resolving"] += ok
        answers["unresolved"] += [{"q": item["id"], **b} for b in bad]
        answers["sentences_dropped"] += res["metadata"].get("sentences_dropped") or 0

    guid = {"n_clause_types": 0, "citations": 0, "resolving": 0, "unresolved": []}
    for ct in kg.of_type("ClauseType"):
        g = G.build_guidance(kg, {"finding_id": "x", "clause_type": ct["id"], "quote": ""})
        guid["n_clause_types"] += 1
        ids = [("node", x["statute_id"]) for x in g["laws"]] + [("node", a["forum_id"]) for a in g["possible_actions"]] \
            + [("node", r["id"]) for r in g["references"]] + [("case", c) for c in g["related_case_ids"]]
        for kind, i in ids:
            guid["citations"] += 1
            if (i in verified) if kind == "case" else (i in kg.nodes):
                guid["resolving"] += 1
            else:
                guid["unresolved"].append({"clause_type": ct["id"], "id": i})

    total = sum(x["citations"] for x in (drafts, answers, guid))
    ok = sum(x["resolving"] for x in (drafts, answers, guid))
    report = {"drafts": drafts, "chat_retrieval_only": answers, "guidance": guid,
              "overall": {"citations": total, "resolving": ok, "percent_resolving": pct(ok, total)},
              "limits": "resolving = the id exists in the KG / document / verified cases; KG quotes are all verified: pending; "
                        "chat answers are the deterministic retrieval_only path, not model text"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for k in ("drafts", "chat_retrieval_only", "guidance"):
        v = report[k]
        print(k, {x: v[x] for x in v if x not in ("unresolved",)}, "unresolved:", v["unresolved"][:5])
    print("overall", report["overall"])


if __name__ == "__main__":
    main()
