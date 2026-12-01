# SELECTION

Checked 2026-12-01. Express depth with a two-candidate cap (Harsh, 1 Dec): candidates were taken in order of how quickly each could clear the feasibility gate, and the first to pass was chosen. Authorship was checked on arXiv metadata (export.arxiv.org API) and on the publications page at https://mimno.infosci.cornell.edu/publications.html. Licenses were read from raw LICENSE files on raw.githubusercontent.com and from the Hugging Face dataset card. No pre-screen file existed at tracker/eligibility/david-mimno-cornell.json, so nothing was inherited. Harsh's records do not name a paper the professor offered. Screening notes on four further papers, written before the cap was applied, sit in private/notes/selection-extra.md and are not candidates here.

Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes on CPU, effect visible at the scale we can run.

## 1. Are LLMs Overkill for Databases? A Study on the Finiteness of SQL (CHOSEN)

- Venue and year: arXiv preprint 2603.25568v1, March 2026 (9 pages)
- Authors: Yue Li, David Mimno, Unso Eun Seo Jo. Mimno is second of three authors; the paper gives all three as Cornell University, and he is listed as a Cornell author on his own publications page.
- Open access: https://arxiv.org/abs/2603.25568
- Code: none released. The arXiv source bundle links no repository, only the ACL style files. Appendices C and D give the hard and soft template rules step by step, so the mechanism can be reimplemented with sqlglot (pip, MIT license, version 30.35.0 on PyPI).
- Data: Spider 1.0 at https://huggingface.co/datasets/xlangai/spider (revision 0c350918f3f29ec754f1181c65cdce76cd6c133c), license cc-by-sa-4.0 in the dataset card front matter, rechecked 2026-12-01. The HF copy has 7,000 train plus 1,034 validation queries, 8,034 in total, against the 11,245 Spider queries the paper used. The paper's drawSQL questions, 2,112 of its 20,489 queries, were generated with Claude Sonnet 4.6 and are not released.
- Gate: authorship pass; access pass; artifact partial (no code, rules fully specified); data pass for the Spider subset; compute pass (parsing 8,034 queries takes seconds on CPU); scale pass, because the claim is about the shape of a frequency distribution and Spider supplies 11,245 of the paper's 20,489 queries (55%).
- Substance: scientific value 20/30, centrality 18/25, headroom 17/20, scale invariance 13/15, application and fit 8/10. Total 76/100.
- Why it won: first candidate to clear the gate. The primary result (Table 4, the number of soft templates that covers 10 to 100% of queries) needs only a parser and public SQL. The paper also leaves clear headroom: canonical forms are named as a limitation and never tested, the Spearman table reports p below 0.05 for five of six proxies while the text says there is no monotonic relationship, and the introduction says 13% of templates cover 90% while Table 4 says 13.19% covers 70%.

## 2. Elias in the Lighthouse, Again? Diagnosing Low Diversity in LLM Stories

- Venue and year: arXiv preprint 2605.26492v1, May 2026
- Authors: Sil Hamilton, David Mimno (Cornell, last author)
- Open access: https://arxiv.org/abs/2605.26492
- Code and data: https://github.com/srhm-ca/elias holds record IDs into OLMo 3 post-training data only. No LICENSE file at the repository root (checked main and the older default branch name).
- Gate: fails data and compute. The 20,000 stories from four models are not released, and regenerating them needs LLM inference far beyond 30 minutes on CPU.
- Substance: not scored (failed gate).

## Chosen paper

Are LLMs Overkill for Databases? A Study on the Finiteness of SQL (arXiv 2603.25568v1). The component to reproduce is soft template extraction and the coverage table (Table 4) on the public Spider 1.0 queries, with the frequency-group table (Table 7) as a secondary check. Hard templates need Spider schemas (tables.json), which the HF copy does not include. They stay secondary and are marked unrun until the schemas are obtained.
