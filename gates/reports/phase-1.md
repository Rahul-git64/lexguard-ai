# Gate report: Phase 1 — Dataset construction & leakage prevention

**Verdict: PASS_WITH_WARNINGS**  
Run: 2026-11-30T21:32:18+05:30 · commit `adc460e` · thresholds `00b04ef9d797`

MUST: 13/13 passed · SHOULD: 3/4 passed

| | Level | Check | Result |
|---|---|---|---|
| ✅ | must | `thresholds_locked` thresholds.yaml unchanged since the human lock | matches lock |
| ✅ | must | `prev` Phase 0 passed | phases ['0'] passed |
| ✅ | must | `regen` Regenerate data report | exit 0 (want 0) |
| ✅ | must | `files` Splits, data card and sources documented | all present |
| ✅ | must | `rows` Enough unified rows | total_rows = 5340  (need >= 4500) |
| ✅ | must | `schema` Every row matches the schema | schema_violations = 0  (need == 0) |
| ✅ | must | `exact_dupes` No exact duplicates across splits | cross_split_exact_duplicates = 0  (need == 0) |
| ✅ | should | `near_dupes` No near-duplicates across splits (normalised text) | cross_split_near_duplicates = 0  (need == 0) |
| ✅ | must | `ratio` Train share is ~80% | split_ratio.train = 0.7998  (need between [0.78, 0.82]) |
| ✅ | must | `hardneg` Enough hard negatives overall | hard_negatives.total = 284  (need >= 200) |
| ✅ | must | `hardneg_val` Hard negatives present in val | hard_negatives.val = 31  (need >= 14) |
| ✅ | should | `hardneg_test` Hard negatives present in test | hard_negatives.test = 29  (need >= 20) |
| ✅ | must | `support_min` Each label has >= 8 test positives | each label_positives.test >= 8; failing: none |
| ⚠️ | should | `support_good` Each label has >= 20 test positives (tighter CIs) | each label_positives.test >= 20; failing: auto_renewal_trap=12, forced_arbitration=10, hidden_non_refundable_deposit=13 |
| ✅ | must | `tests` Data pipeline tests pass | passed 7/7 (need >= 4), failures 0, errors 0, skipped 0 (max 0) |
| ✅ | must | `label_audit` Hand-reviewed >= 50 random rows incl. 20 hard negatives; relabels logged in data/relabel_log.csv | signed by Rahul on 2026-11-30: data/audit/audit_sample.csv (50 rows) + cuad_spotcheck.csv (25 rows); N relabels in data/relabel_log.csv |
| ✅ | should | `licences` Licence terms of OPP-115 and Princeton corpora checked and recorded in data/SOURCES.md | signed by Rahul on 2026-11-30: data/SOURCES.md checked: OPP-115, Princeton, LexGLUE unfair_tos, CUAD |

## Details of failing checks

### `support_good` (should)

Each label has >= 20 test positives (tighter CIs)

```
each label_positives.test >= 20; failing: auto_renewal_trap=12, forced_arbitration=10, hidden_non_refundable_deposit=13
```

