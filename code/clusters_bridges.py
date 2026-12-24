# Clusters: all records of one bridge, from every table, under one key.
# Usage: python clusters_bridges.py BE|NL|DE
# Rules (metres): records of the same bridge 75, link on the bridge 40, works on structures 60, other works 40, limit signs 100, crashes 100, counting places 1,000 (three nearest),
# dangerous points and safety measures 200, surface layer 30. Every relation is stored with its rule and its distance, so that a user can apply a stricter one.
from common import *
from scipy.spatial import cKDTree
from pyproj import Transformer
cc = sys.argv[1]; CRS = METRIC[cc]; T = Transformer.from_crs(WGS, CRS, always_xy=True)
def xy(d): x, y = T.transform(d.lon.astype(float).values, d.lat.astype(float).values); return np.column_stack([x, y])
def get(t, cols=None):
    p = f'{OUT}data/{t}/{cc}.parquet'
    if not os.path.exists(p): return None
    d = pd.read_parquet(p, columns=cols); return d[np.isfinite(d.lon.astype(float)) & np.isfinite(d.lat.astype(float))].reset_index(drop=True)
b = get('bridges'); P = xy(b); n = len(b)

# 1. which records are the same bridge ---------------------------------------------------------------------------
key = np.where(b.group_key.notna(), b.group_key, b.bridge_id).astype(object); rel = np.where(b.group_key.notna() & (b.group_key != b.bridge_id), 'same identifier', 'own record').astype(object); dist = np.zeros(n)
def attach(src, anchor, maxd):
    s, a = np.flatnonzero((b.source_id == src) & (rel == 'own record')), np.flatnonzero(b.source_id.isin(anchor))
    if not len(s) or not len(a): return
    d, i = cKDTree(P[a]).query(P[s], distance_upper_bound=maxd); m = np.isfinite(d); key[s[m]] = key[a[i[m]]]; rel[s[m]] = 'nearest within %d m' % maxd; dist[s[m]] = d[m]; print(src, 'joined', int(m.sum()), 'of', len(s))
if cc == 'BE':
    attach('mow_movable_bridges', ['grb_knw'], 75); attach('mow_fixed_bridges', ['grb_knw'], 75); attach('vr_2021_condition', ['mow_fixed_bridges'], 5); attach('rws_fis_bridges', ['grb_knw', 'wallonia_bdoa'], 75)
if cc == 'DE': attach('rws_fis_bridges', ['bast_bridges'], 75)
if cc == 'NL':
    k = np.flatnonzero((b.source_id == 'rws_kerngis_structures') & b.name.notna())                    # parts of one structure with the same name, at most 60 m apart
    t = cKDTree(P[k]); par = {i: i for i in k}
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for i, j in t.query_pairs(60):
        i, j = k[i], k[j]
        if b.name[i] == b.name[j] and root(i) != root(j): par[max(root(i), root(j))] = min(root(i), root(j))
    for i in k:
        r = root(i)
        if r != i: key[i] = key[r]; rel[i] = 'same name within 60 m'; dist[i] = np.hypot(*(P[i] - P[r]))
    attach('rws_state_of_infrastructure', ['rws_kerngis_structures'], 100); attach('rws_fis_bridges', ['rws_kerngis_structures', 'rws_state_of_infrastructure'], 75); attach('rws_state_of_infrastructure', ['rws_fis_bridges'], 100)
