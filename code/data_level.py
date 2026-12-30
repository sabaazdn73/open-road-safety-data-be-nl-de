# compiled/data_level.csv: how complete and how right each kind of data is, one row per measure and country, with the level that follows from it.
# It also writes the table of the start page README.md and the tables of guide/data-level.md, between two marks, so that the numbers there follow the files.
# Usage: python data_level.py (after overview.py, quality_report.py and official_totals.py). It reads the published files only and needs less than a minute.
import os
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT = os.environ.get('OUT', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).rstrip('/') + '/'
HIGH, MEDIUM = 95, 80                                                  # the two limits, in percent. A choice of this project
NAME = {'BE': 'Belgium', 'NL': 'Netherlands', 'DE': 'Germany', 'FL': 'Flanders'}
P = lambda t, c, k=None: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', columns=k)
C = lambda f: pd.read_csv(OUT + f)

def level(p): return 'high' if p >= HIGH else 'medium' if p >= MEDIUM else 'low'
def wilson(k, n, z=1.96):
    """95% interval of a share, in percent"""
    p = k / n; d = 1 + z * z / n; m = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (m - h), 100 * min(m + h, 1)
R = []
def add(data, side, land, k, n, what, frm, best=None):
    """data: kind of data, side: complete or right, k of n. best: the highest year, where the row holds the lowest one"""
    k, n = int(k), int(n); p = 100 * k / n; a, b = wilson(k, n)
    R.append(dict(data=data, side=side, area=NAME[land], agree=k, of=n, percent=round(p, 1), interval_low=round(a, 1), interval_high=round(b, 1), highest_year_percent=best, level=level(p), level_certain='yes' if level(a) == level(p) == level(b) else 'no', measure=what, calculated_from=frm))
def xyz(lon, lat):
    a, b = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float)); return 6371008.8 * np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]

def add_years(data, land, y, col, what, frm):
    """y: one row per section and year. The year with the lowest share stands in the row, the highest one beside it"""
    q = y.groupby('year')[col].agg(['sum', 'size']); q['p'] = 100 * q['sum'] / q['size']; r = q.loc[q.p.idxmin()]
    add(data, 'complete', land, r['sum'], r['size'], what + ('' if q.p.max() == 0 else f'. Year with the lowest share of {q.index.min()} to {q.index.max()} ({q.p.idxmin()}). All years together: {100 * q["sum"].sum() / q["size"].sum():.1f}%'), frm, round(q.p.max(), 1))

# 1. Crashes per year: against the official totals, the lowest year decides
t = C('compiled/official_totals.csv'); t['p'] = 100 * t.value_compared / t.official_value
for data, c, y1, y2, what in (('crashes per year', 'BE', 2017, 2025, 'injury crashes against the total that Statbel published'),
                              ('crashes per year', 'DE', 2019, 2025, 'injury crashes against the total of the Statistisches Bundesamt. In 2019 one state is not in the source'),
                              ('crashes per year, 2017 and 2018', 'DE', 2017, 2018, 'injury crashes against the total of the Statistisches Bundesamt. In 2017 four states and in 2018 three states are not in the source'),
                              ('crashes per year', 'NL', 2019, 2025, 'persons killed registered in the source against the total of Statistics Netherlands. No total of injury crashes is published')):
    q = t[(t.country == c) & t.year.between(y1, y2)]; r = q.loc[q.p.idxmin()]; add(data, 'complete', c, r.value_compared, r.official_value, what + f'. Year with the lowest share of {y1} to {y2} ({int(r.year)})', 'compiled/official_totals.csv', round(q.p.max(), 1))

# 2. Light at the crash against the height of the sun. March and October are left out, because the clock changes in them. Twilight counts as a difference
def sun(lat, lon, day, hour):
    """height of the sun in degrees; hour in UTC"""
    g = 2 * np.pi * (day - 1 + (hour - 12) / 24) / 365
    eq = 229.18 * (.000075 + .001868 * np.cos(g) - .032077 * np.sin(g) - .014615 * np.cos(2 * g) - .040849 * np.sin(2 * g))
    de = .006918 - .399912 * np.cos(g) + .070257 * np.sin(g) - .006758 * np.cos(2 * g) + .000907 * np.sin(2 * g) - .002697 * np.cos(3 * g) + .00148 * np.sin(3 * g)
    ha = np.radians((hour * 60 + eq + 4 * lon) / 4 - 180); la = np.radians(lat); return np.degrees(np.arcsin(np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(ha)))
