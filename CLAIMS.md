# Claims

Every sentence and number that may appear on the site or in the email. Machine copy in claims.json. Paper-reported numbers (Table 4, Table 7) stay in FINDINGS.md and BASELINE_FIDELITY.md as context and are not site claims.

## C1 (actual local execution)

On Spider train (7,000 queries, 0 parse failures), counting each distinct gold SQL once instead of once per question changed the 70% soft-template coverage share by -0.30 percentage points (95% interval -0.68 to 0.13, 3,977 SQL clusters).

- Evidence: results/primary/primary.json#/primary/point_pp, results/primary/primary.json#/primary/ci95, results/primary/primary.json#/primary/clusters, results/primary/primary.json#/queries, results/primary/primary.json#/parse_failures
- Display values: 70, 7,000, 0, -0.30, 95, -0.68, 0.13, 3,977

## C2 (actual local execution)

Per distinct SQL, 157 of 1,009 soft templates cover 70% of clusters (15.56%); per question, the paper's counting, 160 of 1,009 cover 70% of queries (15.86%).

- Evidence: results/primary/primary.json#/dedup/coverage/70, results/primary/primary.json#/raw/coverage/70, results/primary/primary.json#/raw/distinct_templates
- Display values: 157, 1,009, 70, 15.56, 160, 15.86

## C3 (locally frozen)

By the sealed decision rule the result is inconclusive: the +1.0 point target was missed and the interval is neither inside the plus or minus 0.5 tie margin nor below -0.5.

- Evidence: PROTOCOL.md, results/freeze.json, results/primary/primary.json#/primary/ci95
- Display values: 1.0, 0.5, -0.5

## C4 (actual local execution)

The interval half-width was 0.405 points, inside the sealed precision floor of 0.75.

- Evidence: results/primary/primary.json#/primary/half_width_pp, PROTOCOL.md
- Display values: 0.405, 0.75

## C5 (actual local execution)

The development slice (1,034 queries, 551 clusters) gave +2.21 points; on train the sign reversed.

- Evidence: results/baseline-2/baseline-dev.json, CONTINUATION.md
- Display values: 1,034, 551, 2.21

## C6 (actual local execution)

The proposed mechanism was not shown: head-template clusters (101 templates, 2,481 clusters) hold 1.748 questions on average against 1.781 for the other 1,496 clusters.

- Evidence: results/primary/primary.json#/mechanism
- Display values: 101, 2,481, 1.748, 1.781, 1,496

## C7 (actual local execution)

Counting per distinct SQL puts once-only templates above long-tail ones (633 against 296 of 1,009); per question the order is reversed (123 against 757).

- Evidence: results/primary/primary.json#/dedup/groups, results/primary/primary.json#/raw/groups
- Display values: 633, 296, 1,009, 123, 757

## C9 (actual local execution)

Canonical forms reduce 1,009 templates to 995, a 1.388% drop (95% interval 0.888 to 1.467); with canonical templates and per-distinct-SQL counting, 154 templates cover 70% (15.48%).

- Evidence: results/primary/primary.json#/secondary_canonical, results/primary/primary.json#/secondary_canonical_dedup_share70
- Display values: 1,009, 995, 1.388, 95, 0.888, 1.467, 154, 70, 15.48

## C10 (actual local execution)

Both head templates named in the paper are ranks 1 and 2 on train: SELECT COUNT(*) FROM variable (241 queries) and SELECT variable FROM variable WHERE variable = string (197 queries).

- Evidence: results/primary/primary.json#/raw/top5
- Display values: 1, 2, 241, 197

## C11 (separately implemented local validation)

A separately written validator passed 30 of 30 checks and rejected 7 of 7 deliberate corruptions.

- Evidence: results/primary-validation.json
- Display values: 30, 7

## C12 (clean rerun)

A clean rerun matched 62 of 62 compared fields and produced a byte-identical primary.json.

- Evidence: results/rerun.json
- Display values: 62

## C13 (unrun)

Scope: Spider train only, 1 of the paper's 5 sources, with our own deterministic sqlglot reading of Appendix D; hard templates are unrun because the Hugging Face copy lacks tables.json.

- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md
- Display values: 1, 5, D


## C14 (actual local execution)

The five most frequent soft templates on Spider train, counted per question and per distinct SQL: SELECT COUNT(*) FROM variable 241 and 137; SELECT variable FROM variable WHERE variable = string 197 and 106; SELECT variable FROM variable GROUP BY variable ORDER BY COUNT(*) DESC LIMIT num 171 and 99; SELECT COUNT(DISTINCT variable) FROM variable 164 and 91; SELECT variable, COUNT(*) FROM variable GROUP BY variable 161 and 96. Ranks 4 and 5 swap between the two countings.

- Evidence: results/primary/primary.json#/raw/top5, results/primary/primary.json#/dedup/top5
- Display values: 241, 137, 197, 106, 171, 99, 164, 91, 161, 96, 1, 2, 3, 4, 5
- Added at the site stage so the application can show these counts.

## C15 (actual local execution)

Templates needed to reach each coverage level on Spider train, per question (7,000 queries) and per distinct SQL (3,977 clusters), of 1,009 templates: 10% needs 4 and 4 (0.4% and 0.4%); 30% needs 18 and 18 (1.78% and 1.78%); 50% needs 55 and 53 (5.45% and 5.25%); 70% needs 160 and 157 (15.86% and 15.56%); 90% needs 598 and 612 (59.27% and 60.65%); 100% needs all 1,009 (100%).

- Evidence: results/primary/primary.json#/raw/coverage, results/primary/primary.json#/dedup/coverage
- Display values: 10, 30, 50, 70, 90, 100, 4, 0.4, 18, 1.78, 55, 5.45, 53, 5.25, 160, 15.86, 157, 15.56, 598, 59.27, 612, 60.65, 1,009, 7,000, 3,977
- Added at the site stage for the one chart.
