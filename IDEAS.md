# IDEAS

## Candidates
1. Float-dictionary ablation: write Parquet with dictionary encoding off for float columns only, all else at the defaults, and measure how much of Parquet's byte lead over ORC on log and ml disappears. One extra file per workload.
2. Dictionary page limit sweep: vary Parquet `dictionary_pagesize_limit` (256 KiB, 1 MiB, 4 MiB) and see where high-NDV columns fall back to plain encoding and how file size moves. Three extra files per workload.
3. ORC dictionary threshold sweep: vary `dictionary_key_size_threshold` (0.1, 0.8, 1.0) to see whether ORC's lead on classic and geo comes from string dictionaries. Three extra files per workload.

## Novelty check
Not searched (quick depth). Closest paper met in the reading: the source paper itself, arXiv 2304.05028v3 (Zeng, Hui, Shen, Pavlo, McKinney, Zhang), whose Section 5 studies dictionary encoding across formats; whether it already reports a Parquet float-only dictionary toggle was not confirmed in the 5 of 15 pages read in full.

## Chosen hypothesis
Candidate 1. Mechanism: Parquet's default writer dictionary-encodes float columns, and the log and ml workloads have many low-NDV float columns (log 8 of 20, ml 9 of 20 by schema), while ORC stores floats without a dictionary. If this is what makes Parquet smaller, turning off only the float dictionaries removes the lead.
- Supported: explained share E = (Parquet no-float-dict bytes minus Parquet default bytes) / (ORC bytes minus Parquet default bytes) is at least 0.8 on both log and ml.
- Partial: E between 0.3 and 0.8 on either.
- Refuted: E at most 0.3 on log or ml.
These three outcomes are told apart by deterministic byte counts on fixed files.
