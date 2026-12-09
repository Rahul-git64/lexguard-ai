# ruff: noqa: E501
"""CC-8 evaluation 1a: the detector (classifier + the 12 rules) -> reports/v2_eval/detector.json.

- Classifier numbers are COPIED from reports/eval_model.json (written by scripts/eval/eval_model.py on the
  held-out test split). This script never reads data/processed/test.jsonl (AGENTS.md section 4).
- The 12 rules are scored on the VALIDATION split (data/processed/val.jsonl, 536 rows), because the test split
  may be read in one place only. Rules have no tuned thresholds, but they were written while the team had seen
  train/val data, so the rule numbers are not a clean held-out measurement.
- Labels exist for 4 types only (data_selling, auto_renewal_trap, forced_arbitration,
  hidden_non_refundable_deposit). A rule is scored only against the label it maps to. Everything else is
  reported as "no labelled data, not measured".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.lexguard import RULES  # noqa: E402

VAL = ROOT / "data" / "processed" / "val.jsonl"
MODEL_REPORT = ROOT / "reports" / "eval_model.json"
OUT = ROOT / "reports" / "v2_eval" / "detector.json"

PRIORITY = ["auto_renewal_trap", "price_increase_on_renewal", "data_selling", "forced_arbitration",
            "one_sided_arbitrator", "class_action_waiver", "no_refunds", "unilateral_change"]
LABELLED = ["auto_renewal_trap", "data_selling", "forced_arbitration", "hidden_non_refundable_deposit"]
# rule id -> labelled type it can be scored against (one_sided_arbitrator is a narrower case of forced arbitration,
# so its recall against the broad label is expected to be low; only precision is meaningful)
RULE_TO_LABEL = {"deposit_forfeit": "hidden_non_refundable_deposit", "one_sided_arbitrator": "forced_arbitration"}
# classifier / KG clause-type ids -> labelled id
KG_ID = {"price_increase": "price_increase_on_renewal", "class_waiver": "class_action_waiver"}


def prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f = 2 * p * r / (p + r) if p and r else (0.0 if p is not None and r is not None else None)
    return {"precision": None if p is None else round(p, 4), "recall": None if r is None else round(r, 4),
            "f1": None if f is None else round(f, 4)}


def main() -> None:
    rows = [json.loads(ln) for ln in VAL.read_text(encoding="utf-8").splitlines() if ln.strip()]
    model = json.loads(MODEL_REPORT.read_text(encoding="utf-8"))

    classifier = {}
    for label in PRIORITY + ["hidden_non_refundable_deposit"]:
        if label in model["per_label"]:
            m = model["per_label"][label]
            classifier[label] = {"precision": m["precision"], "recall": m["recall"], "f1": m["f1"],
                                 "support": m["support"], "priority_type": label in PRIORITY,
                                 "n_test": model["n_test"]}
        else:
            classifier[label] = {"measured": False, "reason": "no labelled data, not measured",
                                 "priority_type": label in PRIORITY}

    rules = {}
    for key, _title, _w, _plain, rx in RULES:
        hits = [r for r in rows if rx.search(r["text"])]
        entry: dict = {"hits_on_val": len(hits), "n_val": len(rows)}
        label = RULE_TO_LABEL.get(key)
        if label:
            tp = sum(1 for r in hits if r["labels"].get(label))
            fp = len(hits) - tp
            fn = sum(1 for r in rows if r["labels"].get(label) and not rx.search(r["text"]))
            entry.update(scored_against=label, support=tp + fn, tp=tp, fp=fp, fn=fn, **prf(tp, fp, fn))
        else:
            entry.update(measured=False, reason="no labelled data for this rule's type, not measured")
        entry["priority_type"] = KG_ID.get(key, key) in PRIORITY
        rules[key] = entry

    report = {
        "classifier": {"source": "reports/eval_model.json (held-out test split)", "n_test": model["n_test"],
                       "macro_f1": model["macro"]["f1"], "macro_f1_ci95": model["bootstrap"]["macro_f1_ci95"],
                       "per_type": classifier},
        "rules": {"source": "data/processed/val.jsonl (validation split)", "n_val": len(rows), "per_rule": rules,
                  "caveat": "rules not tuned on val, but written with train/val data in view: not a clean held-out number"},
        "labelled_types": LABELLED,
        "priority_types": PRIORITY,
        "priority_types_measured": [t for t in PRIORITY if t in LABELLED],
        "priority_types_not_measured": [t for t in PRIORITY if t not in LABELLED],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for k, v in classifier.items():
        print("clf", k, v)
    for k, v in rules.items():
        print("rule", k, {x: v.get(x) for x in ("hits_on_val", "support", "precision", "recall")})


if __name__ == "__main__":
    main()
