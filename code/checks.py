# Checks of the dataset. Writes CHECKS.md. Every line compares a value of the tables with a value that is expected.
from common import *
R_ = []
def ck(name, got, want, note=''): R_.append((name, got, want, 'yes' if got == want else 'NO', note)); print('ok ' if got == want else 'BAD', name, got, want)
P = lambda t, c, **k: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', **k); CC = ('BE', 'NL', 'DE'); has = lambda t, c: os.path.exists(f'{OUT}data/{t}/{c}.parquet')
c = {x: P('crashes', x, columns=['crash_id', 'year', 'severity', 'lon', 'lat', 'nuts3', 'link_id']) for x in CC}
ck('Belgium, crashes of 2025 as in the open file of Statbel', int((c['BE'].year == 2025).sum()), 36967)
for y, n in ((2022, 122036), (2023, 134005), (2024, 126380)): ck(f'Netherlands, crashes of {y} as in the web service of Rijkswaterstaat', int((c['NL'].year == y).sum()), n)
b = P('bridges', 'DE'); q = b[b.source_id == 'bast_bridges']; ck('Germany, bridge parts as in the file of BASt', len(q), 52553); z = q.condition_value; ck('Germany, parts per class of the condition mark as counted from the class field of the source', [int(z.between(a, e).sum()) for a, e in ((1, 1.4), (1.5, 1.9), (2, 2.4), (2.5, 2.9), (3, 3.4), (3.5, 4))], [3672, 8636, 25823, 12152, 2065, 205])
ck('Belgium, limit signs of AWV: 14,144 rows of the server without 46 rows that it gives twice; signs C21 to C29 of Brussels', P('limit_signs', 'BE', columns=['source_id']).source_id.astype(str).value_counts().reindex(['awv_signs', 'brussels_signs']).tolist(), [14098, 481])
for t, k in (('bridges', 'bridge_id'), ('works', 'work_id'), ('crashes', 'crash_id'), ('count_sites', 'site_id'), ('limit_signs', 'sign_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id'), ('links', 'link_id'), ('road_segments', 'segment_id'), ('transport_routes', 'route_id'), ('cycle_paths', 'path_id'), ('cycle_path_condition', 'section_id'), ('road_features', 'feature_id'), ('structures', 'structure_id'), ('reference_points', 'point_id'), ('dangerous_points', 'point_id')):
    for x in CC:
        if has(t, x): ck(f'{t} {x}, keys that occur twice', int(P(t, x, columns=[k])[k].duplicated().sum()), 0)
for x in CC:
    s = set(P('count_sites', x, columns=['site_id']).site_id); ck(f'counts {x}, values without a counting place', int((~P('counts', x, columns=['site_id']).site_id.isin(s)).sum()), 0)
    l = set(P('links', x, columns=['link_id']).link_id); k = c[x].link_id.dropna(); ck(f'crashes {x}, link that is not in links', int((~k.isin(l)).sum()), 0)
    m = pd.read_parquet(f'{OUT}clusters/bridge_members_{x}.parquet', columns=['cluster_id', 'table', 'record_id', 'theme']); h = pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['cluster_id', 'n_records', 'crashes_injury_100m', 'crashes_fatal_100m', 'crashes_damage_only_100m'])
    ck(f'bridge clusters {x}, members without a cluster', int((~m.cluster_id.isin(set(h.cluster_id))).sum()), 0); ck(f'bridge clusters {x}, records that are not in their table', sum(int((~m.record_id[m.table == t].isin(set(P(t, x, columns=[k])[k].astype(str)))).sum()) for t, k in (('bridges', 'bridge_id'), ('works', 'work_id'), ('crashes', 'crash_id'), ('count_sites', 'site_id'), ('limit_signs', 'sign_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id')) if has(t, x)), 0)
    b = P('bridges', x, columns=['bridge_id', 'lon']); ck(f'bridges {x}, records with coordinates in exactly one cluster', int((m.table == 'bridges').sum()), int(b.lon.notna().sum())); ck(f'bridge clusters {x}, sum of crashes equals the list of members', int((m.table == 'crashes').sum()), int(h[['crashes_injury_100m', 'crashes_damage_only_100m']].sum().sum()))
