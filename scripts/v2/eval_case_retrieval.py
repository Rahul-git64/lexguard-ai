# ruff: noqa: E501
"""Relevance sanity check for the case search (CC-5) and one-off tau tuning.

    python scripts/v2/eval_case_retrieval.py            # evaluate with the tau in MANIFEST
    python scripts/v2/eval_case_retrieval.py --tune     # grid-search tau on this set, store it in MANIFEST

Reads tests/cases_v2/relevance_set.yaml, runs each finding through the same query builder and
search as /cases/search (all statuses, since this is evaluation), and writes reports/v2_case_retrieval.json.

recall@5 = |relevant ∩ returned top 5| / min(|relevant|, 5), averaged over queries that have relevant cases.
Negative queries (no relevant case) report whether anything was returned (should be nothing).
Tuning objective: mean recall@5 - fraction of negative queries returning anything; ties -> higher tau.
With 12 queries tau is a rough setting, to be re-tuned on the CC-8 set.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.kg.load import get_graph  # noqa: E402
from backend.app.v2.case_index import INDEX_DIR, CaseIndex, finding_query  # noqa: E402

SET = ROOT / "tests" / "cases_v2" / "relevance_set.yaml"
OUT = ROOT / "reports" / "v2_case_retrieval.json"


def run(ix: CaseIndex, queries: list[dict], ranked: dict[str, list[dict]], tau: float) -> dict:
    per, recalls, neg_hits = [], [], []
    for q in queries:
        returned = [c["case_id"] for c in ranked[q["id"]] if ix.passes(c, tau)][:5]
        rel = set(q["relevant"])
        row = {"id": q["id"], "clause_type": q["clause_type"], "relevant": sorted(rel), "returned": returned}
        if rel:
            r = len(rel & set(returned)) / min(len(rel), 5)
            row["recall@5"] = round(r, 3)
            recalls.append(r)
        else:
            row["returned_anything"] = bool(returned)
            neg_hits.append(bool(returned))
        per.append(row)
    mean_recall = sum(recalls) / len(recalls) if recalls else 0.0
    neg_rate = sum(neg_hits) / len(neg_hits) if neg_hits else 0.0
    return {"tau_dense": tau, "mean_recall@5": round(mean_recall, 3), "n_positive_queries": len(recalls),
            "negative_queries_returning_cases": f"{sum(neg_hits)}/{len(neg_hits)}",
            "objective": round(mean_recall - neg_rate, 3), "per_query": per}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tune", action="store_true")
    args = ap.parse_args()
    spec = yaml.safe_load(SET.read_text(encoding="utf-8"))
    queries = spec["queries"]
    kg = get_graph()
    report: dict = {"date": date.today().isoformat(), "relevance_set": str(SET.relative_to(ROOT)),
                    "judged_by": spec["judged_by"], "statuses_searched": "all (evaluation)"}
    for mode, dense in (("hybrid", True), ("bm25_only", False)):
        ix = CaseIndex(dense=dense)
        if dense and not ix.dense_ok:
            report[mode] = {"unavailable": ix.dense_error or "dense index not built"}
            continue
        ranked = {}
        for q in queries:
            text, ct, dps = finding_query(kg, {"clause_type": q["clause_type"], "quote": q["quote"]})
            ranked[q["id"]] = ix.rank(text, ct, dps)["cases"]
        if dense and args.tune:
            grid = [round(0.50 + 0.01 * i, 2) for i in range(41)]
            results = [run(ix, queries, ranked, t) for t in grid]
            best = max(results, key=lambda r: (r["objective"], r["tau_dense"]))
            report["tuning"] = {"grid": [{"tau": r["tau_dense"], "recall@5": r["mean_recall@5"],
                                          "neg": r["negative_queries_returning_cases"], "objective": r["objective"]}
                                         for r in results], "chosen_tau": best["tau_dense"]}
            mpath = INDEX_DIR / "MANIFEST.json"
            manifest = json.loads(mpath.read_text(encoding="utf-8"))
            manifest["tau_dense"] = best["tau_dense"]
            manifest["tau_tuning"] = {
                "set": str(SET.relative_to(ROOT)), "queries": len(queries), "date": report["date"],
                "objective": "mean recall@5 - fraction of negative queries returning any case; ties -> higher tau",
                "mean_recall@5": best["mean_recall@5"], "negatives": best["negative_queries_returning_cases"],
                "caveat": "12 hand-judged queries over a 25-case library; rough setting, re-tune on the CC-8 set",
            }
            mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            ix.tau_dense = best["tau_dense"]
        report[mode] = run(ix, queries, ranked, ix.tau_dense)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for mode in ("hybrid", "bm25_only"):
        r = report.get(mode, {})
        print(mode, {k: r.get(k) for k in ("tau_dense", "mean_recall@5", "negative_queries_returning_cases")})


if __name__ == "__main__":
    main()
