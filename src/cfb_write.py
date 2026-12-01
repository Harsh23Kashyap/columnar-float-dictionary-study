"""Write the benchmark CSVs as Parquet and ORC with the paper's default settings (pq_default.json, orc_default.json)."""
import re

import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.orc as paorc
import pyarrow.parquet as pq

WORKLOADS = ["core", "bi", "classic", "geo", "log", "ml"]
_TYPES = {"int64": pa.int64(), "int32": pa.int32(), "double": pa.float64(), "float": pa.float32(), "boolean": pa.bool_()}


def parse_arrow_schema(text):
    fields = []
    for m in re.finditer(r"optional\s+(\w+)\s+(\w+)(\s*\(String\))?;", text):
        kind, name, is_str = m.group(1), m.group(2), m.group(3)
        if kind == "binary":
            if not is_str:
                raise ValueError(f"binary column {name} without String annotation")
            fields.append(pa.field(name, pa.string()))
        else:
            fields.append(pa.field(name, _TYPES[kind]))
    if not fields:
        raise ValueError("no columns parsed from schema")
    return pa.schema(fields)


def load_table(csv_path, schema, nrows=None):
    read = pacsv.ReadOptions(column_names=schema.names, block_size=1 << 24)
    conv = pacsv.ConvertOptions(column_types=schema)
    table = pacsv.read_csv(csv_path, read_options=read, convert_options=conv)
    return table.slice(0, nrows) if nrows else table


def float_columns(schema):
    return [f.name for f in schema if pa.types.is_floating(f.type)]


def write_parquet(table, path, dictionary_columns=True):
    """dictionary_columns: True for every column (paper default) or a list of column names."""
    pq.write_table(table, path, compression="snappy", use_dictionary=dictionary_columns,
                   dictionary_pagesize_limit=1048576, row_group_size=1048576,
                   version="2.6", data_page_version="2.0")


def write_orc(table, path):
    paorc.write_table(table, path, compression="snappy", compression_strategy="speed",
                      dictionary_key_size_threshold=0.8)


def column_bytes_parquet(path):
    md = pq.ParquetFile(path).metadata
    out = {}
    for rg in range(md.num_row_groups):
        for c in range(md.num_columns):
            col = md.row_group(rg).column(c)
            out[col.path_in_schema] = out.get(col.path_in_schema, 0) + col.total_compressed_size
    return out
