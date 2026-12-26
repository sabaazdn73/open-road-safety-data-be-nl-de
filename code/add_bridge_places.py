# Fields of the Dutch bridges and limit signs that need the table road_segments. Runs after add_roads.py and other_tables.py and before the clusters. It can be run twice with the same result.
# Bridges: the municipality is that of the nearest road segment within 250 m. No source of the Dutch bridges gives it; the waterway register gives a place, which stands in the field place.
# Signs: the segment that the source names is kept only where road_segments has it.
from common import *
from scipy.spatial import cKDTree
from pyproj import Transformer
T = Transformer.from_crs(WGS, RD, always_xy=True); xy = lambda d: np.column_stack(T.transform(d.lon.astype(float).values, d.lat.astype(float).values))
s = pd.read_parquet(OUT + 'data/road_segments/NL.parquet', columns=['segment_id', 'municipality', 'lon', 'lat']); ids = set(s.segment_id); s = s[s.municipality.notna()]; code, names = pd.factorize(s.municipality.astype(str)); tree = cKDTree(xy(s)); del s
def municipality(d): r, i = tree.query(xy(d), distance_upper_bound=250); ok = np.isfinite(r); return np.where(ok, names[code[np.where(ok, i, 0)]], None)
b = pd.read_parquet(OUT + 'data/bridges/NL.parquet'); b['municipality'] = municipality(b); print('bridges NL with a municipality', int(b.municipality.notna().sum()), 'of', len(b)); save(b, 'bridges', 'NL')
g = pd.read_parquet(OUT + 'data/limit_signs/NL.parquet'); n = int(g.segment_id.notna().sum()); g['segment_id'] = g.segment_id.where(g.segment_id.isin(ids)); print('signs NL with a segment', n, 'of these in road_segments', int(g.segment_id.notna().sum())); save(g, 'limit_signs', 'NL')