box = dict(BE=(2.5, 49.4, 6.5, 51.6), NL=(3.2, 50.7, 7.3, 53.6), DE=(5.8, 47.2, 15.1, 55.1))
for t in ('bridges', 'crashes', 'works', 'count_sites', 'limit_signs', 'pavement_surface', 'dangerous_points', 'road_segments', 'transport_routes', 'cycle_paths', 'cycle_path_condition', 'road_features', 'structures', 'reference_points'):
    for x in CC:
        if has(t, x): d = P(t, x, columns=['lon', 'lat', 'nuts3']); d = d[d.lon.notna() & d.nuts3.notna()]; a = box[x]; ck(f'{t} {x}, places outside the box of the country', int((~(d.lon.between(a[0], a[2]) & d.lat.between(a[1], a[3]))).sum()), 0)
w = P('works', 'BE'); k = w.end.str[:10] < w.start.str[:10]; ck('works BE, periods that end before they start (nine projects of Wallonia have such dates in the source)', [int((k & (w.source_id == 'wallonia_projects')).sum()), int((k & (w.source_id != 'wallonia_projects')).sum())], [9, 0])
# added after the audit of 22 December 2026
for t in sorted(x for x in os.listdir(OUT + 'data') if os.path.isdir(OUT + 'data/' + x)):
    S = [[(f.name, str(f.type)) for f in pq.ParquetFile(f'{OUT}data/{t}/{x}.parquet').schema_arrow] for x in CC if has(t, x)]; ck(f'{t}, fields or types that differ between the countries', sum(a != S[0] for a in S[1:]), 0)
S = [[(f.name, str(f.type)) for f in pq.ParquetFile(f'{OUT}clusters/bridges_{x}.parquet').schema_arrow] for x in CC]; ck('bridge clusters, fields or types that differ between the countries', sum(a != S[0] for a in S[1:]), 0)
rg = pd.read_csv(OUT + 'data/regions.csv')
for t in ('bridges', 'works', 'crashes', 'count_sites', 'limit_signs', 'pavement_surface', 'road_segments', 'transport_routes', 'cycle_paths', 'road_features', 'structures'): ck(f'regions.csv, sum of {t} equals the rows of the tables with a region', int(rg[t].sum()), int(sum(P(t, x, columns=['nuts3']).nuts3.notna().sum() for x in CC if has(t, x))))
ck('regions.csv, sum of bridges and other structures equals the cluster files', int(rg.bridge_clusters.sum() + rg.other_structures.sum()), int(sum(pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['nuts3']).nuts3.notna().sum() for x in CC)))
from pyproj import Transformer
for x in CC:
    h = pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['cluster_id', 'lon', 'lat', 'structure_group']); m = pd.read_parquet(f'{OUT}clusters/bridge_members_{x}.parquet', columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str) == 'bridges'].merge(P('bridges', x, columns=['bridge_id', 'lon', 'lat']), left_on='record_id', right_on='bridge_id').merge(h, on='cluster_id', suffixes=('', '_c'))
    T = Transformer.from_crs(WGS, METRIC[x], always_xy=True); a = np.column_stack(T.transform(m.lon.astype(float).values, m.lat.astype(float).values)); b_ = np.column_stack(T.transform(m.lon_c.values, m.lat_c.values)); ck(f'bridge clusters {x}, records more than 1 km from the centre of their cluster', int((np.hypot(*(a - b_).T) > 1000).sum()), 0)
    ck(f'bridge clusters {x}, clusters without a structure group', int(h.structure_group.isna().sum()), 0)
