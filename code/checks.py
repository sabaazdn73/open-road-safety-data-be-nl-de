# Checks of the dataset. Writes CHECKS.md. Every line compares a value of the tables with a value that is expected.
from common import *
R_ = []
def ck(name, got, want, note=''): R_.append((name, got, want, 'yes' if got == want else 'NO', note)); print('ok ' if got == want else 'BAD', name, got, want)
P = lambda t, c, **k: pd.read_parquet(f'{OUT}data/{t}/{c}.parquet', **k); CC = ('BE', 'NL', 'DE'); has = lambda t, c: os.path.exists(f'{OUT}data/{t}/{c}.parquet')
c = {x: P('crashes', x, columns=['crash_id', 'year', 'severity', 'lon', 'lat', 'nuts3', 'link_id']) for x in CC}
ck('Belgium, crashes of 2025 as in the open file of Statbel', int((c['BE'].year == 2025).sum()), 36967)
for y, n in ((2022, 122036), (2023, 134005), (2024, 126380)): ck(f'Netherlands, crashes of {y} as in the web service of Rijkswaterstaat', int((c['NL'].year == y).sum()), n)
b = P('bridges', 'DE'); q = b[b.source_id == 'bast_bridges']; ck('Germany, bridge parts as in the file of BASt', len(q), 52553); z = q.condition_value; ck('Germany, parts per class of the condition mark as counted from the class field of the source', [int(z.between(a, e).sum()) for a, e in ((1, 1.4), (1.5, 1.9), (2, 2.4), (2.5, 2.9), (3, 3.4), (3.5, 4))], [3672, 8636, 25823, 12152, 2065, 205])
ck('Belgium, limit signs: 14,144 rows of the server without 46 rows that it gives twice', len(P('limit_signs', 'BE')), 14098)
for t, k in (('bridges', 'bridge_id'), ('works', 'work_id'), ('crashes', 'crash_id'), ('count_sites', 'site_id'), ('limit_signs', 'sign_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id'), ('links', 'link_id')):
    for x in CC:
        if has(t, x): ck(f'{t} {x}, keys that occur twice', int(P(t, x, columns=[k])[k].duplicated().sum()), 0)
for x in CC:
    s = set(P('count_sites', x, columns=['site_id']).site_id); ck(f'counts {x}, values without a counting place', int((~P('counts', x, columns=['site_id']).site_id.isin(s)).sum()), 0)
    l = set(P('links', x, columns=['link_id']).link_id); k = c[x].link_id.dropna(); ck(f'crashes {x}, link that is not in links', int((~k.isin(l)).sum()), 0)
    m = pd.read_parquet(f'{OUT}clusters/bridge_members_{x}.parquet', columns=['cluster_id', 'table', 'record_id', 'theme']); h = pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['cluster_id', 'n_records', 'crashes_injury_100m', 'crashes_fatal_100m', 'crashes_damage_only_100m'])
    ck(f'bridge clusters {x}, members without a cluster', int((~m.cluster_id.isin(set(h.cluster_id))).sum()), 0); ck(f'bridge clusters {x}, records that are not in their table', sum(int((~m.record_id[m.table == t].isin(set(P(t, x, columns=[k])[k].astype(str)))).sum()) for t, k in (('bridges', 'bridge_id'), ('works', 'work_id'), ('crashes', 'crash_id'), ('count_sites', 'site_id'), ('limit_signs', 'sign_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id')) if has(t, x)), 0)
    b = P('bridges', x, columns=['bridge_id', 'lon']); ck(f'bridges {x}, records with coordinates in exactly one cluster', int((m.table == 'bridges').sum()), int(b.lon.notna().sum())); ck(f'bridge clusters {x}, sum of crashes equals the list of members', int((m.table == 'crashes').sum()), int(h[['crashes_injury_100m', 'crashes_damage_only_100m']].sum().sum()))
box = dict(BE=(2.5, 49.4, 6.5, 51.6), NL=(3.2, 50.7, 7.3, 53.6), DE=(5.8, 47.2, 15.1, 55.1))
for t in ('bridges', 'crashes', 'works', 'count_sites', 'limit_signs', 'pavement_surface'):
    for x in CC:
        if has(t, x): d = P(t, x, columns=['lon', 'lat', 'nuts3']); d = d[d.lon.notna() & d.nuts3.notna()]; a = box[x]; ck(f'{t} {x}, places outside the box of the country', int((~(d.lon.between(a[0], a[2]) & d.lat.between(a[1], a[3]))).sum()), 0)