# Parts with one identifier that lie far apart (a wrong place in the source, or a long structure with parts in a row) do not share one centre. They become separate clusters. The identifier stays in structure_number.
key0 = key.copy(); nsplit = 0
def comp(p, r):
    par = list(range(len(p)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in cKDTree(p).query_pairs(r): par[root(j)] = root(i)
    return pd.factorize(np.array([root(i) for i in range(len(p))]))[0]
for idx in pd.Series(np.arange(n)).groupby(pd.factorize(key)[0]).agg(list):
    if len(idx) < 2 or np.hypot(*(P[idx] - P[idx].mean(0)).T).max() <= 150: continue
    lab = comp(P[idx], 200)
    if lab.max() > 0:
        nsplit += 1
        for i_, l_ in zip(idx, lab):
            if l_ > 0: key[i_] = f'{key[i_]}#{l_ + 1}'
print('identifier groups split by distance', nsplit)
u = pd.factorize(key)[0]; first = pd.Series(np.arange(n)).groupby(u).first().values; m = u.max() + 1; split = pd.Series(key0).groupby(u).first().map(pd.Series(key).groupby(key0).nunique()).values > 1
cid = np.array([f'BR-{cc}-{i + 1:06d}' for i in range(m)]); C = np.column_stack([pd.Series(P[:, k]).groupby(u).mean().values for k in (0, 1)])
print('records', n, 'bridges', m, flush=True)
M = [pd.DataFrame(dict(c=u, theme='structure', table='bridges', record_id=b.bridge_id, relation=rel, distance_m=dist))]
def radius(d, idc, table, theme, r, knn=None, mask=None):
    if d is None or not len(d): return None
    if mask is not None: d = d[mask].reset_index(drop=True)
    if not len(d): return None
    t = cKDTree(xy(d))
    if knn: q, i = t.query(C, k=knn, distance_upper_bound=r); a, j = np.nonzero(np.isfinite(q)); i, q = i[a, j], q[a, j]
    else:
        h = t.query_ball_point(C, r); a = np.repeat(np.arange(m), [len(v) for v in h]); i = np.fromiter((x for v in h for x in v), dtype='int64', count=len(a)); q = np.hypot(*(C[a] - t.data[i]).T)
    M.append(pd.DataFrame(dict(c=a, theme=theme, table=table, record_id=d[idc].astype(str).values[i], relation=f'within {r} m' + (f', {knn} nearest' if knn else ''), distance_m=q))); return pd.DataFrame(dict(c=a, i=i, d=q)), d

# 2. modelled traffic on the bridge ------------------------------------------------------------------------------
l = pd.read_parquet(f'{OUT}data/links/{cc}.parquet', columns=['link_id', 'osm_category', 'light_per_day', 'heavy_per_day', 'bridge', 'length_m', 'crashes_injury', 'lon', 'lat']); l = l[l.bridge == 'yes'].reset_index(drop=True); l['link_id'] = l.link_id.astype(str)
r = radius(l, 'link_id', 'links', 'modelled traffic', 40); out = pd.DataFrame(index=np.arange(m))
if r:
    q, d = r; q['t'] = (d.light_per_day + d.heavy_per_day).values[q.i]; out['bridge_links'] = q.groupby('c').size(); out['crashes_injury_on_bridge_links'] = pd.Series(d.crashes_injury.values[q.i]).groupby(q.c.values).sum()      # crashes whose nearest road link, within 30 m, is a link on this bridge
    q = q.sort_values(['c', 't', 'd'], ascending=[True, False, True]); g = q.drop_duplicates('c').set_index('c')      # the link with most traffic stands for the road
    for k in ('link_id', 'osm_category', 'light_per_day', 'heavy_per_day'): out['model_' + k] = pd.Series(d[k].astype(object if k in ('link_id', 'osm_category') else 'Int64').values[g.i], index=g.index)
# 3. crashes -----------------------------------------------------------------------------------------------------
c = get('crashes', ['crash_id', 'severity', 'lon', 'lat', 'on_bridge', 'road_works', 'surface', 'location_level'])
if cc == 'NL': c = c[c.location_level.isin(['exact', 'hectometre', 'junction'])].reset_index(drop=True)      # crashes placed only on a street or a municipality are left out
r = radius(c, 'crash_id', 'crashes', 'crash', 100)
if r:
    q, d = r; s = d.severity.astype(str).values[q.i]; q['inj'] = s != 'damage only'; q['fat'] = s == 'fatal'; q['dam'] = s == 'damage only'
    g = q.groupby('c').agg(crashes_injury_100m=('inj', 'sum'), crashes_fatal_100m=('fat', 'sum'), crashes_damage_only_100m=('dam', 'sum'))
    if cc == 'NL': q['ob'] = (d.on_bridge == 1).values[q.i]; g['crashes_marked_on_bridge'] = q.groupby('c').ob.sum()
    out = out.join(g)
    for k in g: out[k] = out[k].fillna(0).astype('int32')
del c, r
# 4. counting places ---------------------------------------------------------------------------------------------
s = get('count_sites'); va = pd.read_parquet(f'{OUT}data/counts/{cc}.parquet'); v = va[va.quantity == 'motor vehicles per day'].sort_values(['site_id', 'year', 'month']).drop_duplicates('site_id', keep='last').set_index('site_id')
r = radius(s[s.site_id.isin(v.index)].reset_index(drop=True), 'site_id', 'count_sites', 'traffic count', 1000, knn=3)      # places with a volume per day
if r:
    q, d = r; q['site'] = d.site_id.values[q.i]; q = q[q.site.isin(v.index)].sort_values(['c', 'd']).drop_duplicates('c').set_index('c')
    out['nearest_count_site'] = q.site; out['nearest_count_m'] = q.d.round(0); out['nearest_count_vehicles_per_day'] = q.site.map(v.value).round(0); out['nearest_count_year'] = q.site.map(v.year).astype('Int16'); out['nearest_count_directions'] = q.site.map(v.directions.astype(str))
vs = va[va.quantity.isin(['motor vehicles in 1 hour', 'motor vehicles in 12 hours'])].sort_values(['site_id', 'year']).drop_duplicates('site_id', keep='last').set_index('site_id')      # counts of one hour or one day, mostly on municipal streets
r = radius(s[s.site_id.isin(vs.index)].reset_index(drop=True), 'site_id', 'count_sites', 'short traffic count', 300, knn=3)
if r:
    q, d = r; q['site'] = d.site_id.values[q.i]; q['y'] = q.site.map(vs.year).values; q = q.sort_values(['c', 'd', 'y'], ascending=[True, True, False]).drop_duplicates('c').set_index('c')
    out['nearest_short_count_site'] = q.site; out['nearest_short_count_m'] = q.d.round(0); out['nearest_short_count_value'] = q.site.map(vs.value).round(0); out['nearest_short_count_quantity'] = q.site.map(vs.quantity.astype(str)); out['nearest_short_count_year'] = q.site.map(vs.year).astype('Int16')
# 5. signs, dangerous points, measures, surface ------------------------------------------------------------------
r = radius(get('limit_signs'), 'sign_id', 'limit_signs', 'restriction', 100)
if r:
    q, d = r; q['lim'], q['v'], q['ok'] = d.limit.values[q.i], d.value.values[q.i], d.value_plausible.values[q.i] == 'yes'; z = q[(q.lim == 'total mass') & q.ok]; out['mass_limit_sign_t'] = z.groupby('c').v.min(); z = q[(q.lim == 'height') & q.ok]; out['height_limit_sign_m'] = z.groupby('c').v.min()      # the lowest plausible value within 100 m
radius(get('dangerous_points'), 'point_id', 'dangerous_points', 'hazard list', 200); radius(get('safety_measures'), 'measure_id', 'safety_measures', 'safety measure', 200)
sf = get('pavement_surface'); sf = sf[sf.road_part.isna() | sf.road_part.isin(['carriageway', 'junction', 'roundabout', 'slip road'])].reset_index(drop=True) if sf is not None and 'road_part' in sf else sf      # a cycle path or a verge does not stand for the road on the bridge
r = radius(sf, 'surface_id', 'pavement_surface', 'pavement', 30)
if r:
    q, d = r; q['s'] = d.surface.values[q.i]; q['y'] = pd.to_numeric(d.laid.str[:4], errors='coerce').values[q.i]; q['o'] = (d.on_structure == 'yes').values[q.i] if 'on_structure' in d else False
    g = q.sort_values(['c', 'o', 'd'], ascending=[True, False, True]).drop_duplicates('c').set_index('c'); out['surface'] = g.s; out['surface_laid'] = g.y.astype('Int16')
# 6. works -------------------------------------------------------------------------------------------------------
w = pd.read_parquet(f'{OUT}data/works/{cc}.parquet'); w = w[w.lon.notna() & (w.kind.ne('road equipment and roadside') | w.closure.eq('full carriageway'))].reset_index(drop=True)
struct = w.kind.str.contains('structure').values; W = []
tl = Transformer.from_crs(WGS, CRS, always_xy=True); geo = np.array([None] * len(w), object); has = w.wkt.notna().values
geo[has] = shapely.from_wkt(w.wkt[has].values); geo[~has] = shapely.points(w.lon[~has].astype(float), w.lat[~has].astype(float))
geo = shapely.transform(geo, lambda c_: np.column_stack(tl.transform(c_[:, 0], c_[:, 1]))); L = shapely.length(geo)
for name, sel, r_ in (('works on a structure', struct & ((L <= 1500) | (w.kind.values == 'structure')), 60), ('other works at the bridge', ~struct & (L <= 5000), 40)):
    k = np.flatnonzero(sel)
    if not len(k): continue
    t = shapely.STRtree(geo[k]); a, i = t.query(shapely.points(C), predicate='dwithin', distance=r_); W.append(pd.DataFrame(dict(c=a, theme='works', table='works', record_id=w.work_id.values[k[i]], relation=f'{name}, within {r_} m', distance_m=shapely.distance(shapely.points(C)[a], geo[k[i]]), i=k[i])))
norm = lambda s: re.sub(r'\W', '', str(s)).lstrip('0')                                          # exact identifiers, stronger than distance
if cc == 'BE':
    lut = {**{str(i_): c_ for i_, c_ in zip(b.bridge_id, u)}, **{'BE-S' + str(i_): c_ for i_, c_ in zip(b.source_key[b.source_id == 'wallonia_bdoa'], u[b.source_id == 'wallonia_bdoa'])}}
    h = [(lut[x], i_) for i_, sk in enumerate(w.structure_key) if isinstance(sk, str) for x in {sk, 'BE-S' + sk.strip()} if x in lut]
    if h: h = np.array(h); W.append(pd.DataFrame(dict(c=h[:, 0], theme='works', table='works', record_id=w.work_id.values[h[:, 1]], relation='same identifier', distance_m=0.0, i=h[:, 1])))
if W:
    q = pd.concat(W, ignore_index=True).sort_values(['c', 'i', 'distance_m']).drop_duplicates(['c', 'i']); M.append(q.drop(columns='i'))
    q['st'] = q.relation.str.startswith(('works on', 'same')); q['cl'] = w.closure.eq('full carriageway').values[q.i]; q['e'] = w.end.astype(str).str[:10].values[q.i]; q['s'] = w.start.astype(str).str[:10].values[q.i]
    g = q.groupby('c').agg(works=('i', 'size'), works_on_structure=('st', 'sum'), works_full_closure=('cl', 'sum')); g['last_works_on_structure'] = q[q.st & (q.s <= '2026-12-22')].groupby('c').s.max(); out = out.join(g)
    for k in ('works', 'works_on_structure', 'works_full_closure'): out[k] = out[k].fillna(0).astype('int32')
    d = get('detours')
    if d is not None:
        d = d[d.site_key.notna()]; q['site'] = w.site_key.values[q.i]; z = q[q.st][['c', 'site']].drop_duplicates().merge(d[['site_key', 'detour_id']], left_on='site', right_on='site_key'); M.append(pd.DataFrame(dict(c=z.c, theme='detour', table='detours', record_id=z.detour_id, relation='same works site', distance_m=np.nan))); out['detour_lines'] = z.groupby('c').size()
# 7. one row per bridge ------------------------------------------------------------------------------------------
mem = pd.concat(M, ignore_index=True); order = {'grb_knw': 5, 'rws_kerngis_structures': 4, 'rws_fis_bridges': 3}
bs = b.assign(c=u, o=b.source_id.map(order).fillna(1)).sort_values(['c', 'o'], kind='stable')
best = lambda k: bs[bs[k].notna()].drop_duplicates('c').set_index('c')[k]
head = pd.DataFrame(dict(cluster_id=cid, country=cc)); 
for k in ('nuts3', 'municipality', 'name', 'structure_kind', 'carries', 'crosses', 'roads_at_bridge', 'road_numbers', 'owner', 'design', 'material', 'year_built', 'length_m', 'width_m', 'load_index', 'service_state', 'restriction', 'strengthening', 'increased_inspection', 'deferred_works', 'planned_works', 'last_inspection'): head[k] = best(k)
head['last_inspection'] = bs[bs.last_inspection.notna()].groupby('c').last_inspection.max()      # the newest inspection among the parts
w_ = bs[bs.condition_value.notna()].sort_values(['c', 'condition_value'], ascending=[True, False]).drop_duplicates('c').set_index('c')          # several parts: the worst mark
for k in ('condition_value', 'condition_text', 'condition_scale'): head[k] = w_[k]
head['structure_kind'] = head.structure_kind.fillna('bridge (kind not given)'); head['parts'] = pd.Series(u).value_counts().sort_index().values
GRP = {'culvert': 'culvert', 'retaining wall': 'retaining wall', 'tunnel': 'tunnel or underpass', 'underpass': 'tunnel or underpass', 'wildlife crossing': 'wildlife crossing', 'other structure': 'other structure'}
head.insert(2, 'structure_group', head.structure_kind.map(GRP).fillna('bridge').values); k0 = pd.Series(np.where(b.source_id.values == 'bast_bridges', key0, None)).groupby(u).first(); head['structure_number'] = k0.str[3:].values if cc == 'DE' else None; head['parts_elsewhere'] = np.where(split, 'yes', None)
head['lon'], head['lat'] = to_wgs(C[:, 0], C[:, 1], CRS); head = head.join(out)
src = mem.merge(pd.concat([b[['bridge_id', 'source_id']].rename(columns={'bridge_id': 'record_id'})]), on='record_id', how='left')
SRC = {'links': 'nilu_adt', 'crashes': {'BE': 'statbel_crashes', 'NL': 'bron', 'DE': 'unfallatlas'}[cc], 'dangerous_points': 'mow_dangerous_points', 'safety_measures': 'awv_small_measures', 'detours': 'awv_local_detours', 'limit_signs': {'BE': 'awv_signs', 'NL': 'ndw_signs', 'DE': ''}[cc], 'pavement_surface': {'BE': 'awv_surface_layer_2019', 'NL': 'rws_surface_layer', 'DE': ''}[cc]}
src['source_id'] = src.source_id.where(src.source_id.notna(), src.table.map(SRC)); k = src.table == 'works'; src.loc[k, 'source_id'] = src.record_id[k].map(w.set_index('work_id').source_id); k = src.table == 'count_sites'; src.loc[k, 'source_id'] = src.record_id[k].map(s.set_index('site_id').source_id)
for t_, i_ in (('limit_signs', 'sign_id'), ('dangerous_points', 'point_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id'), ('safety_measures', 'measure_id')):      # tables with more than one source: the source of the record itself
    k = src.table == t_
    if k.any(): d = pd.read_parquet(f'{OUT}data/{t_}/{cc}.parquet', columns=[i_, 'source_id']); src.loc[k, 'source_id'] = src.record_id[k].map(d.drop_duplicates(i_).set_index(i_).source_id.astype(str)).values
sg = src[['c', 'source_id']].drop_duplicates(); head['sources'] = sg.sort_values(['c', 'source_id']).groupby('c').source_id.agg('; '.join); head['n_sources'] = sg.groupby('c').size(); tg = mem[['c', 'theme']].drop_duplicates(); head['themes'] = tg.sort_values(['c', 'theme']).groupby('c').theme.agg('; '.join); head['n_themes'] = tg.groupby('c').size(); head['n_records'] = mem.groupby('c').size()
os.makedirs(OUT + 'clusters', exist_ok=True); head.to_parquet(f'{OUT}clusters/bridges_{cc}.parquet', index=False, compression='zstd')
mem.insert(0, 'cluster_id', cid[mem.c.values]); mem['distance_m'] = mem.distance_m.round(1); mem = mem.drop(columns='c').sort_values(['cluster_id', 'theme', 'distance_m']); 
for k in ('theme', 'table', 'relation'): mem[k] = mem[k].astype('category')
pq.write_table(pa.Table.from_pandas(mem, preserve_index=False), f'{OUT}clusters/bridge_members_{cc}.parquet', compression='zstd', row_group_size=100000)
print(cc, 'clusters', len(head), 'members', len(mem)); print(mem.theme.value_counts().to_dict()); print('sources per bridge', head.n_sources.describe().round(1).to_dict()); print('themes per bridge', head.n_themes.value_counts().sort_index().to_dict())
print(head[head.n_sources == head.n_sources.max()].head(3)[['cluster_id', 'name', 'municipality', 'sources']].to_string())
