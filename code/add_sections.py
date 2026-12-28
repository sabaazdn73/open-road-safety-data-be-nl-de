# Sections of road with a measured traffic volume, and their crashes per year: tables road_sections and road_section_years. Facts from the other tables side by side, no model.
# Usage: python add_sections.py [BE] [NL] [DE] (after add_links.py, add_traffic.py and add_screening.py, whose tables it reads)
"""How the extent of a section is known (field basis):
  list of the source        Netherlands, state roads: INWEVA of 2025 names the segments of each section. Two sections, one per direction, on the same single line are one section with both directions.
  drawn by the source       Flanders, motorways: the segments along which the Verkeerscentrum draws the section (count_site_segments, rule drawn shape).
  volume of 2019            Flanders, regional roads: the sections of the noise maps (section_volumes). One volume at the level of 2019 and none per year.
  walked from the counter   Germany, and roads of Dutch provinces: from the counting place along the same road in both directions to the first node where another road of importance or a ramp joins, at most 5 km (Netherlands: 1 km) each way.
                            Germany: links of the network of the modelled traffic (OpenStreetMap), another road is one of the class tertiary or higher. Netherlands: another road is one with a road number.
The other carriageway of the same road belongs to the section when the volume holds both directions. In Germany each carriageway is walked on its own, so the two can end at different places, for example where a rest area joins one of them. length_m is the mean of the two, and the crashes are those of both walks, so crashes and length belong together.
Crashes: those whose segment (BE, NL: crash_segments) or link (DE: link_id of crashes, at most 30 m) belongs to the section. A year without a crash has a row with 0."""
from common import *
from pyproj import Transformer
from register import dutch_lines
P_ = lambda t, c, k=None: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', columns=k)
WALK = {'DE': 5000., 'NL': 1000.}      # tested with pairs of counters: methods/test_sections.py
START = {'DE3': 2018, 'DE8': 2020, 'DEA': 2019, 'DEG': 2019}      # first full year of the crash file of a state; 2017 for the others
MAINKIND = {'carriageway', 'main carriageway', 'roundabout', 'turbo roundabout', 'large roundabout', 'mini roundabout', 'intermediate carriageway'}
YEARS = {'BE': range(2017, 2026), 'NL': range(2016, 2026), 'DE': range(2017, 2026)}

def walk(i, A, B, LN, adj, ok, stop, cap):
    """rows of the lines on both sides of line i, and why each side ends: junction, other road, end of the road, or distance"""
    out, ends = [i], []
    for n in (A[i], B[i]):
        cur, far = i, 0.
        while True:
            q = [j for j in adj.get(n, ()) if j != cur]; w = [j for j in q if ok[j]]
            if stop(n, cur, q): ends.append('junction'); break
            if len(w) != 1: ends.append('junction' if len(w) > 1 else 'end of the road'); break
            j = w[0]
            if j in out: ends.append('ring'); break
            if far + LN[j] > cap: ends.append('distance'); break
            out.append(j); far += LN[j]; n = B[j] if A[j] == n else A[j]; cur = j
    return out, ends

