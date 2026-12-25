# Two tables that are compiled outside the sources and kept as lists in compiled/:
# bridge_closures: dated closures and restrictions of bridges in Flanders, taken from the pages of the owners named in the field sources;
# pavement_works: pavement works on the roads of AWV in the province of Limburg, each with a class read from the type and the description of the record.
# This step attaches the region and, for the bridges, the bridge record and the cluster. Runs after clusters_bridges.py. Usage: python compiled_tables.py
from common import *
from persons import scrub
b = pd.read_csv(OUT + 'compiled/bridge_closures_flanders.csv', dtype=str); m = pd.read_parquet(OUT + 'clusters/bridge_members_BE.parquet', columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str) == 'bridges'].set_index('record_id').cluster_id
ids = b.grb_oidn.fillna('').str.split().map(lambda v: ['BE-V%06d' % int(x) for x in v])
d = pd.DataFrame(dict(closure_id='BE-BC-' + b.id, name=b.name, place=b.place, crosses=b.crosses, owner=b.owner, type=b.type, start=b.start, end=b.end, date_note=b.date_note, dates_complete=b.dates_complete, reason=b.reason, condition=b.condition, detour_route=b.detour_route,
                      bridge_record=ids.str.join('; '), bridge_cluster=ids.map(lambda v: '; '.join(sorted({m[x] for x in v if x in m.index}))), note=b.note, sources=b.sources, source_id='compiled_bridge_closures', lon=pd.to_numeric(b.lon), lat=pd.to_numeric(b.lat)))
assert d.closure_id.is_unique and (d.bridge_cluster != '').all(); d.insert(1, 'country', 'BE'); d.insert(2, 'nuts3', nuts3(d.lon, d.lat, 'BE')); save(d, 'bridge_closures', 'BE')
p = pd.read_csv(OUT + 'compiled/pavement_works_limburg.csv', dtype=str)
# The first reading put the same words in two classes. A renovation of the pavement is a renewal; a renewal whose text gives patches of less than 100 m2 in all is a local repair. The list keeps the class of the table
t_ = p.description.fillna('').str.lower(); m2 = t_.map(lambda s: sum(float(x.replace(',', '.')) * float(y.replace(',', '.')) for x, y in re.findall(r'(\d+(?:[.,]\d+)?)\s*m?\s*x\s*(\d+(?:[.,]\d+)?)\s*m\b', s))); old = p.works_class
new = old.mask(old.eq('local repair') & t_.str.contains(r'\bren(?:ov|av)|asfaltrenovatie|\breconstructie rijweg') & t_.str.contains('verhard|wegvak|asfalt|wegdek|rijweg'), 'renewal').mask(old.eq('renewal') & (m2 > 0) & (m2 < 100), 'local repair')
p['works_class'] = new; txt_ = p.description.map(scrub)
if (new != old).any() or (txt_.fillna('') != p.description.fillna('')).any(): p['description'] = txt_; p.to_csv(OUT + 'compiled/pavement_works_limburg.csv', index=False)
print('pavement works, classes changed', int((new != old).sum()))
for k in ('days', 'detour_lines', 'section_length_m', 'records'): p[k] = pd.to_numeric(p[k]).round(0).astype('Int32')
for k in ('lon', 'lat'): p[k] = pd.to_numeric(p[k])
assert p.pavement_work_id.is_unique; p['source_id'] = 'awv_works'; p.insert(1, 'country', 'BE'); p.insert(2, 'nuts3', nuts3(p.lon, p.lat, 'BE')); save(p[[c for c in p if c not in ('lon', 'lat')] + ['lon', 'lat']], 'pavement_works', 'BE', ('nuts3', 'start'))
