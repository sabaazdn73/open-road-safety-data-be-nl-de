# Two fields that let one search work in every table: road_label, one spelling of the road number, in each table with a road, and municipality for the records of Flanders in the tables that do not name it.
# road_label: from the field road by the rule of extract.py, and where that is empty from road_by_place, where a table has it. In bridges and bridge_clusters it comes from road_numbers (Belgium), carries (Germany) and, in the clusters of the Netherlands, the state road on and under the bridge, and can name several roads. Where the source gives no number, or one that the rule does not read, it is empty.
# municipality: the municipality of 2025 in whose outline (GRB of Flanders, snapshot of 22 December 2026) the point of the record lies. Records outside Flanders keep what they had. A name that a table already has is never changed.
# Runs after all tables and clusters are written and before harmonise.py. It reads and writes only what it needs and can be run twice with the same result. Usage: python add_labels.py [table ...]      without names: all tables
from common import *
from extract import one_label, road_labels, values
from pyproj import Transformer
FROM = {'bridges': {'BE': ['road_numbers'], 'NL': ['road_on', 'road_under'], 'DE': ['carries']}}      # fields that hold the road where a table has no field road
NAMED = {'bridges', 'crashes', 'dangerous_points', 'bridge_condition', 'structures', 'works'}      # tables whose municipality comes from their source and stays as it is
def outlines():
    F = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json'))['municipalities']['features']
    return np.array([shapely.geometry.shape(f['geometry']) for f in F]), np.array([f['properties']['NAAM'] for f in F], object)
def in_flanders(lon, lat, G=[]):
    """The municipality of each point, or None outside Flanders. A point on a border gets the first outline in the order of the names."""
    if not G: g, n = outlines(); i = np.argsort(n); g, n = g[i], n[i]; shapely.prepare(g); G += [g, n, Transformer.from_crs(WGS, L72, always_xy=True)]
    g, n, T = G; o = np.full(len(lon), None, object); ok = np.flatnonzero(np.isfinite(lon) & np.isfinite(lat))
    for i in range(0, len(ok), 100000):
        k = ok[i:i + 100000]; a, b = shapely.STRtree(shapely.points(np.column_stack(T.transform(lon[k], lat[k])))).query(g, predicate='intersects'); w = np.argsort(-a, kind='stable'); o[k[b[w]]] = n[a[w]]
    return o
def add(p, t, cc):
    have = pq.read_schema(p).names; new = {}
    src = [k for k in ('road', 'road_by_place') if k in have] if 'road' in have else [k for k in FROM.get(t, {}).get(cc, []) if k in have]
    if src or 'road_label' in have:
        d = pd.read_parquet(p, columns=src); s = d[src[0]].astype(object) if src else pd.Series([None] * pq.ParquetFile(p).metadata.num_rows, dtype=object); s = s.where(s.notna(), d.road_by_place.astype(object)) if 'road_by_place' in src else s
        if len(src) > 1 and src[0] != 'road': s = pd.Series(['; '.join(v for v in r if isinstance(v, str)) or None for r in zip(*(d[k].astype(object) for k in src))], dtype=object)
        many = lambda v: '; '.join(dict.fromkeys(road_labels(v, cc))) or None; m = {v: (one_label(v, cc) if src[0] == 'road' else many(v)) for v in s.dropna().unique()}; new['road_label'] = s.map(m).astype(object).where(s.notna(), None)
    if cc == 'BE' and t not in NAMED and 'lon' in have:
        d = pd.read_parquet(p, columns=['lon', 'lat'] + ['municipality'] * ('municipality' in have)); f = in_flanders(d.lon.astype(float).values, d.lat.astype(float).values)
        new['municipality'] = d.municipality.astype(object).where(d.municipality.notna(), f) if 'municipality' in d else pd.Series(f, dtype=object)
    new = {k: v for k, v in new.items() if k in have or v.notna().any()}      # an empty field is left to harmonise.py
    if not new: return
    t_ = pq.read_table(p); order = [k for k in ('municipality', 'road_label') if k in new]; meta = t_.schema.metadata or {}; old = json.loads(meta[b'pandas']) if b'pandas' in meta else None
    for k in order:
        c = pd.Categorical(new[k].where(new[k].notna(), None)); a = pa.DictionaryArray.from_arrays(pa.array(c.codes.astype('int32'), mask=c.codes < 0), pa.array(c.categories.astype(str), pa.string())); t_ = t_.set_column(t_.schema.names.index(k), k, a) if k in t_.schema.names else t_.append_column(k, a)
    if old:                                                                    # the note of pandas on the types, with the new fields
        n = json.loads(pa.Table.from_pandas(pd.DataFrame({k: pd.Series([], dtype='category') for k in order}), preserve_index=False).schema.metadata[b'pandas'])['columns']; m = {c['name']: c for c in old['columns']} | {c['name']: c for c in n}; old['columns'] = [m[k] for k in t_.schema.names if k in m]; t_ = t_.replace_schema_metadata({b'pandas': json.dumps(old).encode()})
    pq.write_table(t_, p, compression='zstd', row_group_size=50000); print(t, cc, len(t_), 'rows', {k: int(len(t_) - t_[k].null_count) for k in order}, flush=True)
if __name__ == '__main__':
    L = [(os.path.basename(os.path.dirname(p)), os.path.basename(p)[:2], p) for p in sorted(glob.glob(OUT + 'data/*/*.parquet'))] + [('bridges', c, f'{OUT}clusters/bridges_{c}.parquet') for c in ('BE', 'NL', 'DE')] + [('roads', c, f'{OUT}clusters/roads_{c}.parquet') for c in ('BE', 'NL', 'DE')]
    for t, cc, p in L:
        if os.path.exists(p) and (not sys.argv[1:] or t in sys.argv[1:]) and pq.ParquetFile(p).metadata.num_rows: add(p, t, cc)
