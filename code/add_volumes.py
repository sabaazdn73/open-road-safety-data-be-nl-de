# Volumes per road section and year.
# 1. data/section_volumes/BE.parquet: the main roads of Flanders with more than 3 million vehicles per year, reference year 2021 (Departement Omgeving and AWV, input of the noise maps).
# 2. noncommercial/: the regional roads of Wallonia in 2024 and 2025 (Trafiroutes). The source permits the use of its figures when the use is neither commercial nor advertising, so these files are kept apart and are in no other table.
# Runs after add_network.py (the places in Wallonia come from its kilometre posts). Usage: python add_volumes.py
from common import *
import sqlite3
COL = 'volume_id country nuts3 section_key road road_code road_part direction directions year from_km to_km length_m vehicles_per_day light_per_day heavy_per_day toll_trucks_per_day months_with_value method note lon lat wkt source_id level_year comparable_with'.split()
# Sections of motorways and ring roads whose volume is within 15% of the loops of one direction in 2019 and about half of both directions together. 734 sections with loops on both carriageways were tested
ONE = set('1220 1397 1404 1588 1650 1787 1930 2683 2779 2900 3232 4335 4877 5819 6040 6672 6826 6892 7323 7620 8281 8672 8677 8826 893 9021'.split())
# 1. Flanders ---------------------------------------------------------------------------------------------------
f = [x for x in glob.glob(RAW + 'raw_be_nl_de/be_major_roads_noise_2021/**/*MajorRoadSource*.gpkg', recursive=True) if '__MACOSX' not in x][0]; con = sqlite3.connect(f'file:{f}?immutable=1', uri=True)
d = pd.read_sql('select roadId_identifier as section_key, roadNationalCode as road_code, annualTrafficFlow as v, centrelineGeometry as g from MajorRoadSource', con); head = {0: 8, 1: 40, 2: 56, 3: 56, 4: 72}
g = shapely.force_2d(shapely.from_wkb([b[head[b[3] >> 1 & 7]:] for b in d.g])); d['length_m'] = shapely.length(g).round(1); g = shapely.line_merge(g); m = shapely.line_interpolate_point(g, .5, normalized=True); d['lon'], d['lat'] = to_wgs(shapely.get_x(m), shapely.get_y(m), LAEA)      # EPSG:3035, as the file states
from pyproj import Transformer
T = Transformer.from_crs(LAEA, WGS, always_xy=True); d['wkt'] = shapely.to_wkt(shapely.transform(shapely.simplify(g, 2), lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1]))), rounding_precision=5)
d = d.assign(volume_id='BE-M' + d.section_key.str.rsplit('_', n=1).str[1] + '-2021', country='BE', nuts3=nuts3(d.lon, d.lat, 'BE'), road=d.road_code.str[:5], road_part=np.where(d.road_code.str[5:].isin(['001', '002']), 'main carriageway', 'ramp or link road'), directions='both', year=2021, vehicles_per_day=(d.v / 365).round(0), method='input of the noise maps; the source does not say which values were counted and which modelled', source_id='flanders_major_roads_2021')
d.loc[d.road_part.ne('main carriageway'), 'directions'] = None      # compared with loops on the main carriageways only
k = d.section_key.str.rsplit('_', n=1).str[1].isin(ONE); assert k.sum() == len(ONE); d['note'] = np.where(k, 'the volume is that of one direction, as the loops of 2019 show', None); d.loc[k, 'directions'] = 'one'
d['level_year'] = pd.Series(np.where(d.road_part.eq('main carriageway'), 2019, np.nan)).astype('Int16')      # the volumes agree with the loops of 2019 and not with those of 2021 (LIMITS.md); ramps were not tested
F = d.reindex(columns=COL); F['year'] = F.year.astype('int16'); assert F.volume_id.is_unique; save(F.drop(columns=['direction', 'from_km', 'to_km', 'light_per_day', 'heavy_per_day', 'toll_trucks_per_day', 'months_with_value', 'comparable_with']), 'section_volumes', 'BE'); print(F.groupby(['road_part', F.road.str[0]]).length_m.agg(['size', 'sum']).round(0).to_string())
# 2. Wallonia ---------------------------------------------------------------------------------------------------
W_ = RAW + 'raw_be_nl_de/be_wallonia_traffic/'; num = lambda s: pd.to_numeric(s.astype(str).str.replace(',', '.'), errors='coerce'); MON = list(range(1, 13))
a = pd.read_excel(W_ + '344_2443_Rapport_Trafic_2024_avec_ID_Segments.xlsx', header=None, dtype=object).iloc[2:]; a.columns = 'key road direction name evp_y light_y heavy_y all_y evp light heavy all'.split()
k = a.name.astype(str).str.extract(r'de bk\s+(-?[\d.]+)\s+a bk\s+(-?[\d.]+)').astype(float); A = pd.DataFrame(dict(section_key=a.key, road_code=a.road.astype(str), direction=a.direction, from_km=k[0], to_km=k[1], year=2024, light_per_day=num(a.light), heavy_per_day=num(a.heavy), vehicles_per_day=num(a['all'])))
b = pd.read_excel(W_ + '348_Trafic_2025.xlsx', header=None, dtype=object).iloc[3:]; b.columns = 'order key road direction name from_km to_km length_km c cat total'.split() + MON; h_ = 'order key road direction name from_km to_km length_km'.split(); b[h_] = b[h_].ffill()
for c in ['from_km', 'to_km', 'length_km', 'total'] + MON: b[c] = num(b[c])
h = b.drop_duplicates('key').set_index('key'); days = {m_: pd.Period(f'2025-{m_:02d}').days_in_month for m_ in MON}; t = b.pivot(index='key', columns='cat', values=MON); assert (t.T.groupby(level=1).sum().T - b.pivot(index='key', columns='cat', values='total')).abs().max().max() < 1.5; full = pd.DataFrame({m_: t[m_].notna().all(axis=1) for m_ in MON}); d_ = full.mul(pd.Series(days)).sum(axis=1); t = t.T.groupby(level=1).sum().T.div(d_, axis=0); t['n'] = full.sum(axis=1)      # mean over the months with a value: 72 sections have empty months
B = h[['road', 'direction', 'from_km', 'to_km', 'length_km']].join(pd.DataFrame(dict(light_per_day=t.VL, heavy_per_day=t.PL, toll_trucks_per_day=t.OBU, vehicles_per_day=t.VL + t.PL, months_with_value=t.n))).reset_index().rename(columns=dict(key='section_key', road='road_code')); B['year'] = 2025
Y = pd.concat([A, B], ignore_index=True); Y['length_m'] = (Y.length_km.fillna((Y.to_km - Y.from_km).abs()) * 1000).round(0); Y['road_code'] = Y.road_code.astype(str); Y['section_key'] = pd.to_numeric(Y.section_key, errors='coerce').astype('Int64').astype(str).replace('<NA>', None)
R = pd.read_parquet(OUT + 'data/reference_points/BE.parquet'); R = R[R.source_id.astype(str) == 'wallonia_network'].dropna(subset=['road', 'km']).sort_values(['road', 'km']); P = {q: (z.km.values, z.lon.values, z.lat.values) for q, z in R.groupby(R.road.astype(str))}
def sign(r):
    """The road number as the kilometre posts write it: N063000 is N63, N098b is N98b."""
    m = re.fullmatch(r'([ABNR])0*(\d+?)(000|[a-z])?', r) if len(r) < 5 else re.fullmatch(r'([ABNR])(\d{3})(000|[a-z])', r); return f"{m[1]}{int(m[2])}{'' if m[3] in (None, '000') else m[3]}" if m else r
