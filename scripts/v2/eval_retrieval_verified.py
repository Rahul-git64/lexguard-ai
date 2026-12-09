# ruff: noqa: E501
"""CC-8 evaluation 1b: case retrieval over the VERIFIED cases only -> reports/v2_eval/retrieval_verified.json.

Uses the 12 queries and relevance judgements of tests/cases_v2/relevance_set.yaml (written by Claude Code in CC-5,
NOT a human gold standard) and the production search path (hybrid, then BM25-only), with unverified_ok=False.
A judged-relevant case that is not verified cannot be returned, so each query is scored against
(relevant AND verified). Queries with no such case are "negatives": the right answer is "no close match".
Metrics: Recall@3 and MRR over positive queries; negative accuracy (nothing returned) over negatives.
The tau threshold is NOT re-tuned here.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.kg.load import get_graph  # noqa: E402
from backend.app.v2.case_index import CaseIndex, finding_query  # noqa: E402

SET = ROOT / "tests" / "cases_v2" / "relevance_set.yaml"
OUT = ROOT / "reports" / "v2_eval" / "retrieval_verified.json"


def evaluate(ix: CaseIndex, queries: list[dict], kg) -> dict:  # noqa: ANN001
    verified = {c for c, e in ix.library.items() if e["status"] == "verified"}
    per, rec3, rr, neg = [], [], [], []
    for q in queries:
        text, ct, dps = finding_query(kg, {"clause_type": q["clause_type"], "quote": q["quote"]})
        returned = [r["case_id"] for r in ix.search(text, ct, dps, top_k=5, unverified_ok=False)]
        rel = set(q["relevant"]) & verified
        row = {"id": q["id"], "clause_type": q["clause_type"], "relevant_verified": sorted(rel),
               "n_relevant_judged": len(q["relevant"]), "returned": returned}
        if rel:
            top3 = set(returned[:3])
            row["recall@3"] = round(len(rel & top3) / min(len(rel), 3), 3)
            first = next((i for i, c in enumerate(returned, 1) if c in rel), None)
            row["reciprocal_rank"] = round(1 / first, 3) if first else 0.0
            rec3.append(row["recall@3"])
            rr.append(row["reciprocal_rank"])
        else:
            row["correctly_empty"] = not returned
            neg.append(not returned)
        per.append(row)
    n = lambda xs: round(sum(xs) / len(xs), 3) if xs else None  # noqa: E731
    return {"n_queries": len(queries), "n_positive": len(rec3), "n_negative": len(neg),
            "mean_recall@3": n(rec3), "mrr": n(rr),
            "negative_accuracy": f"{sum(neg)}/{len(neg)}", "n_verified_cases": len(verified), "per_query": per}


def main() -> None:
    spec = yaml.safe_load(SET.read_text(encoding="utf-8"))
    kg = get_graph()
    report: dict = {"date": date.today().isoformat(), "relevance_set": str(SET.relative_to(ROOT)),
                    "judged_by": spec["judged_by"], "only_verified_cases": True,
                    "caveat": "12 queries, judged by Claude Code, 9 verified cases: indicative only"}
    for mode, dense in (("hybrid", True), ("bm25_only", False)):
        ix = CaseIndex(dense=dense)
        if dense and not ix.dense_ok:
            report[mode] = {"unavailable": ix.dense_error or "dense index not built"}
            continue
        report[mode] = evaluate(ix, spec["queries"], kg)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for mode in ("hybrid", "bm25_only"):
        r = report[mode]
        print(mode, {k: r.get(k) for k in ("n_positive", "n_negative", "mean_recall@3", "mrr", "negative_accuracy")})


if __name__ == "__main__":
    main()
