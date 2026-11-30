# Phase 1 label audit
Date: 2026-11-30.
Method: An independent review was performed by Claude (Anthropic), a different AI model
from the one that drafted and labelled the data (Antigravity), at the project author's
request. Rahul read the disputed rows and approved the resulting changes.
Scope: 50-row stratified sample (data/audit/audit_sample.csv: 20 hard negatives,
15 custom Indian, 15 external) and a 25-row CUAD spot-check (data/audit/cuad_spotcheck.csv).
Results: audit sample 48/50 correct (2 errors, both CUAD rows); CUAD spot-check 0/25
correct. The CUAD "deposit" rows were business-to-business liquidated-damages, late-fee
and termination-fee clauses, and the CUAD "auto-renewal" rows were mutual either-party
renewal notices; none matches the consumer definitions of these labels.
Action: all CUAD rows were excluded (rule cuad_excluded_after_audit). To keep enough
support, new AI-drafted Indian template families were added for
hidden_non_refundable_deposit and auto_renewal_trap, with fair counterparts.
Consequence: hidden_non_refundable_deposit is trained only on AI-drafted text; real-world
transfer is measured on the human-verified probe set (data/probe/).
Observation: many fair custom clauses share a "never sells X to Y" pattern; long-scope
negation and exception-flip behaviour is tested separately in data/challenge/.
