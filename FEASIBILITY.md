# FEASIBILITY

Checked 2026-12-01 on this laptop (macOS, Apple silicon, 41 GiB free disk at start).

## Tools
- uv 0.11.31 (Homebrew), CPython 3.12.13 (uv managed).
- pyarrow 18.1.0 (Arrow C++ 18.1.0), numpy 2.1.3, pytest 8.3.4. Lockfile: environment/uv.lock, from environment/pyproject.toml.
- The paper states Arrow v9.0.0. `uv pip compile --python-version 3.12 --only-binary :all:` for pyarrow==9.0.0 reports it unsatisfiable (no wheel), so 18.1.0 is used and every size is reported for this version.

## Install commands used
```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```

## Inputs
- 6 CSVs plus Arrow and ORC schema files from https://cfb-data.xinyuzeng.xyz/<wl>_r1000000_c20/gen_data/, downloaded 2026-12-01 to cache/study-036/cfb/ (private use; no license stated). sha256 of all 18 files: environment/inputs.sha256.
- Settings copied from OpenFormat-Public 49a9ec7 python/experiments/pq_default.json and orc_default.json (MIT).

## Preflight
- 8 of 8 unit tests pass (tests/test_pipeline.py).
- Development-slice baseline (100,000 rows per workload, 6 workloads, 18 files) ran in under a minute; direction matches Figure 6a on 5 of 5 scored workloads (BASELINE_FIDELITY.md).
- Two writes of the same slice are byte-identical for Parquet and ORC on log and ml.
- Sealed run estimate: 6 workloads at 10 times the slice rows, 18 files of up to about 200 MB each, written to a temp directory and deleted after their sizes are recorded. Estimated a few minutes of CPU and under 1 GB of temporary disk (estimate, unrun).
