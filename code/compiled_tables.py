# Two tables that are compiled outside the sources and kept as lists in compiled/:
# bridge_closures: dated closures and restrictions of bridges in Flanders, taken from the pages of the owners named in the field sources;
# pavement_works: pavement works on the roads of AWV in the province of Limburg, each with a class read from the type and the description of the record.
# This step attaches the region and, for the bridges, the bridge record and the cluster. Runs after clusters_bridges.py. Usage: python compiled_tables.py
from common import *
b = pd.read_csv(OUT + 'compiled/bridge_closures_flanders.csv', dtype=str); m = pd.read_parquet(OUT + 'clusters/bridge_members_BE.parquet', columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str) == 'bridges'].set_index('record_id').cluster_id
ids = b.grb_oidn.fillna('').str.split().map(lambda v: ['BE-V%06d' % int(x) for x in v])
d = pd.DataFrame(dict(closure_id='BE-BC-' + b.id, name=b.name, place=b.place, crosses=b.crosses, owner=b.owner, type=b.type, start=b.start, end=b.end, date_note=b.date_note, dates_complete=b.dates_complete, reason=b.reason, condition=b.condition, detour_route=b.detour_route,
                      bridge_record=ids.str.join('; '), bridge_cluster=ids.map(lambda v: '; '.join(sorted({m[x] for x in v if x in m.index}))), note=b.note, sources=b.sources, source_id='compiled_bridge_closures', lon=pd.to_numeric(b.lon), lat=pd.to_numeric(b.lat)))
assert d.closure_id.is_unique and (d.bridge_cluster != '').all(); d.insert(1, 'country', 'BE'); d.insert(2, 'nuts3', nuts3(d.lon, d.lat, 'BE')); save(d, 'bridge_closures', 'BE')
p = pd.read_csv(OUT + 'compiled/pavement_works_limburg.csv', dtype=str)
for k in ('days', 'detour_lines', 'section_length_m', 'records'): p[k] = pd.to_numeric(p[k]).round(0).astype('Int32')
for k in ('lon', 'lat'): p[k] = pd.to_numeric(p[k])
assert p.pavement_work_id.is_unique; p['source_id'] = 'awv_works'; p.insert(1, 'country', 'BE'); p.insert(2, 'nuts3', nuts3(p.lon, p.lat, 'BE')); save(p[[c for c in p if c not in ('lon', 'lat')] + ['lon', 'lat']], 'pavement_works', 'BE', ('nuts3', 'start'))