def place(r, km):      # between two kilometre posts that are at most 2.1 km apart, and whose distance on the map agrees with their kilometres
    r = r if r in P else sign(r)
    if r not in P: return np.nan, np.nan
    x, lo, la = P[r]
    if len(x) < 2 or not x[0] - .6 <= km <= x[-1] + .6: return np.nan, np.nan
    i = min(max(np.searchsorted(x, km), 1), len(x) - 1); far = np.hypot((lo[i] - lo[i - 1]) * 71000, (la[i] - la[i - 1]) * 111200) > 1100 * (x[i] - x[i - 1]) + 150; return (np.interp(km, x, lo), np.interp(km, x, la)) if x[i] - x[i - 1] <= 2.1 and not far else (np.nan, np.nan)
z = np.array([place(r, q) for r, q in zip(Y.road_code, (Y.from_km + Y.to_km) / 2)]); Y['lon'], Y['lat'] = z[:, 0].round(6), z[:, 1].round(6); Y['road'] = Y.road_code.map(sign); Y['direction'] = Y.direction.map({'Croissant': 'increasing kilometres', 'Décroissant': 'decreasing kilometres'}); assert Y.direction.notna().all()
n = Y.groupby('year').cumcount(); Y['volume_id'] = 'BE-W' + Y.section_key.fillna('x' + n.astype(str)) + '-' + Y.year.astype(str); Y = Y.assign(country='BE', nuts3=nuts3(Y.lon, Y.lat, 'BE'), directions='one', method='count data of the source; it does not say which sections have a counter', source_id='wallonia_traffic', comparable_with='values of ' + Y.year.astype(str) + ' only')      # the median section has 41% more heavy vehicles in the workbook of 2025 than in that of 2024
for c in ('light_per_day', 'heavy_per_day', 'toll_trucks_per_day', 'vehicles_per_day'): Y[c] = Y[c].astype(float).round(1)
Y = Y.reindex(columns=COL).drop(columns=['wkt', 'road_part', 'note', 'level_year']).sort_values(['year', 'nuts3', 'road', 'direction', 'from_km'], kind='stable', na_position='last').reset_index(drop=True); Y['year'], Y['months_with_value'] = Y.year.astype('int16'), Y.months_with_value.astype('Int8'); assert Y.volume_id.is_unique
M = []
for m_ in MON: w = b.pivot(index='key', columns='cat', values=m_) / days[m_]; M.append(pd.DataFrame(dict(volume_id=['BE-W' + str(int(x)) + '-2025' for x in w.index], year=2025, month=m_, light_per_day=w.VL.values, heavy_per_day=w.PL.values, toll_trucks_per_day=w.OBU.values)).round(1))
M = pd.concat(M, ignore_index=True); M['vehicles_per_day'] = (M.light_per_day + M.heavy_per_day).round(1); M = M.sort_values(['volume_id', 'month']).reset_index(drop=True); M['year'], M['month'] = M.year.astype('int16'), M.month.astype('int8'); assert set(M.volume_id) == set(Y.volume_id[Y.year == 2025])
os.makedirs(OUT + 'noncommercial', exist_ok=True)
for q, name in ((Y, 'wallonia_section_volumes'), (M, 'wallonia_section_volumes_month_2025')):
    t_ = pa.Table.from_pandas(q, preserve_index=False); t_ = t_.cast(pa.schema([pa.field(x.name, pa.string() if x.type == pa.large_string() else x.type) for x in t_.schema], metadata=t_.schema.metadata)); pq.write_table(t_, f'{OUT}noncommercial/{name}.parquet', compression='zstd', row_group_size=50000); print(name, q.shape, round(os.path.getsize(f'{OUT}noncommercial/{name}.parquet') / 1e6, 2), 'MB')
print(Y.groupby('year').agg(rows=('volume_id', 'size'), km=('length_m', lambda s: s.sum() / 1000), placed=('lon', 'count'), region=('nuts3', 'count'), median=('vehicles_per_day', 'median')).to_string()); print(Y.isna().sum().to_dict(), M.isna().sum().to_dict())
