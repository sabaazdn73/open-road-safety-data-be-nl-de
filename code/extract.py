#!/usr/bin/env python
"""Take the data of any place out of the dataset.

Examples
  python extract.py --region BE211 --out antwerp                    all tables of one region, by its NUTS code of any level: BE211 (arrondissement), BE22 (province), BE2 (Flanders), NL (country)
  python extract.py --region Hasselt --out hasselt                  or by its name. A name of several regions, such as Limburg, is answered with the list of their codes
  python extract.py --find limburg                                  list the regions whose name holds a word. Codes and names: data/regions.csv and data/region_groups.csv
  python extract.py --near 4.4025 51.2194 --km 2 --out point        everything within 2 km of a point (longitude latitude)
  python extract.py --bbox 4.3 51.15 4.5 51.3 --out box             everything in a rectangle
  python extract.py --bridge BR-BE-000181 --out one_bridge          every record of one bridge cluster, with the rule and the distance of each relation
  python extract.py --road N0020 --out n2                           works, crashes, counts and surface of one road number
Options: --tables crashes works    only these tables        --format csv | parquet | gpkg
Needs pandas and pyarrow. gpkg also needs geopandas.
"""
import argparse, os, re, sys, glob, unicodedata
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = ['bridges', 'works', 'crashes', 'count_sites', 'counts', 'counts_hourly', 'limit_signs', 'dangerous_points', 'safety_measures', 'pavement_surface', 'detours', 'links', 'bridge_closures', 'pavement_works', 'road_segments', 'transport_routes', 'cycle_paths', 'cycle_path_condition', 'road_features', 'structures', 'reference_points', 'section_volumes', 'bridge_condition']
KEY = dict(bridges='bridge_id', works='work_id', crashes='crash_id', count_sites='site_id', limit_signs='sign_id', dangerous_points='point_id', safety_measures='measure_id', pavement_surface='surface_id', detours='detour_id', links='link_id', bridge_closures='closure_id', pavement_works='pavement_work_id', road_segments='segment_id', transport_routes='route_id', cycle_paths='path_id', cycle_path_condition='section_id', road_features='feature_id', structures='structure_id', reference_points='point_id', section_volumes='volume_id', bridge_condition='condition_id')
def read(table, cc, filters=None): return pd.read_parquet(f'{HERE}/data/{table}/{cc}.parquet', filters=filters)
def km(lon, lat, x, y): return 111.32 * np.hypot((lon - x) * np.cos(np.radians(y)), lat - y)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if not unicodedata.combining(c)).strip()
def plain(s): return re.sub(r'(^|/)\s*(arr\. |prov\. )(de )?', r'\1', re.sub(r' \((be|nl|de)\)$', '', norm(s)))
def region_table():
    """Every region of every level: code, level, country, name and the words by which it is found."""
    r = pd.read_csv(f'{HERE}/data/regions.csv', dtype=str); g = pd.read_csv(f'{HERE}/data/region_groups.csv', dtype=str).fillna('')
    t = pd.concat([pd.DataFrame(dict(code=g.code, level=g.level.astype(int), country=g.country, name=g.name, words=g.search_words)), pd.DataFrame(dict(code=r.nuts3, level=3, country=r.country, name=r.region, words=''))], ignore_index=True)
    t['keys'] = [sorted({plain(n)} | set(plain(n).split('/')) | {norm(w) for w in ws.split(';') if w.strip()}) for n, ws in zip(t.name, t.words)]; return t, sorted(r.nuts3)
