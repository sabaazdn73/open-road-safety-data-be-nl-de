# Records of the sources of version 1.4.0 that fit tables that exist already: limit signs and crash concentration zones of Brussels, surface layers of the provinces of Zuid-Holland and Utrecht.
# Reads the tables, takes out the rows of these sources if they are there, and adds them again. Usage: python add_points.py (after other_tables.py, or on the published files)
from common import *
ADD = RAW + 'added_2026_12/'
def put(table, cc, d, new):
    p = f'{OUT}data/{table}/{cc}.parquet'; o = pd.read_parquet(p); o = o[~o.source_id.astype(str).isin(new)]; o = o.astype({k: object for k in o if str(o[k].dtype) == 'category'}); d = d[np.isfinite(d.lon)].copy(); d['country'] = cc; d['nuts3'] = nuts3(d.lon, d.lat, cc)
    x = pd.concat([o, d.reindex(columns=list(o.columns) + [k for k in d if k not in o])], ignore_index=True); assert x[x.columns[0]].is_unique, table; print(table, cc, 'before', len(o), 'added', len(d)); save(x, table, cc)
def txt(s): s = s.astype(object).where(s.notna(), None); return s.map(lambda v: v if v is None or str(v).strip() else None)
# 1. Signs of the regional roads of Brussels. The number stands in the code of the sign (C21-3t5 is 3.5 t). The text layer of the source leaves out small digits, so a code without a number, or a text whose first number differs from the code, gives no value
q = pd.read_csv(ADD + 'traffic_signs.csv', low_memory=False); q['c'] = q.code.astype(str).str.strip(); q = q[q.c.str.match(r'^C2[13579]')].reset_index(drop=True); KB = {'C21': ('total mass', 't'), 'C23': ('goods vehicles prohibited', None), 'C25': ('length', 'm'), 'C27': ('width', 'm'), 'C29': ('height', 'm')}
k = q.c.str[:3]; a = q.c.str.extract(r'^C\d\d-(\d+)[tm](\d*)'); v = pd.to_numeric(a[0] + '.' + a[1].fillna('').where(a[1].fillna('') != '', '0'), errors='coerce'); t = pd.to_numeric(q.teksten.astype(str).str.extract(r'(?:C\d\d\|)?(\d+)')[0], errors='coerce'); v = v.where(t.isna() | (t == np.floor(v)))
full = q.teksten.astype(str).str.extract(r'^(?:C\d\d\|)?(\d+)\|(\d\d)\|'); w = pd.to_numeric(full[0] + '.' + full[1], errors='coerce'); one = pd.to_numeric(q.teksten.astype(str).str.extract(r'^(\d+) ?m\|')[0], errors='coerce'); v = v.where(v.notna(), w.where(k.isin(['C27', 'C29']), one.where(k == 'C25'))); v = v.mask(k.isin(['C27', 'C29']) & a[0].notna() & t.notna() & (t != pd.to_numeric(a[0], errors='coerce')))      # no value where the code and the text of a sign contradict each other
RNG = {'total mass': (0.5, 60), 'height': (1.5, 7), 'width': (1.5, 7), 'length': (3, 30)}; lim = k.map(lambda x: KB[x][0]); lo, hi = lim.map(lambda x: RNG.get(x, (np.nan, np.nan))[0]), lim.map(lambda x: RNG.get(x, (np.nan, np.nan))[1])
p = shapely.from_wkt(q.geom); lon, lat = to_wgs(shapely.get_x(p), shapely.get_y(p), L72)
d = pd.DataFrame(dict(sign_id='BE-BXL' + q.gid.astype(str), limit=lim, value=v, unit=k.map(lambda x: KB[x][1]), text=txt((q.c + ' | ' + q.teksten.fillna('')).str.replace(r'\s+', ' ', regex=True).str.strip()), sign_code=k, manager='Brussels Mobility', placed=None, source_id='brussels_signs', lon=lon, lat=lat, value_plausible=np.where(v.isna() | lo.isna(), None, np.where((v >= lo) & (v <= hi), 'yes', 'no'))))
print(d.groupby('limit').value.agg(['size', 'count']).to_dict()); put('limit_signs', 'BE', d, {'brussels_signs'})
# 2. Crash concentration zones of Brussels (ZACA), list of 2020 and 2021 and list of 2022 and 2023
L = []
for f, y, crs in (('zaca_2020_2021', 2021, L72), ('zaca_2024', 2023, 'EPSG:3812')):
    q = pd.read_csv(ADD + f + '.csv'); g = shapely.representative_point(shapely.from_wkt(q.geom)) if hasattr(shapely, 'representative_point') else shapely.point_on_surface(shapely.from_wkt(q.geom)); lon, lat = to_wgs(shapely.get_x(g), shapely.get_y(g), crs)
    L.append(pd.DataFrame(dict(point_id=[f'BE-Z{y}-{i + 1}' for i in range(len(q))], list_year=y, list='crash concentration zones of Brussels, crashes of ' + ('2020 and 2021' if y == 2021 else '2022 and 2023'), municipality=None, description=q.short_name_nl.fillna('') + ' / ' + q.short_name_fr.fillna(''), lon=lon, lat=lat, source_id='brussels_zaca')))
