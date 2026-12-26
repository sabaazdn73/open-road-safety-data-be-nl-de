# Files of the bridges for people without a program: ready/bridges_BE.xlsx, bridges_NL.xlsx, bridges_DE.xlsx, and for QGIS ready/bridges.gpkg (a point for each bridge of the three countries) and ready/bridge_outlines.gpkg (the outlines of Flanders and the Netherlands, with the same fields).
# The rows are those of clusters/bridges_<country>.parquet, one per bridge or other structure, with the fields that an engineer needs first. Runs after describe.py, which writes the meanings of the fields. Usage: python ready_files.py
from common import *
import argparse, csv, datetime, extract as X
import openpyxl, geopandas as gpd
X.HERE = OUT.rstrip('/'); os.makedirs(OUT + 'ready', exist_ok=True); CC = ('BE', 'NL', 'DE')
FIELDS = '''cluster_id structure_group name structure_kind country region municipality road_label roads_at_bridge road_above road_below carries crosses speed_limits_at_bridge owner year_built length_m width_m area_m2 spans material superstructure_material type_class
condition_value condition_scale condition_class_2020 condition_class_2022 condition_class_2026 condition_known condition_link last_inspection last_inspection_date load_index service_state restriction strengthening planned_works works_2026 last_works_on_structure last_works_status closure_records next_closure
road_count_road road_count_vehicles_per_day_both road_count_heavy_per_day road_count_year crashes_injury_on_bridge_links crashes_injury_100m crash_years doubt sources lon lat'''.split()      # a field that is empty for a country is left out of its file
LIMITS = ['What this file is', 'One row per bridge or other structure, joined from the public lists named below. The sheet fields explains each column, the sheet values the words in the columns.', '',
 'Which bridges are in it', 'Flanders: all bridges of the reference map. Wallonia and Brussels: bridges over waterways only. Netherlands: state roads and bridges over waterways. Germany: federal roads. Do not compare numbers of bridges between countries.',
 'The column structure_group tells bridges from tunnels, wildlife crossings and other structures.', '',
 'What it is not for', 'It is no permit and no advice for a transport, no assessment of a structure, and no legal proof of a limit. Ask the manager of the road or bridge.', '',
 'Read this before you use a column', 'An empty cell means that the source gives no value, or that a join found nothing. It does not mean that there is no damage, no restriction and no limit.',
 'Marks of the condition have another scale in each country and list, see condition_scale. Compare marks only within one scale.', 'A condition class of Flanders comes from lists of the Flemish Parliament. Most bridges are not linked to a structure of these lists: no class does not mean good condition.',
 'Traffic volumes are those of a counting place near the bridge. Look at the road, the year and the directions.', 'Crashes within 100 m are crashes around the structure and not on it. crashes_injury_on_bridge_links counts those on the road links of the bridge. Neither shows a cause.',
 'Codes such as road numbers are text. Dates have the year first (2026-12-26).', 'State of the data: 22 to 26 December 2026.', '']