k = w[w.source_id == 'awv_works']; ck('works BE, records of AWV with lanes closed and with the full carriageway closed, as recounted from the source file', [int((k.closure == 'lanes').sum()), int((k.closure == 'full carriageway').sum())], [20534, 12772])
# added after the second audit of 22 December 2026
KEYS = dict(bridges='bridge_id', crashes='crash_id', works='work_id', count_sites='site_id', limit_signs='sign_id', dangerous_points='point_id', detours='detour_id', links='link_id', pavement_surface='surface_id', safety_measures='measure_id')
for x in CC:
    m_ = pd.read_parquet(f'{OUT}clusters/bridge_members_{x}.parquet', columns=['table', 'record_id']); ck(f'bridge clusters {x}, member records that are missing from their table', sum(int((~m_[m_.table.astype(str) == t].record_id.astype(str).isin(set(P(t, x, columns=[k])[k].astype(str)))).sum()) for t, k in KEYS.items() if has(t, x)), 0)
ck('crashes BE, hours outside 0 to 23 (the source writes 99 for an unknown hour)', int((P('crashes', 'BE', columns=['hour']).hour > 23).sum()), 0)
bd = P('bridges', 'DE', columns=['width_m', 'length_m', 'area_m2', 'last_inspection', 'source_id']); q = bd[(bd.source_id == 'bast_bridges') & bd.width_m.notna()]
ck('bridges DE, parts of the file of BASt whose width differs more than 31% from area / length', int((np.abs(np.log(q.width_m * q.length_m / q.area_m2)) > np.log(1.31)).sum()), 0)
ck('bridges DE, years of the last inspection after 2026', int((bd.last_inspection > 2026).sum()), 0)
ck('works BE, records with coordinates that lie in no region (18 such points outside Belgium or off the coast are removed)', int((w.lon.notna() & w.nuts3.isna()).sum()), 0)
ck('works BE, periods that end after 2035 (3,347 of them in 2099, a placeholder of the source)', int((pd.to_numeric(w.end.str[:4], errors='coerce') > 2035).sum()), 3418)
g_ = pd.read_csv(OUT + 'data/region_groups.csv'); T_ = ['bridges', 'works', 'crashes', 'links']
for lv in (0, 1, 2): ck(f'region_groups.csv, totals of level {lv} equal the totals of regions.csv', [int(g_[g_.level == lv][t].sum()) for t in T_], [int(rg[t].sum()) for t in T_])
ck('regions.csv, names of the upper levels that differ from region_groups.csv', int((rg.nuts2_name.values != g_.set_index('code').name.reindex(rg.nuts2).values).sum() + (rg.nuts1_name.values != g_.set_index('code').name.reindex(rg.nuts1).values).sum()), 0)
# added with version 1.2.0
s_ = P('count_sites', 'BE', columns=['site_id', 'source_id']); ck('count_sites BE, permanent loops of AWV with coordinates', int((s_.source_id == 'awv_loops').sum()), 1025)
ck('counts_hourly BE, rows without a counting place', int((~P('counts_hourly', 'BE', columns=['site_id']).site_id.isin(set(s_.site_id))).sum()), 0)
ck('bridges BE, records of the list of July 2021 and bridge clusters with a condition mark', [int((P('bridges', 'BE', columns=['source_id']).source_id == 'vr_2021_condition').sum()), int(pd.read_parquet(OUT + 'clusters/bridges_BE.parquet', columns=['condition_value']).condition_value.notna().sum())], [27, 44])
# added with version 1.2.1
ck('works BE, records without coordinates (1,290 of the source and the 18 removed ones)', int(w.lon.isna().sum()), 1308)
ws_ = pd.read_parquet(OUT + 'clusters/works_sites_BE.parquet', columns=['lon', 'lat', 'nuts3']); ck('works sites BE, sites without coordinates and sites with coordinates in no region', [int(ws_.lon.isna().sum()), int((ws_.lon.notna() & ws_.nuts3.isna()).sum())], [8, 0])
_B = {'BE': (49.4, 51.6, 2.5, 6.5), 'NL': (50.7, 53.8, 3.2, 7.3), 'DE': (47.2, 55.1, 5.8, 15.1)}
for t_ in ('works', 'crashes', 'bridges', 'count_sites'):
    n_ = 0
    for c_ in CC:
        if os.path.exists(f'{OUT}data/{t_}/{c_}.parquet'):
            q_ = P(t_, c_, columns=['lon', 'lat']); a_ = _B[c_]; n_ += int(((q_.lat < a_[0]) | (q_.lat > a_[1]) | (q_.lon < a_[2]) | (q_.lon > a_[3])).sum())
    ck(f'{t_}, points outside the box of latitude and longitude of their country', n_, 0)