def germany():
    f = pq.ParquetFile(RAW + 'nilu_adt_2026/germany.parquet'); L = []; T = Transformer.from_crs(4326, 25832, always_xy=True); KEEP = [a + b for a in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary') for b in ('', '_link')]
    for i in range(f.metadata.num_row_groups):
        d = f.read_row_group(i, columns=['id', 'category', 'maxspeed', 'geometry']).to_pandas(); d = d[d.category.isin(KEEP)]; g = shapely.from_wkb(d.geometry.values); m = shapely.get_type_id(g) == 5; g[m] = shapely.line_merge(g[m]); m = shapely.get_type_id(g) == 5; g[m] = shapely.get_geometry(g[m], 0); d['geometry'] = g; L.append(d)
    d = pd.concat(L, ignore_index=True); g = d.geometry.values; e = [shapely.get_coordinates(shapely.get_point(g, k)) for k in (0, -1)]; A, B = (((np.round(c[:, 0], 6) * 1e6).astype('int64') * 10 ** 9 + (np.round(c[:, 1], 6) * 1e6).astype('int64')) for c in e); g = shapely.transform(g, lambda c: np.c_[T.transform(c[:, 0], c[:, 1])]); LN = shapely.length(g); cat = d.category.values.astype(str); adj = {}
    for i, (a, b) in enumerate(zip(A, B)): adj.setdefault(a, []).append(i); adj.setdefault(b, []).append(i)
    s = P_('count_sites', 'DE'); s = s[s.source_id.astype(str).eq('bast_counts')].reset_index(drop=True); x, y = T.transform(s.lon.values, s.lat.values); p = shapely.points(x, y); ok = {'A': cat == 'motorway', 'B': np.isin(cat, ['trunk', 'primary'])}; tree = {k: (np.flatnonzero(v), shapely.STRtree(g[v])) for k, v in ok.items()}; stop = lambda n, cur, q: len(q) != 1 and len(q) > 0
    def bearing(i, p): q = shapely.line_locate_point(g[i], p); c = shapely.get_coordinates(shapely.line_interpolate_point(g[i], [max(q - 5, 0), min(q + 5, LN[i])])); return np.arctan2(c[1, 1] - c[0, 1], c[1, 0] - c[0, 0])
    S, M, why = [], [], {}
    for k in range(len(s)):
        t = str(s.road[k])[0]; idx, tr = tree[t]; near = idx[tr.query(p[k], predicate='dwithin', distance=60)]
        if not len(near): why['no line within 60 m'] = why.get('no line within 60 m', 0) + 1; continue
        z = shapely.distance(g[near], p[k]); o = near[np.lexsort((d.id.values[near], z))]; i = o[0]; b = bearing(i, p[k]); other = [j for j in o[1:] if shapely.distance(g[j], p[k]) <= z.min() + 50 and np.cos(bearing(j, p[k]) - b) < -.8]
        one, e1 = walk(i, A, B, LN, adj, ok[t], stop, WALK['DE']); two, e2 = walk(other[0], A, B, LN, adj, ok[t], stop, WALK['DE']) if other and other[0] not in one else ([], [])
        if t == 'A' and not two: why['one carriageway only'] = why.get('one carriageway only', 0) + 1; continue
        w = one + [j for j in two if j not in one]; lim = pd.to_numeric(pd.Series(d.maxspeed.values[w]), errors='coerce'); lim = lim.where(lim > 0); sp = pd.Series(LN[w]).groupby(lim.values).sum(); S.append(dict(section_id=s.site_id[k], site_id=s.site_id[k], road=s.road[k], road_kind='motorway' if t == 'A' else 'federal road', directions='both', carriageways=2 if two else 1, basis='walked from the counter', ends='; '.join(sorted(set(e1 + e2))), length_m=(LN[one].sum() + LN[two].sum()) / 2 if two else LN[one].sum(), max_speed=sp.idxmax() if len(sp) else np.nan, max_speed_known=sp.sum() / LN[w].sum(), parts=len(w), source_id='bast_counts')); M += [(s.site_id[k], int(v)) for v in d.id.values[w]]
    print('DE', len(S), 'sections;', why); M = pd.DataFrame(M, columns=['section_id', 'link_id']); return pd.DataFrame(S), M[M.link_id.isin(P_('links', 'DE', ['link_id']).link_id)]

def attributes(M, r):
    """of the segments of each section: length, the speed limit and the number of lanes of its longest part, mean width, shares, junctions inside"""
    q = M.merge(r, on='segment_id'); q['l'] = q.length_m.astype(float); g = q.groupby('section_id', sort=False); o = pd.DataFrame(dict(line_m=g.l.sum(), parts=g.size()))
    for k in ('max_speed', 'lanes'): z = q[q[k].notna()]; z = z.groupby(['section_id', k]).l.sum().reset_index().sort_values(['section_id', 'l', k], kind='stable').drop_duplicates('section_id', keep='last').set_index('section_id'); o[k] = z[k]; o[k + '_known'] = q[q[k].notna()].groupby('section_id').l.sum() / o.line_m
    z = q[q.width_m.notna()]; o['width_m'] = (z.width_m.astype(float) * z.l).groupby(z.section_id).sum() / z.groupby('section_id').l.sum(); o['built_up_share'] = (q.built_up_area.astype(str).map({'yes': 1., 'partly': .5}).fillna(0.) * q.l).groupby(q.section_id).sum() / o.line_m; o.loc[q.built_up_area.isna().groupby(q.section_id).mean() > .5, 'built_up_share'] = np.nan; return o

def netherlands():
    s = P_('count_sites', 'NL'); g = P_('count_site_segments', 'NL'); r = P_('road_segments', 'NL', ['segment_id', 'road', 'street', 'carriageway_kind', 'travel_direction', 'length_m', 'max_speed', 'lanes', 'width_m', 'built_up_area', 'node_from', 'node_to', 'manager_type']); src = s.source_id.astype(str)
    # state roads
    m = s[src.eq('rws_inweva') & s.road_part.astype(str).eq('main carriageway')]; q = g[g.site_id.isin(m.site_id) & g.rule.astype(str).eq('section list')][['site_id', 'segment_id']]; n = q.merge(q, on='segment_id'); n = n[n.site_id_x < n.site_id_y].drop_duplicates(['site_id_x', 'site_id_y']); par = {}      # sections that share a segment
    for a, b in zip(n.site_id_x, n.site_id_y): par.setdefault(a, set()).add(b); par.setdefault(b, set()).add(a)
    opp = m.set_index('site_id').opposite_site_id.astype(object).to_dict(); one = {}
    for a in par:
        b = opp.get(a)
        if par[a] == {b} and par.get(b) == {a}: one[a] = one[b] = min(a, b)
    bad = set(par) - set(one); q = q[~q.site_id.isin(bad)]; q['section_id'] = q.site_id.map(lambda k: one.get(k, k)); sites = q[['section_id', 'site_id']].drop_duplicates(); M = q[['section_id', 'segment_id']].drop_duplicates(); S = sites.groupby('section_id').site_id.agg(['first', 'last', 'size']).reset_index(); road = m.set_index('site_id').road.astype(object); A = attributes(M, r).reindex(S.section_id).reset_index(drop=True)
    z = q.groupby(['section_id', 'segment_id']).site_id.nunique().reset_index().merge(r[['segment_id', 'length_m']], on='segment_id'); z['l'] = z.length_m.astype(float) * np.where(z.site_id.eq(2) | z.section_id.map(S.set_index('section_id')['size']).eq(1), 1, .5); A['line_m'] = z.groupby('section_id').l.sum().reindex(S.section_id).values      # both directions: a line that belongs to one direction only is one of two carriageways and counts half
    S = pd.concat([pd.DataFrame(dict(section_id=S.section_id, site_id=S['first'], site_id_2=S['last'].where(S['size'] > 1), road=S['first'].map(road), directions=np.where(S['size'] > 1, 'both', 'one'), carriageways=1, basis='list of the source', source_id='rws_inweva')), A.drop(columns='line_m').assign(length_m=A.line_m)], axis=1); S['road_kind'] = np.where(S.road.astype(str).str.startswith('A'), 'motorway', 'state road, no motorway'); print('NL state', len(S), 'sections, of which', int(S.site_id_2.notna().sum()), 'with two directions on one line; left out, because they share segments with other sections', len(bad))
    # roads of provinces
    t = P_('traffic_per_year', 'NL', ['site_id', 'directions', 'source_id']); t = t[t.source_id.astype(str).isin(['flevoland_counts', 'overijssel_counts', 'zeeland_counts', 'zuid_holland_counts', 'utrecht_counts'])].drop_duplicates('site_id'); z = t.merge(g[['site_id', 'segment_id', 'rule']], on='site_id').merge(r[['segment_id', 'road', 'carriageway_kind', 'travel_direction']], on='segment_id'); z = z[z.road.notna() & z.carriageway_kind.astype(str).isin(MAINKIND)].sort_values('site_id').reset_index(drop=True); h = z[z.directions.astype(str).eq('one') & z.travel_direction.astype(str).eq('both')].groupby('segment_id').site_id.agg(list); pair = {a[0]: a[1] for a in h if len(a) == 2}; z = z[~z.site_id.isin(pair.values())].reset_index(drop=True)      # two places on one line, one per direction: together both directions
    k = r[r.road.notna()]; w = dutch_lines("WEGNUMMER IS NOT NULL AND WEGNUMMER <> ''").set_index('segment_id').g; k = k[k.segment_id.isin(w.index)].reset_index(drop=True); G = np.asarray(w.reindex(k.segment_id).values, object); del w
    A, B, LN, rd, kind, row = k.node_from.astype(str).values, k.node_to.astype(str).values, k.length_m.astype(float).values, k.road.astype(str).values, k.carriageway_kind.astype(str).values, dict(zip(k.segment_id, k.index)); isroad = ~np.isin(kind, ['cycle path', 'footpath', 'bicycle ferry', 'car ferry']); adj = {}
    for i in np.flatnonzero(isroad): adj.setdefault(A[i], []).append(i); adj.setdefault(B[i], []).append(i)
    mids = shapely.line_interpolate_point(G, .5, normalized=True); byroad = pd.Series(np.arange(len(k))[np.isin(kind, list(MAINKIND))]).groupby(rd[np.isin(kind, list(MAINKIND))]).indices; pos = np.flatnonzero(np.isin(kind, list(MAINKIND))); S2, M2, seen, why, cache = [], [], None, {}, {}
    for a in z.sort_values('site_id').itertuples():
        i = row.get(a.segment_id)
        if i is None: why['segment without a line'] = why.get('segment without a line', 0) + 1; continue
        ok = np.isin(np.arange(len(k)), pos[byroad[rd[i]]]) if rd[i] not in cache else cache[rd[i]]; cache[rd[i]] = ok
        oneway = a.travel_direction != 'both'; path, ends = walk(i, A, B, LN, adj, ok, lambda n, cur, q: any(rd[j] != rd[i] for j in q), WALK['NL']); both = str(a.directions) == 'both' or a.site_id in pair
        if both and oneway:      # the other carriageway: lines of this road within 40 m beside the path
            line = shapely.multilinestrings(G[path]) if len(path) > 1 else G[path[0]]; c = pos[byroad[rd[i]]]; c = c[~np.isin(c, path)]; c = c[shapely.distance(mids[c], line) <= 40]
            if LN[c].sum() < .6 * LN[path].sum() or LN[c].sum() > 1.6 * LN[path].sum(): why['other carriageway not clear'] = why.get('other carriageway not clear', 0) + 1; continue
            member = list(path) + list(c); length = LN[path].sum()
        elif not both and not oneway: why['one direction on a line for both'] = why.get('one direction on a line for both', 0) + 1; continue
        else: member, length = path, LN[path].sum()
        S2.append(dict(section_id=a.site_id, site_id=a.site_id, site_id_2=pair.get(a.site_id), road=rd[i], directions='both' if both else 'one', carriageways=2 if both and oneway else 1, basis='walked from the counter', ends='; '.join(sorted(set(ends))), length_m=length, road_kind='provincial road', source_id=str(a.source_id))); M2 += [(a.site_id, k.segment_id[j]) for j in member]
    S2, M2 = pd.DataFrame(S2), pd.DataFrame(M2, columns=['section_id', 'segment_id']); S2 = S2.join(attributes(M2, r).drop(columns='line_m'), on='section_id'); print('NL provinces', len(S2), 'sections of', len(t), 'counting places;', why)
    return pd.concat([S, S2], ignore_index=True), pd.concat([M, M2], ignore_index=True)

def belgium():
    s = P_('count_sites', 'BE').set_index('site_id'); g = P_('count_site_segments', 'BE'); r = P_('road_segments', 'BE', ['segment_id', 'road', 'road_type', 'length_m', 'max_speed', 'lanes', 'width_m', 'built_up_area']); q = g[g.rule.astype(str).eq('drawn shape')]; M = q[['site_id', 'segment_id']].rename(columns={'site_id': 'section_id'}); n = M.segment_id.value_counts(); A = attributes(M, r)
    S = pd.DataFrame(dict(section_id=A.index, site_id=A.index, road=s.road.astype(object).reindex(A.index).values, road_kind='motorway', directions='one', carriageways=1, basis='drawn by the source', source_id='verkeerscentrum')); S = pd.concat([S, A.reset_index(drop=True).rename(columns={'line_m': 'length_m'})], axis=1); V = json.load(open(RAW + 'verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json'))['geometry']; S['own_m'] = S.section_id.map({'BE-V' + str(f['id']): shapely.length(shapely.geometry.shape(f['g']).buffer(0)) / 2 for lay in sorted(V) for f in V[lay]}).round(); print('BE motorways', len(S), 'sections; segments in two sections', int((n > 1).sum()))
    v = P_('section_volumes', 'BE', ['volume_id', 'road', 'road_part', 'directions', 'length_m', 'vehicles_per_day', 'level_year', 'source_id']); g = P_('section_volume_segments', 'BE'); g = g[g.main_section.astype(str).eq('yes')]; v = v[v.road_part.astype(str).eq('main carriageway') & ~v.road.astype(str).str.startswith('A') & v.volume_id.isin(g.volume_id)]; g = g[g.volume_id.isin(v.volume_id) & ~g.segment_id.isin(M.segment_id)].sort_values(['segment_id', 'share_of_segment', 'volume_id'], ascending=[True, False, True], kind='stable').drop_duplicates('segment_id')      # a segment belongs to the section that covers most of it
    M2 = g[['volume_id', 'segment_id']].rename(columns={'volume_id': 'section_id'}); A = attributes(M2, r); v = v.set_index('volume_id').reindex(A.index); two = g.rule.astype(str).eq('other carriageway').groupby(g.volume_id).any().reindex(A.index).values
    S2 = pd.DataFrame(dict(section_id=A.index, road=v.road.astype(object).values, road_kind='regional road', directions=v.directions.astype(str).values, carriageways=np.where(two, 2, 1), basis='volume of 2019', source_id=v.source_id.astype(str).values, volume_2019=v.vehicles_per_day.values)); S2 = pd.concat([S2, A.reset_index(drop=True)], axis=1); q = g.merge(r[['segment_id', 'length_m', 'road_type']], on='segment_id'); dual, oth = q.road_type.astype(str).isin(['motorway', 'separate carriageways, no motorway']), q.rule.astype(str).eq('other carriageway'); f = lambda k: q[k].groupby('volume_id').length_m.sum().reindex(A.index).fillna(0).values
    son, soth, don, doth = f(~dual & ~oth), f(~dual & oth), f(dual & ~oth), f(dual & oth); src = v.length_m.astype(float).values; both = (don > 0) & (doth > 0); line = (doth == 0) & (don > .5 * (son + don)) & (son + don > 1.5 * src)      # line: both carriageways lie on the line of the source
    S2['length_m'] = np.where(line, son + soth / 2 + don / 2, son + soth / 2 + np.where(both, (don + doth) / 2, don + doth)); S2.loc[line, 'carriageways'] = 2; S2 = S2.drop(columns='line_m'); one_ = S2.directions.eq('one') & (S2.carriageways.eq(2) | (q.assign(x=q.road_type.astype(str).eq('one carriageway') * q.length_m).groupby('volume_id').x.sum() / q.groupby('volume_id').length_m.sum()).reindex(A.index).gt(.5).values); S2.loc[one_, 'volume_2019'] = np.nan; S2.loc[one_, 'directions'] = 'both'; print('volume of one direction and crashes of both, volume left empty', int(one_.sum()), S2.section_id[one_].tolist()); print('BE regional roads', len(S2), 'sections', round(S2.length_m.sum() / 1000), 'km'); return pd.concat([S, S2], ignore_index=True), pd.concat([M, M2], ignore_index=True)

ONE = {'against an obstacle off the carriageway', 'single driver, no obstacle (falls included)', 'against an obstacle on the carriageway', 'fixed object', 'single vehicle', 'loose object', 'left the carriageway to the right', 'left the carriageway to the left', 'obstacle on the carriageway'}; REAR = {'2 drivers, rear-end', 'chain collision, 3 or more drivers', 'rear-end', 'vehicle moving ahead or waiting'}; NOTYPE = {'unknown', 'type not recorded', 'other or unknown', 'other'}

def free_of_overlap(S, M):
    """yes for a choice of sections that share no segment with each other: first the longest series of volumes, then the longest section, then the longest shape that the source draws (own_m, Belgium: two stretches can lie on one long segment, and the segment is counted for both)"""
    key = 'link_id' if 'link_id' in M else 'segment_id'; part = M.groupby('section_id')[key].agg(list); taken, yes = set(), set()
    for k in S.assign(own_m=S.own_m if 'own_m' in S else 0.).sort_values(['years_with_volume', 'length_m', 'own_m', 'section_id'], ascending=[False, False, False, True], kind='stable').section_id:
        if not taken.intersection(part[k]): yes.add(k); taken.update(part[k])
    return np.where(S.section_id.isin(yes), 'yes', 'no')

def years(cc, S, M):
    c = P_('crashes', cc, ['crash_id', 'year', 'severity', 'injury_crash', 'collision', 'lorry', 'goods_vehicle', 'pedestrian', 'bicycle', 'motorcycle_moped', 'link_id', 'nuts3']); key = 'link_id'
    if cc != 'DE': key = 'segment_id'; c = c.merge(P_('crash_segments', cc, ['crash_id', 'segment_id', 'certain', 'junction_id']), on='crash_id'); c = c[c.segment_id.notna()]
    else: c = c[c.link_id.notna()]; c['link_id'] = c.link_id.astype('int64')
    q = M.merge(c, on=key); sv, k = q.severity.astype(str), q.collision.astype(str); inj = q.injury_crash.eq(1); F = dict(crashes_injury=inj, crashes_fatal=sv.eq('fatal'), crashes_serious=sv.eq('serious'), crashes_slight=sv.eq('slight'), crashes_damage_only=sv.eq('damage only'), injury_one_vehicle=inj & k.isin(ONE), injury_rear_end=inj & k.isin(REAR), injury_type_unknown=inj & k.isin(NOTYPE), injury_lorry=inj & q.lorry.eq(1).fillna(False).astype(bool), injury_pedestrian_or_bicycle=inj & (q.pedestrian.eq(1).fillna(False) | q.bicycle.eq(1).fillna(False)).astype(bool))
    if cc != 'DE': F['injury_segment_certain'] = inj & q.certain.astype(str).eq('yes'); F['injury_at_junction'] = inj & q.junction_id.notna()
    z = pd.DataFrame({n: np.asarray(v, 'int32') for n, v in F.items()}); z['section_id'], z['year'] = q.section_id.values, q.year.values.astype(int); z = z.groupby(['section_id', 'year']).sum(); t = P_('traffic_per_year', cc, ['site_id', 'year', 'vehicles_per_day', 'heavy_per_day', 'method', 'series', 'value_plausible', 'heavy_plausible', 'jump_check', 'jump_nearby', 'months_used']); t['year'] = t.year.astype(int); t = t.set_index(['site_id', 'year'])
    I = pd.MultiIndex.from_product([S.section_id, YEARS[cc]], names=['section_id', 'year']); o = pd.DataFrame(index=I).reset_index(); st = S.set_index('section_id'); a = t.reindex(pd.MultiIndex.from_arrays([o.section_id.map(st.site_id), o.year])).reset_index(drop=True); b = t.reindex(pd.MultiIndex.from_arrays([o.section_id.map(st.site_id_2), o.year])).reset_index(drop=True) if 'site_id_2' in st else None
    for f in a.columns:
        o[f] = a[f].astype(object if a[f].dtype.kind not in 'fiu' and str(a[f].dtype) not in ('Int8', 'Int16', 'Int32', 'Int64', 'Float64') else 'float64').values
    if b is not None:      # both directions of one line: the sum of the two, and the worse of the two marks
        two = o.section_id.map(st.site_id_2).notna().values
        for f in ('vehicles_per_day', 'heavy_per_day'): o.loc[two, f] = a[f].astype(float).values[two] + b[f].astype(float).values[two]
        for f, bad in (('value_plausible', ['no', 'doubtful']), ('heavy_plausible', ['no', 'doubtful']), ('jump_check', ['two methods', 'one method'])):
            for w in reversed(bad): o.loc[two & b[f].astype(object).eq(w).values & ~o[f].isin(bad[:bad.index(w)]).values, f] = w
        o.loc[two & (a.method.astype(object).values != b.method.astype(object).values), 'method'] = 'the two directions differ'
        gone = two & o.vehicles_per_day.isna().values; o.loc[gone, [c for c in ('method', 'series', 'value_plausible', 'heavy_plausible', 'jump_check', 'jump_nearby', 'months_used') if c in o]] = None      # no volume of both directions
    n = z.reindex(I); full = np.array([y >= START.get(str(r_)[:3], 2017) if cc == 'DE' else True for r_, y in zip(o.section_id.map(st.nuts3), o.year)])
    for f in z.columns: o[f] = pd.array(np.where(full, n[f].fillna(0).values, 0), 'Int32'); o.loc[~full, f] = pd.NA
    for f, src in (('injury_lorry', 'lorry'), ('injury_pedestrian_or_bicycle', 'pedestrian')):      # years in which the source does not give the kind of vehicle
        no = c.groupby(c.year.astype(int))[src].apply(lambda v: v.notna().mean()); o.loc[o.year.isin(no.index[no == 0]), f] = pd.NA
    if cc == 'DE': o['crashes_damage_only'] = pd.array([pd.NA] * len(o), 'Int32')
    if cc == 'BE': o['crashes_damage_only'] = pd.array([pd.NA] * len(o), 'Int32')
    if cc == 'NL': o['injury_at_junction'] = pd.array([pd.NA] * len(o), 'Int32')      # the source gives a crash on a junction no segment, so none of them is counted here
    if cc == 'NL': o['crashes_serious'] = o['crashes_slight'] = pd.array([pd.NA] * len(o), 'Int32')
    # vehicle kilometres need a whole year: a year made from fewer than twelve months has none, because its months can differ from the others
    whole = pd.to_numeric(o.months_used, errors='coerce').fillna(12).ge(12); o['million_vehicle_km'] = (o.vehicles_per_day.astype(float) * o.section_id.map(st.length_m).astype(float) / 1000 * np.where(o.year % 4 == 0, 366, 365) / 1e6).round(4).where(whole); return o

ORDER = ['section_id', 'country', 'nuts3', 'municipality', 'road', 'road_label', 'road_kind', 'directions', 'carriageways', 'basis', 'ends', 'length_m', 'parts', 'max_speed', 'max_speed_known', 'lanes', 'lanes_known', 'width_m', 'built_up_share', 'volume_2019', 'years_with_volume', 'crashes_injury', 'site_id', 'site_id_2', 'no_overlap', 'source_id', 'lon', 'lat']
def typed(d):
    """a text field without a value in a country stays a text field, a count stays a whole number"""
    d = d.copy()
    for k in d.columns.intersection(['municipality', 'ends', 'site_id_2', 'segment_id', 'series']): d[k] = d[k].astype(object).where(d[k].notna(), None).astype('string')
    for k in d.columns.intersection(['injury_segment_certain', 'injury_at_junction']): d[k] = d[k].astype('Int32')
    return d

YORDER = ['section_id', 'country', 'nuts3', 'year', 'vehicles_per_day', 'heavy_per_day', 'million_vehicle_km', 'method', 'series', 'months_used', 'value_plausible', 'heavy_plausible', 'jump_check', 'jump_nearby', 'crashes_injury', 'crashes_fatal', 'crashes_serious', 'crashes_slight', 'crashes_damage_only', 'injury_one_vehicle', 'injury_rear_end', 'injury_type_unknown', 'injury_lorry', 'injury_pedestrian_or_bicycle', 'injury_segment_certain', 'injury_at_junction']

def main(cc):
    S, M = {'BE': belgium, 'NL': netherlands, 'DE': germany}[cc](); s = P_('count_sites', cc, ['site_id', 'nuts3', 'municipality', 'road_label', 'lon', 'lat']).set_index('site_id'); at = {k: S.site_id.map(s[k].astype(object)) for k in s} if 'site_id' in S else {}
    if cc == 'BE': v = P_('section_volumes', 'BE', ['volume_id', 'nuts3', 'municipality', 'road_label', 'lon', 'lat']).set_index('volume_id'); at = {k: at[k].where(at[k].notna(), S.section_id.map(v[k].astype(object))) for k in at}
    for k, v in at.items(): S[k] = v
    S['country'] = cc; S['length_m'] = S.length_m.round(1)
    for k in ('max_speed_known', 'lanes_known', 'built_up_share', 'width_m'): S[k] = S[k].astype(float).round(3 if k != 'width_m' else 2) if k in S else np.nan
    Y = years(cc, S, M); Y['country'] = cc; Y['nuts3'] = Y.section_id.map(S.set_index('section_id').nuts3); S['years_with_volume'] = S.section_id.map(Y[Y.vehicles_per_day.notna()].groupby('section_id').size()).fillna(0).astype('Int16'); S['crashes_injury'] = S.section_id.map(Y.groupby('section_id').crashes_injury.sum()).astype('Int32')
    S['no_overlap'] = free_of_overlap(S, M)
    for k in ('lon', 'lat', 'max_speed', 'lanes', 'volume_2019'): S[k] = S[k].astype(float) if k in S else np.nan
    for k, t in (('carriageways', 'Int8'), ('parts', 'Int16')): S[k] = S[k].astype(t)
    S = S.reindex(columns=ORDER); Y = Y.reindex(columns=YORDER); Y['year'] = Y.year.astype('Int16'); assert S.section_id.is_unique and not Y.duplicated(['section_id', 'year']).any()
    S, Y = typed(S), typed(Y)
    save(S, 'road_sections', cc, ('nuts3', 'section_id')); save(Y, 'road_section_years', cc, ('nuts3', 'section_id', 'year')); M = M.copy(); M['country'] = cc; M['nuts3'] = M.section_id.map(S.set_index('section_id').nuts3); M = M.reindex(columns=['section_id', 'country', 'nuts3', 'segment_id', 'link_id']); M['link_id'] = M.link_id.astype('Int64'); M = typed(M); save(M, 'road_section_segments', cc, ('nuts3', 'section_id'))
if __name__ == '__main__':
    for cc in (sys.argv[1:] or ['BE', 'NL', 'DE']): main(cc)