START = {1: 1, 2: 32, 4: 91, 5: 121, 6: 152, 7: 182, 8: 213, 9: 244, 11: 305, 12: 335}
for c in ('BE', 'DE'):
    d = P('crashes', c, ['month', 'hour', 'light', 'lon', 'lat']).dropna(); d = d[d.month.isin(list(START))]; g = d.assign(x=d.lon.round(), y=d.lat.round()).groupby(['x', 'y', 'month', 'hour', d.light.astype(str)], observed=True).size().reset_index(name='n')
    h = np.stack([sun(g.y.values + dy, g.x.values + dx, g.month.map(START).values.astype(float) + s, g.hour.values.astype(float) + e - np.where(g.month.between(4, 9), 2, 1)) for s in (0, 7, 14, 21, 28) for e in (0, .5, 1) for dx in (-.5, .5) for dy in (-.5, .5)])
    day, night = h.min(0) > 6, h.max(0) < -6; ok = (day & g.light.eq('day')) | (night & g.light.eq('dark'))
    add('crashes per year', 'right', c, g.n[ok].sum(), g.n[day | night].sum(), 'light noted with the crash against the height of the sun in that month and hour, where the sun is more than 6 degrees above or below the horizon during the whole hour in the whole month. March and October are left out, and twilight counts as a difference', 'crashes')
s = P('crash_segments', 'NL', ['crash_id', 'segment_id', 'certain']); s = s[s.certain.astype(str).eq('yes')]; r = P('road_segments', 'NL', ['segment_id', 'built_up_area', 'max_speed', 'road_class', 'lanes'])
d = P('crashes', 'NL', ['crash_id', 'injury_crash', 'built_up', 'link_id']); q = d.merge(s, on='crash_id').merge(r, on='segment_id'); u = q[q.injury_crash.eq(1) & q.built_up.notna() & q.built_up_area.isin(['yes', 'no'])]
add('crashes per year', 'right', 'NL', (u.built_up.astype(str) == u.built_up_area.astype(str)).sum(), len(u), 'injury crashes with a certain segment: inside or outside a built-up area as noted with the crash, against the road register of today on that segment', 'crashes, crash_segments, road_segments')

# 3. Road segment of a crash
i = d[d.injury_crash == 1]; add('road segment of a crash', 'complete', 'NL', i.crash_id.isin(s.crash_id).sum(), len(i), 'injury crashes with one certain segment (field certain)', 'crashes, crash_segments')
b = P('crashes', 'BE', ['crash_id', 'nuts3', 'road_type', 'link_id']); sb = P('crash_segments', 'BE', ['crash_id', 'segment_id', 'certain']); sb = sb[sb.certain.astype(str).eq('yes')]; rb = P('road_segments', 'BE', ['segment_id', 'manager_type', 'max_speed', 'lanes', 'source_id', 'road_label'])
add('road segment of a crash', 'complete', 'BE', b.crash_id.isin(sb.crash_id).sum(), len(b), 'injury crashes with one certain segment (field certain)', 'crashes, crash_segments')
qb = b.merge(sb, on='crash_id').merge(rb, on='segment_id'); want = {'motorway': 'region', 'regional road': 'region', 'municipal road': 'municipality'}; u = qb[qb.nuts3.astype(str).str.startswith('BE2') & qb.road_type.isin(list(want))]
add('road segment of a crash', 'right', 'FL', (u.manager_type.astype(str) == u.road_type.astype(str).map(want)).sum(), len(u), 'kind of road in the police record against the manager of the segment, crashes with a certain segment. ' + ', '.join(f'{k}: {100 * (g.manager_type.astype(str) == want[k]).mean():.1f}%' for k, g in u.groupby(u.road_type.astype(str))), 'crashes, crash_segments, road_segments')

