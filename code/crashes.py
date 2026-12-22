# Road crashes with injured or killed persons (BE, DE) and all registered crashes (NL), one schema.
# Usage: python crashes.py BE|NL|DE
from common import *
cc = sys.argv[1]
COLS = ['crash_id', 'country', 'nuts3', 'municipality_code', 'municipality', 'year', 'month', 'weekday', 'hour', 'severity', 'pedestrian', 'bicycle', 'motorcycle_moped', 'car', 'goods_vehicle',
        'junction', 'collision', 'light', 'surface', 'pavement', 'weather', 'built_up', 'road_type', 'speed_limit', 'on_bridge', 'in_tunnel', 'road_works', 'temporary_closure', 'location_level', 'road', 'road_manager_kind', 'lon', 'lat']

def small(q):
    for k in q.columns:
        if q[k].dtype == object and k != 'crash_id': q[k] = q[k].astype('category')
    return q

if cc == 'BE':
    en = json.load(open(RAW + 'map/detail/crashes.json'))['en']
    use = ['DT_YEAR_COLLISION', 'DT_MONTH_COLLISION', 'DT_TIME', 'CD_DAY_OF_WEEK', 'CD_NIS', 'TX_MUNTY_COLLISION_FR', 'TX_MUNTY_COLLISION_NL', 'TX_RGN_COLLISION_NL', 'MS_X_COORD', 'MS_Y_COORD', 'CD_CROSSWAY', 'CD_WEATHER', 'CD_ROAD_CONDITION',
           'CD_BUILD_UP_AREA', 'CD_LIGHT_CONDITION', 'CD_ROAD_TYPE', 'CD_CLASS_ACCIDENTS', 'CD_ROAD_USR_TYPE1', 'CD_ROAD_USR_TYPE2', 'CD_COLLISION_TYPE', 'CD_OBSTACLES']
    c = pd.read_csv(RAW + 'statbel_crashes_geolocated/unzipped/opendata_map_2017-2025.txt', sep='|', dtype=str, keep_default_na=False, usecols=use, encoding='utf-8-sig')
    num = lambda s: pd.to_numeric(s.str.replace(',', '.'), errors='coerce')
    x, y = num(c.MS_X_COORD), num(c.MS_Y_COORD); lon, lat = to_wgs(x, y, L72); bad = ~((lon > 2.4) & (lon < 6.5) & (lat > 49.4) & (lat < 51.6)); print('places outside Belgium, taken as unknown', int((bad & np.isfinite(lon)).sum())); lon[bad] = np.nan; lat[bad] = np.nan
    many = lambda col, key: c[col].map({v: '; '.join(en[key].get(t, t) for t in v.split('/')) if v else None for v in c[col].unique()})
    u1, u2 = c.CD_ROAD_USR_TYPE1, c.CD_ROAD_USR_TYPE2
    has = lambda *k: (u1.isin(k) | u2.isin(k)).astype('int8')
    d = pd.DataFrame(dict(crash_id=['BE%06d' % (i + 1) for i in range(len(c))], municipality_code=c.CD_NIS, municipality=np.where(c.TX_RGN_COLLISION_NL.str.contains('Waals'), c.TX_MUNTY_COLLISION_FR, c.TX_MUNTY_COLLISION_NL),
        year=c.DT_YEAR_COLLISION.astype('int16'), month=c.DT_MONTH_COLLISION.astype('int8'), weekday=c.CD_DAY_OF_WEEK.astype('int8'), hour=pd.to_numeric(c.DT_TIME, errors='coerce').where(lambda v: v <= 23).astype('Int8'),
        severity=c.CD_CLASS_ACCIDENTS.map({'1': 'fatal', '2': 'fatal', '3': 'serious', '4': 'slight'}), pedestrian=has('08'), bicycle=has('03'), motorcycle_moped=has('06', '07'), car=has('09'), goods_vehicle=has('04', '05'),
        junction=c.CD_CROSSWAY.map({'1': 'yes', '2': 'no'}), collision=many('CD_COLLISION_TYPE', 'coll'), light=c.CD_LIGHT_CONDITION.map({'1': 'day', '2': 'twilight', '3': 'dark', '4': 'dark', '5': 'dark'}),
        surface=many('CD_ROAD_CONDITION', 'surface'), weather=many('CD_WEATHER', 'weather'), built_up=c.CD_BUILD_UP_AREA.map({'1': 'yes', '2': 'no'}), road_type=many('CD_ROAD_TYPE', 'road'),
        road_works=c.CD_OBSTACLES.str.split('/').map(lambda v: 1 if '55' in v else 0).astype('int8'), lon=lon, lat=lat))
    d['location_level'] = np.where(np.isfinite(lon), 'coordinates', 'none')
    a = pd.read_csv(RAW + 'map/be_awv_beheersegmenten.csv'); ag = shapely.force_2d(shapely.from_wkt(a.geometry)); rn = a.Ident8.str.upper().str[:5].values      # regional road or motorway within 30 m (Flanders)
    k = np.flatnonzero(np.isfinite(lon)); (i, j), q = shapely.STRtree(ag).query_nearest(shapely.points(x.values[k], y.values[k]), max_distance=30, return_distance=True, all_matches=True)
    z = pd.DataFrame(dict(i=i, r=rn[j], q=q)).sort_values(['i', 'q', 'r']).drop_duplicates('i'); d['road'] = None; d.loc[k[z.i.values], 'road'] = z.r.values; d.loc[k[z.i.values], 'road_manager_kind'] = 'region'
