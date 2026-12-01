# Exposure ledger

Every look at data that could inform the design, in order.

| When | What was seen | Rows | Purpose |
|---|---|---|---|
| 2026-12-01 | Figure 6a bar heights (paper) | n/a | reading stage |
| 2026-12-01 | first 3 lines of core CSV, all 6 schema files | 3 | parser format |
| 2026-12-01 | Parquet, ORC and Parquet-without-float-dictionary sizes, all 6 workloads | first 100,000 of 1,000,000 per workload | baseline fidelity and discriminating-power check, before the seal |
| 2026-12-01 | byte identity of two writes, log and ml | first 100,000 | determinism check |

The extension arm (float dictionaries off) was seen on the development slice before the seal. The sealed run uses the full 1,000,000 rows; rows 100,001 to 1,000,000 were not looked at before the seal.
