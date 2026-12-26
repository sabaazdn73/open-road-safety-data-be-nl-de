# Fields of the works that come from other files: local time, municipality, street, road segment, a check of the kilometres, and how a record of GIPOD relates to the periods of AWV.
# Reads the table works, adds the fields behind the others and writes it again; it can run twice. Usage: python add_works.py (after works.py, gipod.py and add_roads.py)
from common import *
import datetime as dt, pyogrio
from zoneinfo import ZoneInfo
from pyproj import Transformer
from register import segments
ADD = RAW + 'added_2026_12/'; NEWF = ['start_local', 'end_local', 'municipality', 'street', 'street_share', 'segment_id', 'segment_distance_m', 'road_by_place', 'km_matches_posts', 'period_relation', 'awv_work_id', 'period_doubtful']
ZONE = ZoneInfo('Europe/Brussels')                                    # the same clock as Amsterdam
def local(s, utc):
    m = {v: dt.datetime.fromisoformat(v).replace(tzinfo=dt.timezone.utc).astimezone(ZONE).strftime('%Y-%m-%d %H:%M') for v in s[utc].dropna().unique()}; return s.where(~utc, s.map(m))
def number(c): return None if not isinstance(c, str) else c[:5] if re.fullmatch(r'[A-Z]\d{7}', c) else c[:-1]      # the road of a road code: N0800001 is N0800, R1a2 is R1a
read = lambda cc, k: pd.read_parquet(f'{OUT}data/works/{cc}.parquet', columns=k)
# 1. Belgium ------------------------------------------------------------------------------------------------------
w = read('BE', ['work_id', 'source_id', 'site_key', 'start', 'end', 'lon', 'lat', 'road_code', 'km_from', 'km_to']); w['source_id'] = w.source_id.astype(str); gi, aw = w.source_id.eq('gipod'), w.source_id.eq('awv_works'); n = pd.DataFrame(index=w.index)
for k in ('start', 'end'): w[k] = w[k].astype(object).where(w[k].notna(), None); n[k + '_local'] = local(w[k], gi)
# Records of GIPOD that stand under a site of AWV: the period of the site that differs least from theirs, in local time
g, a = (pd.DataFrame(dict(work_id=w.work_id, site_key=w.site_key, s=pd.to_datetime(n.start_local.where(n.start_local.str[:4] < '2262'), errors='coerce'), e=pd.to_datetime(n.end_local.where(n.end_local.str[:4] < '2262'), errors='coerce')))[k] for k in (gi & w.site_key.str.startswith('AWV-'), aw))
m = g.reset_index().merge(a[a.s.notna() & a.e.notna()], on='site_key', suffixes=('', '_a')); mi = lambda x: x.dt.total_seconds() / 60
m['diff'] = mi((m.s - m.s_a).abs()) + mi((m.e - m.e_a).abs()); m['over'] = mi(np.minimum(m.e, m.e_a) - np.maximum(m.s, m.s_a)).clip(lower=0); m['less'] = -m.over
near = m.sort_values(['diff', 'less', 'work_id_a']).drop_duplicates('index').set_index('index'); most = m.sort_values(['less', 'diff', 'work_id_a']).drop_duplicates('index').set_index('index').reindex(near.index)
n['period_relation'] = pd.Series(np.select([near['diff'].eq(0), near['diff'].le(120), most.over.gt(0), near['diff'].notna()], ['same period', 'same period within 2 hours', 'overlaps', 'no overlap'], 'no dates'), near.index); n.loc[g.index[~g.index.isin(near.index)], 'period_relation'] = 'no dates'
n['awv_work_id'] = near.work_id_a.where(near['diff'].le(120), most.work_id_a.where(most.over.gt(0))); print(n.period_relation.value_counts().to_dict(), 'with a period of AWV', int(n.awv_work_id.notna().sum())); del m, near, most, g, a
# Municipality: the outline of GRB in which the point lies (Flanders)
T = Transformer.from_crs(WGS, L72, always_xy=True); x, y = T.transform(w.lon.astype(float).values, w.lat.astype(float).values); F = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json'))['municipalities']['features']
i, j = shapely.STRtree(shapely.points(x, y)).query(np.array([shapely.geometry.shape(f['geometry']) for f in F]), predicate='contains')[::-1]; v = np.full(len(w), None, object); v[i] = np.array([f['properties']['NAAM'] for f in F], object)[j]; n['municipality'] = v; del F
# Kilometres of AWV against the posts of today: the nearest post within 150 m of the first code of a main carriageway, or else of the first code, must lie between km_from and km_to, with 1 km to spare
s = open(ADD + 'awv_speed_cycle_refs_2026-12-24.json').read(); p = pd.DataFrame(json.JSONDecoder().raw_decode(s, s.index('[', s.index('"refs"')))[0], columns=['road', 'km', 'x', 'y']); del s
q = w[aw & w.km_from.notna() & w.lon.notna()]; c = q.road_code.str.split(';').map(lambda v: next((k for k in v if k[5:7] == '00'), v[0])); p.loc[(p.road == 'A0140002') & (p.km == 472), 'km'] = 47.2; ok = pd.Series(np.full(len(w), None, object)); P = {k: v for k, v in p.groupby('road')}
for r, ix in c.groupby(c).groups.items():
    if r not in P: continue
    z = P[r]; b, d = shapely.STRtree(shapely.points(z.x, z.y)).query_nearest(shapely.points(x[ix], y[ix]), max_distance=150, return_distance=True, all_matches=False); u = ix[b[0]]; km = z.km.values[b[1]]; ok[u] = np.where((km >= w.km_from[u] - 1) & (km <= w.km_to[u] + 1), 'yes', 'no')
