# GAP

Paper: Are LLMs Overkill for Databases? A Study on the Finiteness of SQL (arXiv 2603.25568v1, Li, Mimno, Jo).

## Demonstrated

On 20,489 SQLite queries from five sources (Bird train filtered, Spider 1.0, Spider 2.0-lite, KaggleDBQA, and 2,112 drawSQL queries written by Claude Sonnet 4.6), soft templates are long-tailed: 605 of 4,587 soft templates (13.19%) cover 70% of queries (Table 4), and 2,341 of 4,587 (51.0%) occur once (Table 7). The unit counted is the query, and a query is a question and SQL pair. Templates were extracted by the rules in Appendices C and D; a commented-out line in the source says an LLM applied them. The paper assumes the benchmark pools stand in for real SQL use.

## Reproducible here

Soft templates on the public Spider 1.0 queries (7,000 train and 1,034 validation, 8,034 of the paper's 11,245 Spider queries). The extraction is our own sqlglot code. On the 1,034-query development slice it reproduces the coverage shape (36.90% of templates cover 70%) and the two head templates the paper names; see BASELINE_FIDELITY.md. Hard templates, the other four sources and the power-law tests are not reproduced here.

## Weakness

1. Frequency is counted per query. Spider attaches several questions to the same gold SQL (1,034 queries hold 551 distinct SQL strings per database on our slice), so a repeated SQL string adds weight to its template without adding a new use of SQL. The paper does not deduplicate and does not mention this. Head templates and the once-only group are the parts most exposed.
2. The paper names the lack of a canonical form as a limitation and does not test it: queries that differ only in table aliases or operand order land in different templates.
3. Extraction may have been done by an LLM (source line 426), with no released code, so counts cannot be checked against the authors' output.

## Prior work

The paper itself names canonical forms as untested and keeps as-found queries. We did not search later work at quick depth. The closest work met in the reading is the Spider benchmark itself, whose design pairs one SQL with several paraphrased questions; the paper does not discuss the effect of that design on template counts.

## Outcomes

- Useful: counting each distinct SQL once moves the 70% coverage share on Spider train by at least 1.0 percentage point with a 95% interval that excludes the 0.5 point tie margin, showing per-query counting changes the headline number.
- Tie: the 95% interval for the change lies inside plus or minus 0.5 points; the per-query count is safe for this statistic.
- Failure: the run cannot parse more than 1% of queries, the seal check fails, or the interval is wider than the precision floor. Any of these is reported as inconclusive, not as a tie.
