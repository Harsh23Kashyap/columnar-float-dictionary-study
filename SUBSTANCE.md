# Substance

Written 1 Dec 2026 by the writer stage (stages 12 and 13). Claim ids refer to `CLAIMS.md`.

## What an expert learns

On the paper's log and ml workloads, Parquet's file-size lead over ORC in Figure 6a comes almost entirely from dictionary-encoding float columns: turning off only those dictionaries in pyarrow 18.1.0 removes 98.6% of the lead on log and 123.2% on ml, with 100.0% of the added bytes in float column chunks and under 2% change on the two 1-float workloads (C1, C2, C4, C5).

## Strongest objection

Both formats were written with one library, pyarrow 18.1.0, not with the authors' arrow-rs, ORC C++ and Arrow v9.0.0 tools. ORC in pyarrow could choose float encodings or stripe sizes that differ from the ORC C++ csv-import tool, which would change bytes(B) and so the denominator of E. The data answers part of this: the direction matches Figure 6a on 6 of 6 workloads and every size is within 2.5% to 8.1% of the read bar heights (C6, C7), so the files are close to the paper's. The numerator, C minus A, is a within-Parquet change and does not depend on the ORC writer. Whether E stays at or above 0.8 with the authors' writers is unrun (C11).

## Auditor verdict

Accept (auditor, stages 17 and 20, 1 Dec 2026). The result is a direct test of the paper's own explanation, with a sealed bar, a negative control on 2 of 2 low-float workloads and a validator that rejected 8 of 8 planted corruptions. It confirms the paper rather than overturning it, and it rests on one writer library (C11), so it is a modest finding, not a thin one. I recomputed C1 and C3 from sizes.json rows 4 and 5: 6,539,938 / 6,632,907 = 0.986, 27,143,222 / 22,034,717 = 1.232, and 5,108,505 / 100,442,327 = 5.09%.
