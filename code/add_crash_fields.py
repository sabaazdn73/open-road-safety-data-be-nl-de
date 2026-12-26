# Fields of the crash table that make it easier to compare the three countries and to find a crash on its road. Reads the published table and the source files; the rows and their order stay.
# Usage: python add_crash_fields.py [BE NL DE]      (after crashes.py, network.py and add_reference_points.py)
#   injury_crash       1 for a crash with an injured or killed person, 0 for damage only
#   lorry, van         BE: codes 04 and 05 (Vrachtwagen, Lichte vrachtauto); NL: Vrachtauto, Trekker, Trekker met oplegger, and Bestelauto; DE: IstGkfz, no field for vans
#   other_road_user    a road user that has no field of its own: bus, tram, tractor, mobility scooter, other. DE: IstSonstige, in 2017 also the goods vehicles
#   surface_state      dry, wet, ice or snow. Empty where the source says nothing, unknown, or only clean or dirty
#   road_layout        NL: straight, bend, roundabout, junction with 3 or 4 arms, slip road (WSE_ID)
#   road_km            BE: kilometre of the road by the posts of reference_points; NL: hectometre post of the source
# The road segment of a crash is not a field here: a join on the segment number of the Netherlands alone finds more segments for later years and makes a false trend. See the table crash_segments
# Belgium: road and road_manager_kind are filled for Wallonia too, by the rule that crashes.py uses for Flanders (nearest axis of a regional road or motorway within 30 m)
from common import *
from pyproj import Transformer
ORDER = ['injury_crash', 'lorry', 'van', 'other_road_user', 'surface_state', 'road_layout', 'road_km']
i8 = lambda b: pd.Series(np.asarray(b)).astype('Int8'); none8 = lambda n: pd.array([pd.NA] * n, dtype='Int8')
def finish(cc, d, t):
    for k in ORDER:
        if k not in d: d[k] = none8(len(d)) if k in ORDER[:4] else np.nan if k == 'road_km' else None
    print(cc, {k: int(d[k].sum()) for k in ORDER[:4]}); g = t.goods_vehicle.astype('Int8').to_numpy('float32', na_value=-1); x = d[['lorry', 'van']].max(axis=1).astype('Int8').to_numpy('float32', na_value=-1) if cc != 'DE' else d.lorry.to_numpy('float32', na_value=-1)
    assert (g == x).all(), 'lorry and van do not add up to goods_vehicle'; extend('crashes', cc, d[[k for k in d if k not in ORDER] + ORDER], ORDER)