# added with version 1.3.0, after a row by row audit of all tables against each other
import shapely, pyarrow.compute as pc
n_ = 0
for f_ in sorted(glob.glob(OUT + 'data/*/*.parquet') + glob.glob(OUT + 'clusters/*.parquet')):
    for a_ in pq.read_schema(f_):
        if pa.types.is_string(a_.type) or pa.types.is_large_string(a_.type) or (pa.types.is_dictionary(a_.type) and pa.types.is_string(a_.type.value_type)): n_ += pc.sum(pc.equal(pc.utf8_trim_whitespace(pq.read_table(f_, columns=[a_.name]).column(0).cast(pa.string())), '')).as_py() or 0
ck('all tables, text cells that hold no characters (such a cell is empty)', int(n_), 0)
ck('all files, text fields stored as another type than string', sum(pa.types.is_large_string(a_.type) for f_ in glob.glob(OUT + 'data/*/*.parquet') + glob.glob(OUT + 'clusters/*.parquet') for a_ in pq.read_schema(f_)), 0)
g_ = P('limit_signs', 'BE'); x_ = g_.text.fillna('').str.extract(r'^\+?(\d+)[mMtT](\d{1,2})'); ck('limit_signs BE, signs written as 3t5 or 3m80 whose value differs from 3.5 or 3.8', int((x_[0].notna() & ((g_.value - (x_[0] + '.' + x_[1]).astype(float)).abs() > 1e-9)).sum()), 0)
ck('limit_signs, dates of placing after 22 December 2026', sum(int((P('limit_signs', c_, columns=['placed']).placed.fillna('').str[:10] > '2026-12-22').sum()) for c_ in ('BE', 'NL')), 0)
for c_ in ('BE', 'NL'):
    h_ = pd.read_parquet(f'{OUT}clusters/bridges_{c_}.parquet', columns=['cluster_id', 'mass_limit_sign_t', 'height_limit_sign_m']); m_ = pd.read_parquet(f'{OUT}clusters/bridge_members_{c_}.parquet', columns=['cluster_id', 'table', 'record_id']); m_ = m_[m_.table.astype(str) == 'limit_signs'].merge(P('limit_signs', c_, columns=['sign_id', 'limit', 'value', 'value_plausible']), left_on='record_id', right_on='sign_id'); m_ = m_[m_.value_plausible == 'yes']
    ck(f'bridge clusters {c_}, limits of signs that differ from the lowest plausible sign within 100 m', sum(int((h_[f_].fillna(-1) != h_.cluster_id.map(m_[m_.limit == l_].groupby('cluster_id').value.min()).fillna(-1)).sum()) for l_, f_ in (('total mass', 'mass_limit_sign_t'), ('height', 'height_limit_sign_m'))), 0)
