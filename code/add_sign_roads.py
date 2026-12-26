# The road of each limit sign, by its segment, and one spelling of the manager. Runs after add_segment_fields.py, add_points.py and add_bridge_places.py and before the clusters. It can be run twice with the same result. Usage: python add_sign_roads.py
# Netherlands: the source names the segment. Flanders: the source gives a point only, so the segment is joined by place: the nearest road of the register for motor vehicles within 15 m, and only when no segment of another street or road lies less than 5 m farther away. segment_distance_m holds the distance of this join. Brussels: no segment.
from common import *
from pyproj import Transformer
from register import segments, NOCAR, street
r = pd.read_parquet(OUT + 'data/road_segments/BE.parquet', columns=['segment_id', 'road']); r = r[r.segment_id.str.startswith('BE-F')].set_index('segment_id').road.astype(object)
g = pd.read_parquet(OUT + 'data/limit_signs/BE.parquet'); g['manager'] = g.manager.astype(object).map(lambda v: re.sub(r'(?<=[a-zé])(?=[A-Z])', ' ', v) if isinstance(v, str) else None); save(g, 'limit_signs', 'BE')      # GemeenteHasselt is written Gemeente Hasselt, as in road_segments
k = np.flatnonzero(g.source_id.astype(str).eq('awv_signs')); x, y = Transformer.from_crs(WGS, L72, always_xy=True).transform(g.lon.values[k].astype(float), g.lat.values[k].astype(float)); pt = shapely.points(x, y); tree = shapely.STRtree(pt); L = []; B = []
def flush():
    if B: l = shapely.linestrings([c for _, c, _ in B]) if len({len(c) for _, c, _ in B}) == 1 else np.array([shapely.LineString(c) for _, c, _ in B]); i, j = tree.query(l, predicate='dwithin', distance=20); L.append(pd.DataFrame(dict(sign=j, d=shapely.distance(l[i], pt[j]), segment=[B[a][0] for a in i], street=[B[a][2] for a in i]))); B.clear()
for i, c, p in segments():
    if p['wegsegmentstatus'] == 'in gebruik' and p['morfologischeWegklasse'] not in NOCAR and len(c) > 1: B.append((i, c, street(p)))
    if len(B) == 50000: flush()
flush(); q = pd.concat(L, ignore_index=True); q['segment_id'] = 'BE-F' + q.segment.astype(str); q = q[q.segment_id.isin(r.index)]; q['road'] = q.segment_id.map(r); q['way'] = q.road.map(lambda v: v[:5] if isinstance(v, str) else None).fillna(q.street).fillna(q.segment_id)
q = q.sort_values(['sign', 'd', 'segment']); f = q.drop_duplicates('sign').set_index('sign'); q['gap'] = q.d - q.sign.map(f.d); q['same'] = q.way == q.sign.map(f.way); near = set(q.sign[~q.same & (q.gap < 5)]); f = f[(f.d <= 15) & ~f.index.isin(near)]
new = pd.DataFrame(dict(street=None, segment_id=None, road=None, segment_distance_m=np.nan), index=range(len(g))).astype({'street': object, 'segment_id': object, 'road': object}); at = k[f.index.values]
for a in ('street', 'segment_id', 'road'): new.loc[at, a] = f[a].values
new.loc[at, 'segment_distance_m'] = f.d.round(1).values; extend('limit_signs', 'BE', new, ['street', 'segment_id', 'road', 'segment_distance_m']); print('signs of Flanders', len(k), 'with a segment', len(f), 'two roads equally near', len(near))
r = pd.read_parquet(OUT + 'data/road_segments/NL.parquet', columns=['segment_id', 'road', 'road_on_signs']); r = r[r.road.notna()].set_index('segment_id'); g = pd.read_parquet(OUT + 'data/limit_signs/NL.parquet', columns=['segment_id']).segment_id.astype(object)
extend('limit_signs', 'NL', pd.DataFrame(dict(road=g.map(r.road_on_signs.astype(object).where(r.road_on_signs.notna(), r.road.astype(object))))), ['road'])
for cc in ('BE', 'NL'):      # one order of the fields, whatever ran before. The municipality and the label of the road come from add_labels.py
    g = pd.read_parquet(f'{OUT}data/limit_signs/{cc}.parquet'); g['manager'] = g.manager.astype(object); new = ['last_seen', 'street', 'segment_id', 'direction_deg', 'road', 'segment_distance_m']; save(g.reindex(columns=[k for k in g if k not in new + ['municipality', 'road_label']] + new), 'limit_signs', cc)
