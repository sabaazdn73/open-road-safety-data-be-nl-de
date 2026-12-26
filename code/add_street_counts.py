# Counts and speeds at the Telraam sensors in the light half of 2026, 7:00 to 19:00: data/street_counts/<country>.parquet, one row per place.
# Source: https://ldes.telraam-api.net/measurements/by-time (CC0). telraam_2026/telraam_be_nl_de_2026_daytime.txt.gz holds the hours as text: a line "#2026-04-14 07" (local time) and then one line per place,
# place|cars left|cars right|heavy left|heavy right|bicycles left|bicycles right|pedestrians left|pedestrians right|V85 of the cars. The lines of the places are in map/telraam_be_nl_de_2026-10.json.
# Usage: python add_street_counts.py (after add_roads.py)
from common import *
import pyogrio
from pyproj import Transformer
D = RAW + 'telraam_2026/'; ADD = RAW + 'added_2026_12/'; FIRST, LAST = '2026-04-14', '2026-09-05'; HOURS = range(7, 19); MODES = {'car': 'car', 'heavy': 'heavy', 'bicycle': 'bike', 'pedestrian': 'ped'}
C_ = [m + s for m in MODES.values() for s in ('_l', '_r')]; L = json.load(open(RAW + 'map/telraam_be_nl_de_2026-10.json'))['lines']; k = None; S_, T_, V_ = [], [], []
with gzip.open(D + 'telraam_be_nl_de_2026_daytime.txt.gz', 'rt') as f:
    for l in f:
        if l[0] == '{': continue
        if l[0] == '#': k = (l[1:11], int(l[12:14])); continue
        a = l.rstrip('\n').split('|')
        if a[0] in L and FIRST <= k[0] <= LAST and k[1] in HOURS: S_.append(a[0]); T_.append(k); V_.append([float(x) if x else np.nan for x in a[1:10]])
h = pd.DataFrame(np.array(V_), columns=C_ + ['v85']); h['site'] = S_; h['day'] = [t[0] for t in T_]; h['hour'] = [t[1] for t in T_]; del S_, T_, V_; assert not h.duplicated(['site', 'day', 'hour']).any()
print('hours', h[['day', 'hour']].drop_duplicates().shape[0], 'days', h.day.nunique(), 'rows', len(h), 'counts missing', int(h[C_].isna().sum().sum()))
h['weekend'] = pd.to_datetime(h.day).dt.dayofweek >= 5; on = h[C_].sum(axis=1).groupby([h.site, h.day]).transform('sum') > 0; h = h[on].copy()      # a day on which the sensor saw nothing at all is a day without a sensor
# Volumes: mean per hour and kind of day, summed over the hours; the mean day weighs five working days and two days of the weekend
m = h.groupby(['site', 'weekend', 'hour'])[C_].mean(); n = m.groupby(level=['site', 'weekend']).size(); m = m.groupby(level=['site', 'weekend']).sum()[n == len(HOURS)]
o = pd.DataFrame({'days_counted': h.groupby('site').day.nunique(), 'weekend_days_counted': h[h.weekend].groupby('site').day.nunique()})
for q, c in MODES.items():
    u = (m[c + '_l'] + m[c + '_r']).unstack('weekend'); o[q + '_workday'] = u[False]; o[q + '_weekend_day'] = u[True]; o[q + '_mean_day'] = (5 * u[False] + 2 * u[True]) / 7
h['cars'] = h.car_l + h.car_r; d = h[~h.weekend].groupby(['site', 'day']).agg(v=('cars', 'sum'), n=('hour', 'size')); o['car_workday_sd'] = d.v[d.n == len(HOURS)].groupby('site').std()
# Speeds: the source gives the V85 of the cars of each hour. Hours with fewer than MIN cars say little and are left out
MIN = 20; w = h[(h.cars >= MIN) & h.v85.notna()]; g = w.groupby('site').v85; o['v85_hours'] = g.size(); o['v85_car'] = g.median(); o['v85_car_p10'] = g.quantile(.1); o['v85_car_p90'] = g.quantile(.9); o.loc[~(o.v85_hours >= 24), ['v85_car', 'v85_car_p10', 'v85_car_p90']] = np.nan; o['v85_hours'] = o.v85_hours.fillna(0).astype('int32')
o = o[(o.days_counted >= 10) & (o.weekend_days_counted >= 2) & o.car_mean_day.notna()].copy()
# Places
g = {s: shapely.LineString(L[s]) if len(L[s]) > 1 else shapely.Point(L[s][0]) for s in o.index}; mid = [x.interpolate(.5, normalized=True) if x.geom_type == 'LineString' else x for x in g.values()]; o['lon'] = np.round([p.x for p in mid], 6); o['lat'] = np.round([p.y for p in mid], 6)
r = regions(); a, b = shapely.STRtree(np.asarray(r.geometry.values)).query(shapely.points(o.lon.values, o.lat.values), predicate='within'); cc = np.full(len(o), None, object); cc[a] = r.country.values[b]; o['country'] = cc; o = o[o.country.isin(['BE', 'NL', 'DE'])].copy()
# Road segment of the table road_segments: Flanders by the Wegenregister (join of 21 December 2026, at most 10 m), Netherlands and Brussels the nearest line for cars within 15 m
seg = {}
x = pd.read_csv(D + 'telraam_wegenregister_2026-12-21.csv', dtype={'site_id': str}); seg.update({s: ('BE-F' + str(i), e) for s, i, e in zip(x.site_id, x.segment_id, x.dist_m) if s in o.index})
def near(q, crs, geo, ids):
    px, py = T4(crs).transform(q.lon.values, q.lat.values); p = shapely.points(px, py); i, j, e = nearest(shapely.STRtree(geo), p, 15, ids); return {q.index[u]: (ids[v], z) for u, v, z in zip(i, j, e)}
