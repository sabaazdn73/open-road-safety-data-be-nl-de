"""Dutch crashes with the road segment on which they are placed: speed limit and width of provincial roads.
Rules used: the join is in the table crash_segments, and only its rows with certain = yes are taken; only injury crashes; only
segments that are managed by the province; a crash on a junction has a junction_id and no segment, so it is not counted here;
the share with a segment is printed per year, to be looked at before years are compared. Needs pandas and pyarrow; reads 80 MB.
Another province: python 4_crashes_on_road_segments.py NL41 (code of NUTS 2024, Netherlands)."""
import os, sys
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v1.8.0/')
REGION = sys.argv[1] if sys.argv[1:] else 'NL22'; NAME = pd.read_csv(BASE + 'data/region_groups.csv').set_index('code').name.get(REGION, REGION)

r = pd.read_parquet(BASE + 'data/road_segments/NL.parquet', columns=['segment_id', 'nuts3', 'manager_type', 'max_speed', 'lanes', 'width_m', 'length_m'], filters=[('manager_type', '==', 'province')])
r = r[r.nuts3.astype(str).str.startswith(REGION) & r.max_speed.notna()]
c = pd.read_parquet(BASE + 'data/crashes/NL.parquet', columns=['crash_id', 'nuts3', 'year', 'severity', 'location_level'])
c = c[c.nuts3.astype(str).str.startswith(REGION) & (c.severity.astype(str) != 'damage only')]
s = pd.read_parquet(BASE + 'data/crash_segments/NL.parquet', columns=['crash_id', 'segment_id', 'rule', 'certain'])
s = s[s.certain.astype(object) == 'yes']
j = c.merge(s.dropna(subset=['segment_id']), on='crash_id', how='left').drop_duplicates('crash_id')
print(f'{NAME}, injury crashes {j.year.min()} to {j.year.max()}: {len(j)}, with a certain road segment {j.segment_id.notna().sum()}')
print('Rule of the join:', ', '.join(f'{k}: {n}' for k, n in j.rule.astype(object).value_counts().items()), '\n')
print('Share with a segment per year (%):', ', '.join(f'{y}: {100 * v:.0f}' for y, v in j.segment_id.notna().groupby(j.year).mean().items()), '\n')

j = j.merge(r, on='segment_id', suffixes=('', '_road')); r['km'] = r.length_m / 1000
t = pd.DataFrame({'km of road': r.groupby('max_speed').km.sum().round(1), 'segments': r.groupby('max_speed').size(), 'median width (m)': r.groupby('max_speed').width_m.median(),
                  'injury crashes': j.groupby('max_speed').size(), 'of these fatal': j[j.severity.astype(str) == 'fatal'].groupby('max_speed').size()})
print('Provincial roads by speed limit (km/h)\n'); print(t.fillna({'injury crashes': 0, 'of these fatal': 0}).astype({'injury crashes': int, 'of these fatal': int}).to_string())
print('\nThe table counts records. It says nothing about the safety of a speed limit: traffic volume, junctions and the layout differ between these roads.')
print('Sources: Rijkswaterstaat (BRON, WKD), CC0. Dataset version 1.8.0')
