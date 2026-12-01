# BASELINE_FIDELITY: Figure 6a file sizes, Parquet vs ORC

Reported, Ours and Tolerance were written on 2026-12-01 before any baseline file was written. Verdict was filled after the run.

## Reported

- Source: arXiv 2304.05028v3, Section 5.2, Figure 6a (file size of each format under default settings; 6 workloads; 1M rows by 20 columns per workload).
- The paper prints no numbers for Figure 6a. Bar heights read by eye from the rendered figure (about plus or minus 3 MB), Parquet then ORC, in MB: core 27, 34; bi 20, 22; classic 190, 179; geo 107, 100; log 17, 23; ml 75, 96.
- Ordering: Parquet smaller on core, bi, log, ml; ORC smaller on classic, geo. Text claim (p7): Parquet wins log and ml through dictionary encoding of low-NDV float columns; ORC wins classic and geo, which are mostly strings.
- The authors release no output files, logs or checkpoints for Figure 6a, only the input CSVs. So this baseline is the smallest run that can show the ordering, not a replay.

## Ours

- Writer: pip pyarrow 18.1.0 (Arrow C++ 18.1.0) on CPython 3.12.13, macOS arm64. The paper says Arrow v9.0.0; the notebook writes Parquet with arrow-rs `parquet-fromcsv` and ORC with ORC C++ `csv-import`. Neither of those tools is used here.
- Settings copied from pq_default.json and orc_default.json: Snappy; Parquet dictionary on for all columns, dictionary page limit 1,048,576 bytes, row group 1,048,576 rows, format 2.6, data page v2; ORC compression strategy speed, dictionary key size threshold 0.8. ORC stripe size is left at the pyarrow default (64 MiB), which matches the paper's stated 64 MB.
- CSV parsing: pyarrow.csv with the released Arrow schema files. Empty string cells stay empty strings, empty numeric cells become nulls. The arrow-rs tool may treat empty strings differently; not checked.
- Development slice: the first 100,000 rows (10%) of each of the 6 released CSVs. Full 1M-row files are written only in the sealed run.

## Tolerance

- Scored workloads: the 5 whose read gap exceeds the 3 MB reading error (core 7 MB, classic 11 MB, geo 7 MB, log 6 MB, ml 21 MB). bi (gap 2 MB) is reported but not scored, because its direction cannot be read from the figure.
- Pass: the Parquet vs ORC direction on the development slice matches Figure 6a on 5 of 5 scored workloads.
- Partial: 4 of 5. The run continues, the mismatch is reported next to the claim it limits, and the mismatched workload is named in PROTOCOL.md.
- Fail: 3 or fewer of 5. The design is changed before the seal.
- Absolute size is not scored on the slice (10% rows, writer differs). On the full sealed run, each size within plus or minus 30% of the read value is recorded as a secondary check.

## Verdict

Filled 2026-12-01 after `scripts/baseline_dev.py` (log: results/baseline-dev.log, output: results/baseline-dev.json; actual local execution, development slice of 100,000 rows per workload).

| Workload | Parquet bytes | ORC bytes | Parquet / ORC | Figure 6a direction | Match |
|---|---|---|---|---|---|
| core | 3,254,604 | 3,618,751 | 0.899 | Parquet smaller | yes |
| bi | 2,504,097 | 2,264,323 | 1.106 | Parquet smaller (not scored) | no (unscored) |
| classic | 19,789,535 | 18,644,922 | 1.061 | ORC smaller | yes |
| geo | 11,988,799 | 11,031,365 | 1.087 | ORC smaller | yes |
| log | 2,210,591 | 2,505,187 | 0.882 | Parquet smaller | yes |
| ml | 8,196,656 | 10,064,887 | 0.814 | Parquet smaller | yes |

Verdict: within tolerance (pass). The direction matches on 5 of 5 scored workloads. bi goes the other way on the slice (ORC 9.6% smaller), against the figure's 2 MB read gap; it was unscored before the run and is reported as a discrepancy. Two writes of the same slice gave byte-identical Parquet and ORC files on log and ml (results/power-check-dev.json), so rerun noise on file size is zero for this writer version.
