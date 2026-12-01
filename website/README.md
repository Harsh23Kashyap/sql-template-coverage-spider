# website

Static site for this study, built with Vite and TypeScript. Design decisions are in UI-SPEC.md, the design review in UNSLOP_REVIEW.md.

- `npm ci`, then `npm run build` (runs build/project_data.py, which writes public/data.json from results/primary/primary.json after asserting the validation passed, then writes dist/).
- `npm run check` compares every projected field back to the results.
- `python3 tools/check_export.py <export.json>` checks an exported comparison.
- `SITE_BASE` sets the base path (default `./`).
