# Kilometre posts of the regional roads of Flanders and Wallonia (table reference_points). A step of its own, because add_ramps.py needs the posts before the bridge clusters exist, and add_network.py needs the clusters.
# Usage: python add_reference_points.py (before add_ramps.py)
from common import *
ADD = RAW + 'added_2026_12/'; J = lambda f: json.load(open(ADD + f))
def geom(g):
    if g is None: return None
    if 'x' in g: return shapely.Point(g['x'], g['y'])
    if 'l' in g: return shapely.MultiLineString(g['l'])
    return shapely.geometry.shape(dict(type=g.get('t', g.get('type')), coordinates=g.get('c', g.get('coordinates'))))
def mid(G, crs):
    G = shapely.force_2d(np.asarray(G, object)); ln = np.isin(shapely.get_type_id(G), (1, 5)); m = shapely.centroid(G); k = np.flatnonzero(ln); a = shapely.line_interpolate_point(shapely.line_merge(G[k]), .5, normalized=True); m[k] = np.where(shapely.is_empty(a) | shapely.is_missing(a), m[k], a); L = np.where(ln, shapely.length(G), np.nan); lon, lat = to_wgs(shapely.get_x(m), shapely.get_y(m), crs); return dict(lon=lon, lat=lat, length_m=np.round(L, 1) if crs != WGS else np.nan)
def out(L, table, cc, key, cols):
    d = pd.concat(L, ignore_index=True) if isinstance(L, list) else L; d = d[np.isfinite(d.lon.astype(float))].copy(); d['country'] = cc; d['nuts3'] = nuts3(d.lon, d.lat, cc); d['lon'] = d.lon.round(6); d['lat'] = d.lat.round(6); assert d[key].is_unique, (table, d[key].duplicated().sum())
    d = d.reindex(columns=[key, 'country', 'nuts3'] + cols + ['source_id', 'lon', 'lat']); d = d[[k for k in d if d[k].notna().any() or k in (key, 'country', 'nuts3')]]; save(d, table, cc)
def frame(rows): return pd.DataFrame([x['p'] for x in rows]), [geom(x['g']) for x in rows]
w = J('wallonia_network_2026-12-24.json')['layers']; s = J('awv_speed_cycle_refs_2026-12-24.json')
r = pd.DataFrame(s['refs'], columns=['road', 'km', 'x', 'y']); lon, lat = to_wgs(r.x, r.y, L72); A = pd.DataFrame(dict(point_id=[f'BE-RF{i + 1}' for i in range(len(r))], road=r.road, km=r.km, source_id='awv_reference_points', lon=lon, lat=lat))
p, G = frame(w['RES_ROUTIER_REGIONAL/2']); B = pd.DataFrame(dict(point_id='BE-RW' + p.OBJECTID.astype(str), road=p.NUMERO_ROUTE.str.strip(), km=p.CUMULEE / 1000, source_id='wallonia_network', **{k: v for k, v in mid(G, L72).items() if k != 'length_m'})); out([A, B], 'reference_points', 'BE', 'point_id', ['road', 'km'])
