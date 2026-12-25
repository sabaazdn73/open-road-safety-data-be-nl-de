# Works sites of Belgium: the periods of works with a closed carriageway, closed lanes or (GIPOD) narrowed lanes, grouped by site.
# Usage: python works_sites.py
# Runs before clean_positions.py, on the works as built: a site keeps its code when the place of its works is removed afterwards.
# An end after the year 2262 cannot be read as a date by every version of pandas; such periods (two records, years 3202 and 6209) are left out.
from common import *
C = ['full carriageway', 'closed except local traffic', 'one direction closed', 'lanes', 'narrowed lanes']      # from the largest to the smallest effect
p_ = OUT + 'data/works/BE.parquet'
# the outline is needed only to see whether two sites are the same record twice, so its hash is kept and not the text
h = np.concatenate([pd.util.hash_array(b.column(0).to_pandas().fillna('').to_numpy(object)) for b in pq.ParquetFile(p_).iter_batches(columns=['wkt'], batch_size=50000)]); noline = h == pd.util.hash_array(np.array([''], object))[0]
w = pd.read_parquet(p_, columns=['work_id', 'site_key', 'country', 'nuts3', 'road', 'kind', 'owner', 'start', 'end', 'date_precision', 'closure', 'closure_basis', 'source_id', 'lon', 'lat']); w['h'] = h; w['new'] = (w.source_id == 'awv_works') & noline; w['late'] = w.closure_basis.astype(str).str.startswith('measure only'); w['noline'] = noline
# AWV periods with narrowed lanes only were never part of the sites: they stay out, so that the codes of the sites do not change. Sites whose only effect is alternating traffic (closure_basis starts with 'measure only') are new in version 1.5.0 and get the codes after the others; sites whose place is only a point in the source are new in version 1.6.0 and come last
w = w[w.lon.notna() & w.start.notna() & w.end.notna() & (w.end.fillna('').str[:4] < '2263') & w.closure.isin(C) & ((w.closure != 'narrowed lanes') | (w.source_id == 'gipod')) & (w.kind != 'event')].reset_index(drop=True)
# start and end hold dates with and without a time, so the format is given
s, e = (pd.to_datetime(w[k].str[:16], errors='coerce', format='ISO8601') for k in ('start', 'end')); ok = s.notna() & e.notna() & (e >= s) & (e >= '2017-01-01') & (s <= '2026-12-31'); w, s, e = w[ok].reset_index(drop=True), s[ok].values.astype('datetime64[m]'), e[ok].values.astype('datetime64[m]')
day = w.date_precision.eq('day').values | w.date_precision.eq('month').values; e = np.where(day, e + np.timedelta64(1439, 'm'), e)       # a period given by day runs to the end of its last day
w['days'] = ((e - s) / np.timedelta64(1, 'D')).round(1); w['rank'] = w.closure.map({k: i for i, k in enumerate(C)}); w['own'] = w.owner.where(w.source_id != 'gipod')
join = lambda v: '; '.join(sorted(set(v))); w['late2'] = w.late | w.new; w = w.sort_values('new', kind='stable')      # the place of a site is that of a period with a line, where it has one
r = w.groupby('site_key').agg(country=('country', 'first'), nuts3=('nuts3', 'first'), road=('road', 'first'), kinds=('kind', join), owner=('own', 'first'), start=('start', 'min'), end=('end', 'max'), periods=('work_id', 'size'), days_max=('days', 'max'),
    closures=('closure', join), sources=('source_id', join), lon=('lon', 'first'), lat=('lat', 'first'), closure_strongest=('rank', 'min'), o2=('owner', 'first'), late=('late2', 'all'), new=('new', 'all')).reset_index()
r['owner'] = r.owner.where(r.owner.notna(), r.o2); r['closure_strongest'] = r.closure_strongest.map(dict(enumerate(C)))      # the owner is AWV where a record of AWV is in the site
det = pd.read_parquet(OUT + 'data/detours/BE.parquet', columns=['site_key']).site_key.value_counts(); r['detour_lines'] = r.site_key.map(det).fillna(0).astype(int); r['late'] = r.late & ~r.new; r = r.sort_values(['new', 'late', 'site_key']).reset_index(drop=True); r.insert(0, 'cluster_id', ['WS-BE-%06d' % (i + 1) for i in range(len(r))])
# Largest distance between the points of the periods of a site. Points in no region (off the coast, at latitude 0) are mistakes of the source and are not used
from pyproj import Transformer
m = w[w.nuts3.notna()]; x, y = Transformer.from_crs(WGS, L72, always_xy=True).transform(m.lon.values, m.lat.values); g = pd.DataFrame(dict(k=m.site_key.values, x=x, y=y)); n = g.k.map(g.k.value_counts())
sp = g[n > 1].groupby('k')[['x', 'y']].apply(lambda v: np.sqrt(((v.values[:, None] - v.values[None]) ** 2).sum(-1)).max()); r['spread_m'] = r.site_key.map(sp).fillna(0).where(r.site_key.isin(set(g.k))).round(0).astype('Int32')
# The same record under two site keys: the same periods, closures and outlines in every period. The later site names the first one
w['z'] = pd.util.hash_pandas_object(w[['start', 'end', 'closure', 'h']], index=False); q = w.sort_values('z').groupby('site_key').agg(z=('z', lambda v: hash(tuple(v))), n=('noline', 'any')); q = q[~q.n].sort_index()
first = q.reset_index().groupby('z').site_key.transform('first').values; r['same_as_site'] = r.site_key.map(pd.Series(np.where(first != q.index.values, first, None), index=q.index))
r = r[['cluster_id', 'site_key', 'country', 'nuts3', 'road', 'kinds', 'owner', 'start', 'end', 'periods', 'days_max', 'closures', 'sources', 'lon', 'lat', 'detour_lines', 'closure_strongest', 'spread_m', 'same_as_site']]
os.makedirs(OUT + 'clusters', exist_ok=True); t_ = pa.Table.from_pandas(r, preserve_index=False); pq.write_table(t_.cast(pa.schema([pa.field(f.name, pa.string() if f.type == pa.large_string() else f.type) for f in t_.schema], metadata=t_.schema.metadata)), OUT + 'clusters/works_sites_BE.parquet', compression='zstd'); print('sites', len(r), 'with two sources', int(r.sources.str.contains(';').sum()), r.closure_strongest.value_counts().to_dict(), 'spread over 1 km', int((r.spread_m > 1000).sum()), 'repeats', int(r.same_as_site.notna().sum()))
