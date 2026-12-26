# Table road_junctions: every place where three or more roads for motor vehicles meet, with its roads and its crashes, places without a crash included. Fills junction_group of crash_segments for Belgium.
# Usage: python add_junctions.py [BE] [NL] (after add_links.py and add_section_segments.py)
"""A junction is a group of nodes of the road network. Node: a point where three or more lines for motor vehicles meet. One junction of roads with separate carriageways has several nodes.
Netherlands: the source numbers the nodes of one junction together (code K); this number is the junction, and a node without a number is a junction of its own.
Belgium (Flanders and Brussels): the register has no such number. Nodes joined by a line of at most JOIN metres, or by a line of a roundabout, are one junction. methods/test_junctions.py tests this rule on the Netherlands against the numbers of the source.
Legs: lines that leave the group, where two lines of one direction each and with less than 30 degrees between them are one leg (the two carriageways of one road)."""
from common import *
import json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from pyproj import Transformer
JOIN = 20.; NEW = RAW + 'raw_be_nl_de/'
P_ = lambda t, c, k=None: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', columns=k)
NOMOTOR = {'NL': {'cycle path', 'footpath', 'pedestrian area', 'bus lane', 'parking place', 'parking place with petrol station', 'bicycle ferry', 'car ferry', 'bridleway', 'gore area'}, 'BE': {'foot or cycle path', 'tramway', 'ferry', 'unpaved road', 'entrance of a car park or service', 'maintenance road'}}
DUAL = {'motorway', 'separate carriageways, no motorway'}      # Flanders: the register gives the direction of few lines; a line of these classes is one carriageway
ROUND = {'roundabout', 'turbo roundabout', 'large roundabout', 'mini roundabout', 'traffic square'}

def ends_nl():
    """x and y of both ends of each line (RD)"""
    from register import dutch_lines
    d = dutch_lines(); g = d.g.values; s, e = shapely.get_coordinates(shapely.get_point(g, 0)), shapely.get_coordinates(shapely.get_point(g, -1)); return pd.DataFrame(dict(segment_id=d.segment_id.values, x0=s[:, 0], y0=s[:, 1], x1=e[:, 0], y1=e[:, 1], len=shapely.length(g)))

def ends_be():
    from register import segments
    L = []
    for g, w in pd.read_csv(RAW + 'added_2026_12/brr_segments_speed.csv', usecols=['gid', 'geom']).itertuples(index=False): c = shapely.get_coordinates(shapely.line_merge(shapely.from_wkt(w))); L.append((f'BE-B{g}', *c[0], *c[-1], np.hypot(*np.diff(c, axis=0).T).sum()))
    for i, xy, p in segments(): c = np.asarray(xy, float)[:, :2]; L.append((f'BE-F{i}', *c[0], *c[-1], np.hypot(*np.diff(c, axis=0).T).sum()))
    return pd.DataFrame(L, columns=['segment_id', 'x0', 'y0', 'x1', 'y1', 'len']).drop_duplicates('segment_id')

def lines(cc):
    """lines for motor vehicles with both nodes"""
    k = 'carriageway_kind' if cc == 'NL' else 'road_type'; r = P_('road_segments', cc, ['segment_id', 'road', 'road_label', 'street', 'municipality', 'nuts3', 'manager_type', 'max_speed', 'built_up_area', 'one_way', 'node_from', 'node_to', 'access', k]).rename(columns={k: 'kind'}); r['kind'] = r.kind.astype(object); r = r[r.node_from.notna() & r.node_to.notna() & ~r.kind.isin(NOMOTOR[cc])]
    if cc == 'BE': r = r[~r.access.astype(str).isin(['private', 'no entry', 'not possible'])]
    r = r[~(r.node_from.astype(str).eq('BE-NB0') | r.node_to.astype(str).eq('BE-NB0'))]      # Brussels: 0 stands for no node
    return r.drop(columns='access').merge(ends_nl() if cc == 'NL' else ends_be(), on='segment_id').reset_index(drop=True)

def group(r, join, extra=None):
    """nodes with three or more lines, and the number of the group of each: joined by a line of at most `join` metres or by a line of a roundabout"""
    e = pd.concat([r.node_from, r.node_to]).astype(object); n = e.value_counts(); r_ = r.kind.isin(ROUND).values; core = pd.Index(n.index[n >= 3]); a, b = core.get_indexer(r.node_from.astype(object)), core.get_indexer(r.node_to.astype(object)); k = (a >= 0) & (b >= 0) & (a != b) & ((r.len.values <= join) | r_); g = connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), shape=(len(core), len(core))), directed=False)[1]; return pd.Series(g, index=core), n

