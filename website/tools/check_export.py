"""Check a file sheet exported by the site against the bundled data.json. Exit 0 if every field ties back, 1 otherwise.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "..", "public", "data.json")
CASE_FIELDS = ("rows", "parquet_bytes", "orc_bytes", "parquet_nofloatdict_bytes", "nonfloat_bytes")


def expected_e(row):
    lead = row["orc_bytes"] - row["parquet_bytes"]
    if lead <= 0:
        return None
    return (row["parquet_nofloatdict_bytes"] - row["parquet_bytes"]) / lead


def check_case(case, rows, problems, label):
    row = rows.get(case.get("workload"))
    if row is None:
        problems.append(f"{label}: unknown workload {case.get('workload')!r}")
        return
    for key in CASE_FIELDS:
        if case.get(key) != row[key]:
            problems.append(f"{label}: {key} {case.get(key)} != {row[key]}")
    if case.get("float_cols") != row["float_cols"]:
        problems.append(f"{label}: float column list differs")
    if case.get("lead_bytes") != row["orc_bytes"] - row["parquet_bytes"]:
        problems.append(f"{label}: lead_bytes is not orc_bytes minus parquet_bytes")
    if case.get("float_dict_off_added_bytes") != row["parquet_nofloatdict_bytes"] - row["parquet_bytes"]:
        problems.append(f"{label}: float_dict_off_added_bytes is not C minus A")
    e, want = case.get("E"), expected_e(row)
    if (want is None) != (e is None) or (want is not None and abs(e - want) > 1e-9 * max(1, abs(want))):
        problems.append(f"{label}: E {e} does not recompute to {want}")
    if want is not None and row["E"] is not None and abs(want - row["E"]) > 1e-9:
        problems.append(f"{label}: recomputed E differs from the sealed analysis")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    export = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DATA))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    for key in ("package_version", "data_sha256"):
        if export.get(key) != data[key]:
            problems.append(f"{key} {export.get(key)!r} != {data[key]!r}")
    known = {c["id"] for c in data["claims"]}
    ids = export.get("claim_ids") or []
    if not ids or not set(ids) <= known:
        problems.append(f"claim_ids {ids} not all in data.json")
    if export.get("source") != data["source"]:
        problems.append("source hashes differ from data.json")
    rows = {r["workload"]: r for r in data["workloads"]}
    if "case" not in export:
        problems.append("no case in export")
    else:
        check_case(export["case"], rows, problems, "case")
    if export.get("compare") is not None:
        check_case(export["compare"], rows, problems, "compare")
        if export["compare"].get("workload") == export.get("case", {}).get("workload"):
            problems.append("compare workload equals the case workload")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(problems)} problems)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