# 4. Yearly traffic volumes: sections of main roads and years with a volume; two countries at one border
for c, kind, land in (('BE', 'motorway', 'FL'), ('BE', 'regional road', 'FL'), ('NL', 'motorway', 'NL'), ('NL', 'provincial road', 'NL'), ('DE', 'motorway', 'DE'), ('DE', 'federal road', 'DE')):
    y = P('road_section_years', c, ['section_id', 'year', 'vehicles_per_day', 'method']).merge(P('road_sections', c, ['section_id', 'road_kind']), on='section_id'); y = y[y.road_kind.astype(str).eq(kind) & y.year.between(2017, 2025)]
    y['any'] = y.vehicles_per_day.notna(); y['observed'] = y['any'] & y.method.astype(str).eq('observed'); w = 'sections with a volume of the year' + (', German sections with a permanent counter only' if c == 'DE' else '')
    add_years(f'yearly volumes, {kind}s', land, y, 'any', w, 'road_sections, road_section_years')
    if (c, kind) == ('NL', 'motorway'): add_years(f'yearly volumes, {kind}s, observed only', land, y, 'observed', 'sections with an observed volume of the year. The other volumes are modelled, corrected or derived by the road manager (field method)', 'road_sections, road_section_years')
K = ['site_id', 'year', 'road', 'road_label', 'road_part', 'vehicles_per_day', 'vehicles_per_day_both', 'directions', 'source_id', 'lon', 'lat', 'value_plausible']
def volumes(c, source):
    v = P('traffic_per_year', c, K); return v[v.source_id.astype(str).eq(source) & v.vehicles_per_day.notna() & ~v.value_plausible.astype(str).isin(['no', 'doubtful'])]
n = volumes('NL', 'rws_inweva'); n = n[n.road_part.astype(str).eq('main carriageway')].merge(P('count_sites', 'NL', ['site_id', 'direction']), on='site_id')
g = volumes('DE', 'bast_counts'); g = g[g.directions.astype(str).eq('both') & g.road.astype(str).str.match(r'A ?\d')].assign(both=lambda x: x.vehicles_per_day)
f = volumes('BE', 'verkeerscentrum'); f = f[f.road_part.astype(str).eq('main carriageway') & f.vehicles_per_day_both.notna()].assign(both=lambda x: x.vehicles_per_day_both)
def border(other, pairs, limit):
    """per road and year: the volume of both directions in the Dutch file and in the other one, at the two places nearest to each other"""
    B = []
    for road, name in pairs:
        m = n[n.road.astype(str).eq(road)].merge(other if name is None else other[other.road_label.astype(str).eq(name)], on='year', suffixes=('', '_o')); m['m'] = np.linalg.norm(xyz(m.lon, m.lat) - xyz(m.lon_o, m.lat_o), axis=1); m = m[m.m <= limit].sort_values(['m', 'site_id', 'site_id_o'])
        m = m[m.site_id_o.eq(m.groupby('year').site_id_o.transform('first'))].groupby(['year', 'direction'], observed=True).head(1).groupby('year').agg(nl=('vehicles_per_day', 'sum'), k=('direction', 'nunique'), o=('both', 'first')).reset_index(); B.append(m[m.k == 2].assign(road=road))
    B = pd.concat(B); B['ratio'] = B.nl / B.o; print(B.groupby('road').ratio.agg(['size', 'median', 'min', 'max']).round(2).to_string()); return B
for land, B in (('DE', border(g, [(x, None) for x in ('A1', 'A7', 'A12', 'A67', 'A74', 'A76', 'A77')], 3500)), ('FL', border(f, [('A4', 'A12'), ('A16', 'A1'), ('A67', 'A21'), ('A76', 'A2')], 3500))):
    add('yearly volumes at the Dutch border', 'right', land, B.ratio.between(.9, 1.1).sum(), len(B), f'yearly volume of both directions in the Dutch file and in that of the neighbour, on the same motorway at two places at most 3.5 km apart, within 10%. {B.road.nunique()} motorways, {B.year.min()} to {B.year.max()}, without the volumes marked as doubtful', 'traffic_per_year, count_sites')

