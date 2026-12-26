# Modelled traffic of the table links against the counts, per country and class of road: compiled/modelled_traffic_against_counts.csv
# Usage: python modelled_against_counts.py (after counts.py, add_counts.py and network.py)
# The newest plausible volume per day of each counting place is set against the link of the model that lies at the place. A count of both directions is halved, so that every ratio is: value of the link / counted volume of ONE direction.
# Belgium and the Netherlands: nearest line within 25 m (places of the Verkeerscentrum, which are points in the outline of a motorway segment: nearest motorway or trunk road within 400 m).
# Germany: the lines are not at hand, so the nearest middle of a link of the class that belongs to the road number, within 300 m (A, B) or 100 m (L, K).
from common import *
K = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary']; m_ = lambda lon, lat, la: np.column_stack([lon * 111320 * np.cos(np.radians(la)), lat * 111230]); R = []
def newest(cc, q): v = load('counts', cc); v = all_days(v[v.quantity.astype(str).isin(q) & ~v.value_plausible.astype(object).isin(['no', 'doubtful'])]).sort_values(['site_id', 'year', 'month']).drop_duplicates('site_id', keep='last'); f = np.where(v.directions.astype(str) == 'both', 2, 1); return pd.Series(v.value.values / f, index=v.site_id.values)
HV = ['heavy vehicles per day', 'vehicles longer than 6.9 m per day', 'vehicles longer than 5.6 m per day']
for cc, la in (('BE', 50.8), ('NL', 52.2), ('DE', 51.0)):
    s = in_network(load('count_sites', cc)).copy(); s['v'], s['h'] = s.site_id.map(newest(cc, ['motor vehicles per day'])), s.site_id.map(newest(cc, HV)); s = s[s.v > 50].reset_index(drop=True); P = shapely.points(m_(s.lon.values, s.lat.values, la))
    if cc == 'DE':
        l = pd.read_parquet(OUT + 'data/links/DE.parquet', columns=['osm_category', 'light_per_day', 'heavy_per_day', 'lon', 'lat']); l = l[l.osm_category.isin(K)].reset_index(drop=True); G = shapely.points(m_(l.lon.values, l.lat.values, la)); let = s.road.fillna('').str[0]
        jobs = [(let == 'A', ['motorway'], 300), (let == 'B', ['trunk', 'primary'], 300), (let == 'L', ['primary', 'secondary'], 100), (let == 'K', ['secondary', 'tertiary'], 100)]
    else:
        f = pq.ParquetFile(RAW + 'nilu_adt_2026/' + {'BE': 'belgium', 'NL': 'netherlands'}[cc] + '.parquet'); A = []; import pyarrow.compute as pc
        for i in range(f.metadata.num_row_groups): t = f.read_row_group(i, columns=['category', 'LV_ADT', 'HV_ADT', 'geometry']); A.append(t.filter(pc.is_in(t['category'], value_set=pa.array(K))).to_pandas())
        l = pd.concat(A, ignore_index=True); l.columns = ['osm_category', 'light_per_day', 'heavy_per_day', 'g']; G = shapely.transform(shapely.from_wkb(l.g.values), lambda a: m_(a[:, 0], a[:, 1], la)); l = l.drop(columns='g'); vc = s.source_id.astype(str) == 'verkeerscentrum'; jobs = [(vc, ['motorway', 'trunk'], 400), (~vc, K, 25)]
    for sel, cl, lim in jobs:
        k, j = np.flatnonzero(sel), np.flatnonzero(l.osm_category.isin(cl))
        if not len(k): continue
        a, b = shapely.STRtree(G[j]).query_nearest(P[k], max_distance=lim, all_matches=False); q = s.iloc[k[a]].reset_index(drop=True); q[['cl', 'lv', 'hv']] = l.iloc[j[b]][['osm_category', 'light_per_day', 'heavy_per_day']].values; q['country'] = cc; R.append(q[['country', 'cl', 'lv', 'hv', 'v', 'h', 'source_id']])
r = pd.concat(R, ignore_index=True); r[['lv', 'hv']] = r[['lv', 'hv']].astype(float); r['r'] = (r.lv + r.hv) / r.v; r['rh'] = (r.hv / r.h).where(r.h > 0); r['sm'] = (r.hv / (r.lv + r.hv)).where(r.h > 0); r['sc'] = (r.h / r.v).where(r.h > 0); g = r.groupby(['country', 'cl'])
o = pd.DataFrame(dict(places=g.size(), median_ratio=g.r.median(), lower_quartile=g.r.quantile(.25), upper_quartile=g.r.quantile(.75), share_outside_factor_2=g.r.agg(lambda v: ((v > 2) | (v < .5)).mean()), places_with_heavy=g.rh.count(), median_ratio_heavy=g.rh.median(), heavy_share_model=g.sm.median(), heavy_share_counts=g.sc.median(), count_sources=g.source_id.agg(lambda v: '; '.join(sorted(set(v.astype(str))))))).round(2).reset_index().rename(columns={'cl': 'road_class'})
o['i'] = o.road_class.map(K.index); o = o[o.places >= 20].sort_values(['country', 'i']).drop(columns='i'); os.makedirs(OUT + 'compiled', exist_ok=True); o.to_csv(OUT + 'compiled/modelled_traffic_against_counts.csv', index=False); print(o.to_string(index=False))