def legs(b, one):
    """number of legs from the bearings (degrees) of the lines that leave the group; one: line of one direction"""
    o = np.argsort(b); b, one = b[o], one[o]; n = len(b)
    if n < 2: return n
    used = np.zeros(n, bool); k = 0
    for i in range(n):
        if used[i]: continue
        used[i] = True; k += 1
        if one[i]:
            d = np.abs((b - b[i] + 180) % 360 - 180); c = [j for j in np.argsort(d) if not used[j] and one[j] and d[j] < 30]
            if c: used[c[0]] = True
    return k

def main(cc):
    r = lines(cc); g, n = group(r, JOIN); print(cc, 'lines', len(r), 'nodes with three or more lines', len(g), 'groups by the rule', g.nunique(), flush=True)
    if cc == 'NL':      # the number of the source, for every node
        z = zipfile.ZipFile(NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); u = pd.read_csv(z.open('01-01-2026_31-12-2025/Netwerkgegevens/juncties.txt'), usecols=['JTE_ID', 'SLE_TYPE', 'SLE_NUMMER'], dtype={'SLE_TYPE': str}).drop_duplicates('JTE_ID', keep='last').set_index('JTE_ID'); i = pd.Series(g.index).str[4:].astype('int64').values; q = u.reindex(i); name = pd.Series(np.where(q.SLE_TYPE.eq('K').values, 'NL-G' + q.SLE_NUMMER.fillna(0).astype('int64').astype(str).values, g.index.astype(object)), index=g.index)
    else: name = 'BE-J' + pd.Series(g.index.astype(object), index=g.index).str[3:].groupby(g.values).transform('min')
    a, b = r.node_from.astype(object).map(name), r.node_to.astype(object).map(name); out = []
    for side, x, y, near, far in ((a, 'x0', 'y0', 0, 1), (b, 'x1', 'y1', 1, 0)):      # the lines that leave a group, seen from their end in it
        k = side.notna() & (a.values != b.values); out.append(pd.DataFrame(dict(j=side[k].values, i=np.flatnonzero(k), x=r[x][k].values, y=r[y][k].values, bx=r[f'x{far}'][k].values, by=r[f'y{far}'][k].values)))
    o = pd.concat(out, ignore_index=True); o['bearing'] = np.degrees(np.arctan2(o.bx - o.x, o.by - o.y)) % 360
    for c in ('road_label', 'road', 'manager_type', 'max_speed', 'built_up_area', 'one_way', 'kind', 'municipality', 'nuts3', 'segment_id'): o[c] = r[c].astype(object).values[o.i]
    inside = pd.DataFrame(dict(j=a.values, ring=r.kind.isin(ROUND).values))[(a.notna() & (a.values == b.values)).values]; xy = pd.concat([pd.DataFrame(dict(node=r.node_from.astype(object), x=r.x0, y=r.y0)), pd.DataFrame(dict(node=r.node_to.astype(object), x=r.x1, y=r.y1))]).drop_duplicates('node').set_index('node').reindex(name.index); c = xy.groupby(name.values).mean(); size = name.value_counts()
    o = o.sort_values(['j', 'bearing'], kind='stable'); G = o.groupby('j', sort=True); t = pd.DataFrame(dict(lines_out=G.size())); one = (o.one_way.eq('yes') | (o.one_way.isna() & o.kind.isin(DUAL))).values; ix = np.r_[0, np.flatnonzero(o.j.values[1:] != o.j.values[:-1]) + 1, len(o)]; be = o.bearing.values; t['legs'] = [legs(be[p:q], one[p:q]) for p, q in zip(ix[:-1], ix[1:])]; t = t[t.legs >= 3]
    t['nodes'] = size.reindex(t.index); t['roundabout'] = np.where(t.index.isin(o.j[o.kind.isin(ROUND)]) | t.index.isin(inside.j[inside.ring]), 'yes', 'no'); w = o[o.j.isin(t.index)]; G = w.groupby('j', sort=True); t['roads'] = w[w.road_label.notna()].drop_duplicates(['j', 'road_label']).sort_values(['j', 'road_label']).groupby('j').road_label.agg('; '.join); sp = w.assign(v=pd.to_numeric(w.max_speed, errors='coerce').astype(float)).groupby('j').v; t['max_speed_highest'], t['max_speed_lowest'] = sp.max(), sp.min()
    m = w.manager_type.astype(object).fillna(''); rank = m.map({'state': 4, 'region': 3, 'province': 2}).fillna(1).where(m.ne(''), 0); t['highest_manager'] = rank.groupby(w.j.values).max().map({4: 'state', 3: 'region', 2: 'province', 1: 'municipality or other', 0: None}); v = w.built_up_area.astype(object); v = v[v.notna()]; u = v.map({'yes': 1., 'no': 0.}).fillna(.5).groupby(w.j[v.index].values).agg(['min', 'max']).reindex(t.index); t['built_up_area'] = np.where(u['min'].isna(), None, np.where(u['min'].eq(1), 'yes', np.where(u['max'].eq(0), 'no', 'partly'))); f = G[['municipality', 'nuts3']].first(); t = t.join(f); T = Transformer.from_crs(28992 if cc == 'NL' else 31370, 4326, always_xy=True); q = c.reindex(t.index); t['lon'], t['lat'] = T.transform(q.x.values, q.y.values)
    # junctions of one roundabout: connected by lines of a roundabout
    y = r[r.kind.isin(ROUND)]; ra, rb = y.node_from.astype(object), y.node_to.astype(object); nn = pd.Index(pd.unique(np.r_[ra.values, rb.values])); lab = connected_components(coo_matrix((np.ones(len(y)), (nn.get_indexer(ra), nn.get_indexer(rb))), shape=(len(nn), len(nn))), directed=False)[1]; v = pd.DataFrame(dict(ring=lab, j=pd.Series(nn).map(name).values)).dropna(); v = v[v.j.isin(t.index)]; first = v.groupby('ring').j.transform('min'); t['roundabout_group'] = v.assign(f=first).drop_duplicates('j').set_index('j').f.reindex(t.index)
    k = P_('crash_segments', cc)
    if cc == 'BE': k['junction_group'] = k.junction_id.astype(object).map(name); save(k, 'crash_segments', cc, ('nuts3', 'crash_id', 'segment_id'))
    h = k[k.junction_group.notna()][['crash_id', 'junction_group']].drop_duplicates('crash_id').merge(P_('crashes', cc, ['crash_id', 'severity', 'injury_crash', 'pedestrian', 'bicycle']), on='crash_id'); sv, inj = h.severity.astype(str), h.injury_crash.eq(1); z = pd.DataFrame(dict(crashes_injury=inj, crashes_fatal=sv.eq('fatal'), crashes_serious=sv.eq('serious'), crashes_slight=sv.eq('slight'), crashes_damage_only=sv.eq('damage only'), injury_pedestrian_or_bicycle=inj & (h.pedestrian.eq(1).fillna(False) | h.bicycle.eq(1).fillna(False)).astype(bool))).astype('int32').groupby(h.junction_group.astype(str).values).sum(); lost = z[~z.index.isin(t.index)]; print(cc, 'junctions', len(t), 'with roundabout', int((t.roundabout == 'yes').sum()), 'injury crashes on them', int(z.reindex(t.index).crashes_injury.sum()), 'on nodes that are no junction by this definition', int(lost.crashes_injury.sum()), flush=True)
    for v in z: t[v] = z[v].reindex(t.index).fillna(0).astype('Int32') if not (cc == 'BE' and v == 'crashes_damage_only') and not (cc == 'NL' and v in ('crashes_serious', 'crashes_slight')) else pd.array([pd.NA] * len(t), 'Int32')
    t['first_year'], t['last_year'] = (2016 if cc == 'NL' else 2017), 2025; t.index.name = 'junction_id'; t = t.reset_index(); t['country'] = cc; t['source_id'] = 'rws_wkd' if cc == 'NL' else np.where(t.junction_id.str.startswith('BE-JNB'), 'brussels_segments', 'wegenregister')
    for v in ('nodes', 'legs', 'lines_out', 'first_year', 'last_year'): t[v] = t[v].astype('Int16')
    t = t[['junction_id', 'country', 'nuts3', 'municipality', 'legs', 'lines_out', 'nodes', 'roundabout', 'roundabout_group', 'roads', 'highest_manager', 'max_speed_highest', 'max_speed_lowest', 'built_up_area', 'first_year', 'last_year', 'crashes_injury', 'crashes_fatal', 'crashes_serious', 'crashes_slight', 'crashes_damage_only', 'injury_pedestrian_or_bicycle', 'source_id', 'lon', 'lat']]; assert t.junction_id.is_unique; t['lon'], t['lat'] = t.lon.round(6), t.lat.round(6); save(t, 'road_junctions', cc, ('nuts3', 'junction_id'))
if __name__ == '__main__':
    for cc in (sys.argv[1:] or ['BE', 'NL']): main(cc)
