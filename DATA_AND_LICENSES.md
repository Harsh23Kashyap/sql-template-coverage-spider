# Data and licenses

| Item | Source and version | License | Where it is used | In the public release |
|---|---|---|---|---|
| Spider 1.0 train and validation | huggingface.co/datasets/xlangai/spider, revision 0c350918f3f29ec754f1181c65cdce76cd6c133c, sha256 in FEASIBILITY.md | CC BY-SA 4.0 (dataset card) | Input SQL for every run | Raw parquet files are not shipped; download them per environment/README.md. Derived templates and counts in results/ and website/ are shared under CC BY-SA 4.0 with attribution to the Spider authors. |
| Paper PDF and LaTeX source, arXiv 2603.25568v1 | arxiv.org | arXiv default distribution license, no CC license shown | Reading only | No. Kept in private/paper/. |
| sqlglot 30.35.0 | PyPI | MIT | Extraction code | Installed from the lockfile, not vendored |
| pyarrow 21.0.0, numpy 2.3.3, pytest 8.4.2 | PyPI, pinned in environment/uv.lock | Their own licenses, not rechecked in this stage | Reading parquet, arithmetic, tests | Installed from the lockfile, not vendored |
| IBM Plex Serif and Mono (Fontsource) | npm | SIL Open Font License 1.1 | Site type | Bundled in website/dist/assets |
| Vite, TypeScript and other npm packages | npm, pinned in website/package-lock.json | Their own licenses, not rechecked in this stage | Site build | Installed from the lockfile |
| Repository github.com/srhm-ca/elias | default branch | No LICENSE file found | Feasibility check of the second candidate only | Nothing copied |
| Our code | this package | MIT (LICENSE) | All of src/, scripts/, tests/, validate/, website source | Yes |
