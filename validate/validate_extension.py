"""Independent validator for the sealed float-dictionary run.

Reads raw outputs (sizes.json, progress.jsonl), the producer's analysis.json, the seal,
the input hashes and the Arrow schema files. Recomputes every endpoint from PROTOCOL.md
without importing scripts/ or src/. Usage:
    python3 validate/validate_extension.py [run_name] [--out results/<name>-validation.json]
"""
import copy
import hashlib
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "study-036", "cfb")
WORKLOADS = ["core", "bi", "classic", "geo", "log", "ml"]
PRIMARY = ["log", "ml"]
NEG_CONTROL = ["classic", "geo"]
ROWS = 1_000_000
TOL = 1e-12


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def schema_floats(wl):
    text = open(os.path.join(DATA, f"{wl}_r1000000_c20_arrow_schema.txt")).read()
    return re.findall(r"\b(?:double|float)\s+(\w+)\s*;", text)


def endpoint(a, b, c):
    # PROTOCOL.md: E = (C - A) / (B - A); undefined when B <= A.
    return None if b <= a else (c - a) / (b - a)


def verdict(e):
    vals = [e[w] for w in PRIMARY]
    if any(v is None for v in vals):
        return "inconclusive"
    if all(v >= 0.8 for v in vals):
        return "supported"
    if any(v <= 0.3 for v in vals):
        return "refuted"
    return "partial"


def recompute(sizes):
    rows = {r["workload"]: r for r in sizes["rows"]}
    out = {"E": {}, "negative_control_change": {}, "direction_parquet_smaller": {}, "mechanism": {}}
    for w, r in rows.items():
        a, b, c = r["parquet_bytes"], r["orc_bytes"], r["parquet_nofloatdict_bytes"]
        out["E"][w] = endpoint(a, b, c)
        out["direction_parquet_smaller"][w] = a < b
        if w in NEG_CONTROL:
            out["negative_control_change"][w] = (c - a) / a
        if w in PRIMARY:
            fdelta = sum(r["float_col_bytes_nodict"][k] - r["float_col_bytes_dict"][k] for k in r["float_cols"])
            out["mechanism"][w] = {
                "float_share_of_delta": fdelta / (c - a) if c != a else None,
                "float_cols_dict_encoded": sum("RLE_DICTIONARY" in r["float_encodings_default"][k] for k in r["float_cols"]),
                "float_cols": len(r["float_cols"])}
    out["primary_verdict"] = verdict(out["E"])
    return out


def close(x, y):
    if x is None or y is None:
        return x is None and y is None
    if isinstance(x, bool) or isinstance(x, str):
        return x == y
    return abs(x - y) <= TOL * max(1.0, abs(x), abs(y))


def compare(mine, theirs, path=""):
    diffs = []
    if isinstance(mine, dict):
        if not isinstance(theirs, dict) or set(mine) != set(theirs):
            return [f"{path}: keys {sorted(mine)} vs {sorted(theirs) if isinstance(theirs, dict) else theirs}"]
        for k in mine:
            diffs += compare(mine[k], theirs[k], f"{path}.{k}")
    elif not close(mine, theirs):
        diffs.append(f"{path}: recomputed {mine} vs reported {theirs}")
    return diffs


