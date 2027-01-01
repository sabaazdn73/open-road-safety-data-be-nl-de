# compiled/tables_overview.csv: one row per table and country with the rows, the places, the first and the last year and what the year means. It also writes the list of tables into guide/tables.md and the short table of the start page README.md, between two marks, so that the numbers there follow the files.
# Usage: python overview.py (after all tables and clusters are written)
from common import *
E = 'state of December 2026'
A = 'state of December 2026, some Dutch fields older (compiled/attribute_dates.csv)'
# table: subject, one row is, field of the year, what the year means
T = {'crashes': ('Crashes', 'a registered crash. Belgium and Germany: injury crashes; Netherlands: damage only as well', 'year', 'year of the crash'),
 'crash_segments': ('Crashes', 'a crash with its road segment and junction', None, 'crashes of 2017 to 2025 (BE), 2016 to 2025 (NL)'),
 'road_section_years': ('Crashes', 'a section of a main road and a year, with its volume and its crashes; years without a crash included', 'year', 'year of the crashes'),
 'road_junctions': ('Crashes', 'a junction with its legs, roads, speed limits and crashes; junctions without a crash included', None, 'crashes of 2017 to 2025 (BE), 2016 to 2025 (NL)'),
 'dangerous_points': ('Crashes', 'a place in the official list of dangerous points of one year. The same place can return each year: place_key joins the years, and is empty for Brussels and a part of the lists for cyclists', 'list_year', 'year of the list'),
 'road_segments': ('Roads', 'a road segment with speed limit, width, lanes, class and limits of mass and size', None, A),
 'road_sections': ('Roads', 'a section of a main road with one traffic volume: length and, where known, speed limit, lanes and width (Germany: speed limit only)', None, A),
 'road_section_segments': ('Roads', 'a road segment (Germany: a link) of such a section', None, E),
 'road_stretches': ('Roads', 'a stretch of a state road with one number of lanes, speed limit or surface', None, E),
 'traffic_signs': ('Roads', 'a traffic sign on priority, speed, crossing, warning and others', None, E),
 'limit_signs': ('Roads', 'a sign that limits mass, axle load, height, width or length', None, E),
 'transport_routes': ('Roads', 'a segment of a network for exceptional or long transport, with its limits', None, E),
 'road_features': ('Roads', 'a barrier, median, junction, crossing, hard shoulder or other object', None, E),
 'cycle_paths': ('Roads', 'a section of a cycle path along a regional road', None, E),
 'cycle_path_condition': ('Roads', 'a section of a cycle path with a class of evenness or layout', 'survey_year', 'year of the survey'),
 'reference_points': ('Roads', 'a kilometre post', None, E),
 'traffic_per_year': ('Traffic', 'a counting place and a year with one volume per day; the first choice for traffic', 'year', 'year of the count'),
 'traffic_loads': ('Traffic', 'a permanent counter and a year with classes of lorries and axle passages', 'year', 'year of the count'),
 'count_sites': ('Traffic', 'a counting place', ('first_year', 'last_year'), 'years with counts'),
 'counts': ('Traffic', 'one count value: place, period, quantity', 'year', 'year of the count'),
 'counts_hourly': ('Traffic', 'a mean volume per hour of the day', 'year', 'year of the count'),
 'street_counts': ('Traffic', 'a street with volumes of cars, heavy vehicles, cyclists and pedestrians, and the V85', None, '19 days, April to September 2026'),
 'section_volumes': ('Traffic', 'a section of a main road with one yearly volume', None, 'level of 2019'),
 'section_volume_segments': ('Traffic', 'a road segment along such a section', None, 'level of 2019'),
 'count_site_segments': ('Traffic', 'a counting place and a road segment to which it belongs', None, E),
 'links': ('Traffic', 'a road link with modelled traffic', None, 'published in 2026; the source states no reference year'),
 'bridges_c': ('Bridges', 'a bridge or other structure, with the best value of every source; the first choice for bridges', None, E),
 'bridge_members': ('Bridges', 'a record of another table that belongs to a bridge', None, E),
 'bridge_segments': ('Bridges', 'a road segment that meets the outline of a bridge', None, E),
 'bridge_outlines': ('Bridges', 'the outline of a bridge', None, E),
 'bridges': ('Bridges', 'a record of one source: a bridge or a part of it', None, E),
 'bridge_condition': ('Bridges', 'a structure with its condition class in the lists of the Flemish administration', None, 'lists of 2020, 2022 and 2026'),
 'bridge_closures': ('Bridges', 'a dated closure or restriction of a bridge, chosen cases', 'start', 'start of the closure'),
 'structures': ('Bridges', 'a structure in the list of a road authority', None, E),
 'works': ('Works', 'a work or event with place, period and closure', 'start', 'start of the works, 1st to 99th percentile'),
 'works_sites': ('Works', 'a site of works with a closure or narrowed lanes, all periods together', 'start', 'start of the works, 1st to 99th percentile'),
 'detours': ('Works', 'a detour line', None, E),
 'pavement_works': ('Works', 'a period of pavement works in the province of Limburg, with a class', 'start', 'start of the works'),
 'safety_measures': ('Works', 'a small safety measure of the road agency', None, E),
 'pavement_surface': ('Pavement', 'a section with one type of surface, and in the Netherlands the date of laying', None, 'BE archive of 2019, NL December 2026'),
 'roads': ('Roads', 'a numbered road with length, crashes, volume and bridges', None, E)}
