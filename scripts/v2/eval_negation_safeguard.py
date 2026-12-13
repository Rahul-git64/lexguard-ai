# ruff: noqa: E501
"""CC-12: effect of the clause-level negation safeguard -> reports/v2_eval/negation_safeguard.json.

Validation split ONLY (data/processed/val.jsonl; the test split is never read here) plus the negation stress
fixture. For each clause the classifier runs as in the app; "before" = the document-level safeguards alone,
"after" = with the clause-level check too. A model finding marked mitigated does not count as flagged.
The rule was written from two black-box examples, not tuned on these rows.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app import lexguard as L  # noqa: E402
from backend.app.main import _predictor  # noqa: E402

VAL = ROOT / "data" / "processed" / "val.jsonl"
STRESS = ROOT / "tests" / "fixtures" / "negation_stress.jsonl"
OUT = ROOT / "reports" / "v2_eval" / "negation_safeguard.json"
TYPES = ("data_selling", "hidden_non_refundable_deposit")


def flagged(findings: list[dict], label: str) -> bool:
    return any(f["id"] == label and not f.get("mitigated") for f in findings)


def run(texts: list[str]) -> tuple[list[list[dict]], list[list[dict]]]:
    before, after = [], []
    saved = L.CLAUSE_NEGATIONS
    for t in texts:
        doc = _predictor().predict_document([t], include_shap=False)
        for bucket, rules in ((before, {}), (after, saved)):
            L.CLAUSE_NEGATIONS = rules
            f = L.model_findings(doc)
            L.apply_safeguards(f, t)
            bucket.append(f)
    L.CLAUSE_NEGATIONS = saved
    return before, after


def main() -> None:
    rows = [json.loads(ln) for ln in VAL.read_text(encoding="utf-8").splitlines() if ln.strip()]
    before, after = run([r["text"] for r in rows])
    report: dict = {"data": "data/processed/val.jsonl", "n_val": len(rows), "test_split_read": False, "per_type": {}}
    for label in TYPES:
        entry = {}
        for name, pick in (("all_val", lambda r: True), ("hard_negatives", lambda r: r.get("is_hard_negative")),
                           ("negated_safe", lambda r: r.get("is_negated_safe"))):
            idx = [i for i, r in enumerate(rows) if pick(r)]
            pos = [i for i in idx if rows[i]["labels"].get(label)]
            neg = [i for i in idx if not rows[i]["labels"].get(label)]
            entry[name] = {
                "n": len(idx), "positives": len(pos),
                "false_alarms_before": sum(flagged(before[i], label) for i in neg),
                "false_alarms_after": sum(flagged(after[i], label) for i in neg),
                "true_positives_before": sum(flagged(before[i], label) for i in pos),
                "true_positives_after": sum(flagged(after[i], label) for i in pos),
            }
        entry["rows_changed"] = [{"id": rows[i]["id"], "label": rows[i]["labels"].get(label), "text": rows[i]["text"][:200]}
                                 for i in range(len(rows)) if flagged(before[i], label) != flagged(after[i], label)]
        report["per_type"][label] = entry
    stress = [json.loads(ln) for ln in STRESS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    key = "text" if "text" in stress[0] else next(k for k in stress[0] if "text" in k or "clause" in k)
    texts = [" ".join(s[key]) if isinstance(s[key], list) else s[key] for s in stress]
    b, a = run(texts)
    report["negation_stress"] = {"n": len(stress), "changed": [
        stress[i].get("id", i) for i in range(len(stress))
        if any(flagged(b[i], t) != flagged(a[i], t) for t in TYPES)]}
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for label, e in report["per_type"].items():
        for k, v in e.items():
            if k != "rows_changed":
                print(label, k, v)
        for row in e["rows_changed"]:
            print("  changed", row["label"], row["text"][:160])
    print("stress changed", report["negation_stress"]["changed"])


if __name__ == "__main__":
    main()
