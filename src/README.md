# src

`cfb_write.py` writes one workload three ways with pyarrow 18.1.0: A Parquet with the paper's default settings, B ORC with default settings, C Parquet with dictionary encoding off for float columns only. It reads float columns from the workload's Arrow schema file. Sealed in results/freeze.json; do not edit it without an amendment.
