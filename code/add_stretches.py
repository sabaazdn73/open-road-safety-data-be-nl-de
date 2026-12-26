# Lanes, speed limit by day and by night, and surface of the state roads of the Netherlands per stretch, from the Weggegevens (WEGGEG) of Rijkswaterstaat. road_segments gives one value per segment; here a value begins and ends where it changes on the road.
# Usage: python add_stretches.py (after add_roads.py, whose segments give segment_id)
from common import *
import pyogrio
from pyproj import Transformer
ADD = RAW + 'added_2026_12/'; g_ = json.load(open(ADD + 'weggeg_2026-12-24.json'))['layers']; T = Transformer.from_crs(WGS, RD, always_xy=True); L = []
KIND = {'rijstroken_kenmerk': 'lanes', 'maximum_snelheden_kenmerk_overdag': 'speed limit, day', 'maximum_snelheden_kenmerk_nacht': 'speed limit, night', 'verhardingen_kenmerk': 'surface'}
SURF = {'Zeer open asfalt beton (ZOAB)': 'porous asphalt (ZOAB)', 'Dicht asfaltbeton (DAB)': 'dense asphalt concrete (DAB)', 'Cementbeton (CB)': 'cement concrete (CEBE)', 'Klinkers': 'block or stone paving'}      # the words of pavement_surface
for k, kind in KIND.items():
    f = g_[k]; p = pd.DataFrame([x['p'] for x in f]); g = np.array([shapely.geometry.shape(x['g']) for x in f], object); m = shapely.transform(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1]))); one = shapely.line_merge(m)
    n = pd.DataFrame(dict(stretch_id='NL-' + pd.Series([x['id'] for x in f]).str.replace('_kenmerk', '').str.replace('.', '-'), kind=kind, road='state road ' + p.wegnummer.str.lstrip('0'), from_km=p.beginkm, to_km=p.eindkm, side=p.izi_side.map({'R': 'right', 'L': 'left', 'M': 'middle'}), length_m=np.round(shapely.length(m), 1), wkt=shapely.to_wkt(g, rounding_precision=5)))
    if kind == 'lanes': v = p.omschr.str.extract(r'^(\d) -> (\d)$').astype('Int16'); n['lanes_start'], n['lanes_end'] = v[0], v[1]
    elif kind == 'surface': n['surface'] = p.omschr.map(SURF)
    else: n['max_speed'] = p.omschr.astype('Int16'); n['from_hour'] = p.begintijd.astype('Int16'); n['to_hour'] = p.eindtijd.astype('Int16')
    a = shapely.line_interpolate_point(one, .5, normalized=True); a = np.where(shapely.is_empty(a) | shapely.is_missing(a), shapely.centroid(m), a); n['x'], n['y'] = shapely.get_x(a), shapely.get_y(a); L.append(n)
d = pd.concat(L, ignore_index=True); assert d.stretch_id.is_unique and not d[['lanes_start', 'max_speed', 'surface']].isna().all(axis=1).any(); d['lon'], d['lat'] = to_wgs(d.x, d.y, RD)
# The segment under the middle of the stretch: the nearest line of a state road within 10 m, with the same road number
_, _, w, f = pyogrio.raw.read(ADD + 'wkd/Snelheden.gpkg', columns=['WVK_ID', 'WEGNUMMER'], where="WEGBEHSRT = 'R'"); w = shapely.from_wkb(w); t = shapely.STRtree(w); (i, j), q = t.query_nearest(shapely.points(d.x, d.y), max_distance=10, return_distance=True, all_matches=False); ok = pd.Series(f[1][j]).astype(str).str.lstrip('0').radd('state road ').values == d.road.values[i]; i, j = i[ok], j[ok]
d['segment_id'] = None; d.loc[i, 'segment_id'] = ['NL-%d' % v for v in f[0][j]]; s = pd.read_parquet(OUT + 'data/road_segments/NL.parquet', columns=['segment_id', 'source_type']).set_index('segment_id').source_type
from add_segment_fields import CARRIAGEWAY
d['carriageway_kind'] = d.segment_id.map(s.astype(object)).map(CARRIAGEWAY); print('stretches', d.kind.value_counts().to_dict(), 'with a segment', int(d.segment_id.notna().sum()), 'without', d.stretch_id[d.segment_id.isna()].tolist()[:8])
d['country'] = 'NL'; d['nuts3'] = nuts3(d.lon, d.lat, 'NL'); d['source_id'] = 'rws_weggeg'
save(d[['stretch_id', 'country', 'nuts3', 'kind', 'road', 'from_km', 'to_km', 'side', 'carriageway_kind', 'lanes_start', 'lanes_end', 'max_speed', 'from_hour', 'to_hour', 'surface', 'length_m', 'segment_id', 'source_id', 'lon', 'lat', 'wkt']], 'road_stretches', 'NL', ('nuts3', 'stretch_id'))