w = P('works', 'BE'); k = w.end.str[:10] < w.start.str[:10]; ck('works BE, periods that end before they start (nine projects of Wallonia have such dates in the source)', [int((k & (w.source_id == 'wallonia_projects')).sum()), int((k & (w.source_id != 'wallonia_projects')).sum())], [9, 0])
# added after the audit of 22 December 2026
for t in sorted(x for x in os.listdir(OUT + 'data') if os.path.isdir(OUT + 'data/' + x)):
    S = [[(f.name, str(f.type)) for f in pq.ParquetFile(f'{OUT}data/{t}/{x}.parquet').schema_arrow] for x in CC if has(t, x)]; ck(f'{t}, fields or types that differ between the countries', sum(a != S[0] for a in S[1:]), 0)
S = [[(f.name, str(f.type)) for f in pq.ParquetFile(f'{OUT}clusters/bridges_{x}.parquet').schema_arrow] for x in CC]; ck('bridge clusters, fields or types that differ between the countries', sum(a != S[0] for a in S[1:]), 0)
rg = pd.read_csv(OUT + 'data/regions.csv')
for t in ('bridges', 'works', 'crashes', 'count_sites', 'limit_signs'): ck(f'regions.csv, sum of {t} equals the rows of the tables with a region', int(rg[t].sum()), int(sum(P(t, x, columns=['nuts3']).nuts3.notna().sum() for x in CC if has(t, x))))
ck('regions.csv, sum of bridges and other structures equals the cluster files', int(rg.bridge_clusters.sum() + rg.other_structures.sum()), int(sum(pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['nuts3']).nuts3.notna().sum() for x in CC)))
from pyproj import Transformer
for x in CC:
    h = pd.read_parquet(f'{OUT}clusters/bridges_{x}.parquet', columns=['cluster_id', 'lon', 'lat', 'structure_group']); m = pd.read_parquet(f'{OUT}clusters/bridge_members_{x}.parquet', columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str) == 'bridges'].merge(P('bridges', x, columns=['bridge_id', 'lon', 'lat']), left_on='record_id', right_on='bridge_id').merge(h, on='cluster_id', suffixes=('', '_c'))
    T = Transformer.from_crs(WGS, METRIC[x], always_xy=True); a = np.column_stack(T.transform(m.lon.astype(float).values, m.lat.astype(float).values)); b_ = np.column_stack(T.transform(m.lon_c.values, m.lat_c.values)); ck(f'bridge clusters {x}, records more than 1 km from the centre of their cluster', int((np.hypot(*(a - b_).T) > 1000).sum()), 0)
    ck(f'bridge clusters {x}, clusters without a structure group', int(h.structure_group.isna().sum()), 0)
k = w[w.source_id == 'awv_works']; ck('works BE, records of AWV with lanes closed and with the full carriageway closed, as recounted from the source file', [int((k.closure == 'lanes').sum()), int((k.closure == 'full carriageway').sum())], [20534, 12772])
o = ['# Checks', '', 'Run on ' + pd.Timestamp.now().strftime('%d %B %Y').lstrip('0') + '. ' + f'{sum(r[3] == "yes" for r in R_)} of {len(R_)} checks have the expected value.', '', '| Check | Found | Expected | Equal |', '|---|---|---|---|'] + [f'| {a} | {b_} | {d} | {e} |' for a, b_, d, e, _ in R_]
o += ['', '## Share of crashes with coordinates', '', '| Year | ' + ' | '.join(CC) + ' |', '|---|---|---|---|'] + [f'| {y} | ' + ' | '.join('' if not len(k := c[x][c[x].year == y]) else f'{100 * k.lon.notna().mean():.1f}% of {len(k):,}' for x in CC) + ' |' for y in range(2016, 2026)]
open(OUT + 'CHECKS.md', 'w').write('\n'.join(o) + '\n'); print(sum(r[3] != 'yes' for r in R_), 'not equal')
