# Condition classes of the bridges of the Flemish administration, from annexes to answers on written questions in the Flemish Parliament.
# The list compiled/bridge_condition_flanders.csv was read from the PDF files of the annexes: classes of the last main inspection on 9 April 2020 (1 good, 2 acceptable, 3 moderate, 4 very poor)
# and the structures of class 4 (poor) or 5 (very poor) on 28 April 2026. Runs after clusters_bridges.py. Usage: python add_condition.py
from common import *
import unicodedata
m = pd.read_csv(OUT + 'compiled/bridge_condition_flanders.csv', dtype=str, keep_default_na=False); c = pd.read_parquet(OUT + 'clusters/bridges_BE.parquet'); c = c[c.structure_group.astype(str) == 'bridge']
key = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', str(s).lower()).encode('ascii', 'ignore').decode())
NOW = dict(bilzen='bilzenhoeselt', hoeselt='bilzenhoeselt', overpelt='pelt', neerpelt='pelt', tongeren='tongerenborgloon', borgloon='tongerenborgloon', kortessem='hasselt', ham='tessenderloham', tessenderlo='tessenderloham', galmaarden='pajottegem', gooik='pajottegem', herne='pajottegem')      # municipalities that merged after the list was made
town = lambda s: NOW.get(key(s), key(s)); short = lambda x: x[0] + str(int(x[1:4])) if re.fullmatch(r'[ABNRT]\d{3}[A-Z0-9]?', x or '') else None
# Link 1: the number of the structure, where the table bridges has it
b = pd.read_parquet(OUT + 'data/bridges/BE.parquet', columns=['bridge_id', 'source_id', 'source_key']); b = b[b.source_id.astype(str).isin(['mow_fixed_bridges', 'vr_2021_condition'])]; q = pd.read_parquet(OUT + 'clusters/bridge_members_BE.parquet', columns=['cluster_id', 'table', 'record_id']); q = q[q.table.astype(str) == 'bridges']
b = b.merge(q, left_on='bridge_id', right_on='record_id'); by = b.drop_duplicates('source_key').set_index('source_key').cluster_id; m['cluster_id'] = m.vnr.map(by); m['link'] = np.where(m.cluster_id.notna(), 'number of the structure', None)
# Link 2: both road numbers and the municipality, where exactly one bridge fits exactly one structure. Tested on the structures of link 1: right for 10 of 10. One road number and the municipality was right for 1 of 3 and is not used
c['town'] = c.municipality.map(town); c['roads'] = [{z[0] + str(int(z[1:4])) for z in re.findall(r'\b([ABNRT]\d{3})\d?\b', str(x))} for x in c.road_numbers]; T = {k: g for k, g in c.groupby('town')}
def fit(x):
    a, b_ = short(x.road_above), short(x.road_below); g = T.get(town(x.municipality)); return g[[{a, b_} <= s for s in g.roads]].cluster_id.tolist() if a and b_ and a != b_ and g is not None else []
f = {i: fit(x) for i, x in zip(m.index, m.itertuples())}; one = pd.Series([v[0] for v in f.values() if len(v) == 1]).value_counts(); k = m[m.link.eq('number of the structure')]; t = [(f[i], y) for i, y in zip(k.index, k.cluster_id) if len(f[i]) == 1]; print('test of link 2: right', sum(v[0] == y for v, y in t), 'of', len(t)); used = set(m.cluster_id.dropna())
f = {i: v for i, v in f.items() if m.vnr[i] != '4932'}      # under this number the two lists describe two different bridges
for i, v in f.items():
    if len(v) == 1 and one[v[0]] == 1 and v[0] not in used and pd.isna(m.cluster_id[i]): m.loc[i, ['cluster_id', 'link']] = [v[0], 'both road numbers and the municipality']
# Region: that of the bridge, or of the municipality. A municipality that lies in two regions gets none
g = pd.concat([c[['municipality', 'nuts3']]] + [pd.read_parquet(f'{OUT}data/{t_}/BE.parquet', columns=['municipality', 'nuts3']) for t_ in ('bridges', 'dangerous_points')]).dropna(); g = g[~g.municipality.str.contains(',')]; u = g.municipality.unique()
def region(f): z = g.assign(town=g.municipality.map({x: f(x) for x in u}), nuts3=g.nuts3.astype(str)).groupby(['town', 'nuts3']).size().reset_index(name='n'); z['p'] = z.n / z.groupby('town').n.transform('sum'); return z[z.p > .9].set_index('town').nuts3
g_, g = region(key), region(town)      # the name as it was, then the name after a merger
EN = {'vervanging': 'replacement', 'renovatie': 'renovation', 'afbraak': 'demolition', 'onderhoud': 'maintenance'}; at = c.set_index('cluster_id'); num = lambda s: pd.to_numeric(s, errors='coerce').astype('Int8'); L = m.cluster_id
d = pd.DataFrame(dict(condition_id='BE-C' + m.vnr, country='BE', nuts3=L.map(at.nuts3).where(L.notna(), m.municipality.map(key).map(g_).fillna(m.municipality.map(town).map(g))), province=m.province, municipality=m.municipality, name=m['name'], structure_number=m.structure_number, old_number=m.old_number, road_above=m.road_above, road_below=m.road_below, manager=m.managers,
    condition_class_2020=num(m.class_2020), previous_inspection=m.previous_inspection, latest_inspection=m.latest_inspection, condition_class_2026=num(m.class_2026), works_2026=m.action_2026.replace(EN, regex=True), works_2026_timing=m.timing_2026.replace({'>2030': 'after 2030', 'ntb': 'to be decided'}), cluster_id=L, link=m.link, lon=L.map(at.lon), lat=L.map(at.lat), source_id='vp_bridge_condition', source_key=m.vnr))
for k_ in d: 
    if d[k_].dtype == object or pd.api.types.is_string_dtype(d[k_].dtype): d[k_] = d[k_].astype(object).where(d[k_].notna() & d[k_].ne(''), None)
assert d.condition_id.is_unique; print('bridges with more than one structure', int(d.cluster_id.dropna().duplicated().sum()))
save(d, 'bridge_condition', 'BE', ('nuts3', 'condition_id')); print(d.link.value_counts().to_dict(), 'class 2020', d.condition_class_2020.value_counts().sort_index().to_dict(), 'class 2026', d.condition_class_2026.value_counts().sort_index().to_dict(), 'without region', int(d.nuts3.isna().sum())); print(d[d.nuts3.isna()].municipality.value_counts().head(12).to_dict()); print(pd.crosstab(d.province, d.nuts3.astype(str).str[:4]).to_string())
