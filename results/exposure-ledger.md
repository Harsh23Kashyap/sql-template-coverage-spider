# Exposure ledger

Every look at data before the seal, newest last.

| Date | Data | Rows | What was looked at | Why |
|---|---|---|---|---|
| 2026-12-01 | Spider validation (development slice) | 1 of 1,034 | first `query` value, while checking the parquet schema | confirm column names |
| 2026-12-01 | Spider train (evaluation cohort) | 0 of 7,000 | row count only | confirm cohort size |
| 2026-12-01 | Spider validation (development slice) | 1,034 of 1,034 | baseline coverage, groups, top 5, and the canonicalization power check | baseline fidelity and discriminating-power check |
