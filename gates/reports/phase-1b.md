# Gate report: Phase 1b — Hard test sets (challenge suite + real-world probe), frozen before modelling

**Verdict: FAIL**  
Run: 2026-11-30T21:35:54+05:30 · commit `68c6f04` · thresholds `00b04ef9d797`

MUST: 2/20 passed · SHOULD: 0/4 passed

| | Level | Check | Result |
|---|---|---|---|
| ✅ | must | `thresholds_locked` thresholds.yaml unchanged since the human lock | matches lock |
| ✅ | must | `prev` Phases 0-1 passed | phases ['0', '1'] passed |
| ❌ | must | `regen` Regenerate test-set report | exit 2 (want 0) |
| ❌ | must | `files` Guide, challenge suite and probe set present | missing: docs/ANNOTATION_GUIDE.md, data/challenge/challenge_v1.jsonl, data/challenge/README.md, data/probe/SOURCES.csv, data/audit/probe_audit.csv |
| ❌ | must | `ch_n` Challenge suite has >= 600 items | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_cats` >= 12 difficulty categories | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_min_cat` Every category has >= 40 items | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_pairs` >= 150 minimal contrast pairs (one edit flips the label) | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_inv` >= 60 invariance groups (paraphrase/noise, same label) | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_labels` Each label has >= 60 positives in the challenge suite | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `ch_negs` >= 250 hard-negative items (scary but fair) | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `leak_exact` No exact/near overlap with train or val | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `leak_sim` No item with TF-IDF cosine >= 0.90 to any train/val row | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `leak_family` No Phase 1 template_family reused | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `pr_n` Real-world probe has >= 80 clauses | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ⚠️ | should | `pr_n_good` Real-world probe has >= 150 clauses | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `pr_src` Probe drawn from >= 20 distinct public sources | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `pr_verified` Every probe label verified by a human | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ⚠️ | should | `pr_pos` Probe has >= 5 real positives per label | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ⚠️ | should | `pr_kappa` Second annotator agreement (Cohen's kappa) >= 0.70 | FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?) |
| ❌ | must | `tests` Test-set integrity tests | passed 0/0 (need >= 5), failures 0, errors 0, skipped 0 (max 0) |
| ❌ | must | `probe_labels` I verified the label of every probe clause in data/audit/probe_audit.csv | not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml |
| ❌ | must | `challenge_review` I read >= 5 items from every challenge category; they are hard and correctly labelled | not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml |
| ⚠️ | should | `second_annotator` A second person labelled >= 50 probe clauses blind; kappa recorded | not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml |

## Details of failing checks

### `regen` (must)

Regenerate test-set report

```
exit 2 (want 0)
C:\Users\rahul\AppData\Local\Programs\Python\Python313\python.exe: can't open file 'C:\\Untrap-main\\scripts\\eval\\testset_report.py': [Errno 2] No such file or directory
```

### `files` (must)

Guide, challenge suite and probe set present

```
missing: docs/ANNOTATION_GUIDE.md, data/challenge/challenge_v1.jsonl, data/challenge/README.md, data/probe/SOURCES.csv, data/audit/probe_audit.csv
```

### `ch_n` (must)

Challenge suite has >= 600 items

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_cats` (must)

>= 12 difficulty categories

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_min_cat` (must)

Every category has >= 40 items

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_pairs` (must)

>= 150 minimal contrast pairs (one edit flips the label)

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_inv` (must)

>= 60 invariance groups (paraphrase/noise, same label)

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_labels` (must)

Each label has >= 60 positives in the challenge suite

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `ch_negs` (must)

>= 250 hard-negative items (scary but fair)

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `leak_exact` (must)

No exact/near overlap with train or val

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `leak_sim` (must)

No item with TF-IDF cosine >= 0.90 to any train/val row

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `leak_family` (must)

No Phase 1 template_family reused

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_n` (must)

Real-world probe has >= 80 clauses

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_n_good` (should)

Real-world probe has >= 150 clauses

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_src` (must)

Probe drawn from >= 20 distinct public sources

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_verified` (must)

Every probe label verified by a human

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_pos` (should)

Probe has >= 5 real positives per label

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `pr_kappa` (should)

Second annotator agreement (Cohen's kappa) >= 0.70

```
FileNotFoundError: reports/testset_report.json does not exist (did the regenerate step run?)
```

### `tests` (must)

Test-set integrity tests

```
passed 0/0 (need >= 5), failures 0, errors 0, skipped 0 (max 0)
no tests ran in 0.00s
ERROR: file or directory not found: tests/test_testsets.py
```

### `probe_labels` (must)

I verified the label of every probe clause in data/audit/probe_audit.csv

```
not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml
```

### `challenge_review` (must)

I read >= 5 items from every challenge category; they are hard and correctly labelled

```
not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml
```

### `second_annotator` (should)

A second person labelled >= 50 probe clauses blind; kappa recorded

```
not signed off (needs ok: true, by, date, evidence) in gates\signoffs\phase-1b.yaml
```

