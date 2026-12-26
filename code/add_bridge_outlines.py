# Outlines of the bridges in plan, one row per outline, for maps: the reference map of Flanders (GRB) and the structures of the state roads of the Netherlands (KernGIS). Both licences let the lines be passed on. No open source gives outlines for Germany, Wallonia and Brussels.
# WGS 84, six decimals (about 0.1 m). Runs after clusters_bridges.py and before harmonise.py. Usage: python add_bridge_outlines.py
from common import *
from outlines import kerngis, grb
from pyproj import Transformer
for cc, read in (('BE', grb), ('NL', kerngis)):
    b = pd.read_parquet(f'{OUT}data/bridges/{cc}.parquet', columns=['bridge_id', 'country', 'nuts3', 'municipality', 'area_m2', 'source_id', 'lon', 'lat']); m = pd.read_parquet(f'{OUT}clusters/bridge_members_{cc}.parquet', columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str) == 'bridges'].set_index('record_id').cluster_id
    g = read(); g = g[g.bridge_id.isin(set(b.bridge_id))].set_index('bridge_id').geometry; assert g.index.is_unique; d = b[b.bridge_id.isin(g.index)].reset_index(drop=True); T = Transformer.from_crs(METRIC[cc], WGS, always_xy=True)
    ll = lambda q, n: shapely.transform(q, lambda c: np.round(np.column_stack(T.transform(c[:, 0], c[:, 1])), n)); areas = lambda q: shapely.union_all([z for z in shapely.get_parts(shapely.make_valid(q)) if shapely.get_dimensions(z) == 2])      # without the loose lines and points of a repair
    src_ = shapely.force_2d(np.array(g.reindex(d.bridge_id).values, object)); p = ll(src_, 6); bad = np.flatnonzero(~shapely.is_valid(p))
    for k in bad: q = ll(src_[k], 7); p[k] = q if shapely.is_valid(q) else areas(q)      # the smallest outlines need a seventh decimal
    for k in np.flatnonzero(~np.isin(shapely.get_type_id(p), (3, 6))): p[k] = areas(p[k])
    d['wkt'] = shapely.to_wkt(p, rounding_precision=9); assert shapely.is_valid(shapely.from_wkt(d.wkt.values)).all() and not shapely.is_empty(p).any(); d['cluster_id'] = d.bridge_id.map(m); assert d.cluster_id.notna().all() and d.wkt.notna().all()
    print(cc, 'outlines', len(d), 'repaired or with a seventh decimal', len(bad), pd.Series(shapely.get_type_id(p)).value_counts().to_dict()); save(d[['bridge_id', 'cluster_id', 'country', 'nuts3', 'municipality', 'area_m2', 'source_id', 'lon', 'lat', 'wkt']], 'bridge_outlines', cc)
