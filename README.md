# Float dictionaries and Parquet's size lead over ORC

This study builds on "An Empirical Evaluation of Columnar Storage Formats" by Xinyu Zeng, Yulong Hui, Jiahong Shen, Andrew Pavlo, Wes McKinney and Huanchen Zhang (arXiv 2304.05028v3). It re-runs the paper's Figure 6a file size comparison and tests one explanation for it.

## Question

In Figure 6a, Parquet files are smaller than ORC files on the log and ml workloads under default settings. How much of that lead comes from Parquet dictionary-encoding float columns?

## Finding

Turning off dictionary encoding for float columns only removes 98.6% of Parquet's byte lead over ORC on log and 123.2% on ml (E = 0.986 and 1.232). The sealed bar was at least 0.8 on both, so the verdict is supported on 2 of 2 primary workloads.

- Mechanism: in the default Parquet files, 8 of 8 float columns on log and 9 of 9 on ml use RLE_DICTIONARY, and float column chunks carry 100.0% of the size change on both.
- Negative control: on classic and geo, which have 1 float column of 20, the same change moves Parquet's size by +0.83% and -0.23%, both under the 2% bar.
- Limit: one writer (pyarrow 18.1.0) for both formats. The authors' arrow-rs, ORC C++ and Arrow v9.0.0 path was not run.

## What was reproduced, extended and measured

- Reproduced (actual local execution): Figure 6a, Parquet vs ORC file size under default settings, 6 workloads at 1,000,000 rows by 20 columns. Parquet is smaller on core, bi, log and ml and larger on classic and geo, matching the figure on 6 of 6. Every size is 2.5% to 8.1% above the bar height read by eye from the figure (12 of 12 bars inside the 30% band).
- Extended (actual local execution): a third arm, Parquet with float dictionaries off, sealed in PROTOCOL.md before the full run.
- Checked: an independent validator passed 14 of 14 checks and rejected 8 of 8 planted corruptions (separately implemented local validation). A clean rerun reproduced 18 of 18 file byte counts exactly (clean rerun).
- The site (website/) shows the paper's result, this result and a file bench where you pick a workload and compare per-column bytes, with a JSON export and a checker for it.

## Install and run

From this folder:

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

Inputs: download the 6 benchmark CSVs and schema files listed in environment/README.md, set `CFB_DATA` to their folder and check them against environment/inputs.sha256. The CSVs are not included here (see DATA_AND_LICENSES.md).

Validator on the saved sealed run, then a new run under the sealed method and its analysis:

```
python3 validate/validate_extension.py sealed-1 --out "$(mktemp -d)/sealed-1-validation.json"
environment/.venv/bin/python scripts/launch_sealed.py rerun-2
environment/.venv/bin/python scripts/analyze.py results/runs/rerun-2
```

`launch_sealed.py` refuses to run if the seal in results/freeze.json does not match. The analysis and the validator refuse to overwrite an existing output, so give each new run its own name and each validation its own `--out` path. The validator ignores `CFB_DATA` and reads the CSVs and schema files from `../../cache/study-036/cfb`, so place them there for it.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The preview binds 127.0.0.1.

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label: actual local execution, separately implemented local validation, clean rerun or unrun.

## Limits

- One writer, pyarrow 18.1.0, for both formats; pyarrow 9.0.0 has no wheel for CPython 3.12.
- File size only. Scan time and other float encodings, such as byte-stream-split, were not tested.
- The 6 tables are the paper's released synthetic workloads; no real data set was tested.
- The Figure 6a comparison rests on bar heights read by eye; the paper prints no numbers for that figure.
- The extension arm was seen on the first 100,000 rows before the seal (results/exposure-ledger.md).

## Licenses and credits

Our code is MIT (LICENSE). The paper's artifact code is MIT, copyright 2023 Xinyu Zeng, Yulong Hui, Jiahong Shen; only its default settings were read. Other notices are in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This study was done independently by Harsh Kashyap with help from AI coding tools. It is not affiliated with or endorsed by the paper's authors, Carnegie Mellon University or Tsinghua University.
