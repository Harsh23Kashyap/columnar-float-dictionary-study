# Claims

Every sentence and number that may appear on the site or in the email. Machine copy: claims.json. Run: results/runs/sealed-1, 1 Dec 2026.

## C1

Turning off dictionary encoding for float columns only removes 98.6% of Parquet's byte lead over ORC on log and 123.2% on ml.

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/E/log, results/runs/sealed-1/analysis.json#/E/ml
- Display values: 98.6%, 123.2%

## C2

The protocol's bar was at least 80% on both workloads, so the sealed verdict is supported (2 of 2 primary workloads at or above 0.8).

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/primary_verdict, PROTOCOL.md
- Display values: 80%, 2 of 2, 0.8

## C3

On log the lead is 6,632,907 bytes and C adds 6,539,938 bytes; on ml the lead is 22,034,717 bytes and C adds 27,143,222 bytes, leaving Parquet 5,108,505 bytes (5.09%) larger than ORC.

- Label: actual local execution
- Evidence: results/runs/sealed-1/sizes.json#/rows/4, results/runs/sealed-1/sizes.json#/rows/5
- Display values: 6,632,907, 6,539,938, 22,034,717, 27,143,222, 5,108,505, 5.09%

## C4

In the default Parquet files, 8 of 8 float columns on log and 9 of 9 on ml use RLE_DICTIONARY, and float column chunks carry 100.0% of the size change on both.

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/mechanism
- Display values: 8 of 8, 9 of 9, 100.0%

## C5

On the negative-control workloads with 1 float column of 20, the change is +0.83% on classic and -0.23% on geo, both under 2%.

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/negative_control_change
- Display values: 1, 20, +0.83%, -0.23%, 2%

## C6

Under default settings Parquet is smaller than ORC on core, bi, log and ml and larger on classic and geo, matching the Figure 6a readings on 6 of 6 workloads.

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/direction_parquet_smaller, BASELINE_FIDELITY.md
- Display values: 6 of 6, 6a

## C7

Every measured size is 2.5% to 8.1% above the bar height read by eye from Figure 6a, 12 of 12 bars inside the 30% band.

- Label: actual local execution
- Evidence: results/runs/sealed-1/sizes.json, BASELINE_FIDELITY.md
- Display values: 2.5%, 8.1%, 12 of 12, 30%, 6a

## C8

An independent validator passed 14 of 14 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/sealed-1-validation.json
- Display values: 14 of 14, 8 of 8

## C9

A clean rerun reproduced all 18 of 18 file byte counts exactly.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 18 of 18

## C10

Files were written with pyarrow 18.1.0 at 1,000,000 rows by 20 columns per workload, because pyarrow 9.0.0 has no wheel for CPython 3.12.

- Label: actual local execution
- Evidence: results/runs/sealed-1/sizes.json, environment/uv.lock
- Display values: 18.1.0, 1,000,000, 20, 9.0.0, 3.12

## C11

The authors' writer path (arrow-rs parquet-fromcsv, ORC C++ csv-import, Arrow v9.0.0) was not run.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: v9.0.0

## C12

E is 1.120 on core and 0.708 on bi, and undefined on classic and geo, where Parquet is larger than ORC.

- Label: actual local execution
- Evidence: results/runs/sealed-1/analysis.json#/E
- Display values: 1.120, 0.708

