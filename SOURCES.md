# SOURCES

Checked 2026-12-01.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Paper PDF | https://arxiv.org/abs/2603.25568v1 | arXiv v1, 26 Mar 2026, sha256 949e8141936c7030fb560bb114c9a0289b625e06aceeb00b508a6513ca80311f | arXiv default distribution licence (no CC licence shown); kept in private/paper/ | Reading, numbers in reading notes |
| Paper LaTeX source bundle | https://arxiv.org/e-print/2603.25568v1 | v1 | as above; kept in private/paper/src/ | Exact table values, extraction rules (Appendices C and D), figure images |
| Spider 1.0 (Hugging Face copy) | https://huggingface.co/datasets/xlangai/spider | revision 0c350918f3f29ec754f1181c65cdce76cd6c133c; 7,000 train plus 1,034 validation queries | cc-by-sa-4.0 (dataset card front matter) | Planned input SQL for the soft-template coverage reproduction (not yet downloaded) |
| sqlglot | https://pypi.org/project/sqlglot/ | 30.35.0 | MIT (PyPI metadata) | Planned SQL parser for reimplementing the template rules (not yet installed) |
| Mimno homepage | https://mimno.infosci.cornell.edu/ | fetched 2026-12-01 | page content, quoted only | PROFILE title, email pattern |
| Mimno students page | https://mimno.infosci.cornell.edu/students.html | fetched 2026-12-01 | page content, quoted only | PROFILE notes on the students page |
| Mimno publications page | https://mimno.infosci.cornell.edu/publications.html | fetched 2026-12-01 | page content | Authorship check in SELECTION |
| Bowers directory | https://bowers.cornell.edu/people/david-mimno | fetched 2026-12-01 | page content, quoted only | PROFILE title, dm655 email |
| arXiv API | http://export.arxiv.org/api/query | queried 2026-12-01 | metadata | Author lists for both candidates |
| Second candidate repo | https://github.com/srhm-ca/elias | default branch, no commit pinned | no LICENSE file found | Gate check only, nothing copied |

The paper releases no code. The reproduction will reimplement the Appendix C and D rules from the text.