# 5. Modelled traffic
m = C('compiled/modelled_traffic_against_counts.csv')
for c in ('BE', 'NL', 'DE'):
    l = pd.read_parquet(f'{OUT}data/links/{c}.parquet', columns=['light_per_day']); add('modelled traffic', 'complete', c, l.light_per_day.notna().sum(), len(l), 'links with a volume of one direction. The model gives one for every link', 'links')
    q = m[m.country == c]; add('modelled traffic', 'right', c, (q.places * (1 - q.share_outside_factor_2)).round().sum(), q.places.sum(), 'modelled volume within a factor of two of the counted one', 'compiled/modelled_traffic_against_counts.csv')

# 6. Speed limits and lanes
f = rb[rb.source_id.astype(str).isin(['awv_speed', 'wegenregister'])]; add('speed limits', 'complete', 'FL', f.max_speed.notna().sum(), len(f), 'road segments with a speed limit', 'road_segments'); add('lanes', 'complete', 'FL', f.lanes.notna().sum(), len(f), 'road segments with a number of lanes', 'road_segments')
v = f[f.road_label.notna()]; add('lanes, main roads', 'complete', 'FL', v.lanes.notna().sum(), len(v), 'segments of numbered roads with a number of lanes', 'road_segments')
v = r[~r.road_class.astype(str).isin(['cycle path', 'cycle and moped path', 'footpath', 'bridleway'])]; add('speed limits', 'complete', 'NL', v.max_speed.notna().sum(), len(v), 'road segments with a speed limit, without paths', 'road_segments')
v = r[r.road_class.astype(str).isin(['motorway', 'expressway', 'regional road', 'urban main road'])]; add('lanes, main roads', 'complete', 'NL', v.lanes.notna().sum(), len(v), 'segments of motorways, expressways, regional and urban main roads with a number of lanes', 'road_segments')
for c, land, x in (('BE', 'FL', qb[qb.source_id.astype(str).eq('awv_speed')]), ('NL', 'NL', d.merge(s, on='crash_id').merge(r, on='segment_id'))):
    l = P('links', c, ['link_id', 'speed_limit']).rename(columns={'speed_limit': 'osm'}); u = x.dropna(subset=['link_id', 'max_speed']).sort_values('crash_id').merge(l, on='link_id').dropna(subset=['osm']).drop_duplicates('segment_id')
    add('speed limits', 'right', land, (u.osm == u.max_speed).sum(), len(u), f'limit of the register equal to that of OpenStreetMap, on segments with a crash. Within 20 km/h: {100 * ((u.osm - u.max_speed).abs() <= 20).mean():.0f}%', 'road_segments, links, crashes')
d_ = d.merge(P('crashes', 'NL', ['crash_id', 'speed_limit', 'year']), on='crash_id'); d_ = d_[d_.speed_limit.notna() & d_.year.eq(2025)].merge(s, on='crash_id').merge(P('road_segments', 'NL', ['segment_id', 'max_speed', 'max_speed_lowest']), on='segment_id'); d_ = d_[d_.max_speed.notna()]
add('speed limits, police record of 2025', 'right', 'NL', (d_.speed_limit.eq(d_.max_speed) | d_.speed_limit.eq(d_.max_speed_lowest)).sum(), len(d_), 'limit that the police noted with a crash of 2025 equal to the limit of its segment in the register of December 2026 (max_speed or max_speed_lowest). For the crashes of 2018 it is 50.8% (DATA_QUALITY.md)', 'crashes, crash_segments, road_segments')
add('lanes, main roads', 'right', 'NL', round(.836 * 6673), 6673, 'number of lanes in two registers of the Dutch state roads', 'FIELD_QUALITY.csv, road_segments, lanes')

