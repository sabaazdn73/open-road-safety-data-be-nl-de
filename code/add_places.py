# One key per place for the dangerous points of the yearly lists, the mark of the lists for cyclists, and the measures in English with the place to which they belong.
# Reads the tables dangerous_points and safety_measures, adds the fields behind the others and writes them again; it can run twice. Usage: python add_places.py (after other_tables.py and add_points.py)
from common import *
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
T = Transformer.from_crs(WGS, L72, always_xy=True); xy = lambda d: shapely.points(*T.transform(d.lon.astype(float).values, d.lat.astype(float).values))
p = pd.read_parquet(OUT + 'data/dangerous_points/BE.parquet', columns=['point_id', 'list', 'list_year', 'lon', 'lat']); g = xy(p); al = np.flatnonzero(p.list.astype(str).eq('all road users')); y = p.list_year.values
# Points of the lists for all road users that lie within 25 m of each other in different years are one place. Its key is that of its first point
a, b = shapely.STRtree(g[al]).query(g[al], predicate='dwithin', distance=25); k = y[al[a]] != y[al[b]]; lab = connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), shape=(len(al), len(al))), directed=False)[1]
q = p.iloc[al].assign(lab=lab, n=lambda d: d.point_id.str.extract(r'-(\d+)$')[0].astype(int)).sort_values(['list_year', 'n']); key = q.groupby('lab').point_id.first(); n = pd.DataFrame(index=p.index, columns=['place_key', 'on_dynamic_list'], dtype=object); n.loc[al, 'place_key'] = key.reindex(lab).values; assert not n.loc[al].assign(y=y[al]).duplicated(['place_key', 'y']).any()
D = {}                                                                 # lists for cyclists: the source says whether the point is on the list for all road users too
for t, v in json.load(open(NEW + 'be_mow/be_mow_points_bridges_2026-12-22.json'))['layers'].items():
    z = re.search(r't_(bff|nobff)_gevaarlijkepunten_(\d{4})', t)
    if z: D.update({f'BE-G{z[2]}{z[1]}-{i + 1}': {'JA': 'yes', 'NEEN': 'no'}.get(x['p'].get('dynamische_lijst')) for i, x in enumerate(v)})
n['on_dynamic_list'] = p.point_id.map(D).astype(object).where(p.point_id.isin(D), None); c = np.flatnonzero(n.on_dynamic_list.eq('yes'))
for i in c:                                                            # their place is that of the nearest point of the same year within 100 m
    j = al[y[al] == y[i]]; d = shapely.distance(g[i], g[j]); n.loc[i, 'place_key'] = n.place_key[j[d.argmin()]] if d.min() <= 100 else None
extend('dangerous_points', 'BE', n, ['place_key', 'on_dynamic_list']); print('places', n.place_key[al].nunique(), 'on all lists', int((n.loc[al].groupby('place_key').size() == len(set(y[al]))).sum()))
# Measures: the terms of the agency in English, and the nearest point within 50 m of a list year that the measure names
EN = {'Horizontale signalisatie': 'road markings', 'VRI (plaatsen/aanpassen)': 'traffic lights (new or changed)', 'Infrastructuurwerken (weg)': 'road works', 'Oversteekvoorzieningen': 'crossing facilities', 'Punctuele verlichting (VVOP/VFOP)': 'lighting of a crossing', 'Verticale signalisatie/bebakening': 'traffic signs or beacons', 'Fietsinfrastructuur: aanliggend (aanleg/vernieuwing)': 'cycle path beside the carriageway (new or renewed)', 'Fietsinfrastructuur: vrijliggend (aanleg/vernieuwing)': 'separate cycle path (new or renewed)', 'Snelheidsregime': 'speed limit', 'Structureel onderhoud': 'structural maintenance', 'Halteinfrastructuur: toegankelijk': 'accessible public transport stop', 'Halteinfrastructuur: niet-toegankelijk': 'public transport stop, not accessible', 'Circulatiemaatregelen': 'traffic circulation', 'Handhaving (TC, SNC, RLC...)': 'enforcement (section control, speed or red light camera)', 'Verbeteren zichtbaarheid': 'better visibility', 'Straatmeubilair (omegabeugels, paaltjes...)': 'street furniture (barriers, bollards)', 'Openbare verlichting': 'street lighting', 'Afschermende constructies': 'safety barriers', 'Hoppinzuil': 'mobility hub sign', 'Voorrangsregeling': 'priority rule', 'Kunstwerk (brug, tunnel)': 'structure (bridge or tunnel)', 'Fietsenstalling': 'bicycle parking', 'Onbekend': 'unknown'}
s = pd.read_parquet(OUT + 'data/safety_measures/BE.parquet', columns=['measures_nl', 'list_years', 'lon', 'lat']); R = re.compile('|'.join(sorted(map(re.escape, EN), key=lambda v: -len(v)))); rest = s.measures_nl.map(lambda v: R.sub('', v).strip(' ,')); print('terms without a translation', rest[rest != ''].value_counts().to_dict())
m = pd.DataFrame(dict(measures=s.measures_nl.map(lambda v: '; '.join(EN[z] for z in R.findall(v)) or None)), index=s.index); h = xy(s); K, E = [], []
for i, v in enumerate(s.list_years):
    j = al[np.isin(y[al], [int(z) for z in re.findall(r'\d{4}', v)])] if isinstance(v, str) else []; d = shapely.distance(h[i], g[j]) if len(j) else np.array([np.inf]); u = d.min() <= 50; K.append(n.place_key[j[d.argmin()]] if u else None); E.append(round(float(d.min()), 1) if u else np.nan)
m['place_key'] = K; m['place_distance_m'] = E; extend('safety_measures', 'BE', m, ['measures', 'place_key', 'place_distance_m'])
