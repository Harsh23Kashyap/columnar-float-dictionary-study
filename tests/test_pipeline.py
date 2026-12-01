import json
import os
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze
import cfb_write as cw
import run_sealed

SCHEMA = "message schema {\n  optional int64 col0;\n  optional double col1;\n  optional binary col2 (String);\n}\n"


def test_parse_schema():
    s = cw.parse_arrow_schema(SCHEMA)
    assert [f.type for f in s] == [pa.int64(), pa.float64(), pa.string()]
    assert cw.float_columns(s) == ["col1"]


def test_parse_schema_rejects_empty():
    with pytest.raises(ValueError):
        cw.parse_arrow_schema("message schema {}")


def test_float_dictionary_toggle(tmp_path):
    t = pa.table({"col0": list(range(1000)), "col1": [1.5, 2.5] * 500, "col2": ["a", "b"] * 500})
    d, n = tmp_path / "d.parquet", tmp_path / "n.parquet"
    cw.write_parquet(t, str(d))
    cw.write_parquet(t, str(n), ["col0", "col2"])
    enc = lambda p: {pq.ParquetFile(p).metadata.row_group(0).column(i).path_in_schema:
                     pq.ParquetFile(p).metadata.row_group(0).column(i).encodings for i in range(3)}
    assert "RLE_DICTIONARY" in enc(d)["col1"]
    assert "RLE_DICTIONARY" not in enc(n)["col1"]
    assert "RLE_DICTIONARY" in enc(n)["col2"]


def test_orc_writes(tmp_path):
    t = pa.table({"col0": list(range(100))})
    cw.write_orc(t, str(tmp_path / "x.orc"))
    assert os.path.getsize(tmp_path / "x.orc") > 0


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_sealed.main(str(tmp_path / "run"), seal_path="results/does-not-exist.json")


def test_runner_refuses_broken_seal(tmp_path):
    seal = tmp_path / "seal.json"
    seal.write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        run_sealed.main(str(tmp_path / "run"), seal_path=os.path.relpath(seal, PKG))


def test_analysis_refuses_overwrite(tmp_path):
    p = tmp_path / "a.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        open(p, "x")


def test_verdict_rules():
    assert analyze.verdict(0.9, 0.85) == "supported"
    assert analyze.verdict(0.9, 0.2) == "refuted"
    assert analyze.verdict(0.5, 0.9) == "partial"
    assert analyze.verdict(None, 0.9) == "inconclusive"
    r = {"orc_bytes": 100, "parquet_bytes": 80, "parquet_nofloatdict_bytes": 96}
    assert analyze.explained_share(r) == pytest.approx(0.8)
    assert analyze.explained_share({"orc_bytes": 80, "parquet_bytes": 100, "parquet_nofloatdict_bytes": 90}) is None
