"""Traffic volume of a road with year, direction and method, for one Flemish and one Dutch motorway.
Rules used: the volume is in counts, the road and the direction are in count_sites; only main carriageways; values marked
no or doubtful are left out; for Flanders the twelve months of the year are averaged by their number of days; places of
the Dutch network that ended before the year are left out by the year itself. The table traffic_per_year gives one value
per place and year ready made; this script shows how it follows from the counts. Needs pandas and pyarrow; reads 4 MB.
Another road and year: python 2_volume_of_a_road.py BE N80 2023 (country, road, year). In the Netherlands A2 and 2 are the same road."""
import os, sys
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.0/')
YEAR = int(sys.argv[3]) if sys.argv[3:] else 2025
ROADS = [('BE', 'A13', 'E313, number A13'), ('NL', '2', 'A2')]      # the spelling of road_label: the number alone in the Netherlands
if sys.argv[2:]: ROADS = [(sys.argv[1], sys.argv[2].lstrip('AN') if sys.argv[1] == 'NL' else sys.argv[2], sys.argv[2])]
QUANTITIES = ['motor vehicles per day', 'vehicles longer than 6.9 m per day', 'heavy vehicles per day']

def volumes(country, road):
    s = pd.read_parquet(f'{BASE}data/count_sites/{country}.parquet', columns=['site_id', 'road_label', 'name', 'direction', 'road_part'])
    s = s[(s.road_label.astype(object) == road) & (s.road_part.isna() | (s.road_part.astype(str) == 'main carriageway'))]
    c = pd.read_parquet(f'{BASE}data/counts/{country}.parquet', filters=[('year', '==', YEAR)])
    c = c[c.site_id.isin(s.site_id) & c.quantity.astype(str).isin(QUANTITIES)]
    c = c[~c.value_plausible.astype(object).isin(['no', 'doubtful'])].copy()
    for k in ('quantity', 'method', 'directions', 'source_id'): c[k] = c[k].astype(str)
    c['days'] = [pd.Period(year=YEAR, month=int(m), freq='M').days_in_month if pd.notna(m) else 365 for m in c.month]
    c['x'] = c.value * c.days
    g = c.groupby(['site_id', 'quantity', 'directions', 'method', 'source_id'])[['x', 'days']].sum().reset_index()
    g = g[g.days >= 365].assign(vehicles_per_day=lambda t: (t.x / t.days).round(-1).astype(int))      # whole years only
    return g.merge(s[['site_id', 'name', 'direction']], on='site_id')

for country, road, label in ROADS:
    v = volumes(country, road)
    if v.empty: print(f'\n{label}, {YEAR}: no counting place with a whole year on this road'); continue
    print(f'\n{label}, {YEAR}: {v.site_id.nunique()} counting places with a whole year, source {", ".join(v.source_id.unique())}')
    print(v.groupby(['quantity', 'directions', 'method']).vehicles_per_day.describe()[['count', 'min', '50%', 'max']].astype(int).to_string())
    print(v[['name', 'direction', 'quantity', 'directions', 'vehicles_per_day', 'method']].sort_values(['name', 'quantity']).head(6).to_string(index=False))
print('\nAll values are of one direction: add the two directions of a place for the volume of the road. Heavy is defined in a\n'
      'different way: longer than 6.9 m in Flanders, the length classes middle and heavy in the Netherlands.')
print('Sources: Vlaams Verkeerscentrum, Gratis Open Data Licentie Vlaanderen; Rijkswaterstaat (INWEVA), CC0. Dataset version 2.0.0')