r_ = pd.read_parquet(OUT + 'clusters/roads_NL.parquet', columns=['road', 'count_sites']); ck('road clusters NL, national roads not written with three digits, and provincial roads with counting places', [int((r_.road.str.startswith('national') & ~r_.road.str.fullmatch(r'national \d{3}')).sum()), int((r_.road.str.startswith('provincial') & (r_.count_sites > 0)).sum())], [0, 229])
r_ = pd.read_parquet(OUT + 'clusters/roads_BE.parquet', columns=['length_km', 'crashes_per_km_year']); ck('road clusters BE, roads of 0.5 km or longer without a crash rate', int(((r_.length_km >= .5) & r_.crashes_per_km_year.isna()).sum()), 0)
k_ = pd.concat([pd.read_parquet(f'{OUT}clusters/bridges_{c_}.parquet', columns=['restriction', 'service_state', 'structure_group']) for c_ in CC]); k_ = k_[k_.structure_group.astype(str) == 'bridge']
ck('regions.csv, bridges restricted or closed against the bridge clusters', int(rg.bridges_restricted_or_closed.sum()), int((k_.restriction.notna() | k_.service_state.fillna('').str.startswith(('closed to traffic', 'traffic limited', 'out of service', 'not in service', 'ruined'))).sum()))
ck('regions.csv, safety measures against the table', int(rg.safety_measures.sum()), int(P('safety_measures', 'BE', columns=['nuts3']).nuts3.notna().sum()))
h_ = pd.read_parquet(OUT + 'clusters/bridges_DE.parquet', columns=['cluster_id', 'structure_number', 'last_inspection']); m_ = pd.read_parquet(OUT + 'clusters/bridge_members_DE.parquet', columns=['cluster_id', 'table', 'record_id']); m_ = m_[m_.table.astype(str) == 'bridges'].merge(P('bridges', 'DE', columns=['bridge_id', 'source_id', 'last_inspection']), left_on='record_id', right_on='bridge_id')
ck('bridge clusters DE, clusters with parts of BASt and no structure number, and clusters whose last inspection is older than that of a part', [int((h_.structure_number.isna() & h_.cluster_id.isin(set(m_.cluster_id[m_.source_id == 'bast_bridges']))).sum()), int((h_.last_inspection.fillna(0) < h_.cluster_id.map(m_.groupby('cluster_id').last_inspection.max()).fillna(0)).sum())], [0, 0])
ck('works, periods that are over and have another status than period over (GIPOD and the Netherlands)', [int(((w.source_id == 'gipod') & w.end.notna() & (w.end < '2026-12-22') & (w.status != 'period over')).sum()), int(((lambda n_: n_.end.notna() & (n_.end.str[:10] < '2026-12-22') & (n_.status != 'period over'))(P('works', 'NL', columns=['end', 'status']))).sum())], [0, 0])
ck('works BE, numbers of GIPOD that hold the placeholder -1', int(w.gipod_id.fillna('').str.contains(r'(?:^|;)-1(?:;|$)').sum()), 0)
q_ = w[(w.source_id == 'gipod') & w.wkt.notna() & w.lon.notna()]; import pyproj; tf_ = pyproj.Transformer.from_crs(4326, 31370, always_xy=True); m_ = lambda g: shapely.transform(g, lambda c: np.column_stack(tf_.transform(c[:, 0], c[:, 1]))); d_ = shapely.distance(shapely.make_valid(m_(shapely.from_wkt(q_.wkt.values))), m_(shapely.points(q_.lon.values, q_.lat.values)))
ck('works BE (GIPOD), points more than 100 m and more than 1 km from their own outline (long or curved outlines, whose centre lies outside them)', [int((d_ > 100).sum()), int((d_ > 1000).sum())], [2664, 255])
ck('works sites BE, sites and their codes (the codes do not change between versions)', [len(ws_), int(pd.read_parquet(OUT + 'clusters/works_sites_BE.parquet', columns=['cluster_id']).cluster_id.is_unique)], [603084, 1])
for t_ in ('bridges',):
    ck('bridges, sizes of zero (length, width, area)', sum(int((P(t_, c_, columns=[k_])[k_] == 0).sum()) for c_ in CC for k_ in ('length_m', 'width_m', 'area_m2') if k_ in pq.read_schema(f'{OUT}data/{t_}/{c_}.parquet').names), 0)
