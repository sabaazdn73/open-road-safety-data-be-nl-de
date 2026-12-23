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
MASK = [(1, 'no motor traffic'), (2, 'local traffic only'), (4, 'closed in one direction'), (8, 'fewer lanes'), (16, 'alternating traffic'), (32, 'narrowed lanes')]
for i, (k, r) in enumerate(records()):
    t, status, ev, mask, s, e, np_, ty, rel, desc, owner, rings = r[:12]
    P = [np.array(q, float).reshape(-1, 2) for q in rings or [] if len(q) >= 6]
    if P: a = [shapely.polygons(p) for p in P if len(p) >= 3]; g = max(a, key=lambda v: abs(v.area)); gv = g if g.is_valid else shapely.make_valid(g); c = gv.centroid if g.area > 0 and gv.area > 0 else shapely.Point(P[0].mean(0)); w = shapely.to_wkt(shapely.transform(shapely.simplify(shapely.MultiPolygon([v for v in a if v.area > 0]) if sum(v.area > 0 for v in a) > 1 else g, 3), lambda z: np.column_stack(T.transform(z[:, 0], z[:, 1])).round(5)), rounding_precision=5) if g.area > 0 else None
    else: c = w = None
    clo = 'full carriageway' if mask & 1 else 'closed except local traffic' if mask & 2 else 'one direction closed' if mask & 4 else 'lanes'
    R.append(('BE-G' + str(k), {'Work': 'other', 'Groundwork': 'other', 'Event': 'event'}.get(ty, 'other'), {'Work': 'works above ground', 'Groundwork': 'excavation', 'Event': 'event'}.get(ty, ty), '; '.join(n for b, n in MASK if mask & b), None, ((s or '')[:16].replace('T', ' ') or None) if (s or '9') > '2000' else None, (e or '')[:16].replace('T', ' ') or None, clo, np_, site.get(str(k)) or site.get(str(rel)) or 'GIPOD-' + str(rel or k), str(k), c.x if c is not None else np.nan, c.y if c is not None else np.nan, w))
d = pd.DataFrame(R, columns='work_id kind action source_type owner start end closure periods site_key gipod_id x y wkt'.split()); del R, txt_
d['lon'], d['lat'] = to_wgs(d.x, d.y, L72); d['country'] = 'BE'; d['nuts3'] = nuts3(d.lon.values, d.lat.values, 'BE'); d['status'] = np.where(d.end.notna() & (d.end < '2026-12-22'), 'period over', np.where(d.start.fillna('9') > '2026-12-22', 'planned', np.where(d.end.isna(), 'period over', 'under way'))); d['date_precision'] = 'minute, permitted period'; d['detour'] = 'not recorded'; d['source_id'] = 'gipod'
print('GIPOD', len(d), d.closure.value_counts().to_dict(), d.action.value_counts().to_dict(), 'also in AWV', int(d.site_key.str.startswith('AWV').sum()), 'no place', int(d.lon.isna().sum())); print(d.start.str[:4].value_counts().sort_index().to_dict())
for k in A.columns:
    if k not in d: d[k] = None
A = pd.concat([A, d[A.columns]], ignore_index=True); assert A.work_id.is_unique; save(A, 'works', 'BE', ('nuts3', 'start'))
