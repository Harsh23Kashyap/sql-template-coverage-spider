# validate

validate_primary.py recomputes the primary result from the raw Spider parquet without importing src/ or scripts/. Arguments: the primary.json to check and a new output path. It refuses to overwrite. Output for the first run: results/primary-validation.json (passed, 30 of 30 checks, 7 of 7 corruptions rejected).
