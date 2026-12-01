# PROTOCOL: does float dictionary encoding explain Parquet's size lead on log and ml?

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `prt seal` (results/freeze.json). Before the seal only the development slice (first 100,000 of 1,000,000 rows per workload) was used; see results/exposure-ledger.md.

## Question
In arXiv 2304.05028v3 Figure 6a, Parquet files are smaller than ORC on the log and ml workloads. The paper attributes this to Parquet's dictionary encoding of low-NDV float columns. How much of Parquet's byte lead goes away when only the float dictionaries are turned off?

## Hypothesis
Float dictionaries account for most of the lead: the explained share E is at least 0.8 on both log and ml. Mechanism: log has 8 of 20 and ml 9 of 20 float columns; Parquet stores them with RLE_DICTIONARY by default, ORC stores floats without a dictionary.

## Data
The 6 released CSVs (core, bi, classic, geo, log, ml; 1,000,000 rows by 20 columns each) with their Arrow schema files, sha256 in environment/inputs.sha256. Private use; not redistributed.

## Evaluation cohort
All 1,000,000 rows of each of the 6 workloads, one file per arm per workload (18 files). This is the paper's own scale and the smallest cohort that matches Figure 6a; byte counts are deterministic (two writes byte-identical on the slice), so no repeats are needed to reach precision. Primary analysis uses log and ml; the other 4 workloads are secondary. The rule is fixed now and does not change after the run.

## Methods
pyarrow 18.1.0 writes each full table three ways (scripts/run_sealed.py, src/cfb_write.py):
- A, Parquet default: pq_default.json settings, dictionary on for every column.
- B, ORC default: orc_default.json settings.
- C, Parquet no-float-dict: as A but `use_dictionary` lists only the non-float columns.
For every file the runner records total bytes; for A and C, compressed bytes per float column and for non-float columns combined, and the encodings of each float column in A.
Launch: `cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python scripts/launch_sealed.py`, then `environment/.venv/bin/python scripts/analyze.py`.

## Control
B (ORC default) is the comparison format from the paper. A (Parquet default) is the within-format control: C differs from A in one setting only. Negative control: classic and geo have 1 float column of 20 each, so C should change their Parquet size by under 2%.

## Primary endpoint
E = (bytes(C) minus bytes(A)) / (bytes(B) minus bytes(A)), computed for log and ml. Target: E at least 0.8 on both. E is undefined when bytes(B) is at most bytes(A) (no lead to explain).

## Analysis plan
- Independent unit: the workload file (6). No clustering; each workload is one deterministic measurement.
- Minimum detectable effect and sample size: rerun noise is 0 bytes (byte-identical writes), so any E difference larger than 1 byte over the gap is resolved at n = 1 file per arm. On the slice the gap was 294,596 bytes (log) and 1,868,231 bytes (ml), so the 0.3 and 0.8 boundaries are 147,298 bytes apart on log at slice scale.
- Discordant-pair floor: not applicable (no paired binary outcomes).
- Equivalence margin for a tie: Parquet within 3% of ORC under C counts as the lead removed.
- Decision: supported if E is at least 0.8 on both; refuted if E is at most 0.3 on either; partial otherwise; inconclusive if E is undefined on either (Parquet not smaller under A). Rule coded in scripts/analyze.py.
- Seeds: none; there is no randomness.
- Mechanism check: in A, count float columns on log and ml whose encodings include RLE_DICTIONARY, and compute the share of bytes(C) minus bytes(A) that comes from float column chunks. The mechanism is supported if at least 90% of the change is in float columns.

## Secondary measures
- Direction (Parquet smaller or not) on all 6 workloads under A vs Figure 6a, and each size against the read bar height within plus or minus 30%.
- E on core and bi (if defined); the slice showed bi Parquet larger than ORC under A.
- Negative-control change on classic and geo.

## Costs
About a few minutes of CPU and under 1 GB of temporary disk (estimate from the slice, unrun at full scale). No network, no GPU.

## Rerun tolerance
A clean rerun with the same lockfile and inputs must give identical byte counts for all 18 files. Any difference is reported and the rerun is marked failed.

## Failure handling
The runner refuses to start without an intact seal and refuses to write into an existing run directory. A failed run keeps its directory, progress.jsonl and receipt; a fix goes in AMENDMENT-1.md and a new run directory (sealed-2). If A does not show Parquet smaller on log or ml at full scale, the verdict is inconclusive and that is the finding.

## Validation scope
Validated: byte counts from one writer (pyarrow 18.1.0) on the 6 released synthetic tables. Not validated: the authors' writer path (arrow-rs parquet-fromcsv, ORC C++ csv-import, Arrow v9.0.0), other float encodings such as byte-stream-split, real data sets, scan time.

## Unrun
- The sealed run and analysis (commands in Methods).
- The rerun for the rerun tolerance check: `python3 -m prt heavy -- environment/.venv/bin/python scripts/launch_sealed.py rerun-1`, then `environment/.venv/bin/python scripts/analyze.py results/runs/rerun-1`.
