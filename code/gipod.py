# Works on the public domain of Flanders since January 2021 (GIPOD event stream): validated records with an effect on motor traffic. Added to the works of Belgium.
# Usage: python gipod.py
from common import *
RAWF = sorted(glob.glob(NEW + 'be_gipod/gipod_hindrances_*.json*'))[-1]
txt_ = gzip.open(RAWF, 'rt', encoding='utf-8').read() if RAWF.endswith('.gz') else open(RAWF, encoding='utf-8').read()
def records():                                                        # one record at a time, so that the file never stands in memory as objects
    dec = json.JSONDecoder(); i = txt_.index('"records":{') + 11
    while txt_[i] == '"': k = txt_.index('"', i + 1); r, e = dec.raw_decode(txt_, k + 2); yield txt_[i + 1:k], r; i = e + 1 if txt_[e] == ',' else e
A = pd.read_parquet(OUT + 'data/works/BE.parquet'); A = A[A.source_id != 'gipod'].reset_index(drop=True)
site = {g: s for g, s in zip(A.gipod_id, A.site_key) if isinstance(g, str) for g in g.split(';')}
from pyproj import Transformer
T = Transformer.from_crs(L72, WGS, always_xy=True); R = []
def crossed(W):
    # centre of the repaired outline, in degrees, when the largest part of the outline as published crosses itself; None when it does not
    g = max(getattr(W, 'geoms', [W]), key=lambda p: p.area)
    if g.is_valid: return None
    c = shapely.make_valid(g).centroid; return (c.x, c.y)
MASK = [(1, 'no motor traffic'), (2, 'local traffic only'), (4, 'closed in one direction'), (8, 'fewer lanes'), (16, 'alternating traffic'), (32, 'narrowed lanes')]
for i, (k, r) in enumerate(records()):
    t, status, ev, mask, s, e, np_, ty, rel, desc, owner, rings = r[:12]
    P = [np.array(q, float).reshape(-1, 2) for q in rings or [] if len(q) >= 6]
    if P: a = [shapely.polygons(p) for p in P if len(p) >= 3]; g = max(a, key=lambda v: abs(v.area)); c = g.centroid if g.area > 0 else shapely.Point(P[0].mean(0)); W = shapely.transform(shapely.simplify(shapely.MultiPolygon([v for v in a if v.area > 0]) if sum(v.area > 0 for v in a) > 1 else g, 3), lambda z: np.column_stack(T.transform(z[:, 0], z[:, 1])).round(5)) if g.area > 0 else None; w = shapely.to_wkt(W, rounding_precision=5) if W is not None else None; f = crossed(W) if W is not None else None; c = shapely.make_valid(g).centroid if f is None and g.area > 0 and not shapely.box(*g.bounds).buffer(10).contains(c) else c      # an outline that crosses itself only before it is simplified
    else: c = w = f = None
    clo = 'full carriageway' if mask & 1 else 'closed except local traffic' if mask & 2 else 'one direction closed' if mask & 4 else 'narrowed lanes' if mask == 32 else 'lanes'      # narrower lanes alone close nothing
    R.append(('BE-G' + str(k), {'Work': 'other', 'Groundwork': 'other', 'Event': 'event'}.get(ty, 'other'), {'Work': 'works above ground', 'Groundwork': 'excavation', 'Event': 'event'}.get(ty, ty), '; '.join(n for b, n in MASK if mask & b), owner, ((s or '')[:16].replace('T', ' ') or None) if (s or '9') > '2000' else None, (e or '')[:16].replace('T', ' ') or None, clo, np_, site.get(str(k)) or site.get(str(rel)) or 'GIPOD-' + str(rel or k), str(k), c.x if c is not None else np.nan, c.y if c is not None else np.nan, w, *(f or (np.nan, np.nan)), status, (s or '9') < '2000'))
d = pd.DataFrame(R, columns='work_id kind action source_type owner start end closure periods site_key gipod_id x y wkt fx fy status_source early'.split()); del R, txt_
d['lon'], d['lat'] = to_wgs(d.x, d.y, L72)
# An outline that crosses itself has its centre outside of the place: the centre of the repaired outline replaces it when the two are more than 1 m apart. The points are those of the versions since 1.2.3
far = np.hypot((d.lat - d.fy) * 111000, (d.lon - d.fx) * 111000 * np.cos(np.radians(d.fy))) > 1; n0 = nuts3(d.lon.values, d.lat.values, 'BE'); d['lon'] = d.lon.where(~far, d.fx.round(6)); d['lat'] = d.lat.where(~far, d.fy.round(6))
# early: a start before the year 2000 is left out as a mistake, but such a record is not planned
d['country'] = 'BE'; d['nuts3'] = nuts3(d.lon.values, d.lat.values, 'BE'); d['status'] = np.where(d.end.notna() & (d.end < '2026-12-22'), 'period over', np.where(d.start.isna() & d.end.isna(), 'no dates', np.where(~d.early & (d.start.fillna('9') > '2026-12-22'), 'planned', np.where(d.end.isna(), 'period over', 'under way')))); d['date_precision'] = 'minute, permitted period'; d['detour'] = 'not recorded'; d['source_id'] = 'gipod'; d['periods'] = pd.array(d.periods.where(d.periods > 0), dtype='Int32')      # number of periods inside start and end
print('GIPOD', len(d), d.closure.value_counts().to_dict(), d.action.value_counts().to_dict(), 'also in AWV', int(d.site_key.str.startswith('AWV').sum()), 'no place', int(d.lon.isna().sum())); print(d.start.str[:4].value_counts().sort_index().to_dict())
for k in A.columns:
    if k not in d: d[k] = None
A = pd.concat([A, d[A.columns]], ignore_index=True); assert A.work_id.is_unique
for k in ('lanes_open', 'periods'): A[k] = pd.to_numeric(A[k]).astype('Int32')
# Rows of one region with the same start keep the order of the earlier versions, in which they were sorted by the region of the centre before the repair
A['n0'] = np.concatenate([A.nuts3.values[:len(A) - len(d)], n0]); A = A.sort_values(['n0', 'start'], kind='stable', na_position='last').drop(columns='n0'); save(A, 'works', 'BE', ('nuts3', 'start'))
