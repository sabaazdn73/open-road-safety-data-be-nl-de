# Road links with modelled traffic, and the link of each crash.
# Usage: python network.py BE|NL|DE
# A crash gets the nearest link within 30 m. The link table then holds the number of crashes per link, so that it can be used as a road graph with labels.
from common import *
import shutil, tempfile
cc = sys.argv[1]; src = RAW + 'nilu_adt_2026/' + {'BE': 'belgium', 'NL': 'netherlands', 'DE': 'germany'}[cc] + '.parquet'
TMP = tempfile.mkdtemp(); MAXD = 30
f = pq.ParquetFile(src)

# 1. links by tile of one degree
parts = {}
att = []
for i in range(f.metadata.num_row_groups):
    t = f.read_row_group(i); b = t['bbox'].combine_chunks()
    x0, y0, x1, y1 = (np.asarray(b.field(k)) for k in ('xmin', 'ymin', 'xmax', 'ymax'))
    q = t.drop_columns(['bbox', 'geometry']).to_pandas(); q['lon'] = np.round((x0 + x1) / 2, 6); q['lat'] = np.round((y0 + y1) / 2, 6); att.append(q)
    g = t['geometry'].combine_chunks(); ids = np.asarray(t['id'])
    e = .0006
    for tx in range(int(np.floor(x0.min() - e)), int(np.floor(x1.max() + e)) + 1):
        for ty in range(int(np.floor(y0.min() - e)), int(np.floor(y1.max() + e)) + 1):
            m = np.flatnonzero((x1 + e >= tx) & (x0 - e < tx + 1) & (y1 + e >= ty) & (y0 - e < ty + 1))
            if len(m):
                n = f'{TMP}/{tx}_{ty}_{i}.parquet'; pq.write_table(pa.table({'id': ids[m], 'g': g.take(pa.array(m))}), n); parts.setdefault((tx, ty), []).append(n)
    del t, b, g
links = pd.concat(att, ignore_index=True); del att
first = links.sort_values('id').groupby(['lon', 'lat', 'length', 'category'], sort=False).id.transform('first'); first = dict(zip(links.id[first.index[first != links.id.loc[first.index]]], first[first != links.id.loc[first.index]]))
k = links.sort_values('id').duplicated(['lon', 'lat', 'length', 'category']); print('double links dropped', int(k.sum())); links = links.drop(index=k.index[k]).reset_index(drop=True)   # same line twice in the source; crashes go to the lowest id
print('links', len(links), 'unique ids', links.id.nunique(), 'tiles', len(parts), flush=True)

# 2. nearest link of each crash
cr = pd.read_parquet(f'{OUT}data/crashes/{cc}.parquet', columns=['lon', 'lat', 'location_level', 'place_segment_length_m']); n = len(cr)
lid = np.full(n, -1, 'int64'); dist = np.full(n, np.nan, 'float32')
lon, lat = cr.lon.values, cr.lat.values; ok = np.isfinite(lon) & ~cr.location_level.astype(str).isin(['street', 'municipality']).values & ~(cr.place_segment_length_m > 200).fillna(False).values.astype(bool)      # a crash placed only on a street or a municipality gets no link, nor one on the middle of a segment longer than 200 m, whose place can be more than 100 m away
tx, ty = np.floor(lon), np.floor(lat)
for (a, b), files in sorted(parts.items()):
    k = np.flatnonzero(ok & (tx == a) & (ty == b))
    if not len(k): continue
    q = pa.concat_tables([pq.read_table(n_) for n_ in files]); ids = np.asarray(q['id']); geo = shapely.from_wkb(np.asarray(q['g'].combine_chunks().to_pylist(), object)); del q
    for h in range(4):                                       # bands of a quarter degree: scale of longitude stays within 0.4 percent
        s0 = b + h / 4; j = k[(lat[k] >= s0) & (lat[k] < s0 + .25)]
        if not len(j): continue
        bb = shapely.bounds(geo); sel = np.flatnonzero((bb[:, 3] >= s0 - .001) & (bb[:, 1] <= s0 + .251))
        sx, sy = 111320 * np.cos(np.radians(s0 + .125)), 111230.
        T = lambda c: c * [sx, sy]
        tree = shapely.STRtree(shapely.transform(geo[sel], T)); p = shapely.transform(shapely.points(lon[j], lat[j]), T)
        (ia, ib), dd = tree.query_nearest(p, max_distance=MAXD, return_distance=True, all_matches=True)
        z = pd.DataFrame(dict(a=ia, l=ids[sel[ib]], d=dd)).sort_values(['a', 'd', 'l']).drop_duplicates('a')      # equal distance: lowest id
        lid[j[z.a.values]] = z.l.values; dist[j[z.a.values]] = np.round(z.d.values, 1)
    del geo