def check_run(sizes, progress, analysis, floats_by_wl):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    names = [r["workload"] for r in sizes["rows"]]
    add("membership: exactly the 6 protocol workloads, no duplicates",
        sorted(names) == sorted(WORKLOADS) and len(names) == len(set(names)), str(names))
    add("order: sizes.json rows follow the protocol workload order", names == WORKLOADS, str(names))
    prog = [p["workload"] for p in progress if p.get("done")]
    add("progress.jsonl lists the same workloads in the same order", prog == names, f"{prog} vs {names}")
    add("pyarrow version is the locked 18.1.0", sizes.get("pyarrow") == "18.1.0", str(sizes.get("pyarrow")))
    if sorted(names) != sorted(WORKLOADS):
        return checks, None
    rows = {r["workload"]: r for r in sizes["rows"]}
    add("every workload has 1,000,000 rows", all(r["rows"] == ROWS for r in rows.values()),
        str({w: r["rows"] for w, r in rows.items()}))
    bad = {w: (rows[w]["float_cols"], floats_by_wl[w]) for w in WORKLOADS if rows[w]["float_cols"] != floats_by_wl[w]}
    add("float column list matches the Arrow schema file per workload", not bad, str(bad))
    counts = {w: len(rows[w]["float_cols"]) for w in WORKLOADS}
    add("protocol float counts: log 8, ml 9, classic 1, geo 1",
        counts["log"] == 8 and counts["ml"] == 9 and counts["classic"] == 1 and counts["geo"] == 1, str(counts))
    ident = []
    for w, r in rows.items():
        fl = r["float_cols"]
        if set(r["float_col_bytes_dict"]) != set(fl) or set(r["float_col_bytes_nodict"]) != set(fl) or set(r["float_encodings_default"]) != set(fl):
            ident.append(f"{w}: per-column keys differ from float_cols")
        if r["nonfloat_bytes_dict"] != r["nonfloat_bytes_nodict"]:
            ident.append(f"{w}: non-float bytes changed between A and C")
        for arm, colkey in (("parquet_bytes", "float_col_bytes_dict"), ("parquet_nofloatdict_bytes", "float_col_bytes_nodict")):
            chunks = sum(r[colkey].values()) + r["nonfloat_bytes_dict"]
            if chunks > r[arm]:
                ident.append(f"{w}: column chunks {chunks} exceed file bytes {r[arm]} ({arm})")
        if any(v <= 0 for v in (r["parquet_bytes"], r["orc_bytes"], r["parquet_nofloatdict_bytes"])):
            ident.append(f"{w}: non-positive byte count")
    add("identities: non-float bytes equal in A and C; column chunks fit inside each file; keys consistent",
        not ident, "; ".join(ident))
    mine = recompute(sizes)
    diffs = compare(mine, analysis)
    add("analysis.json matches the independent recomputation (E, verdict, controls, direction, mechanism)",
        not diffs, "; ".join(diffs[:6]))
    add("primary decision rule: E >= 0.8 on log and ml gives supported",
        mine["primary_verdict"] == "supported", f"E log {mine['E']['log']}, ml {mine['E']['ml']}")
    add("negative control: |change| under 2% on classic and geo",
        all(abs(mine["negative_control_change"][w]) < 0.02 for w in NEG_CONTROL), str(mine["negative_control_change"]))
    mech = mine["mechanism"]
    add("mechanism: at least 90% of C minus A sits in float chunks on log and ml",
        all(mech[w]["float_share_of_delta"] is not None and mech[w]["float_share_of_delta"] >= 0.9 for w in PRIMARY), str(mech))
    return checks, mine


