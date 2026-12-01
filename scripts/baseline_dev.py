"""Development-slice baseline: Parquet vs ORC file size on the first 100,000 rows of each workload."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cfb_write as cw

DATA = os.environ.get("CFB_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "study-036", "cfb"))
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline-dev.json")
NROWS = 100_000

rows = []
with tempfile.TemporaryDirectory() as tmp:
    for wl in cw.WORKLOADS:
        base = f"{wl}_r1000000_c20"
        schema = cw.parse_arrow_schema(open(os.path.join(DATA, f"{base}_arrow_schema.txt")).read())
        t = cw.load_table(os.path.join(DATA, f"{base}.csv"), schema, NROWS)
        pqp, orcp, pqnf = (os.path.join(tmp, f"{wl}.{e}") for e in ("parquet", "orc", "nofloatdict.parquet"))
        cw.write_parquet(t, pqp)
        cw.write_orc(t, orcp)
        floats = cw.float_columns(schema)
        cw.write_parquet(t, pqnf, [n for n in schema.names if n not in floats])
        rows.append({"workload": wl, "rows": t.num_rows, "float_cols": len(floats),
                     "parquet_bytes": os.path.getsize(pqp), "orc_bytes": os.path.getsize(orcp),
                     "parquet_nofloatdict_bytes": os.path.getsize(pqnf)})
        print(json.dumps(rows[-1]))
with open(OUT, "x") as f:
    json.dump({"slice_rows": NROWS, "pyarrow": cw.pa.__version__, "rows": rows}, f, indent=1)
