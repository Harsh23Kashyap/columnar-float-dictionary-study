# SELECTION: Andy Pavlo, CMU

Checked: 2026-12-01. Speed-first rule (Harsh, 1 Dec): shortlist at most 2 papers and take the first that passes the feasibility gate. No pre-screen file exists at tracker/eligibility/andy-pavlo-cmu.json (checked 2026-12-01), so nothing was inherited. Candidate 1 passed, so a second candidate was not evaluated.

## Candidate 1: An Empirical Evaluation of Columnar Storage Formats

- Venue and year: PVLDB Vol 17 No 2, per the artifact README. Extended version on arXiv: 2304.05028v3 (PDF dated 8 Nov 2023).
- Open-access URL: https://arxiv.org/abs/2304.05028v3
- Authors: Xinyu Zeng, Yulong Hui, Jiahong Shen, Andrew Pavlo, Wes McKinney, Huanchen Zhang. Pavlo is author 4 of 6.
- Verified affiliation: the LaTeX source marks Pavlo with a dagger for Carnegie Mellon University and lists a cs.cmu.edu email address for him. The other authors are at Tsinghua University, except McKinney (Voltron Data).
- Code: https://github.com/XinyuZeng/EvaluationOfColumnarFormats (commit 4ccb020c35ede7ba3cc16f5ab4d967dd7c0a32e6), MIT License, copyright 2023 Xinyu Zeng, Yulong Hui, Jiahong Shen (LICENSE file read). The experiment and generator code is in the submodule https://github.com/XinyuZeng/OpenFormat-Public at pinned commit 49a9ec791a9c303425083f44be2569d4a06589b5, also MIT (LICENSE file read).
- Data: pre-generated benchmark CSVs (1M rows by 20 columns per workload: core, bi, classic, geo, log, ml) at https://cfb-data.xinyuzeng.xyz/ . The core CSV is 110,689,468 bytes (HTTP HEAD). No license is stated for the hosted CSVs. The generator that makes them (benchmark/generator_v2) is in the MIT repo, so the data can be regenerated locally. Treat the hosted CSVs as private working data and do not redistribute them.

### Feasibility gate
- Authorship: pass (CMU affiliation in the paper source).
- Access: pass (arXiv PDF and LaTeX source downloaded).
- Artifact: pass for the file size result. The scan time results need forked Arrow C++, ORC C++ and arrow-rs builds from source, so they are out of scope.
- Data: pass (the core CSV and both schema files return HTTP 200; the generator is MIT).
- Compute fit: pass. The target is Figure 6a, file size of Parquet and ORC under default settings for 6 workloads at 1M rows by 20 columns. Writing 12 files of this size with pip pyarrow should take minutes on a laptop CPU (estimate, unrun).
- Scale: pass. 1M rows is the paper's own scale for Figure 6a, so no downscaling is needed.
- Timing: the target is a byte count, not a wall-clock measurement, so it is deterministic for a fixed writer version and settings.
- Fidelity caveat: the authors' notebook writes Parquet with the arrow-rs `parquet-fromcsv` tool and ORC with the ORC C++ `csv-import` tool, while the paper text says Arrow v9.0.0 generates the files. A pip pyarrow writer is a substitute path; writer-driven size differences are expected and must be reported.

### Substance scores
- Scientific value (30): 20. The result backs Lesson 1 (dictionary encoding pays off even for float columns).
- Centrality (25): 15. Pavlo is a co-author, not first or last author.
- Headroom (20): 14. The paper's explanation (Parquet dictionary-encodes low-NDV float columns) can be tested directly by toggling dictionary encoding per column type.
- Scale invariance (15): 13. Runs at the paper's own scale.
- Application and fit (10): 7. pip only, public data, under 30 minutes expected.
- Total: 69 of 100.

## Candidate 2

Not evaluated. Candidate 1 passed the gate, and the speed-first rule says to stop at the first pass.

## Chosen paper

Winner: An Empirical Evaluation of Columnar Storage Formats (arXiv 2304.05028v3). It is the first candidate to pass the gate, its target result is a byte count rather than a timing study, it runs with pip pyarrow on public data, and Pavlo's CMU affiliation is verified in the paper source. The reproduced result is Figure 6a (file size, default configurations).
