# scripts

- run_primary.py: the sealed primary run on Spider train. Checks the seal and the parquet hash, refuses to overwrite an existing results folder, writes primary.json, progress.jsonl and a gzip receipt.
- run_baseline.py: the pre-seal development runner on Spider validation (results/baseline and results/baseline-2). Not sealed.