put('dangerous_points', 'BE', pd.concat(L, ignore_index=True), {'brussels_zaca'})
# 3. Surface layers of provincial roads. road_part names the part of the road that the area belongs to
def cls(s):
    t = str(s).lower().replace('asf. ', '')
    if s != s or t in ('', 'nan', 'zonnepanelen', 'molgoot'): return None
    if 'grindasfalt' in t or 'met klinker print' in t: return 'asphalt'      # an asphalt with gravel and an asphalt with a pattern, no gravel and no bricks
    if 'print in beton' in t: return 'cement concrete (CEBE)'      # poured concrete with a pattern of bricks
    if 'zoab' in t or 'zoeab' in t or re.match(r'pa ?\d', t): return 'porous asphalt (ZOAB)'
    if re.match('open asfaltbeton', t): return 'open asphalt concrete (OAB)'
    if t.startswith('sma') or 'sma-nl' in t: return 'stone mastic asphalt (SMA)'
    if 'dicht asfaltbeton' in t: return 'dense asphalt concrete (DAB)'
    if re.match(r'ac ?\d', t): return 'asphalt concrete (AC)'
    if re.search(r'dunne|micro|deciville|zsa|nobelpave|redufalt|bruitville|konwe|topfalt|dubofalt|sealpave|combinatie|geluidsred', t): return 'thin surface layer'
    if 'cementbeton' in t: return 'cement concrete (CEBE)'
    if re.search(r'klinker|tegel|straatsten|element|basalton|kl \w+formaat|keien|sierbestrating|perron|grasbeton|giro|bermverharding|vloerplaat|drainsteen|30x30', t): return 'block or stone paving'
    if re.search(r'zand|grind|puin|gravel|schelpen', t): return 'unbound'
    if re.search(r'asfalt|bitum|rubberpave|oppervlak|asphalt', t) or str(s).startswith('asf.'): return 'asphalt'
    return None
PT = [('hoofdrijbaan', 'carriageway'), ('rijstrookscheiding', 'median or traffic island'), ('rijstrook', 'carriageway'), ('kruispunt', 'junction'), ('rotonde', 'roundabout'), ('verkeersplein', 'junction'), ('verkeersplateau', 'junction'), ('parallelweg', 'parallel road'), ('zijweg', 'side road'), ('lokale weg', 'local road'), ('fietspad', 'cycle path'), ('fietsstrook', 'cycle lane'), ('voetpad', 'footpath'), ('trottoir', 'footpath'), ('uitrit', 'access'), ('oprit', 'slip road'), ('bus', 'bus lane or bus stop'), ('bermverh', 'paved verge'), ('berm verhard', 'paved verge'), ('rammelstrook', 'rumble strip'), ('geleider', 'median or traffic island'), ('middeneiland', 'median or traffic island'), ('vluchtstrook', 'hard shoulder'), ('pechhaven', 'lay-by'), ('parkeer', 'parking'), ('drempel', 'speed hump')]
part = lambda s: next((b for a, b in PT if a in str(s).lower()), 'other')
q = pd.read_csv(ADD + 'ABS_W_VERHARDING.csv'); g = shapely.from_wkt(q.SHAPE); c = shapely.centroid(g); lon, lat = to_wgs(shapely.get_x(c), shapely.get_y(c), RD); y = pd.to_numeric(q.Aanlegjaar, errors='coerce')
A = pd.DataFrame(dict(surface_id='NL-ZH' + q.FID.str.split('.').str[-1], surface=q.Deklaag.map(cls), source_code=txt(q.Deklaag), laid=y.where((y >= 1950) & (y <= 2026)).map(lambda v: None if v != v else str(int(v))), road=q.Traject, road_part=q.Onderdeeltype.map(part), manager='Provincie Zuid-Holland', source_id='zuid_holland_surface', lon=lon, lat=lat, area_m2=pd.to_numeric(q.Oppervlakte, errors='coerce')))
under = q.Deklaag.str.contains(r'\b(?:bind|base)\b|STAB|asf\. EME', na=False); same = pd.Series(shapely.to_wkb(shapely.normalize(g)), index=q.index); out_ = under & (~under).groupby(same).transform('any'); print('binder and base courses under a listed surface layer, left out', int(out_.sum())); A = A[~out_.values]
q = pd.read_csv(ADD + 'Assetdata_Verhardingen.csv'); s_ = [k for k in q if q[k].astype(str).str.match(r'^(MULTI)?(POLYGON|LINESTRING|POINT)').any()][0]; g = shapely.from_wkt(q[s_]); c = shapely.centroid(g); lon, lat = to_wgs(shapely.get_x(c), shapely.get_y(c), RD); n = q.OMSCHRIJVING.str.split(';')
B = pd.DataFrame(dict(surface_id='NL-UT' + q.OBJECTID.astype(str), surface=q.VERHARDINGSOORT.map(cls), source_code=txt(q.VERHARDINGSOORT), road_part=n.str[0].map(part).where(q.OMSCHRIJVING.notna(), q.VERHARDINGSOORT.str.startswith('Bermverharding', na=False).map({True: 'paved verge', False: None})), manager='Provincie Utrecht', source_id='utrecht_surface', lon=lon, lat=lat, area_m2=np.round(shapely.area(g), 1))); B['area_m2'] = B.area_m2.where(B.area_m2 > 0)
d = pd.concat([A, B], ignore_index=True); d['laid_precision'] = np.where(d.laid.notna(), 'year', None); print(d.groupby('source_id').surface.value_counts(dropna=False).to_dict()); print(d.road_part.value_counts().to_dict(), 'year known', int(d.laid.notna().sum())); put('pavement_surface', 'NL', d, {'zuid_holland_surface', 'utrecht_surface'})
