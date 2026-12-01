# FEASIBILITY

Checked 2026-12-01 on an Apple silicon laptop, CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv
- sqlglot 30.35.0 (MIT), pyarrow 21.0.0, numpy 2.3.3, pytest 8.4.2
- Lockfile: environment/uv.lock, from environment/pyproject.toml

## Install commands used

```
cd environment
UV_CACHE_DIR=../../../cache/uv uv lock
UV_CACHE_DIR=../../../cache/uv uv sync
```

## Inputs

Spider 1.0 from https://huggingface.co/datasets/xlangai/spider at revision 0c350918f3f29ec754f1181c65cdce76cd6c133c, license cc-by-sa-4.0, stored in the shared cache at cache/study-013/.

| File | Rows | sha256 | Role |
|---|---|---|---|
| validation.parquet | 1,034 | c3e2a46303899a2d4afe3f6a3a62e59f8d589f241b3cbfb52356479b1f054888 | development slice |
| train.parquet | 7,000 | cb4b681558f6f8f428e516fb94c5a1cb19c5a0a0c153c0618c8cc4a28115d4cb | evaluation cohort |

## Preflight

- Imports: sqlglot 30.35.0, pyarrow 21.0.0, numpy 2.3.3 load in the venv.
- Unit tests: 9 of 9 pass (tests/test_study.py).
- Development baseline: 1,034 queries templated with 0 parse failures in 5.84 s including a 2,000-resample bootstrap (results/baseline-2/run.log). The evaluation cohort is 6.8 times larger, so the primary run is expected to take minutes, well under the 30-minute gate.
- Not available: Spider tables.json, so hard templates are out of scope.
