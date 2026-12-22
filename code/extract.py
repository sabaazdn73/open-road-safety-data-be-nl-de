#!/usr/bin/env python
"""Take the data of any place out of the dataset.

Examples
  python extract.py --region BE211 --out antwerp                    all tables of one NUTS 3 region (codes in data/regions.csv)
  python extract.py --near 4.4025 51.2194 --km 2 --out point        everything within 2 km of a point (longitude latitude)
  python extract.py --bbox 4.3 51.15 4.5 51.3 --out box             everything in a rectangle
  python extract.py --bridge BR-BE-000181 --out one_bridge          every record of one bridge cluster, with the rule and the distance of each relation
  python extract.py --road N0020 --out n2                           works, crashes, counts and surface of one road number
Options: --tables crashes works    only these tables        --format csv | parquet | gpkg
Needs pandas and pyarrow. gpkg also needs geopandas.
"""
import argparse, os, sys, glob
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = ['bridges', 'works', 'crashes', 'count_sites', 'counts', 'counts_hourly', 'limit_signs', 'dangerous_points', 'safety_measures', 'pavement_surface', 'detours', 'links']
KEY = dict(bridges='bridge_id', works='work_id', crashes='crash_id', count_sites='site_id', limit_signs='sign_id', dangerous_points='point_id', safety_measures='measure_id', pavement_surface='surface_id', detours='detour_id', links='link_id')
def read(table, cc, filters=None): return pd.read_parquet(f'{HERE}/data/{table}/{cc}.parquet', filters=filters)
def km(lon, lat, x, y): return 111.32 * np.hypot((lon - x) * np.cos(np.radians(y)), lat - y)
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--region', nargs='+'); g.add_argument('--country'); g.add_argument('--near', nargs=2, type=float); g.add_argument('--bbox', nargs=4, type=float); g.add_argument('--bridge'); g.add_argument('--road')
    p.add_argument('--km', type=float, default=1); p.add_argument('--tables', nargs='+', choices=TABLES); p.add_argument('--format', default='csv', choices=['csv', 'parquet', 'gpkg']); p.add_argument('--out', required=True); a = p.parse_args()
    os.makedirs(a.out, exist_ok=True); out = {}; want = a.tables or TABLES
    if a.bridge:
        cc = a.bridge.split('-')[1]; h = pd.read_parquet(f'{HERE}/clusters/bridges_{cc}.parquet'); h = h[h.cluster_id == a.bridge]
        if h.empty: sys.exit('No bridge cluster ' + a.bridge)
        m = pd.read_parquet(f'{HERE}/clusters/bridge_members_{cc}.parquet', filters=[('cluster_id', '==', a.bridge)]); out['bridge'], out['members'] = h.T.reset_index().set_axis(['field', 'value'], axis=1).astype(str), m
        for t, q in m.groupby('table', observed=True):
            ids = q.drop_duplicates('record_id').set_index('record_id'); d = read(t, cc, None if t == 'links' else [(KEY[t], 'in', list(ids.index))]); k = d[KEY[t]].astype(str); d = d[k.isin(ids.index)].copy(); d.insert(0, 'distance_to_bridge_m', k[k.isin(ids.index)].map(ids.distance_m).values); out[t] = d.sort_values('distance_to_bridge_m')
        if 'count_sites' in out: out['counts'] = read('counts', cc, [('site_id', 'in', list(out['count_sites'].site_id))])
    else:
        ccs = [a.country] if a.country else sorted({r[:2] for r in a.region}) if a.region else ['BE', 'NL', 'DE']; flt = [('nuts3', 'in', a.region)] if a.region else None
        if a.near or a.bbox:                                            # first the regions that the place touches, then the exact test
            reg = pd.read_csv(f'{HERE}/data/regions.csv'); x0, y0, x1, y1 = a.bbox or (a.near[0] - a.km / 65, a.near[1] - a.km / 110, a.near[0] + a.km / 65, a.near[1] + a.km / 110)
            reg = reg[(reg.lon_max >= x0) & (reg.lon_min <= x1) & (reg.lat_max >= y0) & (reg.lat_min <= y1)]; ccs = sorted(set(reg.country) & set(ccs)); flt = [('nuts3', 'in', list(reg.nuts3))]
        for t in want:
            L = []
            for cc in ccs:
                f = f'{HERE}/data/{t}/{cc}.parquet'
                if not os.path.exists(f): continue
                col = pq.ParquetFile(f).schema_arrow.names
                if a.road:
                    if 'road' in col: d = read(t, cc); L.append(d[d.road.astype(str) == a.road])
                    continue
                if t in ('counts', 'counts_hourly') and (a.near or a.bbox or t == 'counts_hourly'): continue
                d = read(t, cc, flt if 'nuts3' in col else None)
                if 'lon' in col and a.near: d = d.assign(distance_km=km(d.lon.astype(float), d.lat.astype(float), *a.near).round(3)); d = d[d.distance_km <= a.km].sort_values('distance_km')
                elif 'lon' in col and a.bbox: d = d[d.lon.astype(float).between(x0, x1) & d.lat.astype(float).between(y0, y1)]
                L.append(d)
            if L and sum(map(len, L)): out[t] = pd.concat(L, ignore_index=True)
        if 'count_sites' in out:                                      # the values that belong to the chosen places
            for t in ('counts', 'counts_hourly'):
                if t in want and t not in out: L = [read(t, cc, [('site_id', 'in', list(out['count_sites'].site_id))]) for cc in ccs if os.path.exists(f'{HERE}/data/{t}/{cc}.parquet')]; d = pd.concat(L, ignore_index=True) if L else []; out.update({t: d} if len(d) else {})
    used = set()
    for t, d in out.items():
        if 'source_id' in d: used |= set(d.source_id.dropna().astype(str))
        if a.format == 'parquet': d.to_parquet(f'{a.out}/{t}.parquet', index=False)
        elif a.format == 'gpkg' and 'lon' in d and d.lon.notna().any(): import geopandas as gpd; gpd.GeoDataFrame(d.drop(columns='wkt', errors='ignore'), geometry=gpd.GeoSeries.from_wkt(d.wkt).where(d.wkt.notna(), gpd.points_from_xy(d.lon.astype(float), d.lat.astype(float))) if 'wkt' in d else gpd.points_from_xy(d.lon.astype(float), d.lat.astype(float)), crs=4326).to_file(f'{a.out}/extract.gpkg', layer=t)
        else: d.to_csv(f'{a.out}/{t}.csv', index=False)
        print(f'{t:18s}{len(d):>9,}')
    c = pd.read_csv(f'{HERE}/CATALOGUE.csv'); crash = {'BE': 'statbel_crashes', 'NL': 'bron', 'DE': 'unfallatlas'}; used |= {crash[x[:2]] for x in out['crashes'].crash_id.astype(str).str[:2].unique()} if 'crashes' in out else set(); used |= {'nilu_adt'} if 'links' in out else set(); used |= {'nuts'}
    c[c.source_id.isin(used)][['source_id', 'title', 'holder', 'period', 'licence', 'address']].to_csv(f'{a.out}/sources.csv', index=False); print('sources.csv lists the holders and licences to cite')
if __name__ == '__main__': main()
