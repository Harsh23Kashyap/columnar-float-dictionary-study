# website

Static site for this study, built with Vite and TypeScript.

- `npm ci && npm run build`: `build/project_data.py` writes public/data.json from results/runs/sealed-1/, then Vite writes dist/.
- `npm run check`: `build/check_projection.py` compares every site data field back to the results.
- `npm run preview`: serves dist/ on 127.0.0.1.
- `tools/check_export.py <export.json>`: checks a file exported from the bench.
- `SITE_BASE` sets the base path at build time (unset falls back to `./`).

Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
