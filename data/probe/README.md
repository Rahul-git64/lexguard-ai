# Real-World Indian Probe Corpus (`data/probe/`)

`real_world_in.jsonl` holds verbatim clauses collected manually from real Indian consumer contracts, residential tenancy agreements, fintech checkout modals, and SaaS billing terms.

## Isolation Guarantee

- **Never used for training or validation:** Neither `data_pipeline/fetch_and_verify.py` nor `data_pipeline/build_splits.py` reads `data/probe/real_world_in.jsonl`.
- **Separate Phase 2+ evaluation:** Phase 2 evaluation scripts score `real_world_in.jsonl` (when non-empty) separately from `data/processed/test.jsonl` so performance on genuine in-the-wild Indian contract prose can be compared directly against performance on authored `custom_indian` clauses.

## Row Schema (`ClauseRow`)

Each line in `real_world_in.jsonl` is one UTF-8 JSON object matching `data_pipeline.schema.ClauseRow`:

```json
{
  "id": "probe_in_001",
  "text": "Normalized verbatim clause text from a real Indian contract.",
  "source": "real_world_probe",
  "domain": "consumer",
  "labels": {
    "auto_renewal_trap": 0,
    "data_selling": 0,
    "forced_arbitration": 1,
    "hidden_non_refundable_deposit": 0
  },
  "is_hard_negative": false,
  "is_negated_safe": false,
  "category_hint": "forced_arbitration",
  "sha256": "<64-char sha256 of normalized text>",
  "mapping_confidence": "high",
  "template_family": null,
  "authorship": "real-world-verbatim",
  "raw_source_id": "vendor-or-document-note"
}
```

Compute `text` normalization and `sha256` with `data_pipeline.schema.normalize_text` and `data_pipeline.schema.sha256_text`. Do **not** include personal names, phone numbers, Aadhaar/PAN numbers, or residential street addresses from private leases.
