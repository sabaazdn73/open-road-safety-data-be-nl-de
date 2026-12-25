# Shared helpers. All tables use the same key columns: country, nuts3, municipality, lon, lat.
import os, sys, json, re, gzip, zipfile, glob
import numpy as np, pandas as pd, geopandas as gpd, shapely
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.dirname(HERE)).rstrip('/') + '/'                 # the folder of the dataset
RAW = os.environ.get('RAW', OUT + 'raw').rstrip('/') + '/'                               # the folder of the source files, see SOURCE_FILES.md
# Sources that are read only when their files are there and they are not named here. The release leaves them out: their terms do not permit redistribution or do not state it.
EXCLUDE = set(filter(None, os.environ.get('EXCLUDE', 'wallonia_bdoa,autobahn_api,straatvinken').replace(' ', '').split(',')))
def use(source_id): return source_id not in EXCLUDE
NEW = RAW + 'raw_be_nl_de/'
L72, WGS, RD, UTM, LAEA = 'EPSG:31370', 'EPSG:4326', 'EPSG:28992', 'EPSG:25832', 'EPSG:3035'
METRIC = {'BE': L72, 'NL': RD, 'DE': UTM}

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

def in_network(s):
    """The counting places that stand for a road where they lie. Left out: the sections of INWEVA that ended before the newest year (the national roads were renumbered and cut anew, so an old section lies on a newer one); in Belgium the interchanges, the on and off ramps and the posts for a part of the lanes, and the posts of awv_telposten that are a loop of awv_loops."""
    i = s.source_id.astype(str).eq('rws_inweva'); s = s[~(i & s.last_year.lt(s.last_year[i].max()))]
    if 'road_part' in s: s = s[~s.road_part.isin(['interchange', 'on or off ramp', 'ramp or link road', 'lanes at a junction']) & ~(s.source_id.astype(str).eq('awv_telposten') & s.same_counter_as.notna())]
    return s

def load(table, country=None, columns=None):
    c = [country] if country else [x for x in ('BE', 'NL', 'DE') if os.path.exists(f'{OUT}data/{table}/{x}.parquet')]
    return pd.concat([pd.read_parquet(f'{OUT}data/{table}/{x}.parquet', columns=columns) for x in c], ignore_index=True)
