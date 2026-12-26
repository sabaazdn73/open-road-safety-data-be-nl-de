#!/usr/bin/env python
"""Compare the Parquet files of a rebuild with the published ones, value by value.

  python tests/compare_build.py /path/to/rebuild                      every file, against the clone that holds this script
  python tests/compare_build.py /path/to/rebuild data/works clusters   only files whose path starts with one of these words
  options: --with DIR   another folder to compare with     --shared   only the fields that both files have (for a step whose table gets more fields later)

The order of the rows and of the fields does not count. Numbers may differ by one part in a million million, because the last digit depends on the version of the packages.
A checksum is no test of a rebuild: each file stores the version of pandas that wrote it. Exit code 0: every value is equal.
"""
import argparse, glob, os, sys
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
def column(path, name):
    c = pq.read_table(path, columns=[name])[name].combine_chunks(); return c.dictionary_decode() if pa.types.is_dictionary(c.type) else c
def order(path, names):
    """Row numbers in the order of the key fields."""
    d = pd.DataFrame({k: column(path, k).to_pandas().astype(object).astype(str) for k in names}); return d.sort_values(names, kind='stable').index.values
def differences(old, new, shared=False):
    """{field: number of rows with another value}, or a text that says what is wrong with the file."""
    a, b = pq.read_schema(old).names, pq.read_schema(new).names; n, m = pq.ParquetFile(old).metadata.num_rows, pq.ParquetFile(new).metadata.num_rows
    if n != m: return f'{m:,} rows in place of {n:,}'
    if not shared and set(a) != set(b): return f'fields: more {sorted(set(b) - set(a))}, missing {sorted(set(a) - set(b))}'
    out, i, j = {}, None, None
    for again in (False, True):                                                # first in the order of the files, then sorted by the key
        out = {}
        for k in (k for k in a if k in b):
            x, y = column(old, k), column(new, k)
            if i is not None: x, y = x.take(pa.array(i)), y.take(pa.array(j))
            if x.equals(y): continue
            x, y = x.to_pandas(), y.to_pandas(); e = x.isna() & y.isna()
            if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y): u, v = x.astype('float64').values, y.astype('float64').values; e |= np.isclose(u, v, rtol=1e-12, atol=0)
            else: e |= x.astype(object).values == y.astype(object).values
            if not e.all(): out[k] = int((~e).sum())
        if not out or again: return out
        key = [k for k in ('site_id', 'year', 'month', 'day', 'day_type', 'quantity') if k in a and k in b] if 'site_id' in a else [a[0]] if a[0] in b else list(b)[:1]
        key = ['cluster_id', 'table', 'record_id', 'relation'] if 'record_id' in a and 'cluster_id' in a else key; i, j = order(old, key), order(new, key)
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('new'); p.add_argument('only', nargs='*'); p.add_argument('--with', dest='old', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); p.add_argument('--shared', action='store_true'); a = p.parse_args(); bad = n = 0
    for f in sorted(q for pat in ('data/*/*.parquet', 'clusters/*.parquet', 'noncommercial/*.parquet') for q in glob.glob(os.path.join(a.old, *pat.split('/')))):
        r = os.path.relpath(f, a.old).replace(os.sep, '/')
        if a.only and not r.startswith(tuple(a.only)): continue
        g = os.path.join(a.new, *r.split('/')); d = differences(f, g, a.shared) if os.path.exists(g) else 'not built'; n += 1; bad += bool(d)
        print(f'{r:55s}', 'every value equal' if not d else d if isinstance(d, str) else 'other values: ' + ', '.join(f'{k} in {v:,} rows' for k, v in d.items()), flush=True)
    print(f'{n} files, {n - bad} equal, {bad} not'); return 1 if bad or not n else 0
if __name__ == '__main__': sys.exit(main())
