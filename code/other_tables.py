# Restrictions, hazardous places, safety measures, pavement surface, detours and traffic counts.
# Usage: python other_tables.py
from common import *
from persons import scrub
import csv; csv.field_size_limit(10**9)
def reg(d, cc):
    d.insert(1, 'country', cc); d.insert(2, 'nuts3', nuts3(pd.to_numeric(d.lon), pd.to_numeric(d.lat), cc)); return d
def number(s):
    # number on a sign from the text of the source: '3,5t' gives 3.5. A number split by its unit ('3t5', '3m80', '3,t,5', '3.,5,t') gives 3.5, 3.8, 3.5, 3.5.
    # Names of symbols and sign codes before the number ('sy-C27 ,2,50', 'C29,2,10') and a unit before it ('t,3,5') are skipped.
    t = s.astype(str).str.replace(r'sy-[A-Za-z0-9-]+', '', regex=True).str.replace(r'^[\s,+]*C\d+_?', '', regex=True).str.replace(r'^[\s,+]+', '', regex=True).str.replace(r'^(?:TON|ton|t|T)\s*,\s*(?=\d)', '', regex=True)
    a = t.str.extract(r'^(\d+)(?:[mMtT]|\s*,\s*(?:TON|ton|[tTmM])\s*,\s*|\.\s*[tTmM]?\s*,\s*)(\d{1,2})(?![\d.])')
    v = t.str.replace(',', '.', regex=False).str.extract(r'(\d+(?:\.\d+)?)')[0]; return pd.to_numeric((a[0] + '.' + a[1]).where(a[0].notna(), v), errors='coerce')
# 1. Signs that limit mass, axle load, height, width or length ---------------------------------------------------
RNG = {'total mass': (0.5, 60), 'axle load': (0.5, 20), 'height': (1.5, 7), 'width': (1.5, 7), 'length': (3, 30)}      # tonnes and metres; values outside are in another unit or misread
def plaus(d): lo = d.limit.map(lambda k: RNG.get(k, (np.nan, np.nan))[0]); hi = d.limit.map(lambda k: RNG.get(k, (np.nan, np.nan))[1]); return np.where(d.value.isna() | lo.isna(), None, np.where((d.value >= lo) & (d.value <= hi), 'yes', 'no'))
q = pd.read_csv(NEW + 'be_awv_flanders/Verkeersborden_C21_C23_C24_C25_C27_C29.csv', dtype=str)
p = shapely.from_wkt(q.geometry); lon, lat = to_wgs(shapely.get_x(p), shapely.get_y(p), L72)
KB = {'C21': ('total mass', 't'), 'C23': ('goods vehicles prohibited', None), 'C25': ('length', 'm'), 'C27': ('width', 'm'), 'C29': ('height', 'm')}
dt_ = pd.to_datetime(q.datum_plaatsing, format='%d/%m/%Y', errors='coerce')
d = pd.DataFrame(dict(sign_id='BE-' + q.UUID, limit=q.bordcode.map(lambda k: KB[k][0]), value=number(q.parameters), unit=q.bordcode.map(lambda k: KB[k][1]), text=q.parameters, sign_code=q.bordcode, manager=q.beheerder, placed=dt_.where((dt_.dt.year > 1950) & (dt_ <= pd.Timestamp.now())).dt.strftime('%Y-%m-%d'), source_id='awv_signs', lon=lon, lat=lat))
d['value_plausible'] = plaus(d); d = d.drop_duplicates(); n_ = d.groupby('sign_id').cumcount(); d['sign_id'] = d.sign_id.where(n_ == 0, d.sign_id + '-' + (n_ + 1).astype(str)); print('signs', len(d))      # the server gives some signs twice; a second, different plate gets a number
save(reg(d, 'BE'), 'limit_signs', 'BE'); print(d.limit.value_counts().to_dict())
q = pd.read_csv(NEW + 'nl_ndw/nl_signs_weight_height_width_length.csv', dtype=str)
KN = {'C17': ('length', 'm'), 'C18': ('width', 'm'), 'C19': ('height', 'm'), 'C20': ('axle load', 't'), 'C21': ('total mass', 't')}
q = q[(q.status == 'PLACED') & q.removedOn.isna()]
d = pd.DataFrame(dict(sign_id='NL-' + q.id, limit=q.rvvCode.map(lambda k: KN[k][0]), value=number(q.blackCode), unit=q.rvvCode.map(lambda k: KN[k][1]), text=(q.blackCode.fillna('') + np.where(q.textSigns.notna(), ' | ' + q.textSigns.fillna(''), '')).replace('', np.nan), sign_code=q.rvvCode, manager=q.countyName, placed=q.firstSeenOn, source_id='ndw_signs', lon=pd.to_numeric(q.longitude), lat=pd.to_numeric(q.latitude)))
d['value_plausible'] = plaus(d); d['last_seen'] = q.lastSeenOn; d['street'] = q.roadName; d['segment_id'] = 'NL-' + q.roadSectionId; d['direction_deg'] = pd.to_numeric(q.bearing).astype('Int16')      # the bearing is the direction of travel: signs that announce a limit point towards the sign with that limit
save(reg(d, 'NL'), 'limit_signs', 'NL'); print(d.limit.value_counts().to_dict())
# 2. Dangerous points of Flanders, lists of 2018 to 2025 ---------------------------------------------------------
m = json.load(open(NEW + 'be_mow/be_mow_points_bridges_2026-12-22.json'))['layers']; R = []
for k, v in m.items():
    y = re.search(r'gevaarlijke_punten_(\d\d)$', k); z = re.search(r't_(bff|nobff)_gevaarlijkepunten_(\d{4})', k)
    for i, x in enumerate(v):
        if not (y or z) or not x['g']: continue
        c = shapely.geometry.shape(x['g']).representative_point(); a = x['p']
        R.append((f"BE-G{'20' + y[1] if y else z[2]}{'' if y else z[1]}-{i + 1}", int('20' + y[1]) if y else int(z[2]), 'all road users' if y else 'cyclists, ' + ('on' if z[1] == 'bff' else 'outside') + ' the regional cycle network', a.get('gemeente'), a.get('beschrijving') or a.get('straatnamen'), a.get('prioriteit'), a.get('gevaarlijk_punt_slachtoffer'), a.get('gevaarlijk_punt_kwetsbare_weggebruiker'), c.x, c.y))
