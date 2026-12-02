# How to review `CASE_REVIEW.csv` (about 3 minutes per row)

1. Open `docs\v2\CASE_REVIEW.csv` in Excel (it opens correctly; keep the file type "CSV UTF-8" when saving). Turn on **Wrap Text** for the quote and notes columns.
2. Read `title`, `in_scope`, `proposed_clause_types` and `notes`. In_scope: yes = about online terms, subscriptions, consent, refunds or checkout dark patterns; partial = related but no contract clause; no = misleading-ad or product-listing order.
3. Open the PDF: `data\cases\<case_id>\original.pdf` (it is not in git; if missing, use `source_url` from `meta.draft.json`, or the CCPA orders page).
4. Find the order's last pages (the "directions"). Check the `operative_quote` really is the operative sentence for that order, not an earlier finding.
5. Check the penalty. OCR often misreads the rupee sign as `=`, `%`, `$` or `7`. If the amount is wrong or unclear, type the true figure in `penalty_corrected` (for example `Rs. 2,00,000`). Leave `penalty_quote` alone: it must stay the OCR text.
6. If a row has `proposed_clause_types` blank, it can only be approved after you type one id from the list below (the sheet cannot accept an empty one). If none fits, answer `no` for now.
7. Type `yes` in `approve` if the order is in scope and the quote and types are right; type `no` if not (write why in `reviewer_note`); leave it blank if you are unsure. Never edit `operative_quote`.
8. Save the file (still CSV), then run a **dry run**: `.venv\Scripts\python.exe -m scripts.v2.apply_case_review`. It lists each row's result and any error and writes nothing.
9. When the dry run shows no errors, run `.venv\Scripts\python.exe -m scripts.v2.apply_case_review --apply`, then `.venv\Scripts\python.exe -m scripts.v2.data_inventory`.
10. Result: `yes` becomes `status: verified` (`verified_by` "N. Rahul", `verification` checked_by_team); `no` becomes `withdrawn` with your note. Valid clause-type ids: auto_renewal_trap, price_increase_on_renewal, data_selling, forced_arbitration, one_sided_arbitrator, class_action_waiver, unilateral_change, account_termination, no_refunds, virtual_currency_forfeiture, content_licence_grab, liability_limitation, agree_by_use, penalty_fee, hidden_non_refundable_deposit.
