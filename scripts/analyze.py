"""Primary endpoint and secondary measures from results/runs/sealed-1/sizes.json, as fixed in PROTOCOL.md."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def explained_share(r):
    gap = r["orc_bytes"] - r["parquet_bytes"]
    return None if gap <= 0 else (r["parquet_nofloatdict_bytes"] - r["parquet_bytes"]) / gap


def verdict(e_log, e_ml):
    if e_log is None or e_ml is None:
        return "inconclusive"
    if e_log >= 0.8 and e_ml >= 0.8:
        return "supported"
    if e_log <= 0.3 or e_ml <= 0.3:
        return "refuted"
    return "partial"


def analyze(sizes):
    by = {r["workload"]: r for r in sizes["rows"]}
    e = {wl: explained_share(r) for wl, r in by.items()}
    out = {"E": e, "primary_verdict": verdict(e.get("log"), e.get("ml")),
           "negative_control_change": {wl: by[wl]["parquet_nofloatdict_bytes"] / by[wl]["parquet_bytes"] - 1
                                       for wl in ("classic", "geo") if wl in by},
           "direction_parquet_smaller": {wl: r["parquet_bytes"] < r["orc_bytes"] for wl, r in by.items()}}
    mech = {}
    for wl in ("log", "ml"):
        if wl in by:
            r = by[wl]
            delta = r["parquet_nofloatdict_bytes"] - r["parquet_bytes"]
            float_delta = sum(r["float_col_bytes_nodict"].values()) - sum(r["float_col_bytes_dict"].values())
            mech[wl] = {"float_share_of_delta": float_delta / delta if delta else None,
                        "float_cols_dict_encoded": sum("RLE_DICTIONARY" in v for v in r["float_encodings_default"].values()),
                        "float_cols": len(r["float_cols"])}
    out["mechanism"] = mech
    return out


if __name__ == "__main__":
    run = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "runs", "sealed-1")
    res = analyze(json.load(open(os.path.join(run, "sizes.json"))))
    with open(os.path.join(run, "analysis.json"), "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