ck('bridges DE, values of strengthening in German', int(P('bridges', 'DE', columns=['strengthening']).strengthening.fillna('').str.startswith('Nachrechnung').sum()), 0)
ck('counts BE, means over 0 days', [int((P('counts', 'BE', columns=['days_counted']).days_counted == 0).sum()), int((P('counts_hourly', 'BE', columns=['days_counted']).days_counted == 0).sum())], [0, 0])
b_ = P('bridge_closures', 'BE'); ck('bridge_closures BE, rows, rows without a bridge record of the table bridges, rows without a cluster', [len(b_), int((~b_.bridge_record.str.split('; ').explode().isin(set(P('bridges', 'BE', columns=['bridge_id']).bridge_id))).sum()), int((~b_.bridge_cluster.str.split('; ').explode().isin(set(pd.read_parquet(OUT + 'clusters/bridges_BE.parquet', columns=['cluster_id']).cluster_id))).sum())], [15, 0, 0])
p_ = P('pavement_works', 'BE'); ck('pavement_works BE, rows, and rows whose site is not in the works table', [len(p_), int((~p_.site_key.isin(set(w.site_key))).sum())], [839, 0])
# added with version 1.4.0
g_ = P('road_segments', 'NL', columns=['segment_id', 'max_speed', 'max_speed_lowest', 'max_speed_highest', 'built_up_area', 'width_m']); ck('road_segments NL, segments, and segments in a built-up area or partly in one, as in the two files of the WKD (1,252,922 segments in the file of the built-up areas, 45 of them with a length of 0 there)', [len(g_), int((g_.built_up_area != 'no').sum())], [1676590, 1252877])
ck('road_segments NL, speed limits outside 5 to 130 km/h, and limits outside their own lowest and highest value', [int((~g_.max_speed.dropna().between(5, 130)).sum()), int(((g_.max_speed < g_.max_speed_lowest) | (g_.max_speed > g_.max_speed_highest)).sum())], [0, 0])
g_ = P('road_segments', 'BE', columns=['segment_id', 'max_speed', 'source_id']); ck('road_segments BE, segments per source as counted in the source files (AWV, Wallonia, Brussels)', g_.source_id.astype(str).value_counts().reindex(['awv_speed', 'wallonia_network', 'brussels_segments']).tolist(), [530652, 6525, 25304])
q_ = P('transport_routes', 'BE', columns=['source_id', 'segment_id', 'network']); ck('transport_routes BE, rows per source as counted in the layers (77,163 of AWV, 33,880 of Wallonia)', q_.source_id.astype(str).value_counts().reindex(['awv_exceptional_transport', 'wallonia_network']).tolist(), [77163, 33880])
ck('transport_routes BE, share of the segment numbers that occur in road_segments, in percent', int(100 * q_.segment_id.dropna().isin(set(g_.segment_id)).mean()), 85)
y_ = P('cycle_paths', 'BE', columns=['path_type', 'width_m']); e_ = P('cycle_path_condition', 'BE'); u_ = e_[e_.measure == 'evenness'].groupby('evenness_class').length_m.sum(); v_ = e_[e_.measure == 'layout'].groupby('layout_score').length_m.sum()
ck('cycle_paths BE, sections, and those without a cycle path', [len(y_), int((y_.path_type == 'no cycle path').sum())], [60229, 4751])
ck('cycle_path_condition BE, share of the length in evenness classes 1 and 2, in percent (AWV reports 60.5 for 2021 as excellent or fair)', round(float(100 * u_.loc[[1, 2]].sum() / u_.sum()), 1), 60.6)
ck('cycle_path_condition BE, share of the length with layout scores 1 to 3, in percent (AWV reports 57.5 for 2021 as excellent, good or moderate)', round(float(100 * v_.loc[[1, 2, 3]].sum() / v_.sum()), 1), 57.2)
f_ = P('road_features', 'BE', columns=['kind']).kind.astype(str).value_counts(); ck('road_features BE, safety barriers, medians, sections with speed control, junctions and pedestrian crossings, as counted in the layers', [int(f_[k_]) for k_ in ('safety barrier', 'median', 'section speed control', 'junction', 'pedestrian crossing')], [23579, 9572, 605, 3640, 7244])
s_ = P('structures', 'NL', columns=['source_id', 'nearest_bridge_cluster']); ck('structures NL, rows per source (national roads 3,384 in and 3,736 over the road; Zuid-Holland; Utrecht)', s_.source_id.astype(str).value_counts().reindex(['rws_weggeg', 'zuid_holland_structures', 'utrecht_structures']).tolist(), [7120, 960, 292])
ck('structures, nearest bridge clusters that do not exist', sum(int((~P('structures', c_, columns=['nearest_bridge_cluster']).nearest_bridge_cluster.dropna().astype(str).isin(set(pd.read_parquet(f'{OUT}clusters/bridges_{c_}.parquet', columns=['cluster_id']).cluster_id))).sum()) for c_ in ('BE', 'NL')), 0)
k_ = P('count_sites', 'DE', columns=['source_id']); ck('count_sites DE, permanent counters of BASt with a value (the file names 2,523 counters)', int((k_.source_id == 'bast_counts').sum()), 2430)
v_ = P('counts', 'DE', columns=['site_id', 'year', 'quantity', 'value', 'source_id']); v_ = v_[v_.source_id == 'bast_counts'].pivot_table(index=['site_id', 'year'], columns='quantity', values='value', observed=True); ck('counts DE, years of a counter of BASt with more heavy vehicles than motor vehicles', int((v_['heavy vehicles per day'] > v_['motor vehicles per day']).sum()), 0)
k_ = P('count_sites', 'NL', columns=['source_id']).source_id.astype(str).value_counts(); ck('count_sites NL, places of Utrecht, Flevoland, Overijssel and Zeeland with a value', [int(k_[x_]) for x_ in ('utrecht_counts', 'flevoland_counts', 'overijssel_counts', 'zeeland_counts')], [380, 190, 238, 288])
for x_ in CC:
    m_ = pd.read_parquet(f'{OUT}clusters/bridge_members_{x_}.parquet', columns=['cluster_id', 'table', 'record_id']); m_['table'] = m_.table.astype(str); m_['s'] = m_.table.map({'links': 'nilu_adt', 'crashes': {'BE': 'statbel_crashes', 'NL': 'bron', 'DE': 'unfallatlas'}[x_]}).astype(object)
    for t_, k_ in KEYS.items():
        if t_ not in ('links', 'crashes') and has(t_, x_): q_ = m_.table == t_; m_.loc[q_, 's'] = m_.record_id[q_].astype(str).map(P(t_, x_, columns=[k_, 'source_id']).drop_duplicates(k_).set_index(k_).source_id.astype(str)).values
    g_ = m_[['cluster_id', 's']].drop_duplicates().sort_values(['cluster_id', 's']).groupby('cluster_id').s.agg('; '.join); h_ = pd.read_parquet(f'{OUT}clusters/bridges_{x_}.parquet', columns=['cluster_id', 'sources']).set_index('cluster_id').sources; ck(f'bridge clusters {x_}, clusters whose field sources differs from the sources of their records', int((g_.reindex(h_.index).values != h_.values).sum()), 0)
