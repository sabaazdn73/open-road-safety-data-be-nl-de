# compiled/attribute_dates.csv: the date to which each field of the four tables of roads holds, because the fields of one road come from files of different dates.
# compiled/coverage.csv: how full the main variables are, per region (NUTS 3) and, where the table has years, per year.
# The dates are those that the sources give (the file Definitie.txt or the column Peildatum in the files of Rijkswaterstaat, the state of the network files in BRON, the day on which a service was read). They are typed in here and checked against the fields of the tables: a filled field without a date stops the script.
# Usage: python dates_coverage.py (after all tables)
from common import *
REF, DAY, ROW, SUM, FLD, MADE, NONE = 'reference date given by the source', 'day on which the service was read', 'year of the row', 'sum over the years', 'date in the field itself', 'made from other fields of the row', 'not stated by the source'
W1, W2, W3, N1 = 'WKD, files of December 2026', 'WKD, file of the width', 'WKD, files of lanes, guard rails and medians', 'network files in the archive of BRON'
B1, B2, B3 = 'Wegenregister, copy of 16 December 2026; 24 municipalities read on 25 and 26 December 2026', 'Wegenregister, read on 25 December 2026', 'layer of speed limits of the road agency (AWV)'
F, BR, WA, BM = 'Flanders', 'Brussels', 'Wallonia', 'boundary'
# table, country, area ('' is the whole country), first day, last day, kind of date, from, fields
D = [
 ('road_segments', 'NL', '', '2026-12-01', '2026-12-01', REF, W1, 'segment_id road street manager_type manager length_m source_type source_id carriageway_kind max_speed max_speed_lowest max_speed_highest max_speed_night speed_basis road_class built_up_area limit_total_mass_t limit_axle_load_t limit_height_m limit_length_m narrowest_width_m municipality lon lat'),
 ('road_segments', 'NL', '', '2025-12-01', '2025-12-01', REF, W2, 'width_m width_quality'),
 ('road_segments', 'NL', '', '2026-01-31', '2026-01-31', REF, W3, 'lanes guard_rail median_width_m'),
 ('road_segments', 'NL', '', '2026-08-26', '2026-08-26', REF, N1, 'one_way travel_direction ramp_letter from_km to_km km_direction node_from node_to road_on_signs'),
 ('road_segments', 'NL', '', '', '', FLD, 'WKD; the date of the record and not the first day of the limit', 'max_speed_record_date'),
 ('road_segments', 'NL', '', '', '', MADE, '', 'speed_plausible width_plausible limits_plausible road_label'),
 ('road_segments', 'BE', F, '2026-12-24', '2026-12-24', DAY, B3, 'max_speed max_speed_lowest max_speed_highest speed_basis built_up_area'),
 ('road_segments', 'BE', F, '2026-12-16', '2026-12-26', DAY, B1, 'segment_id road street road_class manager_type manager road_type functional_class access separate_carriageways length_m source_type source_id node_from node_to replaced_by lon lat'),
 ('road_segments', 'BE', F, '2026-12-25', '2026-12-25', DAY, B2, 'lanes width_m'),
 ('road_segments', 'BE', F, '2026-12-25', '2026-12-26', DAY, 'Wegenregister, 24 municipalities only', 'one_way travel_direction'),
 ('road_segments', 'BE', F, '2026-12-22', '2026-12-22', DAY, 'GRB, outlines of the municipalities of 2025', 'municipality'),
 ('road_segments', 'BE', BR, '2026-12-24', '2026-12-24', DAY, 'road network of Brussels Mobility', 'segment_id street road_class manager max_speed speed_code_source lanes length_m source_type source_id node_from node_to lon lat'),
 ('road_segments', 'BE', WA, '2026-12-24', '2026-12-24', DAY, 'regional roads of Wallonia', 'segment_id road street road_class manager from_km to_km km_direction length_m source_type source_id lon lat'),
 ('road_segments', 'BE', '', '', '', MADE, '', 'speed_plausible width_plausible road_label'),
 ('road_sections', 'NL', '', '2026-12-01', '2026-12-01', REF, W1, 'max_speed max_speed_known built_up_share'),
 ('road_sections', 'NL', '', '2026-01-31', '2026-01-31', REF, W3, 'lanes lanes_known'),
 ('road_sections', 'NL', '', '2025-12-01', '2025-12-01', REF, W2, 'width_m'),
 ('road_sections', 'NL', 'state roads', '2025-01-01', '2025-12-31', REF, 'INWEVA, network of 2025', 'length_m parts directions carriageways basis'),
 ('road_sections', 'NL', 'provincial roads', '2026-12-01', '2026-12-01', REF, W1, 'length_m parts directions carriageways basis ends'),
 ('road_sections', 'BE', '', '2026-12-24', '2026-12-24', DAY, B3, 'max_speed max_speed_known built_up_share'),
 ('road_sections', 'BE', '', '2026-12-25', '2026-12-25', DAY, B2, 'lanes lanes_known width_m'),
 ('road_sections', 'BE', 'regional roads', '2021-01-01', '2021-12-31', REF, 'roads of the noise maps of 2021, on the segments of December 2026', 'length_m parts directions carriageways basis'),
 ('road_sections', 'BE', 'regional roads', '2019-01-01', '2019-12-31', REF, 'noise maps of 2021, volumes at the level of 2019', 'volume_2019'),
 ('road_sections', 'BE', 'motorways', '', '', NONE, 'sections of the Verkeerscentrum', 'length_m parts directions carriageways basis'),
 ('road_sections', 'DE', '', '', '', NONE, 'network of the traffic model, published in September 2026, made from OpenStreetMap', 'length_m parts directions carriageways basis ends max_speed max_speed_known'),
 *[('road_sections', c, '', a, '2025-12-31', SUM, 'tables of crashes and volumes', 'years_with_volume crashes_injury') for c, a in (('BE', '2017-01-01'), ('NL', '2016-01-01'), ('DE', '2017-01-01'))],
 *[('road_section_years', c, '', '', '', ROW, 'traffic_per_year', 'vehicles_per_day heavy_per_day method series months_used value_plausible heavy_plausible jump_check jump_nearby') for c in ('BE', 'NL', 'DE')],
 *[('road_section_years', c, '', '', '', ROW, 'crashes of the year, on the network of 2025 or 2026', 'crashes_injury crashes_fatal crashes_serious crashes_slight crashes_damage_only injury_one_vehicle injury_rear_end injury_type_unknown injury_lorry injury_pedestrian_or_bicycle injury_segment_certain injury_at_junction') for c in ('BE', 'NL', 'DE')],
 *[('road_section_years', c, '', '', '', ROW, 'volume of the year times length_m of road_sections, which is of a later date', 'million_vehicle_km') for c in ('BE', 'NL', 'DE')],
 ('road_junctions', 'NL', '', '2026-08-26', '2026-08-26', REF, N1, 'junction_id nodes lon lat'),
 ('road_junctions', 'NL', '', '2026-12-01', '2026-12-01', REF, W1, 'legs lines_out roundabout roundabout_group roads highest_manager max_speed_highest max_speed_lowest built_up_area municipality source_id'),
 ('road_junctions', 'BE', F, '2026-12-16', '2026-12-26', DAY, B1, 'junction_id legs lines_out nodes roundabout roundabout_group roads highest_manager source_id lon lat'),
 ('road_junctions', 'BE', F, '2026-12-24', '2026-12-24', DAY, B3, 'max_speed_highest max_speed_lowest built_up_area'),
 ('road_junctions', 'BE', F, '2026-12-22', '2026-12-22', DAY, 'GRB, outlines of the municipalities of 2025', 'municipality'),
 ('road_junctions', 'BE', BR, '2026-12-24', '2026-12-24', DAY, 'road network of Brussels Mobility', 'junction_id legs lines_out nodes roads max_speed_highest max_speed_lowest source_id lon lat'),
 *[('road_junctions', c, '', a, '2025-12-31', SUM, 'crashes at the junction; the layout is that of the dates above', 'first_year last_year crashes_injury crashes_fatal crashes_serious crashes_slight crashes_damage_only injury_pedestrian_or_bicycle') for c, a in (('BE', '2017-01-01'), ('NL', '2016-01-01'))]]
