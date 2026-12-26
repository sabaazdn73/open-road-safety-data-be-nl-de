# What describe.py needs beside the meaning of a field: its unit, whether it is a class, its logical limits, and the keys and relations of the tables.
# Nothing here is a list of all fields: units and limits follow from the names, classes from the values, and every key and relation is tested on the files before it is written.
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = {'counts': 'site_id, year, month, day, quantity, period', 'counts_hourly': 'site_id, year, day_type', 'traffic_per_year': 'site_id, year', 'traffic_loads': 'site_id, year', 'count_site_segments': 'site_id, segment_id', 'road_section_years': 'section_id, year', 'road_section_segments': 'section_id, segment_id, link_id',
        'clusters/bridge_members': 'cluster_id, table, record_id', 'clusters/bridge_segments': 'bridge_id, segment_id', 'wallonia_section_volumes_month_2025': 'volume_id, month'}      # the other tables have the first field as key
# Field: the table and the field to which it refers. Written for a file only where every filled cell has its row
RELATIONS = {'crash_id': ('crashes', 'crash_id'), 'segment_id': ('road_segments', 'segment_id'), 'link_id': ('links', 'link_id'), 'bridge_id': ('bridges', 'bridge_id'), 'bridge_record': ('bridges', 'bridge_id'), 'work_id': ('works', 'work_id'), 'last_pavement_work_id': ('works', 'work_id'), 'awv_work_id': ('works', 'work_id'),
             'cluster_id': ('clusters/bridges', 'cluster_id'), 'complex_id': ('clusters/bridges', 'cluster_id'), 'bridge_cluster': ('clusters/bridges', 'cluster_id'), 'nearest_bridge_cluster': ('clusters/bridges', 'cluster_id'),
             'site_id': ('count_sites', 'site_id'), 'opposite_site_id': ('count_sites', 'site_id'), 'same_counter_as': ('count_sites', 'site_id'), 'nearest_count_site': ('count_sites', 'site_id'), 'nearest_short_count_site': ('count_sites', 'site_id'),
             'volume_id': ('section_volumes', 'volume_id'), 'section_id': ('road_sections', 'section_id'), 'site_id_2': ('count_sites', 'site_id'), 'junction_group': ('road_junctions', 'junction_id'), 'place_key': ('dangerous_points', 'point_id'), 'same_as_surface': ('pavement_surface', 'surface_id'), 'possible_duplicate_of': ('pavement_works', 'pavement_work_id'), 'source_id': ('catalogue', 'source_id'), 'nuts3': ('regions', 'nuts3')}
OWN = {'clusters/roads', 'clusters/works_sites'}      # their cluster_id is a key of its own
# Text that is a name, a remark, an identifier or a list of these, and no class
TEXT = set('name place crosses carries reason condition detour_route date_note note notes sources themes municipality municipality_code province owner manager road road_label roads street streets via remark remark_nl remark_2026 list_years layers_nl treatment_nl structure_key times road_on road_under value_sources quality_note owner_other_list standard_detour record_note source_status source_type works_2026_timing restriction_2025 segment_condition restriction_2026 next_closure road_above road_below pavement_works.measures ramp_letter day text design product description'.split())
TEXT_END = ('_id', '_key', '_nl', '_name', '_note', '_code_source', '_record', '_cluster', '_site', '_as', '_of', 'wkt')
CLASS = {'crosses_from_name', 'location_note'}      # classes whose names end like a text
WHOLE = {'method', 'heavy_method'}      # a semicolon in the value is a part of the sentence
SPLIT = re.compile(r';\s*(?![^()]*\))')
FORMS = [('date', None, r'\d{4}-\d{2}-\d{2}'), ('yearmonth', None, r'\d{4}-\d{2}'), ('datetime', '%Y-%m-%d %H:%M', r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}'), ('datetime', '%Y-%m-%dT%H:%M:%S', r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}'), ('datetime', '%Y-%m-%dT%H:%M', r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}'), ('year', None, r'\d{4}')]
def codes():
    """Meaning of the values of the classes, from code_meanings.tsv: {(field or table.field, value): meaning}. The value * stands for all values without a line of their own."""
    M = {}
    for l in open(os.path.join(HERE, 'code_meanings.tsv'), encoding='utf8').read().split('\n')[1:]:
        if l: f, v, m = l.split('\t'); M.update({(k, v): m for k in f.split(',')})
    return M
def code_meaning(M, t, k, v):
    for f in (f'{t}.{k}', k):
        if (f, v) in M: return M[f, v]
        for (g, w), m in M.items():
            if g == f and w.endswith('*') and v.startswith(w[:-1]) and w != v: return m
    return None
def dated(values):
    """(type, format, pattern) of a text field whose values are dates: one form, or a pattern when the field has several."""
    use = [f for f in FORMS if any(re.fullmatch(f[2], v) for v in values[:2000])]
    if not use or use == FORMS[-1:]: return None
    if not all(any(re.fullmatch(f[2], v) for f in use) for v in values): return None
    return (use[0][0], use[0][1], None) if len(use) == 1 else ('string', None, '^(' + '|'.join(f[2] for f in use) + ')$')