def regions_of(words):
    """NUTS 3 codes for codes of any level (BE, BE2, BE22, BE224) or names (Hasselt, Flanders, Zuid-Limburg)."""
    t, n3 = region_table(); codes = set(t.code); out = []
    for w in words:
        if w.upper() in codes: c = w.upper()
        else:
            h = t[[norm(w) in k for k in t['keys']]]
            if len(h) > 1 and len({tuple(x for x in n3 if x.startswith(c)) for c in h.code}) == 1: h = h.sort_values('level').head(1)   # one area with a code on several levels, such as Berlin
            if len(h) != 1: sys.exit((f'"{w}" is the name of {len(h)} regions. Give the code:\n' + h[['code', 'level', 'country', 'name']].to_string(index=False)) if len(h) else f'No region is called "{w}". Try: python extract.py --find {w}')
            c = h.code.iloc[0]
        out += [x for x in n3 if x.startswith(c)]
    return sorted(set(out))
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--region', nargs='+'); g.add_argument('--find'); g.add_argument('--country'); g.add_argument('--near', nargs=2, type=float); g.add_argument('--bbox', nargs=4, type=float); g.add_argument('--bridge'); g.add_argument('--road')
    p.add_argument('--km', type=float, default=1); p.add_argument('--tables', nargs='+', choices=TABLES); p.add_argument('--format', default='csv', choices=['csv', 'parquet', 'gpkg']); p.add_argument('--out'); a = p.parse_args()
    if a.find:
        t, _ = region_table(); q = norm(a.find); h = t[[any(q in k for k in ks) for ks in t['keys']]].sort_values(['level', 'code']); print(h[['code', 'level', 'country', 'name']].to_string(index=False) if len(h) else 'No region found'); return
    if not a.out: p.error('--out is needed')
    if a.region: a.region = regions_of(a.region)
    os.makedirs(a.out, exist_ok=True); out = {}; want = a.tables or TABLES
    if a.bridge:
        cc = a.bridge.split('-')[1]; h = pd.read_parquet(f'{HERE}/clusters/bridges_{cc}.parquet'); h = h[h.cluster_id == a.bridge]
        if h.empty: sys.exit('No bridge cluster ' + a.bridge)
        m = pd.read_parquet(f'{HERE}/clusters/bridge_members_{cc}.parquet', filters=[('cluster_id', '==', a.bridge)]); out['bridge'], out['members'] = h.T.reset_index().set_axis(['field', 'value'], axis=1).astype(str), m
        for t, q in m.groupby('table', observed=True):
            ids = q.drop_duplicates('record_id').set_index('record_id'); d = read(t, cc, None if t == 'links' else [(KEY[t], 'in', list(ids.index))]); k = d[KEY[t]].astype(str); d = d[k.isin(ids.index)].copy(); d.insert(0, 'distance_to_bridge_m', k[k.isin(ids.index)].map(ids.distance_m).values); out[t] = d.sort_values('distance_to_bridge_m')
        if cc == 'BE' and os.path.exists(f'{HERE}/data/bridge_condition/BE.parquet'): d = read('bridge_condition', cc); d = d[d.cluster_id == a.bridge]; out.update({'bridge_condition': d} if len(d) else {})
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
                if a.road and t == 'bridge_condition' and re.fullmatch(r'[ABNRT]\d{3}0', a.road): d = read(t, cc); L.append(d[(d.road_above == a.road[:4]) | (d.road_below == a.road[:4])]); continue      # the lists of the parliament write N080 for the N80
                if a.road:
                    if 'road' in col: d = read(t, cc); r_ = d.road.astype(str); L.append(d[(r_ == a.road) | (r_.str.fullmatch(re.escape(a.road) + r'\d{3}') if re.fullmatch(r'[A-Z]\d{4}', a.road) else False)])      # the register of Flanders adds three digits for the direction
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
    c = pd.read_csv(f'{HERE}/CATALOGUE.csv'); crash = {'BE': 'statbel_crashes', 'NL': 'bron', 'DE': 'unfallatlas'}; used |= {crash[x[:2]] for x in out['crashes'].crash_id.astype(str).str[:2].unique()} if 'crashes' in out else set(); used |= {'nilu_adt'} if 'links' in out else set(); used |= {'nuts'} | ({'wegenregister'} if any(t in out and (out[t].country == 'BE').any() for t in ('bridges', 'road_segments')) else set())
    c[c.source_id.isin(used)][['source_id', 'title', 'holder', 'period', 'licence', 'address']].to_csv(f'{a.out}/sources.csv', index=False); print('sources.csv lists the holders and licences to cite')
if __name__ == '__main__': main()
