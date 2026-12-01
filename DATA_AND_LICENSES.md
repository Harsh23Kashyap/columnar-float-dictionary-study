# Data and licenses

| Item | Source | License | In this repository |
|---|---|---|---|
| Benchmark CSVs and schema files, 6 workloads at 1,000,000 rows by 20 columns | https://cfb-data.xinyuzeng.xyz/ (files dated 12 Apr 2025, Last-Modified header) | none stated | No. Used locally only. Hashes in environment/inputs.sha256 so a reader can check their own download. |
| Generator for those CSVs (benchmark/generator_v2) | https://github.com/XinyuZeng/OpenFormat-Public, commit 49a9ec7 | MIT | No. Not run here; it lets anyone regenerate the data under a known license. |
| Default writer settings (pq_default.json, orc_default.json) | OpenFormat-Public, commit 49a9ec7 | MIT | Values restated in src/cfb_write.py; files not copied. |
| Paper, arXiv 2304.05028v3 | https://arxiv.org/abs/2304.05028v3 | arXiv default license | No. Cited only; Figure 6a values were read by eye and are not reproduced as an image. |
| Results (results/) | produced here | MIT, with the code | Yes. Byte counts, encodings and checks only; no rows of the input data. |
| Python packages: pyarrow 18.1.0, numpy 2.1.3, pytest 8.3.4 | PyPI, pinned in environment/uv.lock | Apache 2.0, BSD 3-Clause, MIT | Not vendored; installed by uv. |
| Site build tools: Vite, TypeScript | npm, pinned in website/package-lock.json | MIT, Apache 2.0 | Not vendored; website/dist/ is the built output. |

Our code and text: MIT (LICENSE).