def be():
    t = pd.read_parquet(OUT + 'data/crashes/BE.parquet', columns=['crash_id', 'nuts3', 'road', 'road_manager_kind', 'lon', 'lat', 'location_level', 'road_users_known', 'goods_vehicle', 'year'])
    s = pd.read_csv(RAW + 'statbel_crashes_geolocated/unzipped/opendata_map_2017-2025.txt', sep='|', dtype=str, keep_default_na=False, usecols=['DT_YEAR_COLLISION', 'CD_ROAD_USR_TYPE1', 'CD_ROAD_USR_TYPE2', 'CD_ROAD_CONDITION'], encoding='utf-8-sig')
    assert len(s) == len(t); s = s.iloc[t.crash_id.str[2:].astype(int).values - 1].reset_index(drop=True); assert (s.DT_YEAR_COLLISION.astype(int).values == t.year.values).all()      # crash_id is the number of the row of the source
    ok = t.road_users_known.astype(str).ne('none'); has = lambda *k: i8(s.CD_ROAD_USR_TYPE1.isin(k) | s.CD_ROAD_USR_TYPE2.isin(k)).where(ok); w = s.CD_ROAD_CONDITION.map(lambda v: 'ice or snow' if '3' in v else 'wet' if '2' in v else 'dry' if '1' in v else None)
    x, y = Transformer.from_crs(WGS, L72, always_xy=True).transform(t.lon.values, t.lat.values); own = t.road.astype(object).str.match(r'[A-Z]\d{4}$').fillna(False).astype(bool); road = t.road.astype(object).where(own, None); man = t.road_manager_kind.astype(object).where(own, None); km = np.full(len(t), np.nan)      # the numbers of Flanders have five characters; those of Wallonia are made again
    r = pd.read_parquet(OUT + 'data/reference_points/BE.parquet', columns=['road', 'km', 'lon', 'lat', 'source_id']); r['road'] = r.road.astype(str); r['x'], r['y'] = Transformer.from_crs(WGS, L72, always_xy=True).transform(r.lon.values, r.lat.values)
    main = lambda g: g[g.road.str[5:7] == '00'] if (g.road.str[5:7] == '00').any() else g      # ramps and link roads have a scale of their own that starts at 0: their posts are used only where the road has no other
    P = {k: main(g[g.km < 300]) for k, g in r[r.source_id.astype(str) == 'awv_reference_points'].groupby(r.road.str[:5])}
    for k, g in road[own].groupby(road[own]):      # Flanders: the nearest post of the road, one per 100 m, at most 60 m away
        if k in P: d, i = nearest_post(P[k], x[g.index], y[g.index]); km[g.index] = np.where(d <= 60, P[k].km.values[i], np.nan)
    W = json.load(open(RAW + 'added_2026_12/wallonia_network_2026-12-24.json'))['layers']; N, G = [], []
    for n in ('4', '5', '6'):      # motorways, ring roads, regional roads. One road is one line of up to 170 km: it is cut into its straight pieces, or the search is slow
        for q in W['RES_ROUTIER_REGIONAL/' + n]:
            for l in q['g']['l']: l = np.asarray(l, float)[:, :2]; G.append(np.stack([l[:-1], l[1:]], 1)); N += [q['p']['NUMERO_ROUTE'].strip()] * (len(l) - 1)
    del W; G, N = shapely.linestrings(np.concatenate(G)), np.array(N); k = np.flatnonzero(t.nuts3.astype(str).str.startswith('BE3').values & (t.location_level.astype(str) == 'coordinates').values & ~own.values)
    (i, j), d = shapely.STRtree(G).query_nearest(shapely.points(x[k], y[k]), max_distance=30, return_distance=True, all_matches=True); z = pd.DataFrame(dict(i=k[i], r=N[j], d=d.round(2))).sort_values(['i', 'd', 'r']).drop_duplicates('i').set_index('i').r
    main = lambda v: re.sub(r'^([A-Z])(\d{3})\d{3}$', lambda m: m[1] + str(int(m[2])), v).split('_')[0]      # A015192 is a branch of the A15, N90_J1 a junction lane of the N90
    road.loc[z.index] = z.map(main); man.loc[z.index] = 'region'; P = {k: g for k, g in r[r.source_id.astype(str) == 'wallonia_network'].groupby('road')}
    for k, g in z.groupby(z):      # Wallonia: posts one kilometre apart, so the place between the two nearest posts of the axis
        if k not in P: continue
        p = P[k]; g = g.index.values; d = np.hypot(x[g][:, None] - p.x.values, y[g][:, None] - p.y.values); a = d.argmin(1); d1 = d[np.arange(len(g)), a]; e = np.where(np.abs(p.km.values - p.km.values[a][:, None]) > 1.6, np.inf, d); e[np.arange(len(g)), a] = np.inf
        b = e.argmin(1); d2 = e[np.arange(len(g)), b]; ka, kb, f = p.km.values[a], p.km.values[b], np.isfinite(d2); km[g] = np.where(d1 > 1100, np.nan, np.where(f, ka + (kb - ka) * d1 / np.where(f, np.maximum(d1 + d2, .1), 1), ka))
    print('road number, before', int(t.road.notna().sum()), 'now', int(road.notna().sum()), 'kilometre', int(np.isfinite(km).sum()))
    finish('BE', pd.DataFrame(dict(road=road.values, road_manager_kind=man.values, injury_crash=i8(np.ones(len(t))), lorry=has('04'), van=has('05'), other_road_user=has('01', '02'), surface_state=w.values, road_km=np.round(km, 1))), t)

