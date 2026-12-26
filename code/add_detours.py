# Detours of the Dutch works: the lines of the records ReroutingManagement in the planning feed of NDW, one row per record. Writes data/detours/NL.parquet with the fields of the Belgian table and the ones that only the feed has.
# Usage: python add_detours.py (after works.py and other_tables.py)
from common import *
import xml.etree.ElementTree as ET, pyogrio
from pyproj import Transformer
XT = '{http://www.w3.org/2001/XMLSchema-instance}type'; loc = lambda t: t.split('}')[1]; RDT = Transformer.from_crs(WGS, RD, always_xy=True); metres = lambda g: shapely.transform(g, lambda c: np.column_stack(RDT.transform(c[:, 0], c[:, 1])))
tx = lambda r, n: [e.text.strip() for e in r.iter() if loc(e.tag) == n and e.text and e.text.strip()]; first = lambda r, n: next(iter(tx(r, n)), None); words = lambda t: re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', t).lower()
w = pd.read_parquet(OUT + 'data/works/NL.parquet', columns=['work_id', 'site_key']); site = dict(zip(w.site_key, w.work_id)); R, J = [], []
for ev, s in ET.iterparse(gzip.open(NEW + 'nl_ndw/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz')):
    if loc(s.tag) != 'situation': continue
    if s.get('id') in site:
        n = 0
        for r in s:
            if not r.get(XT, '').endswith('ReroutingManagement'): continue
            A = [np.array(t.split(), float).reshape(-1, 2)[:, ::-1] for e in r.iter() if loc(e.tag) == 'alternativeRoute' for t in tx(e, 'posList')]; A = [a for a in A if len(a) > 1 and np.ptp(a, axis=0).max() > 0]      # a line of length zero shows no route
            if not A: continue
            n += 1; v = set(tx(r, 'vehicleType')); g = shapely.union_all([shapely.LineString(a) for a in A]); g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g; m = metres(g)
            for a in A:                                               # straight pieces of more than 1.5 km, tested below
                p = np.column_stack(RDT.transform(a[:, 0], a[:, 1])); l = np.hypot(*np.diff(p, axis=0).T); J += [(len(R), *p[i], *p[i + 1]) for i in np.flatnonzero(l > 1500)]
            R.append((f"NL-D{s.get('id')}-{n}", 'detour of a works site', s.get('id'), for_whom(v), float(round(shapely.length(m))), 'ndw_planned_works', *shapely.get_coordinates(shapely.centroid(m))[0], shapely.to_wkt(shapely.simplify(g, 5e-5), rounding_precision=5), site[s.get('id')], 'yes' if first(r, 'signedRerouting') == 'true' else None, '; '.join(sorted(map(words, v))) or None, first(r, 'complianceOption')))
    s.clear()
d = pd.DataFrame(R, columns='detour_id kind site_key road_users length_m source_id x y wkt work_id signed vehicles compliance'.split()); assert d.detour_id.is_unique; d['lon'], d['lat'] = to_wgs(d.x, d.y, RD)
# Some lines join two distant points with a straight piece. Such a piece follows a road when at least 80% of 19 points on it lie within 30 m of a road; pieces outside the Netherlands are not tested
q = pd.DataFrame(J, columns=['i', 'x0', 'y0', 'x1', 'y1']); f = np.arange(1, 20) / 20; p = shapely.points((q.x0.values[:, None] + (q.x1 - q.x0).values[:, None] * f).ravel(), (q.y0.values[:, None] + (q.y1 - q.y0).values[:, None] * f).ravel()); box = shapely.STRtree(shapely.buffer(p, 30)); hit = np.zeros(len(p), bool); z = RAW + 'added_2026_12/wkd/Snelheden.gpkg'
for i in range(0, pyogrio.read_info(z)['features'], 200000): hit[np.unique(box.query(shapely.force_2d(pyogrio.read_dataframe(z, columns=[], skip_features=i, max_features=200000).geometry.values), predicate='intersects')[1])] = True
nl = shapely.union_all(np.asarray(regions().query("country == 'NL'").geometry.values)); shapely.prepare(nl); lon, lat = to_wgs(shapely.get_x(p), shapely.get_y(p), RD); inside = shapely.contains_xy(nl, lon, lat).reshape(-1, 19).mean(axis=1) >= .8; bad = hit.reshape(-1, 19).mean(axis=1) < .8
d['line_plausible'] = np.where(d.index.isin(q.i[bad & inside]), 'no', np.where(d.index.isin(q.i[bad & ~inside]), None, 'yes'))
d['country'] = 'NL'; d['nuts3'] = nuts3(d.lon, d.lat, 'NL'); o = pq.read_schema(OUT + 'data/detours/BE.parquet').names; save(d.reindex(columns=[k for k in o if k not in ('vehicles', 'compliance', 'line_plausible')] + ['vehicles', 'compliance', 'line_plausible']), 'detours', 'NL', ('nuts3', 'detour_id'))
print(d.road_users.value_counts().to_dict(), d.line_plausible.value_counts(dropna=False).to_dict(), 'works', d.work_id.nunique())
