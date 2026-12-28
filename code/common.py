# Shared helpers. All tables use the same key columns: country, nuts3, municipality, lon, lat.
import os, sys, json, re, gzip, zipfile, glob
import numpy as np, pandas as pd, geopandas as gpd, shapely
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.dirname(HERE)).rstrip('/') + '/'                 # the folder of the dataset
RAW = os.environ.get('RAW', OUT + 'raw').rstrip('/') + '/'                               # the folder of the source files, see SOURCE_FILES.md
# Sources that are read only when their files are there and they are not named here. The release leaves them out: their terms do not permit redistribution or do not state it.
# vr_2021_condition, a list of July 2021 with the condition class of 41 structures, states no licence. It is left out since version 1.8.0. Without its name here the build reads it again: 27 records in bridges, their marks in the bridge clusters and the class in four rows of bridge_closures.
EXCLUDE = set(filter(None, os.environ.get('EXCLUDE', 'wallonia_bdoa,autobahn_api,straatvinken,vr_2021_condition').replace(' ', '').split(',')))
def use(source_id): return source_id not in EXCLUDE
NEW = RAW + 'raw_be_nl_de/'
BUILD = OUT + 'build/'                                               # files that one step makes for a later one. They are not published, and nothing is ever written into RAW
L72, WGS, RD, UTM, LAEA = 'EPSG:31370', 'EPSG:4326', 'EPSG:28992', 'EPSG:25832', 'EPSG:3035'
METRIC = {'BE': L72, 'NL': RD, 'DE': UTM}

# New road codes of AWV have fewer or more characters than the old ones (N0800001), and the last one is still the direction: R1a2 is the road R1a. The build of the works cuts all codes at five characters in capitals
NEW_ROADS = {'R1A1': 'R1a', 'R1A2': 'R1a', 'R1T1': 'R1t', 'R1T2': 'R1t', 'F203H': 'F203h'}

_reg = None
def regions():
    global _reg
    if _reg is None:
        g = gpd.read_file(RAW + 'boundaries/nuts3_2024_be_de_nl_lu.geojson')
        _reg = g[['NUTS_ID', 'CNTR_CODE', 'NAME_LATN', 'geometry']].rename(columns={'NUTS_ID': 'nuts3', 'CNTR_CODE': 'country', 'NAME_LATN': 'region'})
    return _reg

def nuts3(lon, lat, country, tol_km=6):
    """NUTS 3 code (2024) of each point. Points just outside the border (coast, border) get the nearest region within tol_km."""
    r = regions(); r = r[r.country == country].reset_index(drop=True)
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    out = np.full(len(lon), None, object); ok = np.isfinite(lon) & np.isfinite(lat)
    idx = np.flatnonzero(ok); geo = r.geometry.values; code = r.nuts3.values
    for i in range(0, len(idx), 200000):
        k = idx[i:i + 200000]; p = shapely.points(lon[k], lat[k])
        b, a = shapely.STRtree(p).query(np.asarray(geo), predicate='contains'); out[k[a]] = code[b]
        m = np.array([v is None for v in out[k]])
        if m.any():
            q = shapely.STRtree(np.asarray(geo)).query_nearest(p[m], max_distance=tol_km / 80, all_matches=False); out[k[np.flatnonzero(m)[q[0]]]] = code[q[1]]
    return out

def to_wgs(x, y, crs):
    from pyproj import Transformer
    x, y = np.asarray(x, float), np.asarray(y, float)
    lon, lat = Transformer.from_crs(crs, WGS, always_xy=True).transform(x, y)
    bad = ~np.isfinite(lon) | ~np.isfinite(lat); lon = np.where(bad, np.nan, lon); lat = np.where(bad, np.nan, lat)
    return np.round(lon, 6), np.round(lat, 6)

CARS = {'car', 'van', 'carWithTrailer', 'motorcycle', 'motorscooter', 'anyVehicle'}
def for_whom(v):
    """Road users of a detour of NDW, from the vehicles that the feed names"""
    return 'all road users' if not v or v & CARS and 'bicycle' in v else 'motor vehicles' if v & CARS else 'goods vehicles' if 'lorry' in v else 'cyclists' if v <= {'bicycle', 'moped'} else 'other vehicles'