# 7. Bridges
for c in ('BE', 'NL', 'DE'):
    l = P('links', c, ['nuts3', 'osm_category', 'bridge', 'lon', 'lat']); l = l[l.bridge.astype(str).eq('yes')]; l = l[l.nuts3.astype(str).str.startswith('BE2')] if c == 'BE' else l
    b_ = pd.read_parquet(f'{OUT}clusters/bridges_{c}.parquet', columns=['lon', 'lat', 'condition_value', 'condition_class_2020', 'condition_class_2022', 'condition_class_2026']); z = b_.dropna(subset=['lon']); near = cKDTree(xyz(z.lon, z.lat)).query(xyz(l.lon, l.lat))[0] <= 100; w = l.osm_category.astype(str).eq('motorway').values; land = 'FL' if c == 'BE' else c
    add('bridges', 'complete', land, near.sum(), len(l), 'links marked as a bridge in the road network of the traffic model with a bridge of this dataset within 100 m, all classes of road', 'links, clusters/bridges'); add('bridges on motorways', 'complete', land, near[w].sum(), w.sum(), 'the same, motorways only', 'links, clusters/bridges')
    k = b_[['condition_value', 'condition_class_2020', 'condition_class_2022', 'condition_class_2026']].notna().any(axis=1); add('condition of bridges', 'complete', c, k.sum(), len(b_), 'bridges with a condition mark or class of their owner', 'clusters/bridges')
q = C('methods/result_linking_belgium.csv').set_index('method').loc['rules used in the dataset']; add('bridges', 'right', 'FL', q.right, q.joined_to_an_outline_with_a_road_number, 'records of two registers joined to one bridge that lie at the right road', 'methods/result_linking_belgium.csv')
q = C('methods/result_linking_outlines.csv').set_index('method').filter(like='used in the dataset', axis=0).iloc[0]; add('bridges', 'right', 'NL', q.of_these_right_structure, q.of_these_joined, f'records of two registers joined to one bridge that belong to the right structure. To the right complex of structures: {round(q.records * q.joined * q.right_complex_when_joined)} of {round(q.records * q.joined)}', 'methods/result_linking_outlines.csv')

# 8. Works
q = C('methods/result_classification.csv').set_index('method').loc['word lists']; k = round(q.answered * 14311); add('kind of works', 'right', 'FL', round(q.right_when_answered * k), k, f'class read from the words against the type that the agency gave, records of the Agency for Roads and Traffic whose words name a class ({100 * q.answered:.0f}% of 14,311)', 'methods/result_classification.csv')
w = P('works', 'BE', ['source_id', 'kind', 'kind_from_text']); w['known'] = ~w.kind.astype(str).isin(['other', 'event', 'None', 'nan', '<NA>']) | w.kind_from_text.notna(); add('kind of works', 'complete', 'BE', w.known.sum(), len(w), 'records of works that say what is built', 'works'); v = w[w.source_id.astype(str).eq('awv_works')]; add('kind of works, road agency', 'complete', 'FL', v.known.sum(), len(v), 'the same, records of the Agency for Roads and Traffic only', 'works')
add('closures', 'right', 'FL', 317, 790, 'class of the closure in two registers for the same request, period and place', 'METHODS.md, section 7'); add('closures on motorways', 'right', 'FL', 743 - 552, 743, 'months registered as closed in which less than 80% of the usual traffic was counted', 'LIMITS.md, works')

# 9. Pavement
for c, land in (('BE', 'FL'), ('NL', 'NL')):
    p = P('pavement_surface', c, ['surface', 'laid', 'area_m2'] if c == 'NL' else ['surface', 'laid']); more = f'. Of the area in m2: {100 * p.area_m2[p.surface.notna()].sum() / p.area_m2.sum():.1f}%. State roads and the provinces of Utrecht and Zuid-Holland' if c == 'NL' else '. Roads of the Agency for Roads and Traffic, archive of 2019'
    add('type of surface', 'complete', land, p.surface.notna().sum(), len(p), 'sections with a type of surface' + more, 'pavement_surface'); add('date of laying', 'complete', land, p.laid.notna().sum(), len(p), 'sections with the date on which the surface was laid', 'pavement_surface')

