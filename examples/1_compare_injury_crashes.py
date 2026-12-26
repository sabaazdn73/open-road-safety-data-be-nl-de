"""Injury crashes of a Belgian and a Dutch region with the same definition.
Definition: a crash with at least one injured or killed person, registered by the police, in the same years, whole region.
Rules used: the Dutch file also holds crashes with damage only (left out); the years are those that both files hold;
crashes without coordinates are kept, because nuts3 is filled for them too; serious and slight are not compared,
because the Dutch file does not split the injured. Needs pandas and pyarrow; reads about 40 MB.
Other regions: python 1_compare_injury_crashes.py BE21 NL41 (codes of NUTS 2024, see data/region_groups.csv)."""
import os, sys
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.0/')
REGIONS = {'BE22': 'Limburg (BE)', 'NL42': 'Limburg (NL)'}
if sys.argv[1:]: g = pd.read_csv(BASE + 'data/region_groups.csv').set_index('code').name; REGIONS = {k: f'{g.get(k, k)} ({k})' for k in sys.argv[1:]}

def injury_crashes(code):
    c = pd.read_parquet(f'{BASE}data/crashes/{code[:2]}.parquet',
                        columns=['year', 'severity', 'nuts3', 'bicycle', 'road_users_known', 'location_level'])
    c = c[c.nuts3.astype(str).str.startswith(code)]
    return c[c.severity.astype(str) != 'damage only']

data = {k: injury_crashes(k) for k in REGIONS}
first = max(d.year.min() for d in data.values()); last = min(d.year.max() for d in data.values())
table = {}
for k, d in data.items():
    d = data[k] = d[d.year.between(first, last)]
    table[REGIONS[k], 'injury crashes'] = d.groupby('year').size()
    table[REGIONS[k], 'of these fatal'] = d[d.severity.astype(str) == 'fatal'].groupby('year').size()
table = pd.DataFrame(table).fillna(0).astype(int); table.loc['total'] = table.sum()
print(f'Crashes with injured or killed persons, {first} to {last}\n'); print(table.to_string(), '\n')
for k, d in data.items():
    n = len(d); fatal = (d.severity.astype(str) == 'fatal').sum(); known = d[d.road_users_known.astype(str) != 'none']
    print(f'{REGIONS[k]}: {n / fatal:.0f} injury crashes per fatal crash; a bicycle in {100 * (known.bicycle == 1).mean():.0f}% of the '
          f'crashes with known road users (unknown in {100 - 100 * len(known) / n:.0f}%); no coordinates: {(d.location_level.astype(str) == "none").sum()}')
print('\nRead with care: the files do not explain why the number of injury crashes per fatal crash differs this much between them.\n'
      'Do not read a difference in injury crashes between the two countries as a difference in safety.')
print('Sources: Statbel, CC BY 4.0; Rijkswaterstaat (BRON), CC0. Dataset: https://doi.org/10.5281/zenodo.25568485, version 2.0.0')
