# Part of checks.py, which runs it. crashes and traffic counts: fields and tables of version 1.8.0. The expected values were counted from the source files with other code
q_ = {x: P('crashes', x, columns=['injury_crash', 'lorry', 'van', 'goods_vehicle', 'other_road_user', 'surface_state', 'road_layout', 'road', 'road_km', 'severity', 'nuts3', 'year']) for x in CC}; n_ = lambda x, f: int(q_[x][f].notna().sum()); one_ = lambda x, f: int((pd.to_numeric(q_[x][f]) == 1).sum())
ck('crashes, rows with the field lorry in Belgium, the Netherlands and Germany', [n_(x, 'lorry') for x in CC], [294659, 943440, 2024124])
ck('crashes with a lorry in Belgium, the Netherlands and Germany', [one_(x, 'lorry') for x in CC], [13875, 50448, 92813])
ck('crashes with a van in Belgium, the Netherlands and Germany (Germany gives none)', [one_(x, 'van') for x in CC], [26206, 135957, 0])
ck('crashes, rows where goods_vehicle is not the greater of lorry and van', sum(int((d[['lorry', 'van']].apply(pd.to_numeric).max(axis=1).fillna(-1) != pd.to_numeric(d.goods_vehicle).fillna(-1)).sum()) for d in q_.values()), 0)
ck('crashes with another road user (bus, tram, tractor and others)', [one_(x, 'other_road_user') for x in CC], [12032, 20410, 267478])
ck('crashes, rows with a state of the surface', [n_(x, 'surface_state') for x in CC], [261116, 809877, 2219353])
ck('crashes NL, roundabout, junction with 3 arms, junction with 4 arms, bend, straight, slip road', [int((q_['NL'].road_layout == k).sum()) for k in ('roundabout', 'junction with 3 arms', 'junction with 4 arms', 'bend', 'straight', 'slip road')], [49028, 92523, 171411, 75505, 416650, 57])
ck('crashes, rows with a kilometre in Belgium and the Netherlands', [n_('BE', 'road_km'), n_('NL', 'road_km')], [130121, 366434])
ck('crashes BE, rows with a road number', n_('BE', 'road'), 150905)
ck('crashes, injury_crash is empty in no row', sum(int(d.injury_crash.isna().sum()) for d in q_.values()), 0)
y_ = pd.read_csv(OUT + 'compiled/crashes_per_year.csv'); ck('compiled/crashes_per_year.csv, rows, and years whose injury crashes differ from the table crashes', [len(y_), sum(int((pd.to_numeric(q_[r.country].injury_crash).eq(1) & q_[r.country].year.eq(r.year)).sum()) != r.injury_crashes for r in y_.itertuples())], [28, 0]); del q_
s_ = {x: P('count_sites', x, columns=['site_id', 'source_id', 'road_part', 'opposite_site_id', 'nuts3']).astype({'source_id': str}) for x in CC}; w_ = lambda x, k: s_[x][s_[x].source_id == k]
ck('count_sites BE, loops of AWV with a place, of 1,206', len(w_('BE', 'awv_loops')), 1123)
ck('count_sites NL, sections of INWEVA by part: main carriageway, on or off ramp, interchange, roundabout, other, ramp or link road', [int((w_('NL', 'rws_inweva').road_part == k).sum()) for k in ('main carriageway', 'on or off ramp', 'interchange', 'roundabout', 'other', 'ramp or link road')], [7052, 4559, 1796, 361, 341, 211])
ck('count_sites, places with the other direction: AWV, Verkeerscentrum, INWEVA, Flevoland', [int(w_(x, k).opposite_site_id.notna().sum()) for x, k in (('BE', 'awv_loops'), ('BE', 'verkeerscentrum'), ('NL', 'rws_inweva'), ('NL', 'flevoland_counts'))], [1100, 744, 2174, 112])
o_ = {(a_, b_) for d in s_.values() for a_, b_ in zip(d.site_id, d.opposite_site_id) if pd.notna(b_)}; ck('count_sites, places whose other direction does not name them in turn', sum((b_, a_) not in o_ for a_, b_ in o_), 0)
g_ = {x: P('counts', x, columns=['site_id', 'source_id', 'year', 'quantity', 'period', 'value', 'value_plausible']).astype({'source_id': str, 'quantity': str, 'period': str}) for x in CC}
ck('counts BE, yearly means of the loops of AWV in 2007 and in 2007 to 2016', [int(((g_['BE'].source_id == 'awv_loops') & (g_['BE'].year == k)).sum()) for k in (2007,)] + [int((g_['BE'].source_id == 'awv_loops').sum())], [946, 6635])
ck('counts BE, loops of AWV marked no and doubtful', [int(((g_['BE'].source_id == 'awv_loops') & (g_['BE'].value_plausible == k)).sum()) for k in ('no', 'doubtful')], [48, 60])
i_ = g_['NL'][g_['NL'].source_id == 'rws_inweva']; i_ = i_[i_.quantity == 'motor vehicles per day']; ck('counts NL, volumes of INWEVA, all parts, as in the 14 files of the source without 27 rows that have no line', len(i_), 118301)
ck('counts NL, bicycles and mopeds of Zeeland', int(g_['NL'].quantity.str.contains('bicycles').sum()), 256)
ck('counts DE, yearly values that hold cars with a trailer, and their counters', [int(g_['DE'].quantity.str.contains('trailer').sum()), int(g_['DE'][g_['DE'].quantity.str.contains('trailer')].site_id.nunique())], [1141, 370]); del g_, i_
h_ = P('counts_hourly', 'NL'); ck('counts_hourly NL, sections of INWEVA in 2025, and sections without one of the two kinds of day', [int(h_.site_id.nunique()), int((h_.groupby('site_id').size() != 2).sum())], [8677, 0])
ck('counts_hourly BE, rows', len(P('counts_hourly', 'BE', columns=['site_id'])), 35084)
t_ = {x: P('traffic_per_year', x, columns=['site_id', 'year', 'source_id', 'directions', 'vehicles_per_day', 'heavy_per_day', 'heavy_plausible', 'vehicles_per_day_both']) for x in CC}
ck('traffic_per_year, rows in Belgium, the Netherlands and Germany', [len(t_[x]) for x in CC], [39204, 128223, 43490])
ck('traffic_per_year, places and years that occur twice', sum(int(d.duplicated(['site_id', 'year']).sum()) for d in t_.values()), 0)
ck('traffic_per_year, rows with a volume of both directions', [int(d.vehicles_per_day_both.notna().sum()) for d in t_.values()], [15852, 32981, 43490])
ck('traffic_per_year, rows of the source telraam (one day, left out)', sum(int((d.source_id.astype(str) == 'telraam').sum()) for d in t_.values()), 0)
l_ = P('traffic_loads', 'DE'); ck('traffic_loads DE, counters and years, and rows where the two directions differ from the volume of traffic_per_year by more than 0.5%', [len(l_), int(((l_.vehicles_per_day_1 + l_.vehicles_per_day_2) / l_.merge(t_['DE'][['site_id', 'year', 'vehicles_per_day']], on=['site_id', 'year'], how='left').vehicles_per_day.values - 1).abs().gt(.005).sum())], [32908, 0])
ck('traffic_loads DE, rows with classes of lorries and axle passages', [int(l_.lorry_combinations_per_day.notna().sum()), int(l_.axle_passages_per_day_1.notna().sum())], [30357, 30357])
v_ = P('section_volumes', 'BE', columns=['level_year']); ck('section_volumes BE, sections at the level of 2019, and ramps without a tested level', [int((v_.level_year == 2019).sum()), int(v_.level_year.isna().sum())], [8345, 819])
ck('traffic_per_year, places and years with more heavy vehicles than vehicles that are not marked as doubtful', sum(int(((d.heavy_per_day > d.vehicles_per_day) & ~d.heavy_plausible.isin(['no', 'doubtful'])).sum()) for d in t_.values()), 0)
ck('traffic_loads DE, counters without classes (type 1) with a volume of heavy vehicles', int((l_.counter_type.astype(str).eq('1') & l_.heavy_per_day_1.eq(0)).sum()), 0)
# The crashes beside the totals that the statistical offices publish
o_ = pd.read_csv(OUT + 'compiled/official_totals.csv'); ck('crashes BE, 2017 to 2024, years with another number of injury crashes than Statbel publishes', int((o_[(o_.country == 'BE') & (o_.year < 2025)].official_value != o_[(o_.country == 'BE') & (o_.year < 2025)].value_compared).sum()), 0)
ck('crashes DE, 2020 to 2025, smallest and largest share of the official number of injury crashes in percent', [float(o_[(o_.country == 'DE') & (o_.year >= 2020)].percent.min()), float(o_[(o_.country == 'DE') & (o_.year >= 2020)].percent.max())], [88.5, 92.4])
