# Soft-template coverage on Spider, counted per distinct SQL

An independent study of "arXiv 2603.25568v1" (Li, Mimno, Jo), which measures how few SQL templates cover most text-to-SQL benchmark queries. This package reimplements the paper's soft-template rules (Appendix D) with sqlglot, runs them on Spider 1.0, and tests one extension.

## Question

The paper counts template coverage once per natural-language question. Spider often pairs several questions with the same gold SQL. Does counting each distinct SQL once change the share of templates needed to cover 70% of the data?

## Finding

Inconclusive. On Spider train (7,000 queries, 3,977 distinct SQL clusters, 1,009 soft templates):

- Treatment, one count per distinct SQL: 157 of 1,009 templates cover 70%, 15.56%.
- Control, one count per question (the paper's counting): 160 of 1,009 templates cover 70%, 15.86%.
- Difference -0.30 percentage points, cluster bootstrap 95% interval -0.68 to 0.13 (2,000 resamples, seed 13). The sealed target of +1.0 points was missed; the interval meets neither the supported, tie nor contradicted rule.

## What was reproduced, extended and built

- Reproduced (partly): soft-template extraction on Spider train. Both head templates the paper names in Section 4 are ranks 1 and 2. Coverage shares are not comparable to the paper's Table 4, because Spider train is 1 of its 5 sources.
- Extended and measured: per-distinct-SQL counting (primary), frequency groups under both countings and canonical forms (secondary). See FINDINGS.md.
- Application: the site in website/ lets a reader step through the top five templates under both countings, replay the coverage curve and export a comparison with provenance.

## Install and run

Setup on a fresh machine is in environment/README.md (uv, pinned Spider revision, sha256 checks). From the package folder:

- Tests: `environment/.venv/bin/python -m pytest -q tests`
- Primary run (refuses to overwrite results): `environment/.venv/bin/python scripts/run_primary.py <new results dir>`
- Validator: `environment/.venv/bin/python -B validate/validate_primary.py results/primary/primary.json <new output json>`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

Primary result: actual local execution, separately implemented local validation (30 of 30 checks, 7 of 7 corruptions rejected), clean rerun (62 of 62 fields matched). Site: locally QA checked (44 of 44). Hosted deployment: awaiting deployment. Claim by claim labels are in CLAIMS.md and claims.json.

## Limits

- Pool: Spider train only, 7,000 of the paper's 20,489 queries.
- Extraction is our deterministic reading of Appendix D; the paper's own extraction output is not released. Our rule D1 also renames CTE names and aliases, unlike the paper's Appendix B Example 5.
- The validator reads Appendix D the same way the producer does, so a shared misreading would not be caught.
- Hard templates are unrun: they need Spider tables.json, which the Hugging Face copy lacks.

## Licenses and credits

Our code is MIT (LICENSE). Spider data is CC BY-SA 4.0; derived counts in results/ and the site carry that license. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of arXiv 2603.25568v1 (Li, Mimno, Jo); not affiliated with or endorsed by its authors.
