#!/usr/bin/env python
"""Tests the tables against datapackage.json (Data Package standard, version 2).

  python tests/test_schema.py                       all files that are in the folder
  python tests/test_schema.py bridges works         some tables
  python tests/test_schema.py --data path           another folder with datapackage.json, for example a copy with a part of the files

For each file: number of rows, names and order of the fields, types, cells that must not be empty, values of the classes, limits, form of the dates,
primary key, relations to other tables, share of filled cells, and for the records of a bridge (bridge_members) that each record is in its table.
Needs pandas and pyarrow, 1.5 GB of memory and up to two minutes for all files. Exit code 1 when a test fails."""
import argparse, csv, json, os, re, sys, time
import pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('tables', nargs='*'); p.add_argument('--data', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); a = p.parse_args()
P = json.load(open(os.path.join(a.data, 'datapackage.json'), encoding='utf-8')); R = {r['name']: r for r in P['resources']}; full = lambda r: os.path.join(a.data, r['path'])
LISTS = {}
for t, f, v, *_ in csv.reader(open(os.path.join(a.data, 'code_lists.csv'), encoding='utf-8')): LISTS.setdefault((t, f), set()).add(v)
FORM = {('date', None): r'\d{4}-(0[1-9]|1[0-2])-([0-2]\d|3[01])', ('yearmonth', None): r'\d{4}-(0[1-9]|1[0-2])', ('datetime', '%Y-%m-%d %H:%M'): r'\d{4}-\d\d-\d\d ([01]\d|2[0-3]):[0-5]\d', ('datetime', '%Y-%m-%dT%H:%M:%S'): r'\d{4}-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d:[0-5]\d', ('datetime', '%Y-%m-%dT%H:%M'): r'\d{4}-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d'}
def table(path): return path.split('/')[1] if path.startswith('data/') else 'clusters/' + os.path.basename(path)[:-11] if path.startswith('clusters/') else os.path.basename(path).split('.')[0]
def column(r, k):
    if r['format'] == 'csv': return pa.array(pd.read_csv(full(r), dtype=str, encoding='utf-8', keep_default_na=False)[k].replace('', None), pa.string())
    x = pq.read_table(full(r), columns=[k]).column(0).combine_chunks(); return x.dictionary_decode() if pa.types.is_dictionary(x.type) else x
KEYS = {}
def key(name, k):
    if (name, k) not in KEYS:
        if len(KEYS) > 6: KEYS.pop(next(iter(KEYS)))
        KEYS[name, k] = column(R[name], k)
    return KEYS[name, k]
def missing(x, y): x = x.drop_null(); return len(x) - (pc.sum(pc.is_in(x.cast(y.type), value_set=y)).as_py() or 0)
def test(r):
    bad = []; s = r['schema']; F = s['fields']; names = [f['name'] for f in F]; t = table(r['path'])
    if r['format'] == 'csv': d = pd.read_csv(full(r), dtype=str, encoding='utf-8'); have, n = list(d), len(d)
    else: f = pq.ParquetFile(full(r)); have, n = f.schema_arrow.names, f.metadata.num_rows
    if n != r['rows']: bad.append(f"{n} rows, not {r['rows']}")
    if have != names: return bad + ['other fields: ' + ', '.join(sorted(set(have) ^ set(names)) or ['another order'])]
    for f in F:
        k, ty, c = f['name'], f['type'], f.get('constraints', {}); x = column(r, k); v = x.drop_null()
        if abs(len(v) / max(1, n) - f['filled']) > .0011: bad.append(f"{k}: {len(v) / max(1, n):.3f} filled, not {f['filled']}")
        if c.get('required') and len(v) < n: bad.append(f'{k}: {n - len(v)} empty cells')
        if not len(v): continue
        if ty in ('integer', 'number'):
            if r['format'] == 'csv': v = pa.array(pd.to_numeric(v.to_pandas()))
            if ty == 'integer' and not pa.types.is_integer(v.type): bad.append(f'{k}: not whole numbers')
            m = pc.min_max(v).as_py()
            if m['min'] < c.get('minimum', m['min']) or m['max'] > c.get('maximum', m['max']): bad.append(f"{k}: from {m['min']} to {m['max']}")
        elif not pa.types.is_string(v.type) and not pa.types.is_large_string(v.type): bad.append(f'{k}: {v.type} and not text')
        if c.get('unique') and len(pc.unique(v)) < len(v): bad.append(f'{k}: {len(v) - len(pc.unique(v))} values more than once')
        form = c.get('pattern') or FORM.get((ty, f.get('format')))
        if 'enum' in c or 'separator' in f or form:
            u = pc.unique(v).to_pylist()
            if form: w = [z for z in u if not re.fullmatch(form, z)]
            elif 'enum' in c: w = sorted(set(u) - set(c['enum']))
            else: w = sorted({y for z in u for y in re.split(re.escape(f['separator'].strip()) + r'\s*(?![^()]*\))', z)} - LISTS.get((t, k), set()))
            if w: bad.append(f'{k}: {len(w)} unknown values, first {w[0]!r}')
    for ks in ([s['primaryKey']] if 'primaryKey' in s else []) + s.get('uniqueKeys', []):
        if n:
            d = pd.DataFrame({k: column(r, k).to_pandas() for k in ks})
            if d.duplicated().any(): bad.append(f"key {', '.join(ks)}: {d.duplicated().sum()} rows more than once")
            if 'primaryKey' in s and d.isna().any().any(): bad.append('empty cells in the key')
    for g in s.get('foreignKeys', []) + s.get('relationsNotComplete', []):
        k, q = g['fields'][0], g['reference']; to = q['resource'] or r['name']
        if not os.path.exists(full(R[to])): continue
        m = missing(column(r, k), key(to, q['fields'][0]))
        if m != g.get('rowsWithoutMatch', 0): bad.append(f"{k}: {m} rows without a row in {to}, not {g.get('rowsWithoutMatch', 0)}")
    if t == 'clusters/bridge_members':
        d = pq.read_table(full(r), columns=['table', 'record_id']).to_pandas()
        for u, g in d.groupby('table', observed=True):
            to = f"{u}_{r['name'][-2:]}"
            if to in R and os.path.exists(full(R[to])): m = missing(pa.array(g.record_id.astype(str)), key(to, R[to]['schema']['fields'][0]['name']).cast(pa.string())); bad += [f'{m} records that are not in {u}'] * (m > 0)
    return bad
start, tested, wrong, relations = time.time(), 0, 0, 0
for name, r in R.items():
    if a.tables and not {table(r['path']), table(r['path']).split('/')[-1], name} & set(a.tables): continue
    if not os.path.exists(full(r)): print(f'{name}: not in this folder'); continue
    b = test(r); tested += 1; wrong += bool(b); relations += len(r['schema'].get('foreignKeys', [])); print(f"{name}: {'in order' if not b else 'NOT IN ORDER'}", *b, sep='\n  ', flush=True)
print(f'{tested} files, {tested - wrong} in order, {relations} relations tested, {time.time() - start:.0f} s'); sys.exit(1 if wrong else 0)
