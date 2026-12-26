# Belgium, permanent loops of AWV on regional roads and motorways, 2007 to 2016: counting places, yearly means and mean hours. Takes the rows of awv_loops out of count_sites, counts and counts_hourly and adds them again.
# Usage: python add_loops.py (after counts.py and add_reference_points.py and before add_ramps.py, or on the published files)
# The workbook of 2007 has other columns than those of 2008 to 2016, which are joined in telposten_hourly_2007_2016.csv, so it is read here.
from common import *
import xlrd
SRC, DIR = 'awv_loops', RAW + 'awv_counts_2007_2016/'; HOURS = [f'h{i:02d}' for i in range(24)]; obj = lambda a: a.astype({k: object for k in a if str(a[k].dtype) == 'category'})
DT = {'AlgGem': 'all days', 'WdGem': 'working days', 'ZaGem': 'Saturdays', 'ZoGem': 'Sundays', 'weekdag': 'all days', 'werkdag': 'working days', 'weekenddag': 'weekend days', 'maandag': 'Mondays', 'dinsdag': 'Tuesdays', 'woensdag': 'Wednesdays', 'donderdag': 'Thursdays', 'vrijdag': 'Fridays', 'zaterdag': 'Saturdays', 'zondag': 'Sundays'}
# 1. The values: 2008 to 2016, and the sheet Uurwaarden 2007 (T16, T24 and U1 to U24, U1 is 0:00 to 1:00)
t = pd.read_csv(DIR + 'telposten_hourly_2007_2016.csv', low_memory=False); t = t[t.post.notna() & (pd.to_numeric(t.T24, errors='coerce') > 0)].copy()
b = xlrd.open_workbook(DIR + 'raw/Waarden telposten 2007.xls', on_demand=True).sheet_by_name('Uurwaarden 2007'); r = [b.row_values(i) for i in range(b.nrows)]; h = [str(v).strip() for v in r[1]]; assert h[0] == 'Telpostnr' and h[11:15] == ['Gemeente', 'Richting', '# Dagen', 'Gem'] and h[17:20] == ['T16', 'T24', 'U1'] and h[42] == 'U24', h
s = pd.DataFrame([[v[i] for i in (0, 3, 4, 5, 6, 11, 12, 13, 14)] + v[17:43] for v in r[2:] if isinstance(v[0], float)], columns=['post', 'road', 'number', 'index', 'km', 'municipality', 'direction', 'days_counted', 'day_type', 'T16', 'T24'] + HOURS); s['year'] = 2007
t = pd.concat([s, t], ignore_index=True); t['post'] = t.post.astype(float).astype(int)
for k in ['number', 'km', 'days_counted', 'T16', 'T24'] + HOURS: t[k] = pd.to_numeric(t[k], errors='coerce')
for k in ('road', 'index', 'direction', 'day_type'): t[k] = t[k].fillna('').astype(str).str.strip()
t = t[t.day_type.isin(DT) & (t.T24 > 0)]; print('loops with a volume', t.post.nunique(), 'of these only in 2007', len(set(t.post[t.year == 2007]) - set(t.post[t.year > 2007])))
# 2. The places. A loop stands at a kilometre of a road, and reference_points has the point of each hectometre. Exact kilometre only: the point of the first carriageway, else that of the second one (they are at most 83 m apart).
# telposten_locations.csv holds the places used up to version 1.7.0. They were read from a list of points that was cut off at 50,000 of 82,706, with the next point up to 500 m away where the right one was missing. A place within 50 m of the exact point is kept
u = t.sort_values('year', kind='stable').drop_duplicates('post', keep='last').set_index('post'); u = u[u.number.notna()]; u['rd'] = u.road + u.number.astype(int).astype(str).str.zfill(3) + '0'; q = pd.read_csv(DIR + 'telposten_locations.csv').set_index('post')
p = pd.read_parquet(OUT + 'data/reference_points/BE.parquet'); p = p[p.source_id.astype(str) == 'awv_reference_points']; p = p.assign(road=p.road.astype(str), k=p.km.round(1)); p['off'] = (p.km - p.k).abs(); p = p.sort_values('off', kind='stable').drop_duplicates(['road', 'k']).set_index(['road', 'k'])
from pyproj import Transformer
xy = Transformer.from_crs(WGS, L72, always_xy=True).transform; at = [p.reindex(pd.MultiIndex.from_arrays([(u.rd + c).where(u['index'] == ''), u.km.round(1)])) for c in ('001', '002')]; near = np.full(len(u), np.inf); x0, y0 = q.x_l72.reindex(u.index).values, q.y_l72.reindex(u.index).values
for a in at: a['x'], a['y'] = xy(a.lon.values, a.lat.values); near = np.fmin(near, np.hypot(a.x.values - x0, a.y.values - y0))
exact = pd.DataFrame({k: np.where(at[0].lon.notna(), at[0][k], at[1][k]) for k in ('lon', 'lat', 'x', 'y')}, index=u.index); had, found = np.isfinite(x0), exact.lon.notna().values; move = had & found & (near > 50); lo, la = to_wgs(x0, y0, L72)
u['lon'], u['lat'] = np.where(move | ~had, exact.lon, lo), np.where(move | ~had, exact.lat, la); print('places kept', int((had & ~move).sum()), 'of these without a point of their kilometre', int((had & ~found).sum()), '; put at the point of their kilometre', int(move.sum()), 'more than 100 m away', int((move & (near > 100)).sum()), '; new places', int((~had & found).sum()), '; left out without a place', int((~had & ~found).sum()))
q = u[u.lon.notna()]; t = t[t.post.isin(q.index)].copy()
o = pd.DataFrame(dict(site_id=('BE-A' + q.index.astype(str)), country='BE', nuts3=nuts3(q.lon, q.lat, 'BE'), name=[f'{a} km {b}' for a, b in zip(q.rd, q.km)], road=q.rd.values, direction=q.direction.values, lon=q.lon.values, lat=q.lat.values, source_id=SRC))
# 3. Which years are plausible
a = t[t.day_type.isin(['AlgGem', 'weekdag'])].drop_duplicates(['post', 'year']).copy(); a['r'] = a.h03 / a.h17; m = a.groupby('post')[['T24', 'r']].transform('median'); k = a.groupby('post').year.transform('size'); lanes = pd.to_numeric(a.lanes, errors='coerce').where(lambda v: v > 0); lanes = lanes.fillna(a.post.map(lanes.groupby(a.post).max()))      # the workbook of 2007 gives no lanes
# A loop that counts wrongly: at 3 h more than 30% of the volume at 17 h and more than twice the share of its other years (a road with night traffic has this share in all years), or more than 25,000 vehicles per lane and day, or a volume more than three times above or below the median of its years
a['bad'] = (a.r > .3) & (a.r > 2 * m.r) | (a.T24 / lanes > 25000) | (k >= 3) & ((a.T24 > 3 * m.T24) | (a.T24 * 3 < m.T24))
# doubtful: the loops of the two directions of one place differ by more than a factor of 1.7 in the same year (95% of the pairs stay below 1.31), so one of them is probably too low
a['place'] = a.post.map(q.rd + ' ' + q.km.astype(str)); g = a[~a.bad].groupby(['place', 'year']); a['doubt'] = ~a.bad & (g.post.transform('nunique').reindex(a.index) == 2) & (g['T24'].transform('max').reindex(a.index) > 1.7 * g['T24'].transform('min').reindex(a.index))
a['value_plausible'] = np.select([a.bad, a.doubt], ['no', 'doubtful'], 'yes'); print('yearly means', len(a), a.value_plausible.value_counts().to_dict(), 'in 2007', a[a.year == 2007].value_plausible.value_counts().to_dict())
# 4. The tables
t = t.merge(a[['post', 'year', 'value_plausible']], on=['post', 'year'], how='left'); h = pd.DataFrame(dict(site_id='BE-A' + t.post.astype(str), year=t.year, day_type=t.day_type.map(DT), days_counted=t.days_counted.where(lambda v: v != 0).astype('Int32'), t16=t.T16, t24=t.T24, **{k: t[k] for k in HOURS}, source_id=SRC, value_plausible=t.value_plausible)); assert not h.duplicated(['site_id', 'year', 'day_type']).any()
f = OUT + 'data/counts_hourly/BE.parquet'; e = obj(pd.read_parquet(f)) if os.path.exists(f) else h[:0]; save(pd.concat([e[e.source_id != SRC], h.reindex(columns=e.columns)], ignore_index=True), 'counts_hourly', 'BE', ('site_id', 'year'))
z = h[h.day_type == 'all days']; v = pd.DataFrame(dict(site_id=z.site_id, year=z.year, quantity='motor vehicles per day', value=z.t24, period='mean of all days of the year', directions='one', method='observed', days_counted=z.days_counted, nuts3=z.site_id.map(o.set_index('site_id').nuts3), source_id=SRC, value_plausible=z.value_plausible)); assert len(v) == len(a) and v.nuts3.notna().all()
c, w = obj(pd.read_parquet(OUT + 'data/count_sites/BE.parquet')), obj(pd.read_parquet(OUT + 'data/counts/BE.parquet')); n = v.groupby('site_id').year.agg(['min', 'max', 'size']); o['first_year'], o['last_year'], o['values'] = (o.site_id.map(n[k]) for k in ('min', 'max', 'size'))
c = pd.concat([c[c.source_id != SRC], o.reindex(columns=c.columns)], ignore_index=True); w = pd.concat([w[w.source_id != SRC], v.reindex(columns=w.columns)], ignore_index=True)
if 'same_counter_as' in c:      # a post of awv_telposten that is one of these loops stands at the place of the loop
    k = c.same_counter_as.isin(o.site_id) & c.source_id.eq('awv_telposten')
    for x in ('lon', 'lat', 'nuts3'): c.loc[k, x] = c.same_counter_as[k].map(o.set_index('site_id')[x])
    n3 = c.set_index('site_id').nuts3; k = w.source_id.eq('awv_telposten'); w.loc[k, 'nuts3'] = w.site_id[k].map(n3)
assert c.site_id.is_unique; save(c.astype({'first_year': 'int16', 'last_year': 'int16'}), 'count_sites', 'BE'); save(tidy_counts(w), 'counts', 'BE', ('nuts3', 'site_id', 'year', 'month'))
