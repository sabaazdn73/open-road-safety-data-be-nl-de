# Joins crashes and counting places to the rows of road_segments, and crashes to the junctions of the road network. A join in space or by the number of the source, no model.
# Usage: python add_links.py [BE] [NL] (after add_segment_fields.py, the tables crashes and count_sites, and clean_positions.py)
"""Rules. d is the distance from the point to the line of the segment, NEAR = 10 m, GAP = 10 m.
  certain = yes
  number              Netherlands: the segment number of the source is in road_segments and its line passes within 25 m of the point.
  old number          Netherlands: the number is gone, and five points spread over the old line all lie nearest to one present segment, within 5 m, with the same road number, or the same street where there is no number.
  section list        INWEVA of 2025: the segment is in the list that the source gives for the section. A section has one row per segment. The distance is that from the point of the section, and empty beyond 40 m.
  drawn shape         Verkeerscentrum, main carriageways: the band that the source draws beside the carriageway. One carriageway of the road runs within 10 m of the band over at least 70% of its length and the other over at most 35%; the segments of that carriageway of which half lies there, or which cover half of the band, are given. No distance.
  one line            d <= NEAR, and no other segment lies within d + GAP. The segment stays the nearest when the point moves by up to 5 m.
  certain = no
  one road            d <= NEAR, other segments lie within d + GAP, and all of them carry the same road number, or the same street name and manager (Netherlands: municipality) where there is no number. The nearest is given.
  several roads       d <= NEAR, and segments of other roads lie within d + GAP: a junction, an interchange or a parallel road. The nearest is given.
  number, far         Netherlands: as number, but the line is more than 25 m away or, with an empty distance, more than 40 m.
  old number, split   Netherlands: the old segment is now two or more segments. The one nearest to its middle is given.
  junction            Netherlands: the source places the crash on a junction. No segment, only junction_id.
No row: no line within NEAR; the nearest road of the Wegenregister is not in road_segments; a crash without a place of its own (level municipality, street, or one of several objects); Wallonia: a crash that the police did not record on a motorway or regional road, because the files hold no lines of municipal roads there.
Counting places: where the place has a road number, only segments with that number are candidates, and NEAR is 25 m, because a loop has its place beside the road. A place of INWEVA on a ramp, an interchange, a roundabout or a main carriageway (road_part) is only joined to segments of that kind. Interchanges and ramps of the Verkeerscentrum have no row.
Junction. Netherlands: the junction on which the source places the crash, with the number of branches that the source gives. The source numbers the nodes of one intersection together (code K); junction_group holds this number, or the node itself where it stands alone. Belgium: a crash that the police recorded at a junction gets the nearest node of the road network with three or more arms for motor vehicles within NEAR (Flanders and Brussels)."""
from common import *
import pyogrio
from pyproj import Transformer
from register import segments, NOCAR
NEAR, GAP, FAR = 10., 10., 40.; ABSENT = 10 ** 8      # register segments that road_segments does not hold get their number plus this value: they take part in the search and give no row
SURE = ('number', 'old number', 'section list', 'drawn shape', 'one line')
P_ = lambda t, c, k: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', columns=k)

LINK = {'gore area', 'direct link road', 'indirect link road', 'semi-direct link road', 'short link road', 'collector road of an interchange', 'other link road'}; PART = {'main carriageway': {'main carriageway'}, 'on or off ramp': {'exit slip road', 'entry slip road', 'gore area'}, 'interchange': LINK, 'roundabout': {'roundabout', 'turbo roundabout', 'large roundabout', 'mini roundabout'}}      # road_part of a counting place: carriageway_kind of its segments

class Lines:
    """Lines kept as one array of coordinates; shapely objects are made for one band of the map at a time."""
    def __init__(s): s.xy, s.n, s.id, s.new = [], [], [], []
    def add(s, i, xy):
        s.id.append(i); s.new.append(np.asarray(xy, 'float64')); s.n.append(len(xy))
        if len(s.new) == 20000: s.xy.append(np.concatenate(s.new)); s.new = []
    def close(s):
        s.xy = np.concatenate(s.xy + s.new); s.new = []; s.n = np.array(s.n); s.o = np.r_[0, s.n.cumsum()]; s.id = np.array(s.id, 'int64'); s.lo = np.minimum.reduceat(s.xy[:, 0], s.o[:-1]); s.hi = np.maximum.reduceat(s.xy[:, 0], s.o[:-1]); return s
    def band(s, a, b):
        k = np.flatnonzero((s.hi >= a) & (s.lo <= b)); r = np.repeat(np.arange(len(k)), s.n[k]); v = np.concatenate([np.arange(s.o[i], s.o[i + 1]) for i in k]) if len(k) else np.zeros(0, int)
        return s.id[k], shapely.linestrings(s.xy[v], indices=r) if len(k) else np.zeros(0, object)

