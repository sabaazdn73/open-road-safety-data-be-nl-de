# Gives every table the same fields, in the same order and with the same types, in each country. Runs after all tables and clusters are written, and once before the sections are made, which read fields that not every country has.
# Usage: python harmonise.py [table ...]      without names: all tables and clusters
# A field that a country does not have is empty there. Text with few different values is stored as a dictionary, other text as a string, whole numbers as integers that can be empty.
from common import *
def kind(s, a=None):
    if s.isna().all(): return ('empty', a.bit_width if a is not None and pa.types.is_integer(a) else 0)
    if a is not None and pa.types.is_integer(a): return ('int', a.bit_width, int(np.abs(s.dropna().astype('int64')).max()))      # whole numbers with empty cells are read as floats when the file has no note of pandas
    t = str(s.dtype)
    if t == 'category': return ('cat', 0)
    if t in ('object', 'string', 'str'): return ('str', 0)
    if t == 'bool' or t == 'boolean': return ('bool', 0)
    if t.lower().startswith(('int', 'uint')): return ('int', int(re.sub(r'\D', '', t)), int(np.abs(s.dropna().astype('int64')).max()))
    if t.startswith('float'): v = s.dropna(); return ('whole', 64, int(np.abs(v).max())) if (v == np.floor(v)).all() and np.abs(v).max() < 2 ** 53 else ('float', 64)      # whole numbers that were read as floats because of empty cells
    return ('other', 0)
def target(ks):
    e = max([k[1] for k in ks if k[0] == 'empty'], default=0); ks = [k for k in ks if k[0] != 'empty']; n = {k[0] for k in ks}
    if not ks and e: return 'Int%d' % e                       # empty in every country, but a whole number
    if not ks or 'cat' in n and n <= {'cat', 'str'}: return 'cat' if ks else 'str'
    if n == {'str'}: return 'str'
    if n <= {'int', 'whole'} and 'int' in n: top = max(k[2] for k in ks); return 'Int%d' % min([k[1] for k in ks if k[0] == 'int' and top < 2 ** (k[1] - 1)] or [64])      # the smallest type of a country that holds all values
    if n <= {'int', 'whole', 'float'}: return 'float64'
    if n == {'bool'}: return 'boolean'
    return None                                             # mixed kinds: left as they are and reported
UNTIDY = re.compile('^\\s|\\s$|[\x00-\x1f\x7f]')
def tidy(s):
    """Text without spaces at the ends and without control characters; a cell that holds nothing else is empty. The words of the source stay."""
    m = {x: re.sub('[\x00-\x1f\x7f]+', ' ', x).strip() or None for x in s.dropna().unique() if isinstance(x, str) and UNTIDY.search(x)}; return s.astype(object).where(~s.isin(list(m)), s.astype(object).map(m)) if m else s
def arrow(s, t):
    if t in ('cat', 'str'): s = tidy(s)
    if t == 'cat':
        c = pd.Categorical(s.astype(object).where(s.notna(), None)); return pa.DictionaryArray.from_arrays(pa.array(c.codes.astype('int32'), mask=c.codes < 0), pa.array(c.categories.astype(str), pa.string()))
    if t == 'str': return pa.array(s.astype(object).where(s.notna(), None), pa.string())
    if t.startswith('Int'): return pa.array(s.astype('float64').round().astype(t) if str(s.dtype).startswith('float') else s.astype(t), getattr(pa, t.lower())())
    if t == 'float64': return pa.array(s.astype('float64'), pa.float64())
    if t == 'boolean': return pa.array(s.astype('boolean'), pa.bool_())
def run(files, rows=50000):
    d = {f: pd.read_parquet(f) for f in files}; A_ = {f: {x.name: x.type for x in pq.read_schema(f)} for f in files}; cols = []
    for q in sorted(d.values(), key=lambda q: -q.shape[1]): cols += [k for k in q.columns if k not in cols]
    late = ('length_with_ramps_km', 'opposite_site_id', 'replaced_by', 'road_label'); cols = [k for k in cols if k not in late] + [k for k in late if k in cols]      # fields of later versions stay behind those of 1.7.0
    if 'moved_m' in cols: mid = ['moved_m', 'note', 'same_counter_as', 'road_part']; k = cols.index('values') + 1; cols = cols[:k] + mid + [c for c in cols[k:] if c not in mid]      # count_sites: the order of version 1.7.0
    T = {k: target([kind(q[k], A_[f][k]) for f, q in d.items() if k in q]) for k in cols}; bad = [k for k, t in T.items() if t is None]
    for f, q in d.items():
        n = len(q); A = []
        for k in cols:
            t = T[k] or ('str' if k not in q else None)
            A.append(pa.array(q[k]) if t is None else arrow(q[k] if k in q else pd.Series([None] * n, dtype=object), t))
        dt = lambda k: {'cat': 'category', 'str': object}.get(T[k], T[k]) if T[k] else (str(q[k].dtype) if k in q else object)
        tb = pa.Table.from_arrays(A, names=cols); meta = pa.Table.from_pandas(pd.DataFrame({k: pd.Series([], dtype=dt(k)) for k in cols}), preserve_index=False).schema.metadata      # so that pandas reads whole numbers with empty cells as integers
        pq.write_table(tb.replace_schema_metadata(meta), f, compression='zstd', row_group_size=rows)
    return len(cols), bad
G = [[f'{OUT}data/{t}/{c}.parquet' for c in ('BE', 'NL', 'DE') if os.path.exists(f'{OUT}data/{t}/{c}.parquet')] for t in sorted(os.listdir(OUT + 'data')) if os.path.isdir(OUT + 'data/' + t)]
G += [[f'{OUT}clusters/{k}_{c}.parquet' for c in ('BE', 'NL', 'DE')] for k in ('bridges', 'bridge_members', 'roads')]
if sys.argv[1:]: G = [g for g in G if os.path.basename(os.path.dirname(g[0])) in sys.argv[1:] or os.path.basename(g[0])[:-11] in sys.argv[1:]]
for g in G:
    n, bad = run(g, 100000 if 'bridge_members' in g[0] else 50000); print(os.path.basename(os.path.dirname(g[0])) if '/data/' in g[0] else os.path.basename(g[0])[:-11], len(g), 'files', n, 'fields', ('; mixed kinds: ' + ', '.join(bad)) if bad else '', flush=True)
