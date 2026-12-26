# data/section_volume_segments/BE.parquet: the road segments along each section of section_volumes (Flanders), so that a crash or a bridge gets the volume of its road. A join by the road number and the line, no model.
# Usage: python add_section_segments.py (after add_segment_fields.py and add_volumes.py)
"""One row per section and segment. Points spread over the segment, one for each 25 m and at least 10, each look for the nearest section with the same road number within FAR. A point beyond the end of a section does not count, unless it lies within ON of the line. A pair has a row when at least a tenth of the points of the segment, or 100 m of it, find the section. main_section = yes marks one row for each segment, the section that most points find: take these rows to join crash_segments without multiplying its rows.
The source draws a road with separate carriageways once, on the carriageway of the ascending direction (code 001), with the volume of both directions. The segments of the other carriageway (002) therefore get the section beside them.
  on the line         the segment lies on the line of the section (median distance up to ON).
  other carriageway   the segment has the code 002 and runs beside the line, up to FAR.
  beside the line     another segment beside the line: the road was laid out anew, or the line of the source is rough.
certain = yes: on the line or other carriageway, and at least 80% of the segment runs along this section.
Ramps and link roads: only sections with the same full code (N0800011), on the line."""
from common import *
from pyproj import Transformer
from register import segments
ON, FAR = 5., 60.
v = pd.read_parquet(OUT + 'data/section_volumes/BE.parquet', columns=['volume_id', 'road', 'road_code', 'road_part', 'wkt']).astype(object); T = Transformer.from_crs(WGS, L72, always_xy=True); h = shapely.transform(shapely.from_wkt(v.wkt.values), lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1]))); n = shapely.length(h)
s = pd.read_parquet(OUT + 'data/road_segments/BE.parquet', columns=['segment_id', 'nuts3', 'road']).astype(object); s = s[s.segment_id.str.startswith('BE-F') & s.road.notna()].set_index('segment_id'); want = set(s.index); G = {}
for i, c, _ in segments():
    if f'BE-F{i}' in want: G[f'BE-F{i}'] = shapely.linestrings(c)
print('numbered segments', len(s), 'with a line', len(G)); s = s.loc[list(G)]; g = np.array(list(G.values()), object); key = lambda road, code, main: np.where(main, road, code)      # main carriageways by road, ramps by the full code
main = s.road.str[5:].isin(['001', '002']).values; a = key(s.road.str[:5].values, s.road.values, main); b = key(v.road.values, v.road_code.values, v.road_part.eq('main carriageway').values); L = shapely.length(g)
K = np.maximum(10, np.ceil(L / 25)).astype(int); w = np.repeat(np.arange(len(g)), K); p = shapely.line_interpolate_point(g[w], (np.arange(len(w)) - np.repeat(np.r_[0, K.cumsum()[:-1]], K) + .5) / K[w], normalized=True)
q, j = shapely.STRtree(h).query(p, predicate='dwithin', distance=FAR); k = a[w[q]] == b[j]; q, j = q[k], j[k]; d = shapely.distance(p[q], h[j]); at = shapely.line_locate_point(h[j], p[q]); k = (d <= ON) | (at > .01) & (at < n[j] - .01)
z = pd.DataFrame(dict(q=q, j=j, d=d))[k].sort_values(['q', 'd', 'j'], kind='stable').drop_duplicates('q'); z['i'] = w[z.q]; z = z.groupby(['i', 'j']).d.agg(['size', 'median']).reset_index(); z['share'] = z['size'] / K[z.i]; c = s.road.str[5:].values[z.i]
z['rule'] = np.where(z['median'] <= ON, 'on the line', np.where(c == '002', 'other carriageway', 'beside the line')); z = z[(main[z.i] | z.rule.eq('on the line')) & ((z.share >= .1) | (z.share * L[z.i] >= 100))].sort_values(['i', 'share', 'median', 'j'], ascending=[True, False, True, True])
o = pd.DataFrame(dict(volume_id=v.volume_id.values[z.j], country='BE', nuts3=s.nuts3.values[z.i], segment_id=s.index.values[z.i], distance_m=z['median'].round(1).values, share_of_segment=z.share.round(2).values, rule=z.rule.values, certain=np.where(z.rule.ne('beside the line') & (z.share >= .8), 'yes', 'no'), main_section=np.where(z.i.duplicated(), 'no', 'yes')))
print(o.groupby(['rule', 'certain', 'main_section']).size().to_dict()); assert not o.duplicated(['volume_id', 'segment_id']).any(); save(o, 'section_volume_segments', 'BE', ('nuts3', 'segment_id', 'main_section', 'volume_id'))
