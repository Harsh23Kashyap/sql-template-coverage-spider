# Attempt 1 (kept, superseded)

Run 2026-12-01 with the first version of src/soft_template.py. Spider writes string values in double quotes, which sqlglot's SQLite reader parses as quoted identifiers, so `= "active"` became `= variable` instead of `= string`. The code was fixed (double-quoted values rewritten to single quotes before parsing) and the baseline was rerun into results/baseline-2/. This directory is not used for the verdict.