KEYS = {'road_segments': set(), 'road_sections': {'section_id', 'municipality', 'road', 'road_label', 'road_kind', 'site_id', 'site_id_2', 'no_overlap', 'source_id', 'lon', 'lat'}, 'road_section_years': {'section_id', 'year'}, 'road_junctions': set()}      # names, keys and places of the sections and the marks made here have no date of their own
out = []
for t in KEYS:
    for c in ('BE', 'NL', 'DE'):
        p = f'{OUT}data/{t}/{c}.parquet'
        if not os.path.exists(p): continue
        f = pq.ParquetFile(p); q = {}
        for i in range(f.num_row_groups):
            for j in range(f.metadata.num_columns):
                k = f.metadata.row_group(i).column(j); q[k.path_in_schema] = q.get(k.path_in_schema, 0) + (k.statistics.num_values if k.statistics is not None else 1)
        full = {k for k, n in q.items() if n} - {'country', 'nuts3'} - KEYS[t]; said = set()
        for a, b, area, d1, d2, kind, src, fields in D:
            if (a, b) != (t, c): continue
            for k in fields.split():
                if k in full: said.add(k); out.append((t, c, area, k, d1, d2, kind, src))
        assert not full - said, f'{t} {c}: no date for {sorted(full - said)}'
A = pd.DataFrame(out, columns=['table', 'country', 'area', 'field', 'from_date', 'to_date', 'kind_of_date', 'source']); assert not A.duplicated(['table', 'country', 'area', 'field']).any(); A.to_csv(OUT + 'compiled/attribute_dates.csv', index=False); print('attribute_dates', len(A))
# coverage -----------------------------------------------------------------------------------------------------------------------------------------
C = []
def put(d, table, country, unit, weight=None, year=True, **what):
    """what: name of the variable = rows (True or False) in which it is known"""
    by = [d.nuts3.astype(object).fillna('').astype(str)] + ([d.year.astype(int)] if year else []); w = pd.Series(1, d.index) if weight is None else d[weight].astype(float).fillna(0) / 1000; n = w.groupby(by).sum()
    for k, ok in what.items():
        m = w.where(np.asarray(ok, bool), 0).groupby(by).sum(); r = pd.DataFrame(dict(known=m, of=n)).reset_index(); r = r[r.of > 0]; C.append(r.assign(table=table, variable=k, country=country, unit=unit, year=r.year if year else pd.NA))
