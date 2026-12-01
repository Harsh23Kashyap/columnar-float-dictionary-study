# GAP: Figure 6a, Parquet vs ORC file size

## Demonstrated
On six synthetic 1M-row by 20-column tables whose column properties are drawn from real data sets (Public BI, ClickHouse, UCI-ML, Yelp, EDGAR logs, Geonames, IMDb), with default settings and Snappy on both formats, Parquet is smaller on log and ml and ORC is smaller on classic and geo (Figure 6a; core and bi bars also favor Parquet by eye). The paper attributes Parquet's wins to dictionary encoding of low-NDV float columns, which ORC does not dictionary-encode, and states Lesson 1 (p13): dictionary encoding pays off across data types, floats included. Assumptions: one writer version per format, one file per workload, synthetic data.

## Reproducible here
The released CSVs and schema files for all 6 workloads, the default settings files, and a pip pyarrow 18.1.0 writer. File size is a byte count, so no timing or special hardware is involved. Scan-time results need forked Arrow, ORC and arrow-rs builds and are out of scope.

## Weakness
The float-dictionary explanation is stated, not isolated. Figure 6a compares two whole formats that differ in many encodings at once (integer encodings, string handling, page layout), so the size gap on log and ml could come from something other than float dictionaries. No ablation in the pages read turns float dictionaries off in Parquet while holding everything else fixed.

## Prior work
The paper's own Section 5 has per-encoding studies (dictionary effectiveness, integer and string encodings), skimmed at express depth; a float-only dictionary toggle inside Parquet was not seen in the 5 of 15 pages read in full. Later work was not searched (quick depth).

## Outcomes
- Useful: with float dictionaries off, Parquet loses at least 80% of its byte advantage over ORC on both log and ml, and string-heavy classic and geo change by under 2%. This isolates the stated mechanism.
- Tie or partial: the explained share is between 0.3 and 0.8 on either workload; float dictionaries explain part of the gap.
- Failure of the explanation: the share is 0.3 or less on log or ml; something else drives the gap.
- Failure of the study: the full-scale baseline does not show Parquet smaller on log and ml, so there is no gap to explain.
