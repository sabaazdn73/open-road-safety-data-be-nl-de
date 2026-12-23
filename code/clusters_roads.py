# Road dossiers: everything known about one numbered road.
# Usage: python clusters_roads.py
from common import *
def lab(r): return re.sub(r'^([ABNRE])0*(\d+?)(\d)$', lambda m: m[1] + str(int(m[2])) + ('' if m[3] == '0' else 'abcdefghi'[int(m[3]) - 1] if m[1] != 'R' else '-' + m[3]), r)
def cnt(s, name): return s.value_counts().rename(name)
R = []
def last(cc):
    v = load('counts', cc); v = v[v.quantity == 'motor vehicles per day'].sort_values(['site_id', 'year', 'month']).drop_duplicates('site_id', keep='last'); s = load('count_sites', cc)[['site_id', 'road']].merge(v[['site_id', 'value', 'year', 'directions']], on='site_id'); s['two'] = np.where(s.directions.astype(str) == 'one', 2 * s.value, s.value); return s[s.road.fillna('') != '']
def fin(d, cc):
    d = d.copy(); d.index.name = 'road'; d = d.reset_index(); d = d[d.road.notna() & (d.road != '')]; d.insert(0, 'cluster_id', 'RD-' + cc + '-' + d.road.astype(str)); d.insert(1, 'country', cc)
    for k in d.columns:
        if k.startswith(('crashes', 'works', 'bridges', 'count_sites')) and k != 'crashes_per_km_year': d[k] = d[k].fillna(0).astype('int64')
    d.to_parquet(f'{OUT}clusters/roads_{cc}.parquet', index=False, compression='zstd'); print(cc, len(d)); return d
