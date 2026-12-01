# Environment setup on a fresh machine

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync --python 3.12` (uses uv.lock; pyarrow 18.1.0).
3. Download the inputs for each workload in core, bi, classic, geo, log, ml:
   `https://cfb-data.xinyuzeng.xyz/<wl>_r1000000_c20/gen_data/<wl>_r1000000_c20.csv`, plus `_arrow_schema.txt` and `_orc_schema.txt` with the same prefix. Put them in one folder and set `CFB_DATA` to it (default: `../../cache/study-036/cfb`). Check them against `inputs.sha256`.
4. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
5. The sealed run needs `results/freeze.json` to exist and match; see PROTOCOL.md.