c_ = pd.read_csv(OUT + 'CATALOGUE.csv', keep_default_na=False); ids_ = set()
for f_ in glob.glob(OUT + 'data/*/*.parquet'):
    if 'source_id' in pq.read_schema(f_).names: ids_ |= set(pd.read_parquet(f_, columns=['source_id']).source_id.astype(str).unique())
ck('all tables, sources without a row in CATALOGUE.csv', len(ids_ - set(c_.source_id)), 0)
o = ['# Checks', '', 'Run on ' + pd.Timestamp.now().strftime('%d %B %Y').lstrip('0') + '. ' + f'{sum(r[3] == "yes" for r in R_)} of {len(R_)} checks have the expected value.', '', '| Check | Found | Expected | Equal |', '|---|---|---|---|'] + [f'| {a} | {b_} | {d} | {e} |' for a, b_, d, e, _ in R_]
o += ['', '## Share of crashes with coordinates', '', '| Year | ' + ' | '.join(CC) + ' |', '|---|---|---|---|'] + [f'| {y} | ' + ' | '.join('' if not len(k := c[x][c[x].year == y]) else f'{100 * k.lon.notna().mean():.1f}% of {len(k):,}' for x in CC) + ' |' for y in range(2016, 2026)]
open(OUT + 'CHECKS.md', 'w').write('\n'.join(o) + '\n'); print(sum(r[3] != 'yes' for r in R_), 'not equal')
