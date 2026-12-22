# Regions above NUTS 3: provinces and government regions (NUTS 2), regions and states (NUTS 1) and the countries, with the totals of their NUTS 3 regions.
# Adds the codes and names of the upper levels to data/regions.csv and writes data/region_groups.csv. Needs pandas only.
# Names: Eurostat GISCO, table NUTS_AT_2024.csv, in the raw folder as boundaries/NUTS_AT_2024.csv.
# The column search_words holds English and other common names. They help to find a region and are not official names.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)).rstrip('/') + '/'; RAW = os.environ.get('RAW', OUT + 'raw').rstrip('/') + '/'
WORDS = dict(BE='Belgium', NL='Netherlands; Holland', DE='Germany', BE1='Brussels; Brussel; Bruxelles', BE2='Flanders; Vlaanderen; Flandre', BE3='Wallonia; Wallonie; Wallonië', BE21='Antwerp', BE23='East Flanders', BE24='Flemish Brabant', BE25='West Flanders', BE31='Walloon Brabant',
             NL32='North Holland', NL36='South Holland', NL41='North Brabant', DE2='Bavaria', DE7='Hesse', DE8='Mecklenburg-Western Pomerania', DE9='Lower Saxony', DEA='North Rhine-Westphalia; NRW', DEB='Rhineland-Palatinate', DED='Saxony', DEE='Saxony-Anhalt', DEG='Thuringia', DEA2='Cologne')
n = pd.read_csv(RAW + 'boundaries/NUTS_AT_2024.csv', dtype=str).set_index('NUTS_ID').NAME_LATN
r = pd.read_csv(OUT + 'data/regions.csv'); r = r.drop(columns=[c for c in ('nuts2', 'nuts2_name', 'nuts1', 'nuts1_name') if c in r.columns])
assert (r.region.values == n.reindex(r.nuts3).values).all(), 'the names in regions.csv differ from the table of Eurostat'
at = r.columns.get_loc('region') + 1
for j, (k, c) in enumerate(((4, 'nuts2'), (3, 'nuts1'))): r.insert(at + 2 * j, c, r.nuts3.str[:k]); r.insert(at + 2 * j + 1, c + '_name', n.reindex(r[c]).values)
r.to_csv(OUT + 'data/regions.csv', index=False)
num = list(r.columns[r.columns.get_loc('bridges'):]); G = []
for level, k in ((0, 2), (1, 3), (2, 4)):
    for code, q in r.groupby(r.nuts3.str[:k]):
        G.append(dict(code=code, level=level, country=code[:2], name=n[code], part_of=code[:-1] if level else '', search_words=WORDS.get(code, ''), nuts3_regions=len(q), lon_min=q.lon_min.min(), lat_min=q.lat_min.min(), lon_max=q.lon_max.max(), lat_max=q.lat_max.max(), area_km2=q.area_km2.sum(),
                      **{c: int(q[c].min() if c == 'crash_first_year' else q[c].sum()) for c in num}))
g = pd.DataFrame(G).sort_values('code'); g.to_csv(OUT + 'data/region_groups.csv', index=False)
print(len(r), 'NUTS 3 regions;', g.level.value_counts().sort_index().to_dict(), 'groups by level'); print(g[g.level == 0][['code', 'name', 'nuts3_regions', 'bridge_clusters', 'crashes_injury', 'works']].to_string(index=False))
