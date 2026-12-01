# PROTOCOL

Registered 2026-12-01.

## Status at registration

UNRUN; locally frozen. The seal in results/freeze.json covers this file, the runner, the source modules, the tests and the lockfile. Only the development slice has been looked at (results/exposure-ledger.md).

## Question

Does counting each distinct gold SQL once, instead of once per question, change how many soft templates the paper's coverage statistic needs to reach 70% of Spider queries?

## Hypothesis

Spider attaches several paraphrased questions to one gold SQL, and SQL strings with frequent templates carry slightly more questions. Counting per query therefore inflates the head. Counting per distinct SQL raises the 70% coverage share by at least 1.0 percentage point.

## Data

Spider 1.0 from the Hugging Face copy, revision 0c350918f3f29ec754f1181c65cdce76cd6c133c, cc-by-sa-4.0. Hashes are in FEASIBILITY.md. Only the `db_id` and `query` columns are read.

## Evaluation cohort

Rule fixed now: every row of the Spider train split, 7,000 queries, with no filtering other than parse failures, which are counted and reported. The validation split (1,034 queries) was the development slice and is not reused for the endpoint. The precision floor is a 95% interval half-width of at most 0.75 percentage points. The development slice gave a half-width of 1.045 points at 551 SQL clusters, so the floor needs about 1,070 clusters (551 times (1.045 / 0.75) squared). Train is the smallest whole released split left that clears it: at the development ratio of 551 clusters per 1,034 queries it holds about 3,730 clusters, a projected half-width of about 0.40 points. A random subset of train was rejected because the coverage share depends on pool size and a subset would move it further from the paper's scale.

## Methods

Soft templates by src/soft_template.py: sqlglot 30.35.0 parses each query as SQLite after double-quoted values are rewritten as single-quoted strings; every table, column, CTE and alias identifier becomes `variable`; literals become `num`, `string`, `date` (ISO date strings), `boolean` or `others` (NULL); keywords and structure are kept. A cluster is one (db_id, lowercased whitespace-collapsed SQL) pair. The treatment counts each cluster once, using its template. Run: `cd toolkit && python3 -m prt heavy -- projects/study-013/environment/.venv/bin/python projects/study-013/scripts/run_primary.py`, which checks the seal, refuses an existing results/primary/primary.json and writes a gzip receipt.

## Control

The paper's own counting on the same templates: one count per query. Same parser, same rules, same rows; the only difference is the counting unit.

## Primary endpoint

Difference, treatment minus control, in the percentage of distinct soft templates needed to cover 70% of the counted units (paper Table 4, 70% column). Numerical target: at least +1.0 percentage point.

## Analysis plan

- Independent unit: the SQL cluster. Questions inside a cluster are not independent, so the bootstrap resamples clusters with replacement and recomputes both arms on each resample (paired).
- 2,000 resamples, numpy default_rng seed 13, percentile 95% interval.
- Minimum detectable effect at the precision floor: about 0.75 points; the target of 1.0 point is above it.
- Discordant-pair floor: not applicable to a pool-level statistic; the analogue is that at least 10% of clusters must hold more than one question, otherwise the two arms barely differ by construction and the result is inconclusive.
- Equivalence margin for a tie: plus or minus 0.5 points.
- Supported: point estimate at least 1.0 and interval lower bound above 0.5. Tie: whole interval inside plus or minus 0.5. Contradicted: interval upper bound below minus 0.5. Anything else is inconclusive.
- The percentile bootstrap of a pool-level statistic was biased low on the development slice (bootstrap mean 1.52 against point 2.21); the decision rule uses the interval as computed and this bias is reported, not corrected.
- Mechanism check: mean questions per cluster for clusters whose template is in the top 10% of templates by raw count, against the rest. The mechanism predicts the head mean is higher. If it is not, a supported endpoint is reported with the mechanism marked as not shown.

## Secondary measures

- Frequency groups (Table 7) under both counts, and whether the per-distinct-SQL count restores once above long tail.
- Canonical forms (the paper's named limitation): relative drop in distinct templates when table aliases are dropped and commutative operands sorted, with a query-level bootstrap interval; tie margin 2%. Development slice: 0.37% (95% interval 0.00 to 0.44).
- 70% coverage share under canonical templates and per-distinct-SQL counting together.
- Full coverage table at 10, 30, 50, 90 and 100% for both arms.

## Costs

CPU only. Development slice: 5.84 s for all arms and a 2,000-resample bootstrap. The primary run is expected to take a few minutes. Disk: under 2 MB of inputs in the shared cache, results under 5 MB.

## Rerun tolerance

The computation is deterministic given the seed. A clean rerun must reproduce the template counts exactly and the interval bounds to within 0.01 points.

## Failure handling

If more than 1% of the 7,000 queries fail to parse, the run is inconclusive and a parser fix goes through AMENDMENT-1.md and a new results directory. A failed or interrupted run keeps its directory, receipt and log; reruns go to a new directory. A seal mismatch stops the runner.

## Validation scope

Validated: Spider train and validation SQL as released on Hugging Face, soft templates only, our deterministic extraction. Not validated: hard templates (need tables.json), the other four sources in the paper's pool, the paper's own extraction output (not released), and whether the effect holds on pools without paraphrase duplication.

## Unrun

- The primary run on the evaluation cohort (command in Methods).
- Hard templates: need Spider tables.json, not in the Hugging Face copy.
- Candidate 3 in IDEAS.md (LLM extraction agreement): needs local model inference.
- Novelty search: not searched (quick depth).