def unit(t, k):
    """Unit of a field with numbers. A class, a key, a year or a month has none."""
    if re.fullmatch(r'h\d\d', k): return 'vehicles per hour'
    fixed = {'max_speed_known': 'share, 0 to 1', 'lanes_known': 'share, 0 to 1', 'million_vehicle_km': 'million vehicle kilometres', 'volume_2019': 'vehicles per day', 'injury_one_vehicle': 'crashes', 'injury_rear_end': 'crashes', 'injury_type_unknown': 'crashes', 'injury_lorry': 'crashes', 'injury_pedestrian_or_bicycle': 'crashes', 'injury_segment_certain': 'crashes', 'injury_at_junction': 'crashes', 'lon': 'degree (WGS 84)', 'lat': 'degree (WGS 84)', 'direction_deg': 'degree from north', 't16': 'vehicles in 16 hours', 't24': 'vehicles in 24 hours', 'condition_value': 'mark, see condition_scale', 'mean_condition': 'mark, 1.0 to 4.0', 'substance_mark': 'mark, 1.0 to 4.0', 'priority': 'score', 'nearest_short_count_value': 'see nearest_short_count_quantity', 'metres_inside': 'm', 'road_width_median': 'm', 'cycle_path_width_median': 'm', 'volume_median': 'vehicles per day',
             'crashes_per_km_year': 'crashes per km and year', 'hours_in_periods': 'hour', 'v85_hours': 'hour', 'position_on_segment': 'share, 0 to 1', 'cost_2025_eur': 'EUR', 'two_wheelers_percent': '%', 'jump_years': 'number', 'hour_30_volume': 'vehicles per hour', 'from_hour': 'hour of the day', 'to_hour': 'hour of the day', 'hour': 'hour of the day', 'area_km2': 'km2', 'value': {'counts': 'see quantity', 'limit_signs': 'see unit'}.get(t, 'number')}
    if k in fixed: return fixed[k]
    if re.search(r'(^|_)(year|month|weekday)$|^year|_id$|_class$|_score$|^condition_class|^last_inspection$|^surface_laid$|^level$|^survey_year$', k): return ''
    if re.search(r'^(max_)?speed|^v85|speed_limit', k): return 'km/h'
    if 'share' in k: return 'share, 0 to 1'
    if k.startswith('hour_50'): return 'vehicles per hour'
    if k.startswith(('axle_passages_per_day', 'equivalent_axles_per_year')): return 'axle passages per ' + ('day' if 'day' in k else 'year')
    if re.search(r'per_(working_)?day', k): return 'vehicles per ' + ('working day' if 'working' in k else 'day')
    if re.search(r'_(mean_day|weekend_day|workday|workday_sd)$', k): return {'bicycle': 'two-wheelers', 'pedestrian': 'pedestrians'}.get(k.split('_')[0], 'vehicles') + ' in 12 hours'
    if re.search(r'days?(_|$)', k): return 'day'
    if k.endswith('_years'): return 'year'
    if 'months' in k: return 'month'
    if re.search(r'(^|_)m2$', k): return 'm2'
    if re.search(r'(^|_)km(_|$)', k): return 'km'
    for e, u in (('_m', 'm'), ('_t', 't')):
        if k.endswith(e): return u
    if k.startswith('crashes'): return 'crashes'
    return 'number'
def limits(t, k):
    """Logical limits of a number, never the observed ones."""
    if k in ('lon', 'lon_min', 'lon_max'): return dict(minimum=2, maximum=16)      # the three countries
    if k in ('lat', 'lat_min', 'lat_max'): return dict(minimum=47, maximum=56)
    if k == 'month': return dict(minimum=1, maximum=12)
    if k == 'hour': return dict(minimum=0, maximum=23)
    if k in ('from_hour', 'to_hour'): return dict(minimum=0, maximum=24)
    if k.startswith('year_built'): return dict(minimum=1000, maximum=2100)
    if re.search(r'(^|_)year$|^last_inspection$|^surface_laid$', k) and 'per_' not in k and not k.startswith('crashes'): return dict(minimum=1900, maximum=2100)
    if k in ('condition_value',): return dict(minimum=1, maximum=5)
    if k in ('mean_condition', 'substance_mark'): return dict(minimum=1, maximum=4)
    u = unit(t, k)
    if u.startswith('share'): return dict(minimum=0, maximum=1)
    if u == '%': return dict(minimum=0, maximum=100)
    if u.startswith('degree from'): return dict(minimum=0, maximum=360)
    if u == 'month': return dict(minimum=0, maximum=12)
    if not u or 'offset' in k or k == 'level' or re.fullmatch(r'(road_)?km(_from|_to)?|(from|to)_km', k): return {}      # a kilometre scale can start below 0
    return dict(minimum=0)
INTEGER_CLASSES = set('pedestrian bicycle motorcycle_moped car goods_vehicle lorry van other_road_user injury_crash on_bridge in_tunnel road_works temporary_closure weekday evenness_class layout_score width_score buffer_score hindrance_class condition_class_2020 condition_class_2022 condition_class_2026'.split())
