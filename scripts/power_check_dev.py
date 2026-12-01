"""Discriminating-power check on the development slice: byte determinism of two writes, and the explained share E per workload."""
import hashlib
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cfb_write as cw

HERE = os.path.dirname(__file__)
DATA = os.environ.get("CFB_DATA", os.path.join(HERE, "..", "..", "..", "cache", "study-036", "cfb"))
dev = json.load(open(os.path.join(HERE, "..", "results", "baseline-dev.json")))

out = {"determinism": {}, "explained_share": {}}
with tempfile.TemporaryDirectory() as tmp:
    for wl in ("log", "ml"):
        base = f"{wl}_r1000000_c20"
        schema = cw.parse_arrow_schema(open(os.path.join(DATA, f"{base}_arrow_schema.txt")).read())
        t = cw.load_table(os.path.join(DATA, f"{base}.csv"), schema, dev["slice_rows"])
        digests = []
        for i in range(2):
            for kind in ("parquet", "orc"):
                p = os.path.join(tmp, f"{wl}{i}.{kind}")
                (cw.write_parquet if kind == "parquet" else cw.write_orc)(t, p)
                digests.append((kind, hashlib.sha256(open(p, "rb").read()).hexdigest()))
        out["determinism"][wl] = {k: len({d for kk, d in digests if kk == k}) == 1 for k in ("parquet", "orc")}
for r in dev["rows"]:
    gap = r["orc_bytes"] - r["parquet_bytes"]
    out["explained_share"][r["workload"]] = {
        "orc_minus_parquet": gap,
        "nofloatdict_minus_parquet": r["parquet_nofloatdict_bytes"] - r["parquet_bytes"],
        "E": round((r["parquet_nofloatdict_bytes"] - r["parquet_bytes"]) / gap, 4) if gap else None,
        "pq_over_orc": round(r["parquet_bytes"] / r["orc_bytes"], 4),
        "pq_nofloatdict_over_orc": round(r["parquet_nofloatdict_bytes"] / r["orc_bytes"], 4)}
with open(os.path.join(HERE, "..", "results", "power-check-dev.json"), "x") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
