"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


SIZES = "results/runs/sealed-1/sizes.json"
ANALYSIS = "results/runs/sealed-1/analysis.json"
WORKLOAD_CLAIMS = {"log": ["C1", "C3", "C4"], "ml": ["C1", "C3", "C4"], "core": ["C12"], "bi": ["C12"], "classic": ["C5", "C12"], "geo": ["C5", "C12"]}


def workloads():
    sizes = json.load(open(os.path.join(PKG, SIZES)))
    an = json.load(open(os.path.join(PKG, ANALYSIS)))
    out = []
    for r in sizes["rows"]:
        w = r["workload"]
        out.append({
            "workload": w, "rows": r["rows"], "parquet_bytes": r["parquet_bytes"], "orc_bytes": r["orc_bytes"],
            "parquet_nofloatdict_bytes": r["parquet_nofloatdict_bytes"], "nonfloat_bytes": r["nonfloat_bytes_dict"],
            "float_cols": [{"name": c, "bytes_dict": r["float_col_bytes_dict"][c], "bytes_nodict": r["float_col_bytes_nodict"][c],
                            "dictionary_in_default": "RLE_DICTIONARY" in r["float_encodings_default"][c]} for c in r["float_cols"]],
            "E": an["E"][w], "parquet_smaller": an["direction_parquet_smaller"][w],
            "negative_control_change": an["negative_control_change"].get(w), "claim_ids": WORKLOAD_CLAIMS[w],
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["workloads"] = workloads()
    data["pyarrow"] = json.load(open(os.path.join(PKG, SIZES)))["pyarrow"]
    data["source"] = {"sizes": SIZES, "analysis": ANALYSIS, "sizes_sha256": sha256(os.path.join(PKG, SIZES)), "analysis_sha256": sha256(os.path.join(PKG, ANALYSIS))}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