n['km_matches_posts'] = ok.values; print(n.km_matches_posts.value_counts().to_dict()); del P, p, q
# Street and road segment of GIPOD: the segments of the Wegenregister that lie in the outline and 5 m around it. The street with the greatest length there, and its longest segment; without one, the nearest segment within 20 m
I, N, G = [], [], []
for i_, c_, o in segments():
    if o['wegsegmentstatus'] == 'in gebruik' and not o['morfologischeWegklasse'].startswith(('wandel', 'aardeweg')): I.append(i_); N.append(o['linkerstraatnaam'] or o['rechterstraatnaam'] or None); G.append(shapely.linestrings(np.array(c_)))
I = np.array(I); N = np.array(N, object); G = np.array(G); tree = shapely.STRtree(G); r = pd.read_parquet(OUT + 'data/road_segments/BE.parquet', columns=['segment_id', 'road']); r = r[r.segment_id.str.startswith('BE-F')]; road = dict(zip(r.segment_id.str[4:].astype(int), r.road.map(number))); nr = np.array([road.get(k) for k in I], object); known = np.isin(I, list(road)); fac = pd.factorize(pd.Series(N).fillna('-' + pd.Series(I).astype(str)))[0]
print('segments', len(G), 'with a street', int(pd.notna(N).sum()), 'in road_segments', int(known.sum())); seg = np.full(len(w), -1); share = np.full(len(w), np.nan); dist = np.full(len(w), np.nan); row = 0
for b in pq.ParquetFile(OUT + 'data/works/BE.parquet').iter_batches(columns=['wkt'], batch_size=25000):
    t = b.column(0).to_pandas().values; k = np.arange(row, row + len(t)); row += len(t); h = gi.values[k] & np.isfinite(x[k])
    if not h.any(): continue
    k, t = k[h], t[h]; o = shapely.points(x[k], y[k]); f = pd.notna(t); q = shapely.transform(shapely.from_wkt(t[f]), lambda c_: np.column_stack(T.transform(c_[:, 0], c_[:, 1]))); bad = ~shapely.is_valid(q); q[bad] = shapely.make_valid(q[bad]); o[f] = q
    u = shapely.buffer(o, 5); e, j = tree.query(u, predicate='intersects'); L = shapely.length(shapely.intersection(G[j], u[e])); d = pd.DataFrame(dict(e=e, j=j, L=L, s=fac[j])); d = d[d.L > 0]
    d['S'] = d.groupby(['e', 's']).L.transform('sum'); d['A'] = d.groupby('e').L.transform('sum'); d = d.sort_values(['e', 'S', 's', 'L', 'j'], ascending=[True, False, True, False, True]).drop_duplicates('e'); seg[k[d.e]] = d.j.values; share[k[d.e]] = (d.S / d.A).round(2).values; dist[k[d.e]] = 0
    m = np.setdiff1d(np.arange(len(k)), d.e.values); e, j, z = nearest(tree, o[m], 20, I); seg[k[m[e]]] = j; dist[k[m[e]]] = np.maximum(z, .1).round(1)