def pairs(x, y, band, along, step):
    """All segments within FAR of each point: p (row of the point), seg, d. band(a, b) gives the lines between a and b on the axis `along`."""
    c = x if along == 'x' else y; out = []
    for a in np.arange(np.floor(np.nanmin(c) / step) * step, np.nanmax(c) + 1, step):
        m = np.flatnonzero((c >= a) & (c < a + step))
        if not len(m): continue
        i, g = band(a - FAR - 1, a + step + FAR + 1)
        if not len(i): continue
        t = shapely.STRtree(g); P = shapely.points(x[m], y[m])
        for b in range(0, len(m), 40000): p, j = t.query(P[b:b + 40000], predicate='dwithin', distance=FAR); q = pd.DataFrame(dict(p=(m[p + b]).astype('int32'), seg=i[j], d=shapely.distance(P[b:b + 40000][p], g[j]).astype('float32'))); out.append(q.sort_values('d').drop_duplicates(['p', 'seg']))
        del t, g
    return pd.concat(out, ignore_index=True)

def rule(q, road, near):
    """q: p, seg, d. road: name of the road of each segment (Series, missing where unknown). One row per point."""
    q = q.sort_values(['p', 'd', 'seg'], kind='stable'); f = q.drop_duplicates('p'); q = q.merge(f[['p', 'd']].rename(columns={'d': 'm'}), on='p'); q = q[q.d < q.m + GAP]
    q['r'] = road.reindex(q.seg).values; g = q.groupby('p').agg(n=('seg', 'nunique'), r=('r', 'nunique'), known=('r', 'count'), k=('r', 'size'))
    g['rule'] = np.where(g.n == 1, 'one line', np.where((g.r == 1) & (g.known == g.k), 'one road', 'several roads')); f = f[f.d <= near].set_index('p'); return f.join(g.rule)

def put(table, cc, d, key, more=()):
    """d: key, segment_id, distance_m, rule. The region is that of the crash or the counting place."""
    at = P_('crashes' if key == 'crash_id' else 'count_sites', cc, [key, 'nuts3']).set_index(key).nuts3.astype(object); d = d[[key, 'segment_id', 'distance_m', 'rule', *more]].copy(); d['distance_m'] = d.distance_m.astype('float64').round(1); d['certain'] = np.where(d.rule.isin(SURE), 'yes', 'no'); assert not d.duplicated([key, 'segment_id']).any()
    d.insert(1, 'country', cc); d.insert(2, 'nuts3', at.reindex(d[key]).values); print(table, cc, len(d), 'rows', d[key].nunique(), 'keys', d.rule.value_counts().to_dict(), flush=True); save(d[[key, 'country', 'nuts3', 'segment_id', 'distance_m', 'rule', 'certain', *more]], table, cc, ('nuts3', key, 'segment_id'))

def shapes(s, S, L):
    """Main carriageways of the Verkeerscentrum. The source draws a band of about 60 m wide beside the carriageway of the direction, so the band and not its middle is joined."""
    V = json.load(open(RAW + 'verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json'))['geometry']; B = {'BE-V' + str(f['id']): f['g'] for lay in sorted(V) for f in V[lay]}
    code = np.array(S.road.reindex(L.id).astype(object).fillna('').tolist(), dtype=str); k = np.flatnonzero(np.char.endswith(code, '001') | np.char.endswith(code, '002')); G = shapely.linestrings(np.concatenate([L.xy[L.o[i]:L.o[i + 1]] for i in k]), indices=np.repeat(np.arange(len(k)), L.n[k])); num, way, seg = np.array([c[:5] for c in code[k]]), np.array([c[5:] for c in code[k]]), L.id[k]; t = shapely.STRtree(G); R = []
    for i, r in zip(s.site_id, s.road):
        if r is None or r != r: continue
        g = shapely.geometry.shape(B[i]).buffer(0); b = g.buffer(10); n = g.length / 2; j = t.query(b, predicate='intersects'); j = j[num[j] == r]
        if not len(j): continue
        w = shapely.length(shapely.intersection(G[j], b)); a = {x: w[way[j] == x].sum() / n for x in ('001', '002')}; x = max(a, key=a.get)
        if a[x] < .7 or min(a.values()) > .35: continue
        q = (way[j] == x) & ((w >= .5 * shapely.length(G[j])) | (w >= .5 * n)); R += [(i, h, 'drawn shape') for h in seg[j[q]]]
    return pd.DataFrame(R, columns=['site_id', 'seg', 'rule']).assign(d=np.nan)

