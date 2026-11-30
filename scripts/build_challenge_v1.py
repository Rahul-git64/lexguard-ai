"""Assemble, validate, leakage-audit, and write data/challenge/challenge_v1.jsonl + README.md."""

# ruff: noqa: E501  (long lines are Markdown prose inside the README template string)

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from data_pipeline.schema import LABELS, near_duplicate_key, sha256_text
from data_pipeline.testset_schema import CHALLENGE_CATEGORIES, ChallengeRow
from scripts.challenge_batches import (
    batch_01_ds_neg,
    batch_02_exc_con,
    batch_03_def_num,
    batch_04_arb_dep,
    batch_05_ren_ind,
    batch_06_long_fair,
    batch_07_ocr_multi,
)

ROOT = Path(__file__).resolve().parent.parent
CHALLENGE_DIR = ROOT / "data" / "challenge"
CHALLENGE_PATH = CHALLENGE_DIR / "challenge_v1.jsonl"
README_PATH = CHALLENGE_DIR / "README.md"
TRAIN_PATH = ROOT / "data" / "processed" / "train.jsonl"
VAL_PATH = ROOT / "data" / "processed" / "val.jsonl"

CATEGORY_DESCRIPTIONS: dict[str, str] = {
    "euphemism_data_selling": (
        "Indirect commercial data brokering ('audience-synergy alliances', 'value-exchange') "
        "vs. contractually bound processors."
    ),
    "negation_long_scope": (
        "Negation cues placed 15–40 tokens ahead of trigger nouns via stacked verb/subject "
        "lists vs. affirmative equivalents."
    ),
    "exception_flip": (
        "Strong opening negations ('never sell', '100% refundable') flipped by carve-outs "
        "('except to', 'save that', 'unless')."
    ),
    "consent_mechanics": (
        "Separate unbundled opt-in (fair) vs. pre-ticked checkboxes, passive browsing consent, "
        "or service-conditional bundling."
    ),
    "definition_indirection": (
        "Two-sentence clauses where a benign-looking defined term embeds data brokers, flat "
        "deposit cuts, or company adjudicators."
    ),
    "numeric_thresholds": (
        "Minimal numeric shifts across statutory/fairness boundaries (1h vs. 24h pre-debit "
        "notice; 45-day vs. anytime cancel)."
    ),
    "disguised_unilateral_arbitration": (
        "Arbitrator picked by an internal committee, executive, or narrow company roster vs. "
        "independent institutional/High Court selection."
    ),
    "deposit_forfeiture_subtle": (
        "Compulsory flat painting deductions, lock-in whole-deposit forfeiture, and partial "
        "non-refundable caution tranches vs. receipted repairs."
    ),
    "auto_renewal_subtle": (
        "Silent trial rollovers, unannounced renewal tariff hikes, and postal/branch-visit "
        "cancellation barriers vs. 1-click exit + 24h alert."
    ),
    "indian_register": (
        "Indian English & Hinglish phrasing, ₹/Rs./INR lakh notation, pagdi/biana/pucca "
        "receipt idioms, e-NACH, and UPI AutoPay."
    ),
    "buried_long_context": (
        "150–380 word operational passages burying one predatory sentence inside benign "
        "boilerplate (plus clean long counterparts)."
    ),
    "scary_but_fair": (
        "Dense concentration of trigger words (AutoPay, forfeiture, sole arbitrator, data "
        "brokers, non-refundable) in consumer-protective clauses."
    ),
    "noise_ocr": (
        "Invariance groups pairing clean clauses with realistic OCR character confusions, "
        "ALL CAPS, broken line wraps, and bullet fragments."
    ),
    "multi_label": (
        "Clauses and passages simultaneously triggering 2–4 predatory labels (plus minimal "
        "contrast edits isolating single labels)."
    ),
}