h = seg >= 0; pick = lambda a, c_=None: [None if not q else a[z] for q, z in zip(h if c_ is None else h & c_[seg], seg)]
n['street'] = pick(N); n['street_share'] = share; n['segment_id'] = pick(np.array(['BE-F%d' % z for z in I], object), known); n['segment_distance_m'] = dist; n['road_by_place'] = pick(nr)
n['period_doubtful'] = period_doubtful(w.start, w.end); del w, G, tree, N, I, road; extend('works', 'BE', n[NEWF], NEWF); del n
# 2. Netherlands: the nearest segment of the national road database within 20 m, without cycle paths and footpaths ------------------------------------
w = read('NL', ['work_id', 'start', 'end', 'lon', 'lat']); n = pd.DataFrame(index=w.index)
for k in ('start', 'end'): w[k] = w[k].astype(object).where(w[k].notna(), None); n[k + '_local'] = local(w[k], w.start.notna() | True)
ok = np.flatnonzero(w.lon.notna()); x, y = Transformer.from_crs(WGS, RD, always_xy=True).transform(w.lon.values[ok], w.lat.values[ok]); o = shapely.points(x, y); box = shapely.STRtree(shapely.buffer(o, 20)); K = []; f = ADD + 'wkd/Snelheden.gpkg'
for i in range(0, pyogrio.read_info(f)['features'], 200000):
    z = pyogrio.read_dataframe(f, columns=['WVK_ID', 'WEGNUMMER', 'STT_NAAM', 'GME_NAAM', 'BST_CODE'], skip_features=i, max_features=200000); z['geometry'] = shapely.force_2d(z.geometry.values); K.append(z.iloc[np.unique(box.query(z.geometry.values, predicate='intersects')[0])])
z = pd.concat(K, ignore_index=True); z = z[~z.BST_CODE.isin(['VP', 'FP'])].reset_index(drop=True); e, j, d = nearest(shapely.STRtree(np.asarray(z.geometry.values)), o, 20, z.WVK_ID.values); u = ok[e]
for k, v in dict(municipality=z.GME_NAAM, street=z.STT_NAAM, segment_id='NL-' + z.WVK_ID.astype(str), road_by_place=z.WEGNUMMER).items(): c = np.full(len(w), None, object); c[u] = v.where(v.notna() & v.ne(''), None).values[j]; n[k] = c
n['segment_distance_m'] = np.nan; n.loc[u, 'segment_distance_m'] = d.round(1); n['street_share'] = np.nan; n[['km_matches_posts', 'period_relation', 'awv_work_id']] = None; n['period_doubtful'] = period_doubtful(w.start, w.end)
extend('works', 'NL', n[NEWF], NEWF); extend('works', 'DE', pd.DataFrame({k: pd.Series([], dtype=float if k in ('street_share', 'segment_distance_m') else object) for k in NEWF}), NEWF)
