# BASELINE_FIDELITY

Written 2026-12-01 before the baseline ran. The authors release no code, outputs or logs, so this is the smallest baseline that can show the reported ordering, run on the development slice only.

## Reported

- Table 4 (soft templates, 20,489 queries, 4,587 templates): templates needed to cover 10, 30, 50, 70, 90 and 100% of queries are 7 (0.15%), 42 (0.92%), 140 (3.05%), 605 (13.19%), 2,565 (55.92%) and 4,587.
- Table 7 (soft templates per frequency group): high, 100 or more uses, 28 (0.6%); middle, 10 to 99, 260 (5.7%); long tail, 2 to 9, 1,958 (42.7%); once, 2,341 (51.0%).
- Section 4 text: the two most frequent soft templates are `SELECT variable FROM variable WHERE variable = string` and `SELECT COUNT(*) FROM variable`.

## Ours

- Pool: Spider 1.0 validation split from the Hugging Face copy (revision 0c350918), 1,034 queries. This is the development slice. The paper's pool is 20,489 queries from five sources, so our slice is 1,034 of 20,489 (5.0%) and holds Spider only.
- Extraction: our own sqlglot 30.35.0 code in src/soft_template.py, following Appendix D. Rule D1 is applied to CTE names and aliases too, against the Appendix B Example 5 output. The paper's extraction may have been done by an LLM (commented-out source line 426); ours is deterministic code.
- Hard templates are not run: they need Spider tables.json, which the HF copy does not include.
- Queries sqlglot cannot parse are counted and excluded, with the count reported.

## Tolerance

Stated before running. Absolute counts are not compared, because a pool 5.0% of the paper's size has fewer repeats by construction. The baseline passes if all of these hold on the 1,034-query slice:

1. Long tail: the share of templates needed for 50% coverage is at most 20%, and the share needed for 70% coverage is below 50%.
2. Monotone coverage: template counts rise strictly from the 10% level to the 100% level.
3. Group ordering: once-only templates are the largest group, and the counts order once, then long tail, then middle, then high, with ties allowed only between middle and high.
4. Head: both templates named in Section 4 appear in our top 5.
5. Parse failures are at most 1% of queries (10 of 1,034).

Failing 1 or 3 means our extraction does not show the paper's ordering and the extension design must change before the seal. Failing only 4 is recorded as a discrepancy and does not block.

## Verdict

Filled 2026-12-01 after the run. Label: actual local execution, development slice only. Output in results/baseline-2/baseline-dev.json, log in results/baseline-2/run.log.

Attempt 1 (results/baseline/) is kept and not used: our code read Spider's double-quoted values as identifiers, so `= string` came out as `= variable`. The fix rewrites double-quoted values to single quotes before parsing; see results/baseline/ATTEMPT-NOTE.md.

Attempt 2, 1,034 queries, 0 parse failures, 271 distinct soft templates:

- Coverage: 10% needs 3 templates (1.11%), 30% needs 13 (4.80%), 50% needs 37 (13.65%), 70% needs 100 (36.90%), 90% needs 204 (75.28%), 100% needs 271.
- Groups: high 0, middle 20, long tail 219, once 32.
- Top 5: `SELECT COUNT(*) FROM variable` (40) and `SELECT variable FROM variable WHERE variable = string` (40) are ranks 1 and 2.

Against the tolerance:

1. Pass. 13.65% at 50% (limit 20%); 36.90% at 70% (limit 50%).
2. Pass. 3, 13, 37, 100, 204, 271.
3. Fail. Once-only templates (32 of 271) are fewer than long-tail templates (219 of 271). The paper has once 2,341 above long tail 1,958.
4. Pass. Both named templates are ranks 1 and 2.
5. Pass. 0 of 1,034 failed.

Discrepancy decision for criterion 3: the slice pairs most gold SQL strings with more than one question. 1,034 queries hold 551 distinct SQL strings per database, 1.88 questions per SQL on average, so a template seen once as SQL is usually counted twice as queries. Counting each distinct SQL once gives groups once 194, long tail 68, middle 9, high 0 out of 271, which is the paper's order. The coverage shape (criteria 1 and 2) holds either way. The tolerance rule said a failure of criterion 3 forces a design change before the seal; the change is that duplicate counting becomes the extension's primary question (PROTOCOL.md), and the raw pipeline stays as the control. Verdict: the extraction reproduces the paper's coverage ordering and head templates on this slice; the frequency-group ordering reproduces only after deduplication.
