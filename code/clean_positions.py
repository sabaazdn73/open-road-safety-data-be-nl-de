# Removes coordinates that cannot be right: a works record or a works site of a country whose point lies in no region of that country
# (more than 6 km outside its borders or off its coast, see nuts3() in common.py). The record stays; lon, lat, wkt and the fields taken from the place become empty.
# Runs after the clusters are built, so that the codes of the works sites do not change. Usage: python clean_positions.py
from common import *
def clean(path, cols):
    if not os.path.exists(path): return
    sch = pq.read_schema(path); d = pd.read_parquet(path); m = d.lon.notna() & d.nuts3.isna()
    if not m.any(): print(path[len(OUT):], 'coordinates removed: 0'); return
    for k in cols:
        if k in d: d[k] = d[k].where(~m)
    pq.write_table(pa.Table.from_pandas(d, schema=sch, preserve_index=False), path, compression='zstd', row_group_size=50000)
    print(path[len(OUT):], 'coordinates removed:', int(m.sum()), 'of', len(d), flush=True)
for c in ('BE', 'NL', 'DE'): clean(f'{OUT}data/works/{c}.parquet', ('lon', 'lat', 'wkt', 'municipality', 'street', 'street_share', 'segment_id', 'segment_distance_m', 'road_by_place'))
clean(OUT + 'clusters/works_sites_BE.parquet', ('lon', 'lat'))
