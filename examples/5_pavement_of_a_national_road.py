"""Surface layer of a Dutch national road: type, area and year of laying.
Rules used: road_label finds the road in every spelling; areas that the source gives twice are left out (same_as_surface);
an area without a clear code or without a date is shown as not known; the date is that of the surface layer and not of the
construction below. Needs pandas and pyarrow; reads 5 MB.
Another road: python 5_pavement_of_a_national_road.py A50"""
import os, sys
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.0/')
NAME = sys.argv[1] if sys.argv[1:] else 'A2'; ROAD = NAME.lstrip('AN')      # road_label of the Netherlands is the number alone. Slip roads and parallel carriageways carry the number of the road too
PERIODS = ['to 2004', '2005 to 2009', '2010 to 2014', '2015 to 2019', '2020 to 2026']

p = pd.read_parquet(BASE + 'data/pavement_surface/NL.parquet', filters=[('source_id', '==', 'rws_surface_layer')])
print(f'State roads: {len(p):,} areas, {p.road_label.notna().sum():,} with a road number')
p = p[(p.road_label.astype(object) == ROAD) & p.same_as_surface.isna()]
p['surface'] = p.surface.astype(object).fillna('not known'); p['year'] = pd.to_numeric(p.laid.astype(object).str[:4])
p['period'] = pd.cut(p.year, [0, 2004, 2009, 2014, 2019, 2026], labels=PERIODS).astype(object).fillna('not known')
if p.empty: sys.exit(f'No area with the road number {NAME}. The table holds the state roads of the Netherlands.')
print(f'{NAME}: {len(p):,} areas, {p.area_m2.sum() / 1e6:.2f} square km, date of laying known for {100 * p.area_m2[p.year.notna()].sum() / p.area_m2.sum():.0f}% of the area\n')
t = p.pivot_table(index='surface', columns='period', values='area_m2', aggfunc='sum', fill_value=0).reindex(columns=PERIODS + ['not known'], fill_value=0) / 1000; t['all'] = t.sum(axis=1)
print('Area in 1,000 square metres, by surface and period of laying\n'); print(t.sort_values('all', ascending=False).round(1).to_string())
y = p[p.on_structure.astype(object) == 'yes']; print(f'\nOn structures: {len(y):,} areas, {y.area_m2.sum() / 1000:,.0f} thousand square metres')
print('Source: Rijkswaterstaat (KernGIS droog), CC0. Dataset version 2.0.0')
