#!/usr/bin/env python3
"""Build road_data.sqlite, the file that server.py reads, from the Parquet files of the dataset.

    pip install pyarrow
    python3 build_db.py                       # reads the folder above this one, writes road_data.sqlite here
    python3 build_db.py --data DIR --out FILE
    python3 build_db.py --only works,bridges  # rebuild some tables in an existing file

Outlines (field wkt) are left out: they are large and are in the Parquet files.
"""
from __future__ import annotations
import argparse, csv, glob, json, os, re, sqlite3, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"wkt"}
INDEXED = {"site_key", "road", "nuts3", "record_id"}  # and every key: a field that ends in _id, except source_id and gipod_id
SQLTYPE = lambda t: "INTEGER" if pa.types.is_integer(t) or pa.types.is_boolean(t) else "REAL" if pa.types.is_floating(t) or pa.types.is_decimal(t) else "TEXT"


def tables(data):
    """{table name: [files]}; the cluster files get names of their own, because data/bridges and clusters/bridges are different tables."""
    out = {}
    for d in sorted(glob.glob(os.path.join(data, "data", "*", ""))):
        out[os.path.basename(d.rstrip("/\\"))] = sorted(glob.glob(os.path.join(d, "*.parquet")))
    names = {"bridges": "bridge_clusters", "roads": "road_clusters"}
    for f in sorted(glob.glob(os.path.join(data, "clusters", "*.parquet"))):
        k = os.path.basename(f).rsplit("_", 1)[0]
        out.setdefault(names.get(k, k), []).append(f)
    return {k: v for k, v in out.items() if v}