if cc == 'NL':
    z = zipfile.ZipFile(NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); P = '01-01-2026_31-12-2025/'
    use = ['VKL_NUMMER', 'JAAR_VKL', 'AP3_CODE', 'AOL_ID', 'NIVEAUKOP', 'WSE_ID', 'BEBKOM', 'MAXSNELHD', 'WVG_ID', 'WDK_ID', 'LGD_ID', 'WGD_CODE_1', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3', 'FK_VELD5', 'GME_ID', 'GME_NAAM', 'DIENSTCODE', 'WVK_ID']
    pl = pd.read_csv(z.open(P + 'Netwerkgegevens/puntlocaties.txt'), dtype={'FK_VELD5': str}); pl = pl.drop_duplicates('FK_VELD5')
    pl = pl[~pl.FK_VELD5.str.startswith('XXX')].set_index('FK_VELD5')
    kinds = {'pedestrian': {71}, 'bicycle': {64, 66}, 'motorcycle_moped': {31, 61, 62, 63}, 'car': {1}, 'goods_vehicle': {11, 21, 22, 23}}
    sets = {k: [] for k in kinds}
    wv = pd.concat([q for q in pd.read_csv(z.open(P + 'Netwerkgegevens/wegvakken.txt'), usecols=['WVK_ID', 'WVK_BEGDAT', 'WEGBEHSRT', 'WEGNUMMER', 'ROUTELTR'], dtype=str, encoding='latin-1', keep_default_na=False, chunksize=400000)]).sort_values('WVK_BEGDAT').drop_duplicates('WVK_ID', keep='last').set_index('WVK_ID')
    for q in pd.read_csv(z.open(P + 'Ongevallengegevens/partijen.txt'), usecols=['VKL_NUMMER', 'OTE_ID'], encoding='latin-1', chunksize=400000):
        q = q.dropna()
        for k, v in kinds.items(): sets[k].append(q.VKL_NUMMER[q.OTE_ID.isin(v)].astype('int64').values)
    sets = {k: np.unique(np.concatenate(v)) for k, v in sets.items()}
    coll = {'0': 'unknown', '1': 'pedestrian', '2': 'parked vehicle', '3': 'animal', '4': 'fixed object', '5': 'loose object', '6': 'head-on', '7': 'from the side', '8': 'rear-end', '9': 'single vehicle'}
    L = []
    for c in pd.read_csv(z.open(P + 'Ongevallengegevens/ongevallen.txt'), usecols=use, dtype=str, encoding='latin-1', keep_default_na=False, chunksize=150000):
        c = c.reset_index(drop=True); xy = pl.reindex(c.FK_VELD5); lon, lat = to_wgs(xy.X_COORD.values, xy.Y_COORD.values, RD)
        key = c.VKL_NUMMER.astype('int64').values; fl = {k: np.isin(key, v).astype('int8') for k, v in sets.items()}
        rd = wv.reindex(c.WVK_ID); code = lambda k, *cols: c[list(cols)].isin([k]).any(axis=1).astype('int8')
        L.append(small(pd.DataFrame(dict(crash_id='NL' + c.VKL_NUMMER, municipality_code='GM' + c.GME_ID.str.zfill(4), municipality=c.GME_NAAM, year=c.JAAR_VKL.astype('int16'), severity=c.AP3_CODE.map({'DOD': 'fatal', 'LET': 'injury, severity not published', 'UMS': 'damage only'}), **fl,
            junction=c.WSE_ID.map({'1': 'no', '2': 'no', '3': 'yes', '4': 'yes', '5': 'yes', '6': 'no', '7': 'no', '8': 'no'}), collision=c.AOL_ID.map(coll), light=c.LGD_ID.map({'1': 'day', '2': 'dark', '3': 'twilight'}),
            surface=c.WDK_ID.map({'1': 'dry', '2': 'wet', '3': 'ice or snow'}), pavement=c.WVG_ID.map({'1': 'porous asphalt', '2': 'other asphalt', '3': 'concrete', '4': 'bricks', '5': 'unpaved', '6': 'gravel tiles', '7': 'wooden tiles'}),
            built_up=c.BEBKOM.map({'BI': 'yes', 'BU': 'no'}), road_type=np.where(c.DIENSTCODE != '', 'national road', None), speed_limit=pd.to_numeric(c.MAXSNELHD, errors='coerce').astype('Int16'),
            on_bridge=code('200', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3'), in_tunnel=code('280', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3'), road_works=code('330', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3'), temporary_closure=code('320', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3'),
            location_level=c.NIVEAUKOP.map({'E': 'exact', 'K': 'junction', 'S': 'street', 'G': 'municipality', 'H': 'hectometre'}), road=rd.WEGNUMMER.replace('', None).values, road_manager_kind=rd.WEGBEHSRT.map({'R': 'national', 'P': 'province', 'G': 'municipality', 'W': 'water board'}).values, lon=lon, lat=lat))))
    del pl, sets, wv
    d = pd.concat([q.astype({k: object for k in q.columns if str(q[k].dtype) == 'category'}) for q in L], ignore_index=True); del L; d = small(d)
if cc == 'DE':
    art = {'0': 'other', '1': 'vehicle that starts, stops or is stationary', '2': 'vehicle moving ahead or waiting', '3': 'vehicle moving in the same direction, sideways', '4': 'oncoming vehicle', '5': 'vehicle turning or crossing', '6': 'vehicle and pedestrian', '7': 'obstacle on the carriageway', '8': 'left the carriageway to the right', '9': 'left the carriageway to the left'}
    L = []
    for f in sorted(glob.glob(NEW + 'de_unfallatlas/*.zip')):
        z = zipfile.ZipFile(f); n = [n for n in z.namelist() if re.search(r'LinRef|LR_BasisDLM', n)][0]
        q = pd.read_csv(z.open(n), sep=';', dtype=str, keep_default_na=False, encoding='utf-8-sig'); q.columns = [k.strip() for k in q.columns]
        g = lambda *k: next((q[j] for j in k if j in q.columns), None)
        yr = q.UJAHR.iloc[0]; lon, lat = (pd.to_numeric(q[k].str.replace(',', '.'), errors='coerce').round(6) for k in ('XGCSWGS84', 'YGCSWGS84'))
        gk = g('IstGkfz'); st = g('IstStrassenzustand', 'STRZUSTAND', 'USTRZUSTAND', 'istStrasse', 'IstStrasse')
        L.append(pd.DataFrame(dict(crash_id=[f'DE{yr}{i + 1:06d}' for i in range(len(q))], municipality_code=q.ULAND.str.zfill(2) + q.UREGBEZ + q.UKREIS.str.zfill(2) + q.UGEMEINDE.str.zfill(3), year=q.UJAHR.astype('int16'), month=q.UMONAT.astype('int8'),
            weekday=((q.UWOCHENTAG.astype(int) + 5) % 7 + 1).astype('int8'), hour=pd.to_numeric(q.USTUNDE, errors='coerce').astype('Int8'), severity=q.UKATEGORIE.map({'1': 'fatal', '2': 'serious', '3': 'slight'}),
            pedestrian=q.IstFuss.eq('1').astype('int8'), bicycle=q.IstRad.eq('1').astype('int8'), motorcycle_moped=q.IstKrad.eq('1').astype('int8'), car=q.IstPKW.eq('1').astype('int8'), goods_vehicle=(gk.eq('1').astype('Int8') if gk is not None else pd.array([pd.NA] * len(q), 'Int8')),
            collision=q.UART.map(art), light=g('ULICHTVERH', 'LICHT').map({'0': 'day', '1': 'twilight', '2': 'dark'}), surface=st.map({'0': 'dry', '1': 'wet', '2': 'ice or snow'}), location_level='coordinates', lon=lon, lat=lat)))
        L[-1] = small(L[-1])
        print(yr, len(q), list(q.columns)[-6:], flush=True); del q
    for k in [k for k in L[0].columns if any(str(q[k].dtype) == 'category' for q in L)]:
        from pandas.api.types import union_categoricals
        cats = sorted(set().union(*[set(q[k].dropna().unique()) for q in L]))
        for q in L: q[k] = q[k].astype(pd.CategoricalDtype(cats))
    d = pd.concat(L, ignore_index=True); del L
d['country'] = cc
d['nuts3'] = nuts3(d.lon.values, d.lat.values, cc)
if cc in ('BE', 'NL'):                                     # rows without coordinates take the region of their municipality
    m = d[d.nuts3.notna()].groupby('municipality_code', observed=True).nuts3.agg(lambda s: s.value_counts().index[0]); k = d.nuts3.isna(); d.loc[k, 'nuts3'] = d.municipality_code[k].astype(object).map(m)
for k in COLS:
    if k not in d: d[k] = pd.Categorical([None] * len(d))
save(d[COLS], 'crashes', cc, ('nuts3', 'year'))
print(d.groupby('year').size().to_dict(), 'no coordinates', int(d.lon.isna().sum()), 'no region', int(d.nuts3.isna().sum()))
print(d.severity.value_counts().to_dict())
