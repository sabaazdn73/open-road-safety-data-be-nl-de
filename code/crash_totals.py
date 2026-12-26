# compiled/crashes_per_year.csv: crashes per country, year and severity, with what is missing, and the totals over the same area in all years (Germany: the 12 states that are in the source from 2017 on).
# It also gives the table links the field crash_years: the number of years that its crash fields add up, by state in Germany.
# Usage: python crash_totals.py (after network.py and add_crash_fields.py)
from common import *
LAND = {'01': 'Schleswig-Holstein', '02': 'Hamburg', '03': 'Niedersachsen', '04': 'Bremen', '05': 'Nordrhein-Westfalen', '06': 'Hessen', '07': 'Rheinland-Pfalz', '08': 'Baden-Württemberg', '09': 'Bayern', '10': 'Saarland', '11': 'Berlin', '12': 'Brandenburg', '13': 'Mecklenburg-Vorpommern', '14': 'Sachsen', '15': 'Sachsen-Anhalt', '16': 'Thüringen'}
NUTS1 = dict(zip(LAND, 'DEF DE6 DE9 DE5 DEA DE7 DEB DE1 DE2 DEC DE3 DE4 DE8 DED DEE DEG'.split()))
R = []
for c in ('BE', 'NL', 'DE'):
    d = pq.read_table(f'{OUT}data/crashes/{c}.parquet', columns=['year', 'severity', 'injury_crash', 'location_level', 'road_users_known']).to_pandas(); d['severity'] = d.severity.astype('category'); i = d.injury_crash == 1; n = lambda m: d.year[m].value_counts(); s = d.severity; r = pd.DataFrame(dict(injury_crashes=n(i), fatal=n(s == 'fatal')))
    r['serious'], r['slight'], r['damage_only'] = (n(s == k) if (s == k).any() else pd.NA for k in ('serious', 'slight', 'damage only')); r['injury_crashes_with_place'] = n(i & ~d.location_level.isin(['none', 'municipality'])); r['injury_crashes_users_unknown'] = n(i & (d.road_users_known == 'none')).reindex(r.index).fillna(0)
    r['states_missing'], r['injury_crashes_same_area'], r['fatal_same_area'] = '', r.injury_crashes, r.fatal; years = None
    if c == 'DE':
        l = pq.read_table(f'{OUT}data/crashes/DE.parquet', columns=['municipality_code'])['municipality_code'].to_pandas().astype(str).str[:2].astype('category'); h = pd.crosstab(d.year, l); full = [k for k in LAND if (h[k] > 0).all()]; r['states_missing'] = ['; '.join(LAND[k] for k in LAND if h[k][y] == 0) for y in r.index]; m = l.isin(full); r['injury_crashes_same_area'], r['fatal_same_area'] = n(m), n(m & (s == 'fatal')); print('states in all years', len(full)); years = {NUTS1[k]: int((h[k] > 0).sum()) for k in LAND}
    s = pq.read_table(f'{OUT}data/links/{c}.parquet', columns=['nuts3'])['nuts3'].to_pandas().astype(str).str[:3]; s = s.map(years) if years else pd.Series(d.year.nunique(), index=s.index); print('links', c, 'years', s.value_counts(dropna=False).to_dict()); extend('links', c, pd.DataFrame(dict(crash_years=s.astype('Int8'))), ['crash_years'])
    R.append(r.sort_index().rename_axis('year').reset_index().assign(country=c)); del d, s, i
R = pd.concat(R, ignore_index=True); R = R[['country'] + [k for k in R if k != 'country']]
for k in R.columns[2:]:
    if k != 'states_missing': R[k] = pd.to_numeric(R[k]).astype('Int64')
os.makedirs(OUT + 'compiled', exist_ok=True); R.to_csv(OUT + 'compiled/crashes_per_year.csv', index=False); print(R.to_string())