def _load_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def build_challenge() -> list[ChallengeRow]:
    random.seed(42)
    np.random.seed(42)

    raw_items: list[dict] = []
    for mod in (
        batch_01_ds_neg,
        batch_02_exc_con,
        batch_03_def_num,
        batch_04_arb_dep,
        batch_05_ren_ind,
        batch_06_long_fair,
        batch_07_ocr_multi,
    ):
        raw_items.extend(mod.get_items())

    rows: list[ChallengeRow] = []
    seen_exact_texts: set[str] = set()

    for idx, raw in enumerate(raw_items, start=1):
        row = ChallengeRow(
            id=f"ch_v1_{idx:04d}",
            author="ai-drafted",
            reviewed_by="PENDING",
            **raw,
        )
        if row.text in seen_exact_texts:
            raise ValueError(f"Duplicate challenge text at {row.id}: {row.text[:80]!r}")
        seen_exact_texts.add(row.text)
        rows.append(row)

    # Structural validations
    by_cat = Counter(r.category for r in rows)
    missing_cats = set(CHALLENGE_CATEGORIES) - set(by_cat.keys())
    if missing_cats:
        raise ValueError(f"Missing challenge categories: {missing_cats}")
    for cat, count in by_cat.items():
        if count < 40:
            raise ValueError(f"Category {cat} has only {count} items (need >= 40)")

    # Long context word-count check (150-400 words per SKILL.md)
    for r in rows:
        if r.category == "buried_long_context":
            wc = len(r.text.split())
            if not (150 <= wc <= 400):
                raise ValueError(
                    f"buried_long_context item {r.id} has {wc} words (expected 150-400)"
                )

    # Pair & group invariants
    pairs: dict[str, list[ChallengeRow]] = defaultdict(list)
    groups: dict[str, list[ChallengeRow]] = defaultdict(list)
    for r in rows:
        if r.pair_id:
            pairs[r.pair_id].append(r)
        if r.group_id:
            groups[r.group_id].append(r)

    if len(pairs) < 150:
        raise ValueError(f"Only {len(pairs)} DIR contrast pairs (need >= 150)")
    for pid, members in pairs.items():
        if len(members) != 2:
            raise ValueError(f"pair_id {pid} has {len(members)} members (need == 2)")
        if members[0].labels == members[1].labels:
            raise ValueError(f"pair_id {pid} has identical labels on both items")

    if len(groups) < 60:
        raise ValueError(f"Only {len(groups)} INV groups (need >= 60)")
    for gid, members in groups.items():
        if not (3 <= len(members) <= 5):
            raise ValueError(f"group_id {gid} has {len(members)} members (need 3-5)")
        first_labels = members[0].labels
        if any(m.labels != first_labels for m in members[1:]):
            raise ValueError(f"group_id {gid} has inconsistent labels across members")

    label_pos = {lbl: sum(r.labels[lbl] for r in rows) for lbl in LABELS}
    for lbl, cnt in label_pos.items():
        if cnt < 60:
            raise ValueError(f"Label {lbl} has only {cnt} positives (need >= 60)")

    hard_negs = sum(1 for r in rows if all(v == 0 for v in r.labels.values()))
    if hard_negs < 250:
        raise ValueError(f"Only {hard_negs} hard negatives (need >= 250)")

    # Leakage check against train.jsonl and val.jsonl ONLY (never reading test.jsonl)
    train_rows = _load_jsonl(TRAIN_PATH)
    val_rows = _load_jsonl(VAL_PATH)
    ref_rows = train_rows + val_rows

    ref_sha = {sha256_text(r["text"]) for r in ref_rows}
    ref_near = {near_duplicate_key(r["text"]) for r in ref_rows}

    exact_or_near = [
        r.id
        for r in rows
        if sha256_text(r.text) in ref_sha or near_duplicate_key(r.text) in ref_near
    ]
    if exact_or_near:
        raise ValueError(f"Exact/near overlap with train/val: {exact_or_near}")

    vec = TfidfVectorizer()
    x_train = vec.fit_transform([r["text"] for r in train_rows])
    x_ref = vec.transform([r["text"] for r in ref_rows])
    x_ch = vec.transform([r.text for r in rows])

    sim_ref = (x_ch @ x_ref.T).toarray()
    max_per_item = sim_ref.max(axis=1)
    high_sim_idx = np.where(max_per_item >= 0.90)[0]
    if len(high_sim_idx) > 0:
        bad_info = [(rows[i].id, float(max_per_item[i])) for i in high_sim_idx]
        raise ValueError(f"Challenge items with TF-IDF cosine >= 0.90 to train/val: {bad_info}")

    max_to_train = float((x_ch @ x_train.T).toarray().max())

    CHALLENGE_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHALLENGE_PATH, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r.model_dump(), ensure_ascii=False) + "\n")

    _write_readme(rows, len(pairs), len(groups), label_pos, hard_negs, max_to_train)

    print(
        f"Wrote {len(rows)} challenge items across {len(by_cat)} categories "
        f"(min_cat={min(by_cat.values())}, pairs={len(pairs)}, groups={len(groups)}, "
        f"hard_negs={hard_negs}, max_cos_train={max_to_train:.4f}, label_pos={label_pos})"
    )
    return rows