def columns(d): return d[[k for k in FIELDS if k in d and d[k].notna().any()]]
region = pd.read_csv(OUT + 'data/regions.csv', dtype=str).set_index('nuts3').region; cat = pd.read_csv(OUT + 'CATALOGUE.csv', keep_default_na=False); every = []
M = pd.read_csv(OUT + 'code_lists.csv', dtype=str, keep_default_na=False); M = M[M.table == 'clusters/bridges']; a = argparse.Namespace(out=OUT + 'ready', all_columns=False, format='xlsx')
for cc in CC:
    d = pd.read_parquet(f'{OUT}clusters/bridges_{cc}.parquet'); d.insert(0, 'region', d.nuts3.map(region)); every.append(d := columns(d).sort_values(['region', 'municipality', 'cluster_id'] if 'municipality' in d and d.municipality.notna().any() else ['region', 'cluster_id'], na_position='last'))
    w = openpyxl.Workbook(write_only=True); w.properties.creator = 'Open road safety data BE NL DE'; w.properties.created = w.properties.modified = datetime.datetime(2026, 12, 26); r = X.Result.__new__(X.Result); X.MEANING.OWN['region'] = ('Name of the statistical region, NUTS 2024 level 3', '')
    f = X.MEANING.table({'bridge_clusters': list(d)}, [cc]).drop(columns='table'); v = M[M.field.isin(d.columns) & (M['rows_' + cc] > '0')][['field', 'value', 'meaning', 'rows_' + cc]].rename(columns={'rows_' + cc: 'rows'}).astype({'rows': int})
    use = {x for s in d.sources.dropna().unique() for x in s.split('; ')} | ({'wegenregister'} if cc == 'BE' else set()); q = cat[cat.source_id.isin(use)]; name = r.names(q)
    r.sheet(w.create_sheet('bridges'), d); r.sheet(w.create_sheet('fields'), f); r.sheet(w.create_sheet('values'), v); s = w.create_sheet('sources and limits'); s.column_dimensions['A'].width = 150
    for l in [f'Open road safety data for Belgium, the Netherlands and Germany, version {X.version()}, {X.DOI}', ''] + LIMITS + ['Sources to name when you use this file'] + [f'{n}: {x.title}. {x.licence}. {x.address}' for n, x in zip(name, q.itertuples())] + ['The joins and the added fields: Open road safety data for Belgium, the Netherlands and Germany, CC BY 4.0.', 'All limits: LIMITS.md of the dataset. All records of one bridge: python code/extract.py --bridge and its code in the first column.']: s.append([l])
    p = f'{OUT}ready/bridges_{cc}.xlsx'; w.save(p); print(p[len(OUT):], len(d), 'rows', d.shape[1], 'columns', round(os.path.getsize(p) / 1e6, 1), 'MB', flush=True)
p = OUT + 'ready/bridges.gpkg'; os.path.exists(p) and os.remove(p); d = pd.concat([x.astype({k: object for k in x if str(x[k].dtype) == 'category'}) for x in every], ignore_index=True)[[k for k in FIELDS if any(k in x for x in every)]]
gpd.GeoDataFrame(d.drop(columns=['lon', 'lat']), geometry=gpd.points_from_xy(d.lon, d.lat), crs=4326).to_file(p, layer='bridges', driver='GPKG'); L = []
for cc in CC:
    f = f'{OUT}data/bridge_outlines/{cc}.parquet'
    if os.path.exists(f): q = pd.read_parquet(f, columns=['cluster_id', 'wkt']); L.append(gpd.GeoDataFrame(q[['cluster_id']], geometry=gpd.GeoSeries.from_wkt(q.wkt), crs=4326))
print(p[len(OUT):], len(d), 'points', round(os.path.getsize(p) / 1e6, 1), 'MB')
if L:
    p = OUT + 'ready/bridge_outlines.gpkg'; os.path.exists(p) and os.remove(p); g = pd.concat(L, ignore_index=True).merge(d.drop(columns=['lon', 'lat']), on='cluster_id', how='left'); g = g[['geometry'] + [k for k in g if k != 'geometry' and g[k].notna().any()]]; g.to_file(p, layer='bridge_outlines', driver='GPKG'); print(p[len(OUT):], len(g), 'outlines', round(os.path.getsize(p) / 1e6, 1), 'MB')
open(OUT + 'ready/README.md', 'w', encoding='utf8').write('''# Ready files

The bridges of the dataset for Excel and QGIS, without a program. One row per bridge or other structure.

| File | What it is |
|---|---|
| bridges_BE.xlsx, bridges_NL.xlsx, bridges_DE.xlsx | The bridges of one country. Sheets: bridges, fields (meaning, unit, origin and known errors of each column), values (meaning of the words in the columns), sources and limits (read this one first) |
| bridges.gpkg | The same rows of the three countries as points, for QGIS (WGS 84) |
| bridge_outlines.gpkg | The outlines of the bridges of Flanders and of the state roads of the Netherlands, with the same fields |

A column that is empty for a country is left out of its Excel file. The files hold a part of the fields of clusters/bridges_<country>.parquet. They are made by code/ready_files.py.
For one road, region or municipality, and for the other tables: `python code/extract.py --road A13 --region BE22 --format xlsx --out a13`.
''')
assert all(os.path.getsize(f) < 25e6 for f in glob.glob(OUT + 'ready/*')), 'a file is larger than 25 MB'