def be():
    S = P_('road_segments', 'BE', ['segment_id', 'road', 'street', 'source_id', 'lon', 'lat', 'length_m']); S['no'] = np.arange(len(S)); no = dict(zip(S.segment_id, S.no)); L = Lines(); st = {}; N = []      # N: node, x, y of both ends of each line for motor vehicles
    w = json.load(open(RAW + 'added_2026_12/wallonia_network_2026-12-24.json'))['layers']
    for k in '456':
        for f in w['RES_ROUTIER_REGIONAL/' + k]:
            for a in f['g']['l']: L.add(no[f'BE-W{k}-{f["p"]["OBJECTID"]}'], [c[:2] for c in a])
    del w
    for g, u, v, w in pd.read_csv(RAW + 'added_2026_12/brr_segments_speed.csv', usecols=['gid', 'from_node', 'to_node', 'geom']).itertuples(index=False):
        w = shapely.line_merge(shapely.from_wkt(w))
        for a in shapely.get_parts(w): L.add(no[f'BE-B{g}'], shapely.get_coordinates(a))
        c = shapely.get_coordinates(w); N += [(f'BE-NB{u}', *c[0]), (f'BE-NB{v}', *c[-1])]
    for i, xy, p in segments():
        n = no.get(f'BE-F{i}'); car = p['morfologischeWegklasse'] not in NOCAR
        if n is None and car: n = ABSENT + i
        if n is not None: L.add(n, xy); st[n] = (sys.intern(p['linkerstraatnaam'] or p['rechterstraatnaam'] or '') or None, sys.intern(p['labelWegbeheerder'] or ''))
        if car: N += [(p['beginknoopObjectId'], *xy[0]), (p['eindknoopObjectId'], *xy[-1])]
    del no; L.close(); S = S.set_index('no'); t = pd.DataFrame.from_dict(st, orient='index', columns=['s', 'm'], dtype=object); del st
    num = S.road.astype(object).where(S.source_id.astype(str).ne('awv_speed') & S.source_id.astype(str).ne('wegenregister'), S.road.astype(object).str[:5]); k = S.index.union(t.index); road = num.reindex(k); road = road.where(road.notna(), (t.s + ' | ' + t.m).where(t.s.notna()).reindex(k)); del t      # Flanders: the first five characters are the road, the last ones the carriageway or ramp
    N = pd.DataFrame(N, columns=['node', 'x', 'y']); N = N.groupby('node', sort=False).agg(x=('x', 'first'), y=('y', 'first'), arms=('x', 'size')).reset_index(); N = N[N.arms >= 3].reset_index(drop=True); print('lines', len(L.id), 'nodes with three or more arms', len(N))
    l72 = Transformer.from_crs(4326, 31370, always_xy=True); gone = S[~np.isin(S.index, L.id)]; gx, gy = l72.transform(gone.lon.values, gone.lat.values); gt = shapely.points(gx, gy); gr = gone.length_m.values / 2 + NEAR; print('segments of the table without a line', len(gone)); T = shapely.STRtree(gt)
    def holes(x, y, r):      # a segment without a line can pass here
        if not len(gt): return r
        P = shapely.points(x, y); i, j = T.query(P, predicate='dwithin', distance=min(gr.max(), 500)); k = np.unique(i[shapely.distance(P[i], gt[j]) <= gr[j]]); h = np.isin(np.arange(len(x)), k); r.loc[h[r.index] & r.rule.ne('several roads').values, 'rule'] = 'several roads'; return r
    num_ = lambda s: pd.to_numeric(s.str.replace(',', '.'), errors='coerce'); c = pd.read_csv(RAW + 'statbel_crashes_geolocated/unzipped/opendata_map_2017-2025.txt', sep='|', dtype=str, keep_default_na=False, usecols=['MS_X_COORD', 'MS_Y_COORD'], encoding='utf-8-sig'); c = pd.DataFrame(dict(crash_id=['BE%06d' % (i + 1) for i in range(len(c))], x=num_(c.MS_X_COORD), y=num_(c.MS_Y_COORD)))
    c = c.merge(P_('crashes', 'BE', ['crash_id', 'location_level', 'road_type', 'junction']), on='crash_id'); c = c[c.location_level.astype(str).eq('coordinates')].reset_index(drop=True); r = rule(pairs(c.x.values, c.y.values, L.band, 'x', 10000), road, NEAR); print('crashes whose nearest road is not in road_segments', int((r.seg >= ABSENT).sum())); r = holes(c.x.values, c.y.values, r[r.seg < ABSENT].copy())
    r['crash_id'] = c.crash_id.reindex(r.index); r['segment_id'] = S.segment_id.reindex(r.seg).values; wal = r.segment_id.str.startswith('BE-W') & ~c.road_type.astype(str).reindex(r.index).isin(['motorway', 'regional road']); r = r[~wal].rename(columns={'d': 'distance_m'})
    k = np.flatnonzero(c.junction.astype(str).eq('yes').values & np.isin(np.arange(len(c)), r.index)); i, j, e = nearest(shapely.STRtree(shapely.points(N.x, N.y)), shapely.points(c.x.values[k], c.y.values[k]), NEAR, N.node.astype(str).values); q = N.iloc[j]; at = k[i]
    r['junction_id'] = pd.Series(np.where(q.node.map(lambda v: isinstance(v, str)), q.node.astype(str), 'BE-NF' + q.node.astype(str)), index=at).reindex(r.index); r['junction_arms'] = pd.Series(q.arms.values, index=at).reindex(r.index).astype('Int16'); r['junction_distance_m'] = pd.Series(e, index=at).reindex(r.index).round(1); put('crash_segments', 'BE', r, 'crash_id', ['junction_id', 'junction_distance_m', 'junction_arms'])
    s = P_('count_sites', 'BE', ['site_id', 'road', 'source_id', 'road_part', 'lon', 'lat']).astype({'road': object}); v = shapes(s[s.source_id.astype(str).eq('verkeerscentrum') & s.road_part.astype(str).eq('main carriageway')], S, L); s = s[s.source_id.astype(str).ne('verkeerscentrum') & s.lon.notna()].reset_index(drop=True); x, y = l72.transform(s.lon.values, s.lat.values); q = pairs(x, y, L.band, 'x', 10000); a = s.road.str[:5].reindex(q.p).values; q = q[pd.isna(a) | (a == num.reindex(q.seg).values)]; r = rule(q, road, 25.); r = holes(x, y, r[r.seg < ABSENT].copy())
    r['site_id'] = s.site_id.reindex(r.index); r = pd.concat([r, v]); r['segment_id'] = S.segment_id.reindex(r.seg).values; put('count_site_segments', 'BE', r.rename(columns={'d': 'distance_m'}), 'site_id')