def load(db, name, files):
    schema, n = {}, 0
    for f in files:
        for x in pq.read_schema(f):
            if x.name not in SKIP:
                t = x.type.value_type if pa.types.is_dictionary(x.type) else x.type
                schema.setdefault(x.name, SQLTYPE(t))
    if "country" not in schema:
        schema = {"country": "TEXT", **schema}
    geo = "lon" in schema and "lat" in schema
    cols = list(schema) + (["gx", "gy"] if geo else [])
    db.execute('DROP TABLE IF EXISTS "%s"' % name)
    db.execute('CREATE TABLE "%s" (%s)' % (name, ", ".join('"%s" %s' % (c, schema.get(c, "INTEGER")) for c in cols)))
    sql = 'INSERT INTO "%s" VALUES (%s)' % (name, ",".join("?" * len(cols)))
    for f in files:
        country = re.search(r"([A-Z]{2})\.parquet$", f).group(1)
        for b in pq.ParquetFile(f).iter_batches(batch_size=100000, columns=[c for c in pq.read_schema(f).names if c not in SKIP]):
            have, m = set(b.schema.names), b.num_rows
            col = []
            for c in schema:
                if c not in have:
                    col.append([country if c == "country" else None] * m); continue
                a = b.column(b.schema.get_field_index(c))
                if pa.types.is_dictionary(a.type): a = a.dictionary_decode()
                if pa.types.is_temporal(a.type) or pa.types.is_decimal(a.type): a = pc.cast(a, pa.string())
                if pa.types.is_nested(a.type): col.append([None if v is None else json.dumps(v, ensure_ascii=False) for v in a.to_pylist()]); continue
                v = a.to_pylist()
                if pa.types.is_floating(a.type): v = [None if q is None or q != q else round(q, 6) for q in v]
                col.append(v)
            if geo:
                lon, lat = col[list(schema).index("lon")], col[list(schema).index("lat")]
                col += [[None if q is None else int(q * 100 // 1) for q in lon], [None if q is None else int(q * 100 // 1) for q in lat]]
            db.executemany(sql, zip(*col)); n += m
    for k in schema:
        if k in INDEXED or k.endswith("_id") and k not in ("source_id", "gipod_id"): db.execute('CREATE INDEX "ix_%s_%s" ON "%s" ("%s")' % (name, k, name, k))
    if geo: db.execute('CREATE INDEX "ix_%s_g" ON "%s" (gx, gy)' % (name, name))
    return n


def dictionary(path):
    """Meaning of every field, from DATA_DICTIONARY.md: [(table, field, meaning)] and {table: description}."""
    rows, desc, sec, names = [], {}, None, {"bridges": "bridge_clusters", "roads": "road_clusters"}
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n"); h = re.match(r"(##|###) (\w+?)(_<country>)?$", line)
        if h: sec = names.get(h.group(2), h.group(2)) if h.group(3) else h.group(2); continue
        c = [x.strip() for x in line.strip("|").split("|")]
        if sec and len(c) > 1 and not re.match(r"(Field|File|-+)$", c[0]):
            f = re.match(r"(\w+?)_(?:<country>|BE)\.parquet$", c[0])
            if f: desc[names.get(f.group(1), f.group(1))] = c[1]
            else: rows.append((sec, c[0], c[1]))
        elif sec and line and not line.startswith("|"): desc[sec] = (desc.get(sec, "") + " " + line).strip()
    return rows, desc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.dirname(HERE)); ap.add_argument("--out", default=os.path.join(HERE, "road_data.sqlite")); ap.add_argument("--only", default=""); ap.add_argument("--note", default="", help="a sentence about this copy, given with every answer")
    a = ap.parse_args(); only = {x for x in a.only.split(",") if x}
    db = sqlite3.connect(a.out); db.execute("PRAGMA journal_mode=OFF"); db.execute("PRAGMA synchronous=OFF"); db.execute("PRAGMA temp_store=MEMORY")
    db.execute("CREATE TABLE IF NOT EXISTS _tables (name TEXT PRIMARY KEY, rows INTEGER, countries TEXT, files TEXT)")
    for name, files in tables(a.data).items():
        if only and name not in only: continue
        t = time.time(); n = load(db, name, files)
        db.execute("INSERT OR REPLACE INTO _tables VALUES (?,?,?,?)", (name, n, ",".join(sorted({f[-10:-8] for f in files})), ",".join(os.path.relpath(f, a.data).replace(os.sep, "/") for f in files)))
        db.commit(); print("%-18s %9d rows  %5.1f s" % (name, n, time.time() - t), flush=True)
    if not only or "_about" in only:
        for t, f in (("sources", "CATALOGUE.csv"), ("regions", "data/regions.csv"), ("region_groups", "data/region_groups.csv"), ("bridge_codes", "clusters/bridge_codes_1.4_to_1.5.csv")):
            p = os.path.join(a.data, f)
            if not os.path.exists(p): continue
            r = list(csv.reader(open(p, encoding="utf-8"))); num = [all(re.fullmatch(r"-?\d+(\.\d+)?", x[i]) or x[i] == "" for x in r[1:]) and any(x[i] for x in r[1:]) for i in range(len(r[0]))]
            db.execute('DROP TABLE IF EXISTS "%s"' % t); db.execute('CREATE TABLE "%s" (%s)' % (t, ", ".join('"%s" %s' % (c, "NUMERIC" if num[i] else "TEXT") for i, c in enumerate(r[0]))))
            db.executemany('INSERT INTO "%s" VALUES (%s)' % (t, ",".join("?" * len(r[0]))), [[v if v != "" else None for v in x] for x in r[1:]])
        rows, desc = dictionary(os.path.join(a.data, "DATA_DICTIONARY.md"))
        db.execute("DROP TABLE IF EXISTS _fields"); db.execute("CREATE TABLE _fields (name TEXT, field TEXT, meaning TEXT)"); db.executemany("INSERT INTO _fields VALUES (?,?,?)", rows)
        db.execute("DROP TABLE IF EXISTS _sections"); db.execute("CREATE TABLE _sections (name TEXT, description TEXT)"); db.executemany("INSERT INTO _sections VALUES (?,?)", desc.items())
        cff = open(os.path.join(a.data, "CITATION.cff"), encoding="utf-8").read(); g = lambda k: (re.search(r'^%s:\s*"?([^"\n]+)' % k, cff, re.M) or [None, None])[1]
        db.execute("DROP TABLE IF EXISTS _about"); db.execute("CREATE TABLE _about (key TEXT, value TEXT)")
        db.executemany("INSERT INTO _about VALUES (?,?)", [("title", g("title")), ("version", g("version")), ("date", g("date-released")), ("repository", g("repository-code")), ("map", g("url")), ("built", time.strftime("%Y-%m-%d %H:%M")),
                        ("note", a.note or None)])
        db.commit()
    db.execute("ANALYZE"); db.commit(); db.close()
    print("%s  %.0f MB" % (a.out, os.path.getsize(a.out) / 1e6))


if __name__ == "__main__":
    main()