T4 = lambda crs: Transformer.from_crs(WGS, crs, always_xy=True)
R_ = {c: load('road_segments', c, ['segment_id', 'max_speed', 'road_class', 'speed_plausible']).set_index('segment_id') for c in ('BE', 'NL')}
q = o[o.country == 'NL']; px, py = T4(RD).transform(q.lon.values, q.lat.values); box = shapely.STRtree(shapely.buffer(shapely.points(px, py), 15)); G, I = [], []; no = set(R_['NL'].index[R_['NL'].road_class.isin(['cycle path', 'cycle and moped path', 'footpath', 'bridleway', 'public transport lane'])]); p_ = ADD + 'wkd/Snelheden.gpkg'
for i in range(0, pyogrio.read_info(p_)['features'], 200000):
    z = pyogrio.read_dataframe(p_, columns=['WVK_ID'], skip_features=i, max_features=200000); y = shapely.force_2d(z.geometry.values); u = np.unique(box.query(y, predicate='intersects')[0]); G += list(y[u]); I += list('NL-' + z.WVK_ID.iloc[u].astype(str))
ok = [i for i, s in enumerate(I) if s not in no]; seg.update(near(q, RD, np.array(G)[ok], np.array(I)[ok]))
z = pd.read_csv(ADD + 'brr_segments_speed.csv', low_memory=False); q = o[(o.country == 'BE') & ~o.index.isin(list(seg))]; seg.update(near(q, L72, shapely.force_2d(shapely.from_wkt(z.geom)), ('BE-B' + z.gid.astype(str)).values))
o['segment_id'] = [seg.get(s, (None, None))[0] for s in o.index]; o['segment_distance_m'] = [seg.get(s, (None, None))[1] for s in o.index]; lim = pd.concat(R_.values()); known = o.segment_id.isin(lim.index); o.loc[~known, ['segment_id', 'segment_distance_m']] = None
o['speed_limit'] = o.segment_id.map(lim.max_speed).astype('Int16'); o['source_id'] = 'telraam'
# Two marks. Volume: doubtful where the working days differ from each other by more than three quarters of their mean, or where more heavy vehicles than cars are seen. Speed: doubtful where the hours differ by more than a factor of 2.5, below 15 km/h, or more than 40 km/h above the limit
o['value_plausible'] = np.where((o.car_workday_sd > .75 * o.car_workday) | (o.heavy_mean_day > o.car_mean_day), 'doubtful', 'yes')
lm = pd.to_numeric(o.speed_limit).astype('float64'); o['speed_plausible'] = np.where(o.v85_car.isna(), None, np.where((o.v85_car_p90 > 2.5 * o.v85_car_p10) | (o.v85_car < 15) | (o.v85_car > lm + 40), 'doubtful', 'yes'))
COL = ['site_id', 'country', 'nuts3', 'segment_id', 'segment_distance_m', 'speed_limit', 'days_counted', 'weekend_days_counted'] + [q + s for q in MODES for s in ('_workday', '_weekend_day', '_mean_day')] + ['car_workday_sd', 'v85_car', 'v85_car_p10', 'v85_car_p90', 'v85_hours', 'value_plausible', 'speed_plausible', 'source_id', 'lon', 'lat']
for c in ('BE', 'NL', 'DE'):
    d = o[o.country == c].copy(); d['site_id'] = c + '-T' + d.index.astype(str); d['nuts3'] = nuts3(d.lon, d.lat, c)
    for k in [x for x in COL if x.endswith(('day', '_sd')) or x.startswith('v85_car') or x == 'segment_distance_m']: d[k] = pd.to_numeric(d[k]).astype('float64').round(1)
    for k in ('days_counted', 'weekend_days_counted'): d[k] = d[k].astype('int16')
    save(d.reindex(columns=COL), 'street_counts', c, ('nuts3', 'site_id'))
