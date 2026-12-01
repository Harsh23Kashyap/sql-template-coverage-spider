# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access to PyPI and Hugging Face. No GPU, no Docker, no credentials.

1. Create the venv from the lockfile:

   ```
   cd environment
   uv sync --frozen
   ```

2. Download the two Spider files at the pinned revision into `../../../cache/study-013/` (the package expects the cache two levels above the package):

   ```
   R=0c350918f3f29ec754f1181c65cdce76cd6c133c
   for f in train validation; do
     curl -sfL -o $f.parquet "https://huggingface.co/datasets/xlangai/spider/resolve/$R/spider/$f-00000-of-00001.parquet"
   done
   shasum -a 256 *.parquet
   ```

   Compare the hashes with FEASIBILITY.md. The runners stop on a mismatch.

3. Run the tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.

The runners import `prt.integrity` from the toolkit directory at `../../toolkit`.