# Belgium, regional roads and motorways of Flanders
a = pd.read_csv(RAW + 'map/be_awv_beheersegmenten.csv'); a['r'] = a.Ident8.str.upper().str[:5]; a['L'] = shapely.length(shapely.force_2d(shapely.from_wkt(a.geometry))); a['dir'] = a.Ident8.str[-1]; ln = a.groupby(['r', 'dir']).L.sum().unstack().max(axis=1) / 1000
c = pd.read_parquet(OUT + 'data/crashes/BE.parquet', columns=['road', 'severity', 'surface', 'light']); c = c[c.road.notna()]; c['road'] = c.road.astype(str); w = load('works', 'BE', ['work_id', 'road', 'kind', 'action', 'start', 'status', 'closure']); w = w[w.road.notna()]
b = load('bridges', 'BE', ['bridge_id', 'road_numbers']); b = b[b.road_numbers.notna()].assign(r=lambda d: d.road_numbers.str.split('; ')).explode('r'); s = last('BE'); p = load('pavement_surface', 'BE'); p = p[p.surface.notna()]
d = pd.DataFrame(dict(length_km=ln.round(2))); d['crashes_injury'] = cnt(c.road, 'n'); d['crashes_fatal'] = cnt(c.road[c.severity == 'fatal'], 'n'); d['crashes_wet'] = cnt(c.road[c.surface.astype(str).str.contains('wet')], 'n')
ex = w[w.status.isin(['executed', 'under way'])]; d['works_pavement'] = cnt(ex.road[ex.kind.str.startswith('pavement')], 'n'); d['works_structure'] = cnt(ex.road[ex.kind.str.contains('structure')], 'n'); d['works_full_closure'] = cnt(ex.road[ex.closure == 'full carriageway'], 'n')
z = ex[ex.kind.str.startswith('pavement') & ex.action.isin(['construction or renewal', 'structural maintenance']) & (ex.start.fillna('9') <= '2026-12-22')]; d['last_pavement_renewal'] = z.groupby('road').start.max().str[:10]
d['bridges'] = cnt(b.r, 'n'); d['count_sites'] = cnt(s.road, 'n'); d['volume_median'] = s.groupby('road').two.median().round(-1); d['volume_last_year'] = s.groupby('road').year.max()
u = p.groupby(['road', 'surface']).length_m.sum().unstack(fill_value=0); d['asphalt_share_2019'] = (u.get('asphalt', 0) / u.sum(axis=1)).round(2); d['label'] = [lab(x) for x in d.index]; d['crashes_per_km_year'] = (d.crashes_injury.fillna(0) / d.length_km / 9).where(d.length_km >= .5).round(2)
print(fin(d, 'BE').sort_values('crashes_injury', ascending=False).head(4).to_string())
# Netherlands, national and provincial roads by number
c = pd.read_parquet(OUT + 'data/crashes/NL.parquet', columns=['road', 'road_manager_kind', 'severity', 'surface', 'pavement', 'on_bridge', 'road_works', 'nuts3']); c = c[c.road.notna() & c.road_manager_kind.isin(['national', 'province'])]; c['k'] = np.where(c.road_manager_kind == 'national', 'national ' + c.road.astype(str).str.extract(r'(\d+)')[0].str.zfill(3), 'provincial ' + c.road.astype(str))      # national roads by their number in three digits (018), provincial roads as written (N207)
inj = c.severity.astype(str) != 'damage only'; d = pd.DataFrame(index=sorted(c.k.unique())); d['crashes_injury'] = cnt(c.k[inj], 'n'); d['crashes_fatal'] = cnt(c.k[c.severity == 'fatal'], 'n'); d['crashes_damage_only'] = cnt(c.k[~inj], 'n'); d['crashes_wet'] = cnt(c.k[inj & (c.surface == 'wet')], 'n'); d['crashes_marked_on_bridge'] = cnt(c.k[c.on_bridge == 1], 'n'); d['crashes_marked_road_works'] = cnt(c.k[c.road_works == 1], 'n'); d['crashes_on_porous_asphalt'] = cnt(c.k[c.pavement == 'porous asphalt'], 'n')
s = last('NL'); s['k'] = np.where(s.site_id.str.startswith('NL-I'), 'national ' + s.road.str.extract(r'(\d+)')[0].str.zfill(3), 'provincial ' + s.road); d['count_sites'] = cnt(s.k, 'n'); d['volume_median'] = s.groupby('k').two.median().round(-1); d['volume_last_year'] = s.groupby('k').year.max(); d['label'] = d.index
print(fin(d, 'NL').sort_values('crashes_injury', ascending=False).head(4).to_string())
# Germany, federal roads by number, from the bridge list
b = load('bridges', 'DE'); q = b.carries.fillna('').str.extract(r'^([AB]) ?(\d+)'); b['k'] = (q[0] + q[1]).where(q[0].notna()); b = b[b.k.notna()]; LI = ['I', 'II', 'III', 'IV', 'V']; b['li'] = b.load_index.map({v: i for i, v in enumerate(LI)}); b = b.groupby(['k', 'group_key'], as_index=False).agg(condition_value=('condition_value', 'max'), li=('li', 'max'), restriction=('restriction', 'first')); b['load_index'] = b.li.map(lambda i: LI[int(i)] if i == i else None)      # parts of one structure count once, with the worst mark
d = pd.DataFrame(index=sorted(b.k.unique())); d['bridges'] = cnt(b.k, 'n'); g = b.groupby('k'); d['bridges_condition_3_0_or_worse'] = g.condition_value.agg(lambda v: (v >= 3).sum()); d['bridges_load_index_4_or_5'] = g.load_index.agg(lambda v: v.isin(['IV', 'V']).sum()); d['bridges_restricted'] = g.restriction.count(); d['mean_condition'] = g.condition_value.mean().round(2)
w = load('works', 'DE'); d['works_current'] = cnt(w.road, 'n'); d['works_structure'] = cnt(w.road[w.kind.str.contains('structure')], 'n'); s = last('DE'); s = s.assign(section=s.site_id.str.replace(r'^(DE-N\d+)-\d+$', r'\1', regex=True)).drop_duplicates(['section', 'road']); d['count_sites'] = cnt(s.road, 'n'); d['volume_median'] = s.groupby('road').two.median().round(-1); d['volume_last_year'] = s.groupby('road').year.max(); d['label'] = d.index      # a census section given in several parts counts once
print(fin(d, 'DE').sort_values('bridges', ascending=False).head(4).to_string())
