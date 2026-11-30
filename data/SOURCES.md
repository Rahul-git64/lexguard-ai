# Dataset Sources, Versions, Checksums & Licences

All external corpora used in Phase 1 were fetched directly from their official academic / benchmark hosts without authentication gates or scraping, verified by SHA-256 checksum, and mapped deterministically in `data_pipeline/fetch_and_verify.py`.

## 1. Ingested Corpora (Active in Processed Splits)

| Source ID (`source`) | Corpus Name | Domain | Exact URL | Version / Commit | Bytes | SHA-256 | Licence |
|---|---|---|---|---|---:|---|---|
| `opp115` | **OPP-115 Online Privacy Policies Corpus** | `consumer` | `https://usableprivacy.org/static/data/OPP-115_v1_0.zip` | `v1.0` (`consolidation/threshold-0.75-overlap-similarity/`) | `99,101,239` | `305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2` | Usable Privacy Policy Project Research Terms (**CC BY-NC** spirit: free for academic research, teaching & scholarship; non-commercial; citation required) |
| `princeton` | **Princeton Shopping Dark Patterns Corpus** | `consumer` | `https://raw.githubusercontent.com/aruneshmathur/dark-patterns/f458f19c4814419acd691f2842d7e1123f14097c/data/final-dark-patterns/dark-patterns.csv` | `f458f19c4814419acd691f2842d7e1123f14097c` | `344,481` | `fb2877af3b7bef359abcfb415f3a477df02481300d84f5eb9762b3ca2523bc9b` | **GPL-3.0** (`GNU General Public License v3.0`) |
| `claudette_unfair_tos` | **CLAUDETTE Unfair ToS (`coastalcph/lex_glue`, `unfair_tos`)** | `consumer` | `https://huggingface.co/datasets/coastalcph/lex_glue/resolve/c23fdff1a6bf74e0e1a71cb86f1e781d37da888c/unfair_tos/{train,validation,test}-00000-of-00001.parquet` | `c23fdff1a6bf74e0e1a71cb86f1e781d37da888c` | `500,893` (`train`)<br>`217,847` (`val`)<br>`146,864` (`test`) | `train`: `09d6d53aa05a1338d399da97f36cae171ca0a85990402318d134a8c668c86182`<br>`val`: `6429ccec1085241b05083880fb73548361bc8fd05a6764152f9b8e43e4c177e6`<br>`test`: `cf3a30be32f5635bc269b12685290a27b144ad837391e776a2070ff0c3a521c4` | **CC BY 4.0** (`Creative Commons Attribution 4.0 International`) |
| `custom_indian` | **UnTrap Indian Statutory & Contrast Corpus** | `consumer` | In-repository `data/custom/indian_clauses.jsonl` | `v1.1` (`authorship: "ai-drafted"`) | — | Tracked in Git; split hashes in `data/processed/MANIFEST.json` | **CC BY 4.0** (authored for this project) |

## 2. Considered, Excluded After Audit / Design Review

- **CUAD v1 (`cuad` — Considered, Excluded After Audit; `cuad_excluded_after_audit = 128`):**
  - **URL & Commit:** `https://huggingface.co/datasets/theatticusproject/cuad/resolve/a3c393f5d103fd0c516374e4fdff676c8176dcb1/CUAD_v1/CUAD_v1.json` (`v1`, commit `a3c393f5d103fd0c516374e4fdff676c8176dcb1`, `40,128,638` bytes, SHA-256 `ed0b77d85bdf4014d7495800e8e4a70565b48ee6f8a2e5dca9cf8655dbf10eae`, **CC BY 4.0**).
  - **Exclusion Reason (`data/audit/AUDIT_NOTES.md`):** Independent label audit (`data/audit/audit_sample.csv` `0/2` CUAD rows correct; `data/audit/cuad_spotcheck.csv` `0/25` correct) established that CUAD's SEC EDGAR B2B `"Liquidated Damages"` clauses represent commercial late fees, supply penalties, and franchise termination fees rather than consumer security-deposit forfeitures, and CUAD's `"Renewal Term"` clauses represent mutual either-party business renewal notices rather than asymmetric consumer auto-renewal traps. All `128` mapped CUAD spans are excluded under `dropped_by_rule.cuad_excluded_after_audit`.
- **ToS;DR (`https://api.tosdr.org` — Considered, Excluded at Design):** Rolling unversioned API without immutable SHA-256 archive, crowd-paraphrased summaries rather than verbatim contractual text, and copyleft **CC BY-SA 3.0 / AGPL-3.0** terms.
- **`real_world_probe` (`data/probe/real_world_in.jsonl` — Separate Evaluation Probe):** Reserved strictly for verbatim real-world Indian consumer clauses added manually; never used in `fetch_and_verify.py` or `build_splits.py`, and evaluated separately in Phase 2+.

## 3. Academic Citations

1. **OPP-115:** Wilson, S., Schaub, F., Dara, A. A., Liu, F., Cherivirala, S., Giovanni Leon, P., Schaarup Andersen, M., Zimmeck, S., Sathyendra, K. M., Russell, N. C., Norton, T. B., Hovy, E., Reidenberg, J. R., & Sadeh, N. (2016). *The Creation and Analysis of a Website Privacy Policy Corpus.* Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics (ACL 2016), pp. 1330–1340.
2. **Princeton Dark Patterns:** Mathur, A., Acar, G., Friedman, M. J., Lucherini, E., Mayer, J., Chetty, M., & Narayanan, A. (2019). *Dark Patterns at Scale: Findings from a Crawl of 11K Shopping Websites.* Proceedings of the ACM on Human-Computer Interaction, 3(CSCW), Article 81.
3. **CLAUDETTE & LexGLUE (`unfair_tos`):**
   - Lippi, M., Pałka, P., Contissa, G., Lagioia, F., Micklitz, H.-W., Sartor, G., & Torroni, P. (2019). *CLAUDETTE: An Automated Detector of Potentially Unfair Clauses in Online Terms of Service.* Artificial Intelligence and Law, 27, 117–139.
   - Chalkidis, I., Jana, A., Hartung, D., Bommarito, M., Androutsopoulos, I., Katz, D. M., & Aletras, N. (2022). *LexGLUE: A Benchmark Dataset for Legal Language Understanding in English.* Proceedings of ACL 2022, pp. 4310–4330.
4. **CUAD v1 (audited & excluded):** Hendrycks, D., Burns, C., Chen, A., & Ball, S. (2021). *CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review.* Advances in Neural Information Processing Systems (NeurIPS 2021 Datasets and Benchmarks Track).
