# Findings: float dictionaries and Parquet's size lead on log and ml

Written 1 Dec 2026 by the writer stage (stages 12 and 13). Source paper: "An Empirical Evaluation of Columnar Storage Formats" (arXiv 2304.05028v3), Figure 6a. Evidence label for every number below: actual local execution, with a separately implemented local validation and a clean rerun.

## Primary result

Turning off dictionary encoding for float columns only removes 98.6% of Parquet's byte lead over ORC on log and 123.2% on ml. The protocol's bar was at least 80% on both workloads, so the sealed verdict is supported (2 of 2 primary workloads at or above 0.8).

Bytes per file, 1,000,000 rows by 20 columns, pyarrow 18.1.0:

| Workload | A Parquet default | B ORC default | C Parquet, no float dictionary | E = (C minus A) / (B minus A) |
|---|---|---|---|---|
| log | 17,893,788 | 24,526,695 | 24,433,726 | 0.986 |
| ml | 78,407,610 | 100,442,327 | 105,550,832 | 1.232 |

- log: the lead is 6,632,907 bytes; C adds 6,539,938 bytes. Parquet under C is 99.62% of ORC's size, inside the protocol's 3% tie margin.
- ml: the lead is 22,034,717 bytes; C adds 27,143,222 bytes. Parquet under C is 5,108,505 bytes (5.09%) larger than ORC, so E is above 1.

## Control beside it

- Within-format control: A and C differ in one setting. Non-float column bytes are equal in A and C on log and ml, and float column chunks carry 100.0% of the C minus A change on both. In A, 8 of 8 float columns on log and 9 of 9 on ml use RLE_DICTIONARY. The mechanism bar was 90%.
- Negative control: classic and geo have 1 float column of 20 each. C changes their Parquet size by +0.83% (classic) and -0.23% (geo), both under the 2% bar.
- Comparison format: B, ORC with default settings, is the format the paper compares against.

## Secondary results

- Direction under A matches the Figure 6a readings on 6 of 6 workloads: Parquet smaller on core, bi, log and ml; ORC smaller on classic and geo.
- Every measured size is 2.5% to 8.1% above the bar height read by eye from Figure 6a (12 of 12 bars inside the 30% band). The readings carry about plus or minus 3 MB of reading error.
- E on the two other workloads where Parquet leads: core 1.120, bi 0.708. E is undefined on classic and geo, where Parquet is larger than ORC under A.

## What failed or changed

- Nothing in the sealed run failed. No amendment was needed.
- bi changed direction between scales: on the first 100,000 rows Parquet was larger than ORC, on all 1,000,000 rows it is smaller. The slice was used only for design checks.
- The planned writer could not match the paper: pyarrow 9.0.0 has no wheel for CPython 3.12, so pyarrow 18.1.0 was used.

## Checks on the result

- Independent validator (validate/validate_extension.py, no imports from scripts/ or src/): 14 of 14 checks pass; 8 of 8 planted corruptions rejected. Its recomputed E matches the analysis to 1e-12 relative.
- Clean rerun with bytecode off: all 18 of 18 file byte counts identical to the sealed run; 205 of 205 values in sizes.json and 21 of 21 in analysis.json match.
- Byte counts are deterministic, so there is no sampling noise and no precision floor to fall below.

## Limits

- One writer only: pyarrow 18.1.0 for both formats. The authors wrote files with arrow-rs parquet-fromcsv, the ORC C++ csv-import tool and Arrow v9.0.0. Their path was not run.
- The 6 tables are the paper's released synthetic workloads. No real data set was tested.
- Only file size was measured. Scan time and other float encodings, such as byte-stream-split, were not tested.
- The Figure 6a comparison rests on bar heights read by eye; the paper prints no numbers for that figure, and the readings live in private notes, not in a raw output.
- The extension arm was seen on the first 100,000 rows before the seal (results/exposure-ledger.md). Rows 100,001 to 1,000,000 were not.

## Unrun

- The authors' writer path: arrow-rs parquet-fromcsv, ORC C++ csv-import and Arrow v9.0.0. No command was prepared; it needs a Rust and C++ toolchain build.
- Byte-stream-split for floats as a fourth arm. Not in the sealed protocol.
- Scan-time effect of turning off float dictionaries. Not in the sealed protocol.