def nearest_post(p, x, y):
    """Distance and number of the nearest post."""
    (_, i), d = shapely.STRtree(shapely.points(p.x.values, p.y.values)).query_nearest(shapely.points(x, y), return_distance=True, all_matches=False); return d, i

def nl():
    t = pd.read_parquet(OUT + 'data/crashes/NL.parquet', columns=['crash_id', 'road_users_known', 'goods_vehicle', 'severity']); z = zipfile.ZipFile(NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); P = '01-01-2026_31-12-2025/Ongevallengegevens/'; S = dict(lorry=(21, 22, 23), van=(11,), other_road_user=(24, 41, 51, 65)); got = {k: [] for k in S}
    for q in pd.read_csv(z.open(P + 'partijen.txt'), usecols=['VKL_NUMMER', 'OTE_ID'], chunksize=400000):
        for k, v in S.items(): got[k].append(q.VKL_NUMMER[q.OTE_ID.isin(v)].astype('int64').values)
    id_ = t.crash_id.str[2:].astype('int64').values; ok = t.road_users_known.astype(str).ne('none'); d = {k: i8(np.isin(id_, np.concatenate(v))).where(ok) for k, v in got.items()}; del got
    lay = {'1': 'straight', '6': 'straight', '2': 'bend', '3': 'roundabout', '4': 'junction with 3 arms', '5': 'junction with 4 arms', '7': 'slip road', '8': 'slip road'}; L = []
    for q in pd.read_csv(z.open(P + 'ongevallen.txt'), usecols=['VKL_NUMMER', 'WSE_ID', 'WDK_ID', 'HECTOMETER'], dtype=str, keep_default_na=False, chunksize=200000):
        L.append(pd.DataFrame(dict(id=q.VKL_NUMMER.astype('int64'), wdk=pd.to_numeric(q.WDK_ID, errors='coerce').fillna(0).astype('int8'), wse=pd.to_numeric(q.WSE_ID, errors='coerce').fillna(0).astype('int8'), hm=pd.to_numeric(q.HECTOMETER, errors='coerce'))))
    q = pd.concat(L, ignore_index=True).set_index('id').reindex(id_); assert q.wdk.notna().all(); cat = lambda s, m: pd.Categorical(s.astype(int).astype(str).map(m))
    finish('NL', pd.DataFrame(dict(injury_crash=i8(t.severity.astype(str).ne('damage only').values), **d, surface_state=cat(q.wdk, {'1': 'dry', '2': 'wet', '3': 'ice or snow'}), road_layout=cat(q.wse, lay), road_km=(q.hm.values / 10).round(1))), t)

def de():
    t = pd.read_parquet(OUT + 'data/crashes/DE.parquet', columns=['crash_id', 'goods_vehicle', 'surface']); year, row = t.crash_id.str[2:6].astype(int).values, t.crash_id.str[6:].astype(int).values - 1; lorry, other = np.full(len(t), -1, 'int8'), np.zeros(len(t), 'int8')
    for f in sorted(glob.glob(NEW + 'de_unfallatlas/*.zip')):
        z = zipfile.ZipFile(f); n = [n for n in z.namelist() if re.search(r'LinRef|LR_BasisDLM', n)][0]; q = pd.read_csv(z.open(n), sep=';', dtype=str, keep_default_na=False, encoding='utf-8-sig', usecols=lambda k: k.strip() in ('UJAHR', 'IstGkfz', 'IstSonstig', 'IstSonstige')); q.columns = [k.strip() for k in q.columns]
        k = year == int(q.UJAHR.iloc[0]); assert k.sum() == len(q); other[k] = q[[c for c in q if c.startswith('IstSonstig')][0]].eq('1').values[row[k]]
        if 'IstGkfz' in q: lorry[k] = q.IstGkfz.eq('1').values[row[k]]
    finish('DE', pd.DataFrame(dict(injury_crash=i8(np.ones(len(t))), lorry=i8(lorry).where(lorry >= 0), other_road_user=i8(other), surface_state=t.surface.astype(str).astype('category').values)), t)

if __name__ == '__main__':
    for c in sys.argv[1:] or ['BE', 'NL', 'DE']: dict(BE=be, NL=nl, DE=de)[c]()