# 10. Files
q = C('compiled/data_quality.csv'); k = q[q.measure.eq('rows whose key occurs more than once')]
def add_all(data, x, what): R.append(dict(data=data, side='right', area='all', agree=int(x['of'].sum() - x['count'].sum()), of=int(x['of'].sum()), percent=round(100 * (1 - x['count'].sum() / x['of'].sum()), 1), level=level(100 * (1 - x['count'].sum() / x['of'].sum())), level_certain='yes', measure=what, calculated_from='compiled/data_quality.csv'))
z = q[q.element.eq('logical consistency, relations')]; gaps = z.assign(p=100 * z['count'] / z['of']).query('p > 5'); print(gaps.to_string())
add_all('files, keys', k, 'rows whose key occurs once'); add_all('files, relations', z, f'references to another table that find their row. {len(gaps)} relations miss more than 5% ({gaps.p.min():.0f}% to {gaps.p.max():.0f}%)')

T = pd.DataFrame(R); T.to_csv(OUT + 'compiled/data_level.csv', index=False); print(T[['data', 'side', 'area', 'agree', 'of', 'percent', 'interval_low', 'highest_year_percent', 'level', 'level_certain']].to_string())

# The table of the start page: the level and the share per area. What was compared stands in short after the shares, and in full in guide/data-level.md
X = T.set_index(['data', 'side', 'area']); CODE = {'Belgium': 'BE', 'Flanders': 'FL', 'Netherlands': 'NL', 'Germany': 'DE', 'all': 'all'}
def pc(x):
    p = 100 * x.agree / x.of; return 'none' if x.agree == 0 else 'over 99%' if 99.5 <= p < 99.95 else f'{p:.0f}%' if level(round(p)) == level(p) else f'{p:.1f}%'
def cell(data, side, areas, hint=''):
    """areas: words of T, or a pair of the word and the text to show"""
    L = {}
    for a in areas: a, show = a if isinstance(a, tuple) else (a, CODE[a]); x = X.loc[(data, side, a)]; L.setdefault(x.level, []).append(f"{show} {pc(x)}{' (not certain)' if x.level_certain == 'no' else ''}".strip())
    return '<br>'.join(f'**{k.capitalize()}** ' + ', '.join(L[k]) for k in ('high', 'medium', 'low') if k in L) + (f'<br>{hint}' if hint else '')