CLUSTER = {'bridges_c': 'bridges', 'bridge_members': 'bridge_members', 'bridge_segments': 'bridge_segments', 'works_sites': 'works_sites', 'roads': 'roads'}
R = []
for t, (theme, one, k, what) in T.items():
    for c in ('BE', 'NL', 'DE'):
        p = f'clusters/{CLUSTER[t]}_{c}.parquet' if t in CLUSTER else f'data/{t}/{c}.parquet'
        if not os.path.exists(OUT + p): continue
        n = pq.read_metadata(OUT + p).num_rows; a = b = None
        if not n: continue
        if isinstance(k, tuple): d = pd.read_parquet(OUT + p, columns=list(k)); a, b = d[k[0]].min(), d[k[1]].max()
        elif k == 'start':
            v = pd.to_numeric(pd.read_parquet(OUT + p, columns=['start']).start.astype('string').str[:4], errors='coerce').dropna().astype(int); a, b = (v.quantile(.01, 'lower'), v.quantile(.99, 'higher')) if 'percentile' in what else (v.min(), v.max())
        elif k: v = pd.to_numeric(pd.read_parquet(OUT + p, columns=[k])[k].astype('string'), errors='coerce').dropna(); a, b = v.min(), v.max()
        R.append(dict(theme=theme, table='clusters/bridges' if t == 'bridges_c' else 'clusters/' + CLUSTER[t] if t in CLUSTER else t, country=c, rows=n, first_year=a, last_year=b, time=what, one_row_is=one, file=p))
d = pd.DataFrame(R); d[['first_year', 'last_year']] = d[['first_year', 'last_year']].astype('Int64'); miss = [os.path.relpath(p, OUT) for p in sorted(glob.glob(OUT + 'data/*/*.parquet') + glob.glob(OUT + 'clusters/*.parquet')) if os.path.relpath(p, OUT) not in set(d.file) and pq.read_metadata(p).num_rows]
assert not miss, miss
d.to_csv(OUT + 'compiled/tables_overview.csv', index=False)
f = lambda n: f'{n:,}' if n is not None else 'none'; L = ['| Subject | Table | One row is | Belgium | Netherlands | Germany | Years |', '|---|---|---|---|---|---|---|']; last = None
for t, q in d.groupby('table', sort=False):
    n = dict(zip(q.country, q.rows)); y = {c: f'{a} to {b}' if a != b else str(a) for c, a, b in zip(q.country, q.first_year, q.last_year) if pd.notna(a)}
    ys = q.time.iloc[0].replace(', 1st to 99th percentile', '') if not y else next(iter(y.values())) if len(set(y.values())) == 1 else ', '.join(f'{c} {v}' for c, v in y.items())
    L.append(f"| {q.theme.iloc[0]} | {t} | {q.one_row_is.iloc[0]} | {f(n.get('BE'))} | {f(n.get('NL'))} | {f(n.get('DE'))} | {ys} |")
    if t == 'crashes': m = {c: int((pd.read_parquet(f'{OUT}data/crashes/{c}.parquet', columns=['injury_crash']).injury_crash == 1).sum()) for c in n}; L.append(f"| Crashes | crashes, injury_crash = 1 | of these, injury crashes | {f(m['BE'])} | {f(m['NL'])} | {f(m['DE'])} | the same |")
L = [L[0], L[1]] + sorted(L[2:], key=lambda r: ['Crashes', 'Roads', 'Traffic', 'Bridges', 'Works', 'Pavement'].index(r.split(' | ')[0][2:]))
def between(p, a, b, lines):
    """puts the lines between two marks of a page"""
    s = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    if a in s: open(p, 'w', encoding='utf-8').write(s[:s.index(a)] + a + '\n' + '\n'.join(lines) + '\n' + s[s.index(b):]); print(os.path.relpath(p, OUT), 'written')
between(OUT + 'guide/tables.md', '<!-- tables: written by code/overview.py -->', '<!-- end of the tables -->', L)
# the short table of the start page
SHORT = [('Injury crashes', 'crashes'), ('Sections of main roads with their crashes per year', 'road_sections'), ('Junctions with their crashes', 'road_junctions'), ('Road segments', 'road_segments'), ('Traffic volumes: places and years', 'traffic_per_year'), ('Bridges and other structures', 'clusters/bridges'), ('Works, events and closures', 'works'), ('Pavement sections', 'pavement_surface')]
q = d.set_index(['table', 'country']).rows; H = ['| | Belgium | Netherlands | Germany |', '|---|---|---|---|']
for name, x in SHORT: H.append(f'| {name} | ' + ' | '.join(f(m[c] if x == 'crashes' else q.get((x, c))) for c in ('BE', 'NL', 'DE')) + ' |')
y = d[d.table == 'crashes'].set_index('country'); H.append('| Years of the crashes | ' + ' | '.join(f'{y.first_year[c]} to {y.last_year[c]}' for c in ('BE', 'NL', 'DE')) + ' |')
between(OUT + 'README.md', '<!-- numbers: written by code/overview.py -->', '<!-- end of the numbers -->', H)
print(len(d), 'rows,', d.table.nunique(), 'tables'); print('\n'.join(L)) if '-v' in sys.argv else None