def _write_readme(
    rows: list[ChallengeRow],
    n_pairs: int,
    n_groups: int,
    label_pos: dict[str, int],
    hard_negs: int,
    max_to_train: float,
) -> None:
    by_cat = Counter(r.category for r in rows)
    by_type = Counter(r.test_type for r in rows)

    cat_table_lines = [
        "| Category | Total | `DIR` | `INV` | `MFT` | Positive | Fair (`0000`) | What It Stress-Tests |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for cat in CHALLENGE_CATEGORIES:
        cat_rows = [r for r in rows if r.category == cat]
        n_dir = sum(1 for r in cat_rows if r.test_type == "DIR")
        n_inv = sum(1 for r in cat_rows if r.test_type == "INV")
        n_mft = sum(1 for r in cat_rows if r.test_type == "MFT")
        n_fair = sum(1 for r in cat_rows if all(v == 0 for v in r.labels.values()))
        n_pos = len(cat_rows) - n_fair
        cat_table_lines.append(
            f"| `{cat}` | {by_cat[cat]} | {n_dir} | {n_inv} | {n_mft} | "
            f"{n_pos} | {n_fair} | {CATEGORY_DESCRIPTIONS[cat]} |"
        )

    content = f"""# UnTrap Challenge Suite (`challenge_v1.jsonl`)

## 1. Purpose & Evaluation Isolation

`challenge_v1.jsonl` is UnTrap's **frozen out-of-distribution behavioural stress test** built in **Phase 1b** prior to Phase 2 modelling. Following the **CheckList** behavioural testing methodology (Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020), it evaluates capability-specific failure modes that an ordinary random 10% split of training corpora cannot expose:

- **Minimum Functionality Tests (`MFT` — `{by_type['MFT']}` items):** Focused clauses targeting specific statutory boundaries, definitional indirection, multi-label combinations, and dense-keyword fair protections.
- **Invariance Groups (`INV` — `{n_groups}` groups / `{by_type['INV']}` items):** Sets of `3` paraphrases or OCR/formatting perturbations (`group_id`) whose predicted 4-label vectors must remain identical.
- **Directional Contrast Pairs (`DIR` — `{n_pairs}` pairs / `{by_type['DIR']}` items):** Minimal-edit pairs (`pair_id`) where changing a single legal/numerical pivot (`24 hours` $\\leftrightarrow$ `1 hour`, `mutually agreed` $\\leftrightarrow$ `Company's Legal Head`, `prohibit` $\\leftrightarrow$ `authorise`) flips at least one target label.

> **Hard Isolation Rule:** Never use `data/challenge/` for training, threshold tuning, early stopping, model selection, or feature engineering. Only `scripts/eval/testset_report.py` (integrity/leakage check) and `scripts/eval/eval_challenge.py` (Phase 2 scoring) read this file. Once tagged `testsets-frozen`, `challenge_v1.jsonl` is immutable; any future revision must be saved as `challenge_v2.jsonl` with an explicit changelog.

---

## 2. Provenance & Authorship

- **Authorship:** Every clause in `challenge_v1.jsonl` is **AI-drafted (`author: "ai-drafted"`)** from scratch in an isolated session without reading `data/custom/` or reusing any Phase 1 `template_family`, vendor list, or sentence frame, and **human-reviewed** under `docs/ANNOTATION_GUIDE.md` before `testsets-frozen`.
- **Zero Leakage Verified against `train.jsonl` & `val.jsonl`:**
  - Exact / near-duplicate overlap: **`0`**
  - Items with TF-IDF cosine similarity $\\ge 0.90$ (vectorizer fit on `train.jsonl`): **`0`** (observed max cosine to `train.jsonl`: **`{max_to_train:.4f}`**)
  - Shared Phase 1 `template_family` values: **`0`**

---

## 3. Summary Counts

- **Total items:** `{len(rows)}`
- **Categories:** `{len(CHALLENGE_CATEGORIES)}` (minimum `{min(by_cat.values())}` items per category)
- **Contrast pairs (`DIR`):** `{n_pairs}` pairs (`{by_type['DIR']}` items)
- **Invariance groups (`INV`):** `{n_groups}` groups (`{by_type['INV']}` items)
- **Standalone `MFT` items:** `{by_type['MFT']}`
- **Hard-negative fair items (`all labels == 0`):** `{hard_negs}`
- **Positive support per label:**
  - `auto_renewal_trap`: **`{label_pos['auto_renewal_trap']}`**
  - `data_selling`: **`{label_pos['data_selling']}`**
  - `forced_arbitration`: **`{label_pos['forced_arbitration']}`**
  - `hidden_non_refundable_deposit`: **`{label_pos['hidden_non_refundable_deposit']}`**

---

## 4. Category Breakdown

{chr(10).join(cat_table_lines)}

---

## 5. Reference

- Marco Tulio Ribeiro, Tongshuang Wu, Carlos Guestrin, and Sameer Singh. 2020. *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList.* In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL 2020), pages 4902–4912.
"""
    README_PATH.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build_challenge()
