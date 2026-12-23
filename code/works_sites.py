# Works sites of Belgium: the periods of works with a closed carriageway or closed lanes, grouped by site.
# Usage: python works_sites.py
# Runs before clean_positions.py, on the works as built: a site keeps its code when the place of its works is removed afterwards.
# An end after the year 2262 cannot be read as a date by every version of pandas; such periods (two records, years 3202 and 6209) are left out.
from common import *
w = pd.read_parquet(OUT + 'data/works/BE.parquet'); w = w[w.lon.notna() & w.start.notna() & w.end.notna() & (w.end.fillna('').str[:4] < '2263') & w.closure.isin(['full carriageway', 'closed except local traffic', 'one direction closed', 'lanes']) & (w.kind != 'event')].reset_index(drop=True)
# start and end hold dates with and without a time, so the format is given
s, e = (pd.to_datetime(w[k].str[:16], errors='coerce', format='ISO8601') for k in ('start', 'end')); ok = s.notna() & e.notna() & (e >= s) & (e >= '2017-01-01') & (s <= '2026-12-31'); w, s, e = w[ok].reset_index(drop=True), s[ok].values.astype('datetime64[m]'), e[ok].values.astype('datetime64[m]')
day = w.date_precision.eq('day').values | w.date_precision.eq('month').values; e = np.where(day, e + np.timedelta64(1439, 'm'), e)       # a period given by day runs to the end of its last day
w['days'] = ((e - s) / np.timedelta64(1, 'D')).round(1)
r = w.groupby('site_key').agg(country=('country', 'first'), nuts3=('nuts3', 'first'), road=('road', 'first'), kinds=('kind', lambda v: '; '.join(sorted(set(v)))), owner=('owner', 'first'), start=('start', 'min'), end=('end', 'max'), periods=('work_id', 'size'), days_max=('days', 'max'),
    closures=('closure', lambda v: '; '.join(sorted(set(v)))), sources=('source_id', lambda v: '; '.join(sorted(set(v)))), lon=('lon', 'first'), lat=('lat', 'first')).reset_index()
det = pd.read_parquet(OUT + 'data/detours/BE.parquet', columns=['site_key']).site_key.value_counts(); r['detour_lines'] = r.site_key.map(det).fillna(0).astype(int); r = r.sort_values('site_key').reset_index(drop=True); r.insert(0, 'cluster_id', ['WS-BE-%06d' % (i + 1) for i in range(len(r))])
os.makedirs(OUT + 'clusters', exist_ok=True); r.to_parquet(OUT + 'clusters/works_sites_BE.parquet', index=False, compression='zstd'); print('sites', len(r), 'with two sources', int(r.sources.str.contains(';').sum()))