q = pd.DataFrame(R, columns='point_id list_year list municipality description priority by_casualties by_vulnerable_users x y'.split()); q['lon'], q['lat'] = to_wgs(q.x, q.y, L72); q['source_id'] = 'mow_dangerous_points'
for k in ('by_casualties', 'by_vulnerable_users'): q[k] = q[k].map({True: 'yes', False: 'no'})
q['priority'] = pd.to_numeric(q.priority, errors='coerce'); save(reg(q.drop(columns=['x', 'y']), 'BE'), 'dangerous_points', 'BE'); print(q.list_year.value_counts().sort_index().to_dict())
# 3. Small safety measures of Flanders ---------------------------------------------------------------------------
L = []
for f, t in (('dynamische_lijst_gevaarlijke_punten', 'dangerous point'), ('schoolroutes', 'school route')):
    q = pd.read_csv(NEW + f'be_awv_flanders/KleineVerkeersveiligheidsingrepen_{f}.csv', dtype=str); g = shapely.from_wkt(q.geometry); c = shapely.centroid(g); c = np.where(shapely.distance(g, c) > 100, shapely.get_point(shapely.shortest_line(g, c), 0), c); lon, lat = to_wgs(shapely.get_x(c), shapely.get_y(c), L72)
    L.append(pd.DataFrame(dict(measure_id='BE-' + q.Ingreepnummer, programme=t, status=q.Status.map({'Beëindigd': 'finished', 'Binnenkort': 'soon'}), list_years=q.Jaartal_dynamische_lijst, measures_nl=q['Ingreep_categorieën'], source_id='awv_small_measures', lon=lon, lat=lat)))
d = pd.concat(L).drop_duplicates('measure_id'); save(reg(d.reset_index(drop=True), 'BE'), 'safety_measures', 'BE')
# 4. Surface layer of roads --------------------------------------------------------------------------------------
j = json.load(open(NEW + 'nl_rws/nl_rws_deklaag_surface_layer_2026-12-22.json')); q = pd.DataFrame(j['rows'], columns=j['cols']); q = q[q.datum_vervallen.fillna('9999').str[:4] == '9999']
# The source has no list of its codes. Read are only codes that spell out a name which the files of Zuid-Holland and Utrecht write in full (AC surf, STAB, emulsieasfaltbeton, dunne geluidsreducerende deklaag, combinatiedeklaag, ZSA, betonstraatstenen) and DIV-BI (bituminous, various). The others (TV, GS, DIV-BE, CGV, SKS, BBN, OGV, DAD, CEG ...) keep an empty surface and their code
RC = {'DIV-BI': 'asphalt', 'STAB': 'asphalt', 'GAB': 'asphalt', 'EAB': 'asphalt', 'DGD': 'thin surface layer', 'COMBID': 'thin surface layer', 'ZSA': 'thin surface layer', 'BSS': 'block or stone paving'}
def cls(t):
    t = str(t)
    if t in RC or t.startswith(('ACSURF', 'ACBIND', 'ACBASE')): return RC.get(t, 'asphalt concrete (AC)')
    return 'porous asphalt (ZOAB)' if 'ZOAB' in t or 'ZOEAB' in t else 'stone mastic asphalt (SMA)' if t.startswith('SMA') else 'dense asphalt concrete (DAB)' if t.startswith('DAB') else 'open asphalt concrete (OAB)' if t.startswith('OAB') else 'cement concrete (CEBE)' if t.startswith('CEBE') else None