shutil.rmtree(TMP)
lid = pd.Series(lid).replace(first).values if len(first) < 5000 else pd.Series(lid).map(lambda v: first.get(v, v)).values
print('crashes with a link', int((lid >= 0).sum()), 'of', n, flush=True)
full = pd.read_parquet(f'{OUT}data/crashes/{cc}.parquet'); full['link_id'] = pd.array(np.where(lid >= 0, lid, 0), 'Int64'); full.loc[lid < 0, 'link_id'] = pd.NA; full['link_distance_m'] = dist
end = ['road_users_known', 'obstacle', 'lighting', 'accident_type', 'place_segment_length_m', 'location_note', 'place_outside_municipality']; full = full[[k for k in full if k not in end] + end]      # fields of version 1.5.0 stay behind those of 1.4.0
pq.write_table(pa.Table.from_pandas(full, preserve_index=False), f'{OUT}data/crashes/{cc}.parquet', compression='zstd', row_group_size=50000)
s = full[lid >= 0]; sev = s.severity.astype(str)
c = pd.DataFrame(dict(id=s.link_id.astype('int64'), crashes_injury=(sev != 'damage only').astype('int32'), crashes_fatal=(sev == 'fatal').astype('int32'), crashes_damage_only=(sev == 'damage only').astype('int32'),
                      crashes_pedestrian_or_bicycle=((s.pedestrian.eq(1).fillna(False) | s.bicycle.eq(1).fillna(False)).astype(bool) & (sev != 'damage only')).astype('int32'))).groupby('id').sum()
del full, s
links = links.join(c, on='id')
for k in c.columns: links[k] = links[k].fillna(0).astype('int32')
if cc != 'NL': links['crashes_damage_only'] = pd.array([pd.NA] * len(links), dtype='Int32')      # the sources of Belgium and Germany hold no such crashes
links = links.rename(columns={'id': 'link_id', 'length': 'length_m', 'LV_ADT': 'light_per_day', 'HV_ADT': 'heavy_per_day', 'category': 'osm_category', 'maxspeed': 'speed_limit'})
for k in ('bridge', 'tunnel'): links[k] = links[k].map({'T': 'yes', 'F': 'no'}).astype('category')
links['osm_category'] = links.osm_category.astype('category'); links['country'] = cc; links['nuts3'] = nuts3(links.lon.values, links.lat.values, cc)
links['speed_limit'] = links.speed_limit.where(links.speed_limit > 0).astype('Int16')
if cc != 'DE': assert links.link_id.is_unique
save(links[['link_id', 'country', 'nuts3', 'osm_category', 'speed_limit', 'length_m', 'light_per_day', 'heavy_per_day', 'bridge', 'tunnel', 'crashes_injury', 'crashes_fatal', 'crashes_damage_only', 'crashes_pedestrian_or_bicycle', 'lon', 'lat']], 'links', cc)
print(links.groupby('bridge', observed=True).agg(n=('link_id', 'size'), km=('length_m', lambda v: v.sum() / 1000), crashes=('crashes_injury', 'sum')).round().to_string())