def corruptions(sizes, progress, analysis):
    def reorder(s, p, a):
        s["rows"][4], s["rows"][5] = s["rows"][5], s["rows"][4]

    def score_change(s, p, a):
        next(r for r in s["rows"] if r["workload"] == "log")["parquet_nofloatdict_bytes"] += 1000

    def membership_drop(s, p, a):
        s["rows"] = [r for r in s["rows"] if r["workload"] != "geo"]

    def membership_dup(s, p, a):
        s["rows"][3] = copy.deepcopy(s["rows"][2])

    def label_flip(s, p, a):
        for r in s["rows"]:
            if r["workload"] in ("log", "ml"):
                r["workload"] = "ml" if r["workload"] == "log" else "log"

    def verdict_flip(s, p, a):
        a["primary_verdict"] = "refuted"

    def direction_flip(s, p, a):
        a["direction_parquet_smaller"]["classic"] = True

    def arm_swap(s, p, a):
        r = next(r for r in s["rows"] if r["workload"] == "ml")
        r["parquet_bytes"], r["orc_bytes"] = r["orc_bytes"], r["parquet_bytes"]

    tests = [("reorder: swap the log and ml rows", reorder),
             ("score change: +1,000 bytes on log arm C", score_change),
             ("membership change: drop geo", membership_drop),
             ("membership change: duplicate classic in place of geo", membership_dup),
             ("label flip: swap log and ml workload labels", label_flip),
             ("label flip: reported verdict set to refuted", verdict_flip),
             ("label flip: classic direction set to Parquet smaller", direction_flip),
             ("score change: swap Parquet and ORC bytes on ml", arm_swap)]
    out = []
    for name, fn in tests:
        s, p, a = copy.deepcopy(sizes), copy.deepcopy(progress), copy.deepcopy(analysis)
        fn(s, p, a)
        floats = {w: schema_floats(w) for w in WORKLOADS}
        try:
            checks, _ = check_run(s, p, a, floats)
            rejected = not all(c["ok"] for c in checks)
            failed = [c["name"] for c in checks if not c["ok"]]
        except (KeyError, TypeError, ZeroDivisionError) as e:
            rejected, failed = True, [f"exception {type(e).__name__}: {e}"]
        out.append({"name": name, "rejected": rejected, "failed_checks": failed[:3]})
    return out


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    run = args[0] if args else "sealed-1"
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(PKG, "results", f"{run}-validation.json")
    rd = os.path.join("results", "runs", run)
    files = {f"{rd}/sizes.json": None, f"{rd}/progress.jsonl": None, f"{rd}/analysis.json": None,
             "environment/inputs.sha256": None, "results/freeze.json": None}
    for k in files:
        files[k] = sha256(os.path.join(PKG, k))
    sizes = json.load(open(os.path.join(PKG, rd, "sizes.json")))
    progress = [json.loads(l) for l in open(os.path.join(PKG, rd, "progress.jsonl")) if l.strip()]
    analysis = json.load(open(os.path.join(PKG, rd, "analysis.json")))

    checks = []
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    broken = [f for f, h in seal["files"].items() if sha256(os.path.join(PKG, f)) != h]
    checks.append({"name": "seal: all sealed files match results/freeze.json", "ok": not broken,
                   "detail": f"{len(seal['files']) - len(broken)} of {len(seal['files'])} match; broken {broken}"})
    expected = dict(reversed(l.split()) for l in open(os.path.join(PKG, "environment", "inputs.sha256")) if l.strip())
    bad = [n for n, h in expected.items() if sha256(os.path.join(DATA, n)) != h]
    checks.append({"name": "input hashes: cache files match environment/inputs.sha256", "ok": not bad and len(expected) == 18,
                   "detail": f"{len(expected) - len(bad)} of {len(expected)} match; mismatched {bad}"})
    floats = {w: schema_floats(w) for w in WORKLOADS}
    run_checks, mine = check_run(sizes, progress, analysis, floats)
    checks += run_checks
    corr = corruptions(sizes, progress, analysis)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corr)
    rec = {"validator": "validate/validate_extension.py", "run": rd, "inputs": files, "passed": passed,
           "checks": checks, "corruption_tests": corr,
           "recomputed": {"primary_endpoint": {w: mine["E"][w] for w in PRIMARY} if mine else None,
                          "primary_verdict": mine["primary_verdict"] if mine else None,
                          "E_all": mine["E"] if mine else None,
                          "negative_control_change": mine["negative_control_change"] if mine else None,
                          "mechanism": mine["mechanism"] if mine else None},
           "counts": {"checks_ok": sum(c["ok"] for c in checks), "checks_total": len(checks),
                      "corruptions_rejected": sum(t["rejected"] for t in corr), "corruptions_total": len(corr)}}
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec["counts"]), "passed" if passed else "FAILED")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
