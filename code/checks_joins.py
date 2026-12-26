# Part of checks.py, which runs it. Joins between the tables, the list of field quality and street_counts (version 1.8.0)
s_ = {x: P('street_counts', x) for x in CC}
ck('street_counts, places in Belgium, the Netherlands and Germany', [len(s_[x]) for x in CC], [1598, 214, 288])
ck('street_counts, places with a V85, and places marked doubtful for the volume', [sum(int(d.v85_car.notna().sum()) for d in s_.values()), sum(int((d.value_plausible == 'doubtful').sum()) for d in s_.values())], [1950, 138])
ck('street_counts, mean days that are not five working days and two days of the weekend', sum(int((((5 * d.car_workday + 2 * d.car_weekend_day) / 7 - d.car_mean_day).abs() > .11).sum()) for d in s_.values()), 0)
seg_ = {x: set(P('road_segments', x, columns=['segment_id']).segment_id) for x in ('BE', 'NL')}
for t_ in ('street_counts', 'crash_segments', 'count_site_segments', 'road_stretches', 'traffic_signs'):
    for x in ('BE', 'NL'):
        if has(t_, x): k_ = P(t_, x, columns=['segment_id']).segment_id.dropna(); ck(f'{t_} {x}, segments that are not in road_segments', int((~k_.isin(seg_[x])).sum()), 0)
for x in ('BE', 'NL'):
    if has('crash_segments', x): k_ = P('crash_segments', x, columns=['crash_id']).crash_id; ck(f'crash_segments {x}, crashes that are not in crashes', int((~k_.isin(set(c[x].crash_id))).sum()), 0)
for t_ in ('traffic_per_year', 'traffic_loads', 'count_site_segments'):
    for x in CC:
        if has(t_, x): k_ = P(t_, x, columns=['site_id']).site_id; ck(f'{t_} {x}, places that are not in count_sites', int((~k_.isin(set(P('count_sites', x, columns=['site_id']).site_id))).sum()), 0)
for x in CC:
    if has('traffic_per_year', x): ck(f'traffic_per_year {x}, places and years that occur twice', int(P('traffic_per_year', x, columns=['site_id', 'year']).duplicated().sum()), 0)
g_ = pd.read_parquet(OUT + 'clusters/bridge_segments_BE.parquet'); ck('bridge_segments_BE, bridges that are not in the table bridges or in the clusters', [int((~g_.bridge_id.isin(set(P('bridges', 'BE', columns=['bridge_id']).bridge_id))).sum()), int((~g_.cluster_id.isin(set(pd.read_parquet(OUT + 'clusters/bridges_BE.parquet', columns=['cluster_id']).cluster_id))).sum())], [0, 0])
# FIELD_QUALITY.csv holds each field of each table
q_ = pd.read_csv(OUT + 'FIELD_QUALITY.csv', dtype=str, keep_default_na=False); have_ = set(zip(q_.table, q_.field)); lack_ = []
for f_ in glob.glob(OUT + 'data/*/*.parquet') + glob.glob(OUT + 'clusters/*.parquet') + glob.glob(OUT + 'noncommercial/*.parquet'):
    f_ = f_.replace(os.sep, '/'); b_ = os.path.basename(f_)[:-8]; t_ = f_.split('/')[-2] if '/data/' in f_ else 'clusters/' + b_[:-3] if '/clusters/' in f_ else 'noncommercial/' + b_; n_ = pq.read_schema(f_).names
    lack_ += [(t_, a_) for a_ in n_[1:] if a_ not in ('country', 'nuts3', 'source_id', 'lon', 'lat') and (t_, a_) not in have_]
ck('FIELD_QUALITY.csv, fields of the files without a row (keys, places and source_id left out)', sorted(set(lack_)), [])
ck('FIELD_QUALITY.csv, rows with another origin or reliability than those explained in RESEARCH_USE.md', int((~q_.origin.isin(['as given by the source', 'recoded from the source', 'computed here', 'modelled by the source']) | ~q_.reliability.isin(['confirmed', 'registered', 'derived', 'indicative'])).sum()), 0)