def nearest(tree, p, limit, key):
    """The nearest line or point of the tree for each point p within the limit: number of the point, number of the line, distance. At the same distance the one with the lowest key is taken, so the result does not depend on the order of the file."""
    k = np.asarray(key); k = k if k.dtype.kind in 'iu' else np.unique(k.astype(str), return_inverse=True)[1]; (i, j), d = tree.query_nearest(p, max_distance=limit, return_distance=True, all_matches=True); o = np.lexsort((k[j], d, i)); i, j, d = i[o], j[o], d[o]; f = np.r_[True, i[1:] != i[:-1]] if len(i) else np.zeros(0, bool); return i[f], j[f], d[f]
def period_doubtful(start, end):
    """Why the period of a work cannot be used as it stands, or None. Values stay as the source gives them."""
    s, e = (pd.to_numeric(pd.Series(v, dtype=object).astype('string').str[:4], errors='coerce').to_numpy(float, na_value=np.nan) for v in (start, end)); a, b = (pd.Series(v, dtype=object).astype('string').fillna('') for v in (start, end))
    ten = (pd.to_datetime(b.str[:10], errors='coerce', format='%Y-%m-%d') > pd.to_datetime(a.str[:10], errors='coerce', format='%Y-%m-%d') + pd.DateOffset(years=10, days=1)).fillna(False).to_numpy(bool)      # one day to spare, because the times are in UTC; years that pandas cannot read (9999) are placeholders and marked above
    a, b, z = (np.asarray(v, bool) for v in ((s < 2000) | (s > 2035), (e == 2099) | (e == 9999), a.ne('') & b.ne('') & (a > b)))
    return np.select([z, b, a, e > 2060, ten], ['end before start', 'end is a placeholder', 'start outside 2000 to 2035', 'end after 2060', 'longer than ten years'], None)
def save(df, table, country, sort=('nuts3',)):
    """One Parquet file per table and country, sorted by region, so that a reader can fetch one region cheaply."""
    d = OUT + 'data/' + table; os.makedirs(d, exist_ok=True)
    df = df.sort_values(list(sort), kind='stable', na_position='last').reset_index(drop=True)
    for k in df.columns:      # a text of no characters is an empty cell
        if df[k].dtype == object or pd.api.types.is_string_dtype(df[k].dtype):
            e = df[k].astype(object).map(lambda v: isinstance(v, str) and not v.strip())
            if e.any(): df[k] = df[k].where(~e)
    t = pa.Table.from_pandas(df, preserve_index=False); t = t.cast(pa.schema([pa.field(f.name, pa.string() if f.type == pa.large_string() else f.type) for f in t.schema], metadata=t.schema.metadata))      # the same text type with every version of pandas; the note of pandas stays, so that whole numbers with empty cells are read as whole numbers
    pq.write_table(t, f'{d}/{country}.parquet', compression='zstd', row_group_size=50000)
    print(table, country, df.shape, round(os.path.getsize(f'{d}/{country}.parquet') / 1e6, 1), 'MB', flush=True)

def extend(table, country, new, order):
    """Adds the fields of the data frame new, whose rows stand in the order of the table, to a published table, behind the older fields and in the given order. A field that is there already gets the new values, so that a script can run twice."""
    p = f'{OUT}data/{table}/{country}.parquet'; t = pq.read_table(p); assert len(t) == len(new), table; old = json.loads(t.schema.metadata[b'pandas']) if t.schema.metadata and b'pandas' in t.schema.metadata else None
    n = pa.Table.from_pandas(new, preserve_index=False); n = n.cast(pa.schema([pa.field(f.name, pa.string() if f.type in (pa.large_string(), pa.null()) else f.type) for f in n.schema], metadata=n.schema.metadata)); col = {k: n[k] for k in n.column_names}
    keep = [k for k in t.column_names if k not in order]; names = keep + [k for k in order if k in col or k in t.column_names]; r = pa.table({k: col[k] if k in col else t[k] for k in names})
    if old: m = {c['name']: c for c in old['columns']} | {c['name']: c for c in json.loads(n.schema.metadata[b'pandas'])['columns']}; old['columns'] = [m[k] for k in names if k in m]; r = r.replace_schema_metadata({b'pandas': json.dumps(old).encode()})
    pq.write_table(r, p, compression='zstd', row_group_size=50000); print(table, country, r.num_rows, 'rows', r.num_columns, 'fields', {k: r.num_rows - r[k].null_count for k in new.columns}, flush=True)