def read(t, c, *k): return pq.read_table(f'{OUT}data/{t}/{c}.parquet', columns=list(k)).to_pandas()
for c in ('BE', 'NL', 'DE'):
    d = read('crashes', c, 'crash_id', 'nuts3', 'year', 'injury_crash', 'lon', 'speed_limit', 'link_id', 'location_level'); d = d[d.injury_crash.astype(float).eq(1)]
    k = dict(place=d.lon.notna() & d.location_level.astype(str).ne('municipality'))
    if c != 'DE': s = read('crash_segments', c, 'crash_id', 'certain').set_index('crash_id').certain.astype(object); v = d.crash_id.map(s); k |= {'road segment': v.notna(), 'road segment, certain': v.eq('yes')}
    if c != 'NL': k['road link of the traffic model'] = d.link_id.notna()
    if d.speed_limit.notna().any(): k['speed limit noted by the police'] = d.speed_limit.notna()
    put(d, 'crashes', c, 'injury crashes', **k)
    d = read('traffic_per_year', c, 'nuts3', 'year', 'vehicles_per_day', 'heavy_per_day', 'value_plausible'); d = d[d.vehicles_per_day.notna()]; put(d, 'traffic_per_year', c, 'counting places with a volume', **{'volume without a mark of doubt': ~d.value_plausible.astype(object).isin(['no', 'doubtful']), 'volume of heavy vehicles': d.heavy_per_day.notna()})
    d = read('road_section_years', c, 'nuts3', 'year', 'vehicles_per_day', 'value_plausible'); put(d, 'road_section_years', c, 'sections of main roads', volume=d.vehicles_per_day.notna(), **{'volume without a mark of doubt': d.vehicles_per_day.notna() & ~d.value_plausible.astype(object).isin(['no', 'doubtful'])})
    if c != 'DE':
        d = read('road_segments', c, 'nuts3', 'length_m', 'manager_type', 'max_speed', 'lanes', 'width_m'); put(d, 'road_segments', c, 'km of road', 'length_m', False, **{'speed limit': d.max_speed.notna(), 'lanes': d.lanes.notna(), 'width': d.width_m.notna()})
        m = d[d.manager_type.astype(object).isin(['region', 'state', 'province'])]; put(m, 'road_segments', c, 'km of road of the region, the state or a province', 'length_m', False, **{'speed limit': m.max_speed.notna(), 'lanes': m.lanes.notna(), 'width': m.width_m.notna()})
C = pd.concat(C); C['percent'] = (100 * C.known / C.of).round(1); C['known'] = C.known.round(1); C['of'] = C.of.round(1); C['year'] = C.year.astype('Int64')
C = C[['table', 'variable', 'country', 'nuts3', 'year', 'unit', 'known', 'of', 'percent']].sort_values(['table', 'unit', 'variable', 'country', 'nuts3', 'year']); C.to_csv(OUT + 'compiled/coverage.csv', index=False); print('coverage', len(C)); print(C.groupby(['table', 'unit', 'variable', 'country'], sort=False).agg(regions=('nuts3', 'nunique'), known=('known', 'sum'), of=('of', 'sum')).assign(percent=lambda x: (100 * x.known / x.of).round(1)).to_string())
