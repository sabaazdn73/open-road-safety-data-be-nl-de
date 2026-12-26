"""One row per crash with its road segment, the speed limit of the segment and the traffic volume of the same road and year.
Rules used: injury crashes on a road with a number (road_label); the segment comes from crash_segments, only where certain = yes,
and has the same road number;
the limit is that of the register of December 2026 and not of the day of the crash, and only where it is plausible; the volume is
vehicles_per_day_both of a counting place on the same segment, in the year of the crash, on a main carriageway and plausible.
A segment can have several counting places: a second reading of the same counter is left out, and of the rest one is taken, the
place with the most months in that year, so that no crash gets a second row. The number of rows is printed after each join.
Needs pandas and pyarrow; reads 90 MB, 0.5 GB of memory.
Other places: python 6_crash_segment_limit_volume.py BE22 --road N80 --year 2024 --out n80.csv   (region of Belgium or the Netherlands)"""
import argparse, os
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.0/')
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('region', nargs='?', default='BE2'); p.add_argument('--road'); p.add_argument('--year', type=int); p.add_argument('--out'); a = p.parse_args(); cc = a.region[:2]
read = lambda t, columns, **k: pd.read_parquet(f'{BASE}data/{t}/{cc}.parquet', columns=columns, **k)
def step(d, text):
    assert d.crash_id.is_unique, 'a crash has two rows'
    print(f'{len(d):>9,}  {text}'); return d

c = read('crashes', ['crash_id', 'year', 'nuts3', 'severity', 'junction', 'road_label'], filters=[('injury_crash', '==', 1)])
c = step(c[c.nuts3.astype(str).str.startswith(a.region)], f'injury crashes in {a.region}, {c.year.min()} to {c.year.max()}')
if a.year: c = step(c[c.year == a.year], f'of the year {a.year}')
c = step(c[c.road_label.notna()], 'on a road with a number')
if a.road: c = step(c[c.road_label.astype(object) == (a.road.lstrip('AN') if cc == 'NL' else a.road)], f'on the {a.road}')

s = read('crash_segments', ['crash_id', 'segment_id', 'certain']); s = s[(s.certain.astype(object) == 'yes') & s.segment_id.notna()]
c = step(c.merge(s[['crash_id', 'segment_id']], on='crash_id', validate='1:1'), 'with a certain road segment')
r = read('road_segments', ['segment_id', 'road_label', 'max_speed', 'speed_plausible']).rename(columns={'road_label': 'road_of_segment'})
c = c.merge(r, on='segment_id', how='left', validate='m:1'); c = step(c[c.road_of_segment.astype(object) == c.road_label.astype(object)], 'on a segment with the same road number')
c = step(c[c.max_speed.notna() & (c.speed_plausible.astype(object) != 'no')].drop(columns=['road_of_segment', 'speed_plausible']), 'with a plausible speed limit')

n = read('count_sites', ['site_id', 'road_label', 'road_part', 'same_counter_as']); n = n[n.same_counter_as.isna() & (n.road_part.isna() | (n.road_part.astype(object) == 'main carriageway'))]
g = read('count_site_segments', ['site_id', 'segment_id', 'certain']); g = g[g.certain.astype(object) == 'yes']
v = read('traffic_per_year', ['site_id', 'year', 'vehicles_per_day_both', 'months_used', 'value_plausible']); v = v[v.vehicles_per_day_both.notna() & ~v.value_plausible.astype(object).isin(['no', 'doubtful'])]
v = v.merge(g[['site_id', 'segment_id']], on='site_id').merge(n[['site_id', 'road_label']], on='site_id'); more = v.groupby(['segment_id', 'year', 'road_label'], observed=True).size()
v = v.sort_values(['months_used', 'site_id'], ascending=[False, True], na_position='last').drop_duplicates(['segment_id', 'year', 'road_label'])
print(f'           counting places: {len(more):,} pairs of segment and year have a volume, {(more > 1).sum():,} of them from several places')
for k in (c, v): k['road_label'] = k.road_label.astype(object)
c = step(c.merge(v[['segment_id', 'year', 'road_label', 'site_id', 'vehicles_per_day_both']], on=['segment_id', 'year', 'road_label'], validate='m:1'), 'with a volume of the same road and year')
print('\nFirst rows\n'); print(c.sort_values('crash_id').head(5)[['crash_id', 'year', 'road_label', 'severity', 'segment_id', 'max_speed', 'site_id', 'vehicles_per_day_both']].to_string(index=False))
print('\nThe last rows are no random part of the crashes: junctions seldom have a certain segment, and counting places stand on main roads.\nA rate needs the segments and years without a crash too: take them from road_segments and traffic_per_year, not from this table.')
print('Sources: see CATALOGUE.csv for crashes, crash_segments, road_segments and traffic_per_year. Dataset version 2.0.0')
if a.out: c.to_csv(a.out, index=False, encoding='utf-8-sig'); print('written:', a.out)
