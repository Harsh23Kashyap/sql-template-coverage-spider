# IDEAS

## Candidates

1. Duplicate SQL counting (chosen). Count each distinct gold SQL per database once and compare coverage and frequency groups with the per-query count. Development slice: 70% coverage share rises from 36.90% to 39.11% of templates.
2. Canonical forms. Drop table aliases and sort commutative operands before templating, and measure how many templates merge. This tests the limitation the paper names. Development slice: 271 templates fall to 270 (0.37%), so it is kept as a secondary measure only.
3. Extraction agreement. Compare our deterministic templates with templates an LLM produces from the same Appendix D rules on a sample, since the source hints an LLM did the extraction. Needs local model inference; not attempted at quick depth.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the Spider 1.0 benchmark, the source of the paired questions; the chosen paper's own Limitations section raises canonical forms but not duplicate counting.

## Chosen hypothesis

Mechanism: the per-query count gives each Spider gold SQL one vote per paraphrased question, and SQL strings with simple, frequent templates carry slightly more questions (development slice: 1.94 questions per SQL for the top 10% of templates against 1.83 for the rest). Removing the duplicate votes spreads the mass, so more templates are needed to reach 70% coverage and the once-only group grows.

Prediction on Spider train: the 70% coverage share counted per distinct SQL is at least 1.0 percentage point higher than the per-query share, and its 95% cluster bootstrap interval lies above 0.5 points. A tie is an interval inside plus or minus 0.5 points. A drop (interval below minus 0.5) would contradict the mechanism. These three outcomes do not overlap.
