# Findings

Study of arXiv 2603.25568v1 (Li, Mimno, Jo), soft-template coverage on Spider 1.0. Labels follow the package standard.

## Primary result (actual local execution, separately implemented local validation, clean rerun)

Inconclusive. Counting each distinct gold SQL once instead of once per question moved the 70% coverage share by -0.30 percentage points, with a cluster bootstrap 95% interval of -0.68 to 0.13 (2,000 resamples, seed 13, 3,977 SQL clusters).

- Treatment (one count per distinct SQL): 157 of 1,009 soft templates cover 70% of 3,977 clusters, 15.56%.
- Control (one count per question, the paper's counting): 160 of 1,009 soft templates cover 70% of 7,000 queries, 15.86%.
- Cohort: Spider train, 7,000 queries, 0 parse failures.
- Precision: half-width 0.405 points, inside the sealed floor of 0.75.
- Sealed decision rule: supported needs a point of at least 1.0 and a lower bound above 0.5; a tie needs the whole interval inside plus or minus 0.5; contradicted needs an upper bound below -0.5. The interval -0.68 to 0.13 meets none of these, so the result is inconclusive. The +1.0 point target was missed.

## What failed

- The hypothesis failed. The development slice (Spider validation, 1,034 queries, 551 clusters) gave +2.21 points; on train the sign reversed to -0.30.
- The mechanism check. Clusters whose template is in the top 10% by raw count (101 templates, 2,481 clusters) hold 1.748 questions on average, against 1.781 for the other 1,496 clusters. The hypothesis needed the head mean to be higher.
- Baseline tolerance criterion 3 on the development slice: once-only templates (32 of 271) were fewer than long-tail templates (219 of 271), unlike the paper. That is why the design changed before the seal.

## Secondary measures (actual local execution)

- Frequency groups per question on train: high 9, middle 120, long tail 757, once 123 (sum 1,009). Per distinct SQL: high 2, middle 78, long tail 296, once 633. Counting per distinct SQL puts once above long tail, the order the paper reports for its 20,489-query pool (once 2,341, long tail 1,958 of 4,587).
- Canonical forms (the paper's named limitation): 1,009 templates fall to 995, a 1.388% drop (95% interval 0.888 to 1.467). With canonical templates and per-distinct-SQL counting, 154 templates cover 70%, a 15.48% share.
- Both head templates named in the paper's Section 4 are ranks 1 and 2 on train: `SELECT COUNT(*) FROM variable` (241 queries) and `SELECT variable FROM variable WHERE variable = string` (197 queries).

## Checks

- Validator: 30 of 30 checks passed and 7 of 7 deliberate corruptions were rejected (results/primary-validation.json). A first validator attempt failed to reject 1 corruption and is kept in results/validation-attempts/.
- Clean rerun: 62 of 62 compared fields matched; primary.json is byte identical (results/rerun.json).

## Limits

- Pool: Spider train only, 7,000 of the paper's 20,489 queries, 1 of its 5 sources. Coverage shares depend on pool size, so our 15.86% at 70% is not comparable to the paper's 13.19% as a reproduction check.
- Extraction: our deterministic sqlglot code following Appendix D. A commented-out source line suggests the paper used an LLM for extraction; its output is not released. Our rule D1 also renames CTE names and aliases, which differs from the paper's Appendix B Example 5.
- The validator reads Appendix D the same way the producer does, so a shared misreading would not be caught.
- The percentile bootstrap of this pool-level statistic was biased low on the development slice (mean 1.52 against point 2.21); the bias is reported, not corrected.

## Unrun

- Hard templates: need Spider tables.json, which the Hugging Face copy lacks.
- Validator on the rerun output: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -B ./validate/validate_primary.py results/rerun-1/primary.json results/rerun-1-validation.json`
- The other 4 sources in the paper's pool, LLM extraction agreement (IDEAS.md candidate 3), and a novelty search.
