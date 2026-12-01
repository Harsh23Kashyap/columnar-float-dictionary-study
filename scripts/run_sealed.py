"""Sealed run: full 1M-row files for all 6 workloads; Parquet default, ORC default, Parquet with float dictionaries off."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import cfb_write as cw
import pyarrow.parquet as pq
from prt import integrity

DATA = os.environ.get("CFB_DATA", os.path.join(PKG, "..", "..", "cache", "study-036", "cfb"))


def float_encodings(path, floats):
    md = pq.ParquetFile(path).metadata
    out = {}
    for c in range(md.num_columns):
        col = md.row_group(0).column(c)
        if col.path_in_schema in floats:
            out[col.path_in_schema] = sorted(col.encodings)
    return out


def main(run_dir, workloads=cw.WORKLOADS, nrows=None, seal_path="results/freeze.json"):
    if not os.path.exists(os.path.join(PKG, seal_path)):
        raise SystemExit("refusing to run: no seal")
    changed = integrity.check_seal(PKG, seal_path)
    if changed:
        raise SystemExit(f"refusing to run: seal broken {changed}")
    os.makedirs(run_dir)
    progress = os.path.join(run_dir, "progress.jsonl")
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for wl in workloads:
            base = f"{wl}_r1000000_c20"
            schema = cw.parse_arrow_schema(open(os.path.join(DATA, f"{base}_arrow_schema.txt")).read())
            t = cw.load_table(os.path.join(DATA, f"{base}.csv"), schema, nrows)
            floats = cw.float_columns(schema)
            pqp, orcp, pqnf = (os.path.join(tmp, f"{wl}.{e}") for e in ("parquet", "orc", "nofloatdict.parquet"))
            cw.write_parquet(t, pqp)
            cw.write_orc(t, orcp)
            cw.write_parquet(t, pqnf, [n for n in schema.names if n not in floats])
            cols_d, cols_n = cw.column_bytes_parquet(pqp), cw.column_bytes_parquet(pqnf)
            row = {"workload": wl, "rows": t.num_rows, "float_cols": floats,
                   "parquet_bytes": os.path.getsize(pqp), "orc_bytes": os.path.getsize(orcp),
                   "parquet_nofloatdict_bytes": os.path.getsize(pqnf),
                   "float_col_bytes_dict": {c: cols_d[c] for c in floats},
                   "float_col_bytes_nodict": {c: cols_n[c] for c in floats},
                   "nonfloat_bytes_dict": sum(v for k, v in cols_d.items() if k not in floats),
                   "nonfloat_bytes_nodict": sum(v for k, v in cols_n.items() if k not in floats),
                   "float_encodings_default": float_encodings(pqp, floats)}
            rows.append(row)
            integrity.append_progress(progress, {"workload": wl, "done": True})
    with integrity.open_new(os.path.join(run_dir, "sizes.json")) as f:
        json.dump({"pyarrow": cw.pa.__version__, "rows": rows}, f, indent=1)
    return rows


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "runs", "sealed-1"))