y = pd.to_numeric(q.datumaanleg.str[:4], errors='coerce'); lon, lat = to_wgs(q.x, q.y, RD)
d = pd.DataFrame(dict(surface_id='NL-' + q.fid.astype(str), surface=q.type.map(cls), source_code=q.type.where(~q.type.astype(str).str.startswith('-')), laid=q.datumaanleg.where((y >= 1950) & (y <= 2026)), on_structure=q.opkunstwerk.map({0: 'no', 1: 'yes', '0': 'no', '1': 'yes'}), area_m2=pd.to_numeric(q.area_m2), manager=q.beheerder, source_id='rws_surface_layer', lon=lon, lat=lat)).reset_index(drop=True)
SC = 'surface_id country nuts3 surface source_code laid road length_m manager source_id lon lat on_structure area_m2 road_part record_date laid_precision'.split()      # one order of the fields for both countries
d['laid_precision'] = np.where(d.laid.isna(), None, np.where(d.laid.str[5:] == '01-01', 'year', 'day')); d = reg(d, 'NL').reindex(columns=SC)      # one date in six is 1 January: only the year is known
save(d, 'pavement_surface', 'NL'); print(d.surface.value_counts(dropna=False).to_dict(), 'laid known', int(d.laid.notna().sum()), d.laid.str[:4].value_counts().sort_index().tail(12).to_dict())
q = gpd.read_file('/vsizip/' + RAW + 'pavement_limburg/raw/Toplagen.zip', engine='pyogrio'); g = shapely.force_2d(np.asarray(q.geometry)); ln = shapely.length(g); p = shapely.line_interpolate_point(shapely.line_merge(g), .5, normalized=True)
p = np.where(shapely.is_empty(p) | shapely.is_missing(p), shapely.centroid(g), p); lon, lat = to_wgs(shapely.get_x(p), shapely.get_y(p), L72); H = {'Asfalt': 'asphalt', 'Beton': 'concrete', 'Bestrating': 'block or stone paving', 'Dunne Toplaag': 'thin surface layer', 'Ongebonden': 'unbound', 'Onbekende en andere': None}
b, made, seen = (pd.to_datetime(q[k], format='%d/%m/%Y', errors='coerce') for k in ('Begindatum', 'Creatiedat', 'Opnamedatu'))
b = b.where((b.dt.year > 1950) & ((made - b).dt.days > 31) & (b != seen))      # Begindatum is the day of entry, of a survey or of a change in all rows but 47: a laying date must be older than the record by more than a month and not be the day of the survey
d = pd.DataFrame(dict(surface_id=['BE-T%05d' % (i + 1) for i in range(len(q))], surface=q.Hoofdverha.map(H), source_code=q.Subverhard.where(~q.Subverhard.fillna('--').str.startswith('--')), laid=b.dt.strftime('%Y-%m-%d'), road=q.Ident8.str[:5], length_m=np.round(ln, 0), manager=q.Gebied, source_id='awv_surface_layer_2019', lon=lon, lat=lat, record_date=made.dt.strftime('%Y-%m-%d'), laid_precision=np.where(b.notna(), 'day', None)))
save(reg(d[np.isfinite(d.lon)].reset_index(drop=True), 'BE').reindex(columns=SC), 'pavement_surface', 'BE'); print('laid known', int(d.laid.notna().sum()))
# 5. Detours of Flanders -----------------------------------------------------------------------------------------
T = __import__('pyproj').Transformer.from_crs(L72, WGS, always_xy=True)
def wkt84(g, tol=8):
    g = shapely.simplify(g, tol); return shapely.to_wkt(shapely.transform(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])).round(5)), rounding_precision=5)