def nl():
    P = '01-01-2026_31-12-2025/'; Z = zipfile.ZipFile(NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); GP = RAW + 'added_2026_12/wkd/Snelheden.gpkg'
    S = P_('road_segments', 'NL', ['segment_id', 'road', 'street', 'municipality', 'carriageway_kind']); S.index = S.segment_id.str[3:].astype('int64'); kind = S.carriageway_kind; S = S[['road', 'street', 'municipality']].astype(object); road = S.road.where(S.road.notna(), S.street + ' | ' + S.municipality).astype('category')
    def band(a, b): _, _, g, f = pyogrio.raw.read(GP, columns=['WVK_ID'], bbox=(0, a, 300000, b)); return f[0], shapely.from_wkb(g)
    L, K = [], []
    for c in pd.read_csv(Z.open(P + 'Ongevallengegevens/ongevallen.txt'), usecols=['VKL_NUMMER', 'NIVEAUKOP', 'WVK_ID', 'JTE_ID', 'FK_VELD5'], dtype=str, keep_default_na=False, chunksize=150000):
        c = c[c.NIVEAUKOP.eq('E')]; j = c.FK_VELD5.str.startswith('JTE'); K.append(c.loc[j, ['VKL_NUMMER', 'JTE_ID']].astype('int64')); L.append(c.loc[~j, ['VKL_NUMMER', 'WVK_ID', 'FK_VELD5']].astype({'VKL_NUMMER': 'int64', 'WVK_ID': 'int64'}))
    c = pd.concat(L, ignore_index=True); K = pd.concat(K, ignore_index=True); del L; o = c.drop_duplicates('FK_VELD5')[['FK_VELD5', 'WVK_ID']].reset_index(drop=True); c['o'] = pd.Series(o.index, index=o.FK_VELD5).reindex(c.FK_VELD5).values; c = c[['VKL_NUMMER', 'o']]; w = set(o.FK_VELD5); p = pd.concat([a[a.FK_VELD5.isin(w)] for a in pd.read_csv(Z.open(P + 'Netwerkgegevens/puntlocaties.txt'), chunksize=300000)]).drop_duplicates('FK_VELD5'); o = o.merge(p, on='FK_VELD5', how='left'); del p, w; o['now'] = o.WVK_ID.isin(S.index); o['mid'] = o.FK_VELD5.str.startswith('WVK'); o = o.drop(columns='FK_VELD5')
    old = set(o.WVK_ID[~o.now]); v = pd.concat([a[a.WVK_ID.isin(old)] for a in pd.read_csv(Z.open(P + 'Netwerkgegevens/wegvakken.txt'), usecols=['WVK_ID', 'WVK_BEGDAT', 'WEGNUMMER', 'STT_NAAM'], dtype={'WEGNUMMER': str, 'STT_NAAM': str}, keep_default_na=False, chunksize=200000)]).sort_values('WVK_BEGDAT').drop_duplicates('WVK_ID', keep='last').set_index('WVK_ID')
    mid = set(o.WVK_ID[~o.now & o.mid]); g = pd.concat([a[a.WVK_ID.isin(mid)] for a in pd.read_csv(Z.open(P + 'Netwerkgegevens/lijnlocaties.txt'), chunksize=1000000)]).drop_duplicates(['WVK_ID', 'I_COORD']).sort_values(['WVK_ID', 'I_COORD']); u, k = np.unique(g.WVK_ID.values, return_inverse=True); g = shapely.linestrings(g[['X_COORD', 'Y_COORD']].values, indices=k)
    q = pairs(o.X_COORD.values, o.Y_COORD.values, band, 'y', 12500); q['w'] = o.WVK_ID.values[q.p]; own = q[q.w == q.seg].set_index('p').d
    # 1 the number of the source
    a = pd.DataFrame(dict(o=o.index[o.now])); a['d'] = own.reindex(a.o).values; a['rule'] = np.where(a.d <= 25, 'number', 'number, far'); a['seg'] = o.WVK_ID.values[a.o]; R = [a]
    # 2 hectometre post on an old segment: the nearest segment with the same road number, or the same street where there is no number
    q = q[~o.now.values[q.p]]; same = lambda ws, sg: np.where(v.WEGNUMMER.reindex(ws).values != '', v.WEGNUMMER.reindex(ws).values == S.road.fillna('').reindex(sg).values, (S.road.isna().reindex(sg).values) & (v.STT_NAAM.reindex(ws).values == S.street.fillna('').reindex(sg).values))
    h = q[~o.mid.values[q.p]]; r = rule(h[same(h.w, h.seg)], road, NEAR); R.append(r.rename_axis('o').reset_index()[['o', 'd', 'rule', 'seg']])
    # 3 middle of an old segment: five points of the old line
    m = o[~o.now & o.mid]; e = shapely.line_interpolate_point(np.repeat(g[pd.Series(np.arange(len(u)), index=u).reindex(m.WVK_ID).values], 5), np.tile([.1, .3, .5, .7, .9], len(m)), normalized=True); e = pairs(shapely.get_x(e), shapely.get_y(e), band, 'y', 12500).sort_values(['p', 'd', 'seg']).drop_duplicates('p'); e['o'] = m.index.values[e.p // 5]; e = e.groupby('o').agg(n=('seg', 'size'), k=('seg', 'nunique'), far=('d', 'max'), seg=('seg', 'first')); e['w'] = o.WVK_ID.reindex(e.index); one = e[(e.n == 5) & (e.k == 1) & (e.far <= 5) & same(e.w, e.seg)]
    z = q[o.mid.values[q.p]].sort_values(['p', 'd', 'seg']); b = z.merge(one[['seg']].reset_index(names='p'), on=['p', 'seg']).assign(rule='old number'); y = z.drop_duplicates('p'); y = y[(y.d <= NEAR) & ~y.p.isin(b.p) & same(y.w, y.seg)]; y = y.assign(rule=np.where(e.k.reindex(y.p).values > 1, 'old number, split', 'several roads')); R.append(pd.concat([b, y]).rename(columns={'p': 'o'})[['o', 'd', 'rule', 'seg']]); del q, z, h, y
    d = c.merge(pd.concat(R, ignore_index=True), on='o').drop(columns='o'); del c, o, R, v; d['segment_id'] = 'NL-' + d.seg.astype(str); d = d.drop(columns='seg').rename(columns={'d': 'distance_m'}); u = pd.read_csv(Z.open(P + 'Netwerkgegevens/juncties.txt'), usecols=['JTE_ID', 'ANTL_TAK', 'SLE_TYPE', 'SLE_NUMMER'], dtype={'SLE_TYPE': str}).set_index('JTE_ID').reindex(K.JTE_ID); K['junction_id'] = 'NL-N' + K.JTE_ID.astype(str); K['junction_arms'] = u.ANTL_TAK.values; K['junction_group'] = np.where(u.SLE_TYPE.eq('K').values, 'NL-G' + u.SLE_NUMMER.fillna(0).astype('int64').astype(str).values, K.junction_id); del u; K['rule'] = 'junction'; d = pd.concat([d, K.drop(columns='JTE_ID')], ignore_index=True); del K
    d['junction_arms'] = d.junction_arms.astype('Int16'); d['junction_distance_m'] = np.nan; d['crash_id'] = 'NL' + d.VKL_NUMMER.astype(str); d = d.drop(columns='VKL_NUMMER'); put('crash_segments', 'NL', d, 'crash_id', ['junction_id', 'junction_distance_m', 'junction_arms', 'junction_group']); del d
    # Counting places: INWEVA by its list of segments, the others by place and road number
    s = P_('count_sites', 'NL', ['site_id', 'road', 'source_id', 'road_part', 'lon', 'lat']).astype({'road': object, 'road_part': object}); s = s[s.lon.notna()].reset_index(drop=True); x, y = Transformer.from_crs(4326, 28992, always_xy=True).transform(s.lon.values, s.lat.values); q = pairs(x, y, band, 'y', 12500)
    z = zipfile.ZipFile(RAW + 'added_2026_12/inweva/INWEVA_2025.zip'); t = pd.read_csv(z.open('INWEVA_2025/inweva_verkeersbanen_2025DEC.csv'), sep=';', dtype=str); t['site_id'] = 'NL-I' + t.VBN_ID; t = t[t.site_id.isin(s.site_id)][['site_id', 'NWB_IDS']].dropna(); t = t.assign(seg=t.NWB_IDS.str.split(',')).explode('seg'); t['seg'] = t.seg.str.strip().astype('int64'); t = t[t.seg.isin(S.index)].drop_duplicates(['site_id', 'seg']); t['p'] = pd.Series(s.index, index=s.site_id).reindex(t.site_id).values; t = t.merge(q, on=['p', 'seg'], how='left'); t['rule'] = 'section list'
    dg = lambda r: pd.to_numeric(r.astype(object).str.extract(r'(\d+)')[0], errors='coerce'); q = q[~q.p.isin(t.p)]; a = dg(s.road).reindex(q.p).values; q = q[np.isnan(a) | (a == dg(S.road).reindex(q.seg).values)]; q = q[[x not in PART or k in PART[x] for x, k in zip(s.road_part.where(s.source_id.astype(str).eq('rws_inweva')).reindex(q.p).values, kind.reindex(q.seg).astype(object).values)]]; r = rule(q, road, 25.); r['site_id'] = s.site_id.reindex(r.index); r = pd.concat([t[['site_id', 'seg', 'd', 'rule']], r[['site_id', 'seg', 'd', 'rule']]]); r['segment_id'] = 'NL-' + r.seg.astype(str); put('count_site_segments', 'NL', r.rename(columns={'d': 'distance_m'}), 'site_id')

for cc in sys.argv[1:] or ('BE', 'NL'): {'BE': be, 'NL': nl}[cc]()