c_, r_, FL, NL, DE, BE = 'complete', 'right', 'Flanders', 'Netherlands', 'Germany', 'Belgium'; NOT = 'not tested'; v_ = X.loc[('yearly volumes, motorways, observed only', c_, NL)]
W = [('Injury crashes', cell('crashes per year', c_, ((BE, 'BE'), (DE, 'DE from 2019'), (NL, 'NL persons killed'))) + '<br>' + cell('crashes per year, 2017 and 2018', c_, ((DE, 'DE 2017 and 2018'),)), cell('crashes per year', r_, (BE, DE), 'hour and light fit the sun') + '<br>' + cell('crashes per year', r_, (NL,), 'built-up area fits the register'), 'numbers per region in one country; per year after a look at the [breaks](compiled/series_breaks.csv)', 'a ranking of countries; crashes that nobody reported'),
 ('Road segment of a crash', cell('road segment of a crash', c_, (NL, BE)), cell('road segment of a crash', r_, (FL,), 'fits the kind of road of the police'), 'crashes away from junctions', 'all crashes of a road'),
 ('Yearly traffic volumes, motorways', cell('yearly volumes, motorways', c_, (FL, NL, DE), f'NL observed volumes only {pc(v_)}'), cell('yearly volumes at the Dutch border', r_, ((FL, 'FL with NL'), (DE, 'DE with NL')), 'two countries agree within 10% at the border'), 'traffic per year on main roads', 'traffic on a given day or hour'),
 ('Yearly traffic volumes, other main roads', cell('yearly volumes, federal roads', c_, ((DE, 'DE federal roads'),)) + ', ' + cell('yearly volumes, provincial roads', c_, ((NL, 'NL provincial roads'),)).replace('**Low** ', '') + ', FL regional roads none', NOT, 'places with a counter', 'regional roads of Flanders in a given year'),
 ('Modelled traffic, one direction', cell('modelled traffic', c_, (BE, NL, DE), 'the model gives a value for every link'), cell('modelled traffic', r_, (BE, NL, DE), 'within a factor of two of a count'), 'a rough picture of a region', 'one road; heavy vehicles'),
 ('Speed limits', cell('speed limits', c_, (NL, FL)), cell('speed limits', r_, (NL, FL), 'equal to OpenStreetMap'), 'NL: classes of speed. FL: a rough class', 'legal proof; an earlier year'),
 ('Lanes of main roads', cell('lanes, main roads', c_, (FL, NL)), cell('lanes, main roads', r_, (NL,), 'equal in two registers') + '<br>FL ' + NOT, 'main roads', 'streets; roads without marked lanes'),
 ('Bridges on motorways', cell('bridges on motorways', c_, (DE, FL, NL)), cell('bridges', r_, (FL, NL), 'records joined to the right road (FL) or structure (NL), all roads') + '<br>DE ' + NOT, 'lists of bridges per road', 'the strength of a bridge'),
 ('Bridges on all roads', cell('bridges', c_, (FL, DE, NL)), 'as above', 'bridges on all roads of Flanders', 'the number of bridges per country'),
 ('Condition of bridges', cell('condition of bridges', c_, (DE, BE, NL)), NOT + ', the mark is that of the owner', 'the bridges of the German federal roads as a group', 'one bridge; a comparison of countries'),
 ('Kind of road works', cell('kind of works, road agency', c_, ((FL, 'FL road agency'),)) + '<br>' + cell('kind of works', c_, ((BE, 'BE all holders'),)), cell('kind of works', r_, (FL,), 'where the words name a class'), 'works of the Flemish road agency', 'works of municipalities'),
 ('Closed roads', 'not known, no list to compare with', cell('closures', r_, (FL,), 'two registers agree') + '<br>' + cell('closures on motorways', r_, (FL,), 'the traffic fell by more than a fifth'), 'finding places for a closer look', 'proof that a road was closed'),
 ('Type of pavement', cell('type of surface', c_, ((FL, 'FL roads of the agency'), (NL, 'NL state roads and two provinces'))), NOT, 'the surface layer', 'the condition of the carriageway, which is in no table'),
 ('Files and keys', 'an empty cell means no value, and not zero', cell('files, keys', r_, (('all', ''),), 'rows with a key of their own') + '<br>' + cell('files, relations', r_, (('all', ''),), 'references that find their row'), 'joining the tables', f'[{len(gaps)} relations](DATA_QUALITY.md#relations-with-gaps) that miss {gaps.p.min():.0f}% to {gaps.p.max():.0f}% of their rows')]
W = ['| Data | Complete | Right | Good for | Not for |', '|---|---|---|---|---|'] + [f'| **{x[0]}** | ' + ' | '.join(x[1:]) + ' |' for x in W]
E = ['| Data | Side | Area | Agree | Of | Share | 95% interval | Level | What was compared | Calculated from |', '|---|---|---|---|---|---|---|---|---|---|'] + [f"| {x.data} | {x.side} | {x.area} | {x.agree:,} | {x.of:,} | {x.percent}%{'' if pd.isna(x.highest_year_percent) else f' (highest year {x.highest_year_percent}%)'} | {'' if pd.isna(x.interval_low) else f'{x.interval_low} to {x.interval_high}'} | {x.level}{', not certain' if x.level_certain == 'no' else ''} | {x.measure} | {x.calculated_from} |" for x in T.itertuples()]
def between(p, a, b, lines):
    """puts the lines between two marks of a page"""
    s = open(OUT + p, encoding='utf-8').read(); assert a in s and b in s, p; open(OUT + p, 'w', encoding='utf-8').write(s[:s.index(a)] + a + '\n' + '\n'.join(lines) + '\n' + s[s.index(b):]); print(p, 'written')
between('README.md', '<!-- level: written by code/data_level.py -->', '<!-- end of the level -->', W)
between('guide/data-level.md', '<!-- tests: written by code/data_level.py -->', '<!-- end of the tests -->', E)