U = {'ALLE_WEGGEBRUIKERS': 'all road users', 'FIETSERS': 'cyclists', 'VOETGANGERS': 'pedestrians', 'GEMOTORISEERD_VERKEER_MINDER_DAN_3500kg': 'motor vehicles under 3.5 t', 'GEMOTORISEERD_VERKEER_MEER_DAN_3500kg': 'motor vehicles over 3.5 t', 'GEMOTORISEERD_VERKEER_MEER_DAN_7500kg': 'motor vehicles over 7.5 t'}
q = gpd.read_file('/vsizip/' + RAW + 'pavement_limburg/raw/Werf_Lokale_omleidingen.zip', engine='pyogrio').to_crs(L72); q = q[q.geometry.notna() & ~q.geometry.is_empty].reset_index(drop=True); g = shapely.force_2d(np.asarray(q.geometry)); c = shapely.centroid(g); lon, lat = to_wgs(shapely.get_x(c), shapely.get_y(c), L72)
# Inname_ID is the key of the AWV record for whose period the line was drawn. It leads to the row of works with the same site, road, period and status (works.py), or to a cancelled record, which is not in works
W = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, usecols=['FID', 'Werf_ID', 'Ident8', 'Inname_van_datum', 'Inname_tot_datum', 'Status']) for f in sorted(glob.glob(NEW + 'be_awv_flanders/Werf_Innames_part*.csv'))]); W['k'] = W.FID.str.split('.').str[-1]; W = W.set_index('k').loc[q.Inname_ID.astype(str)].reset_index(drop=True)
w = pd.read_parquet(OUT + 'data/works/BE.parquet', columns=['work_id', 'site_key', 'road', 'start', 'end', 'status_source'], filters=[('source_id', '==', 'awv_works')]).fillna(''); w = w.set_index(['site_key', 'road', 'start', 'end', 'status_source']).work_id; assert w.index.is_unique
wid = pd.Series([w.get(k) for k in zip('AWV-' + W.Werf_ID, W.Ident8.str.upper().str[:5].replace(NEW_ROADS), W.Inname_van_datum.str[:16].str.replace('T', ' '), W.Inname_tot_datum.str[:16].str.replace('T', ' '), W.Status)]); off = W.Status.eq('Geannuleerd'); assert (wid.isna() == off).all()
a = pd.DataFrame(dict(detour_id=['BE-D%05d' % (i + 1) for i in range(len(q))], kind='detour of a works site', site_key='AWV-' + q.Werf_ID.astype(str).str.split('.').str[0], road_users=q.Type_wegge.map(lambda s: '; '.join(U.get(x, x) for x in s.split(',')) if isinstance(s, str) and s.strip() else None), length_m=np.round(shapely.length(g), 0), source_id='awv_local_detours', lon=lon, lat=lat, wkt=[wkt84(x) for x in g], work_id=wid, works_cancelled=np.where(off, 'yes', 'no')))
q = pd.read_csv(NEW + 'be_awv_flanders/Standaardomleidingen.csv', dtype=str); q['g'] = shapely.from_wkt(q.geometry); R = []; one = lambda s: next(iter(s.dropna()), None)      # the parts of a route repeat its fields
for (k, l, r), v in q.groupby(['Code', 'Letter', 'Route'], dropna=False, sort=False):
    u = shapely.line_merge(shapely.union_all(v.g.values)); c = shapely.centroid(u); R.append((f'BE-R{k}-{l}-{len(R)}', 'standard detour route of a motorway', None, None, None if pd.isna(v.Van.iloc[0]) and pd.isna(v.Naar.iloc[0]) else f"{r}: {v.Van.fillna('unknown').iloc[0]} to {v.Naar.fillna('unknown').iloc[0]}", round(u.length), 'awv_standard_detours', c.x, c.y, wkt84(u, 15), r if isinstance(r, str) else None, l if isinstance(l, str) else None, '; '.join(v.Via.dropna().unique()) or None, 'no' if v.Opmerkingen.fillna('').str.contains('NIET uitgerust met borden').any() else None, one(v.URL_Verkeerscentrum), scrub(one(v.Opmerkingen))))
b = pd.DataFrame(R, columns='detour_id kind site_key road_users route length_m source_id x y wkt route_code sign_letter via signed map_address remark_nl'.split()); b['lon'], b['lat'] = to_wgs(b.x, b.y, L72)
d = pd.concat([a, b.drop(columns=['x', 'y'])], ignore_index=True)[['detour_id', 'kind', 'site_key', 'route', 'road_users', 'length_m', 'source_id', 'lon', 'lat', 'wkt', 'work_id', 'works_cancelled', 'route_code', 'sign_letter', 'via', 'signed', 'map_address', 'remark_nl']]; save(reg(d, 'BE'), 'detours', 'BE'); print(d.kind.value_counts().to_dict())
