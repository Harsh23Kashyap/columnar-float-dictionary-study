# scripts

- `launch_sealed.py [name]`: runs `run_sealed.py` into results/runs/<name>/ and saves a gzip receipt. Default name `sealed-1`.
- `run_sealed.py <run_dir>`: refuses to run unless the seal matches; writes sizes.json and progress.jsonl for all 6 workloads.
- `analyze.py [run_dir]`: computes E, the verdict, the negative control, direction and the mechanism share into analysis.json; refuses to overwrite.
- `baseline_dev.py`, `power_check_dev.py`: design checks on the first 100,000 rows, run before the seal.

Inputs come from `CFB_DATA` (default `../../cache/study-036/cfb`).