def in_network(s):
    """The counting places that stand for a road where they lie. Left out: the sections of INWEVA that ended before the newest year (the national roads were renumbered and cut anew, so an old section lies on a newer one); the interchanges, ramps, link roads, roundabouts, cycle paths and the posts for a part of the lanes (field road_part), and the posts of awv_telposten that are a loop of awv_loops."""
    i = s.source_id.astype(str).eq('rws_inweva'); s = s[~(i & s.last_year.lt(s.last_year[i].max()))]
    if 'road_part' in s: s = s[(s.road_part.isna() | s.road_part.eq('main carriageway')) & ~(s.source_id.astype(str).eq('awv_telposten') & s.same_counter_as.notna())]
    return s

def tidy_counts(v):
    """The table counts with its fields in one order and with small types."""
    F = ['site_id', 'year', 'month', 'day', 'quantity', 'value', 'period', 'directions', 'method', 'days_counted', 'nuts3', 'source_id', 'note', 'value_plausible']; v = v.reindex(columns=F + [k for k in v if k not in F]); v['year'] = v.year.astype('int16')
    for k, t in (('month', 'Int8'), ('days_counted', 'Int32')): v[k] = pd.to_numeric(v[k]).round().astype(t)
    for k in ('quantity', 'period', 'directions', 'method', 'nuts3', 'source_id', 'value_plausible'): v[k] = v[k].astype(object).where(v[k].notna(), None).astype('category')
    return v

def all_days(v):
    """Counts with one volume per place, year, month and quantity: where a source gives the mean of all days and that of the working days, the one of all days."""
    w = v.period.astype(str).eq('mean of the working days of the year'); k = pd.MultiIndex.from_frame(v[['site_id', 'year', 'quantity']].astype({'site_id': object, 'quantity': object})); return v[~(w.values & k.isin(k[~w.values]))]

def usable(v):
    """all_days, and then without the values marked no or doubtful. In this order: a doubtful mean of all days is not replaced by the mean of the working days"""
    v = all_days(v); return v[~v.value_plausible.astype(object).isin(['no', 'doubtful'])]

def load(table, country=None, columns=None):
    c = [country] if country else [x for x in ('BE', 'NL', 'DE') if os.path.exists(f'{OUT}data/{table}/{x}.parquet')]
    return pd.concat([pd.read_parquet(f'{OUT}data/{table}/{x}.parquet', columns=columns) for x in c], ignore_index=True)

def label(v, cc):
    """The road numbers in a text as the field road_label writes them (A13; N80), or None."""
    from extract import road_labels
    return '; '.join(dict.fromkeys(road_labels(v, cc))) or None if isinstance(v, str) else None

def last_volume(cc):
    """The last year with a volume of traffic_per_year that is not marked as doubtful or wrong, one row per counting place. road: the number as on signs; labels: the number as road_label writes it."""
    v = pd.read_parquet(f'{OUT}data/traffic_per_year/{cc}.parquet', columns=['site_id', 'year', 'road', 'vehicles_per_day', 'heavy_per_day', 'heavy_plausible', 'directions', 'value_plausible', 'vehicles_per_day_both', 'lon', 'lat', 'source_id'])
    v = v[~v.value_plausible.astype(object).isin(['no', 'doubtful']) & v.vehicles_per_day.notna()].sort_values(['site_id', 'year']).drop_duplicates('site_id', keep='last').astype({'site_id': str, 'road': object, 'directions': object}).set_index('site_id')
    m = {x: label(x, cc) for x in v.road.dropna().unique()}; v['labels'] = v.road.map(m); v['road'] = v.road if cc == 'NL' else v.labels; v['heavy_per_day'] = v.heavy_per_day.where(~v.heavy_plausible.astype(object).isin(['no', 'doubtful'])); return v

LOOK = r'(?i)inspecti|inspekti|opmeting|opmeten|reinig|kuisen|sondering|boringen|onderzoek'; DO = r'(?i)herstel|renov|vernieuw|vervang|onderhoud|plaats|aanleg|bouw|schilder|beton|asfalt|structur|verwijder|installa|asbest|aanpass|instandhoud|rehabil|versterk|platform'
def inspection(w):
    """Works that look at a structure or clean it and do not change it: the class measurement or inspection or the class cleaning of the source, or another class whose description names only an inspection, a measurement or a cleaning."""
    t = w.description.astype(object).fillna(''); return w.action.astype(object).isin(['measurement or inspection', 'cleaning']) | w.kind.astype(object).fillna('').str.contains('structure') & t.str.contains(LOOK) & ~t.str.contains(DO)
