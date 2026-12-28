# Road crashes with injured or killed persons (BE, DE) and all registered crashes (NL), one schema.
# Usage: python crashes.py BE|NL|DE
from common import *
cc = sys.argv[1]
COLS = ['crash_id', 'country', 'nuts3', 'municipality_code', 'municipality', 'year', 'month', 'weekday', 'hour', 'severity', 'pedestrian', 'bicycle', 'motorcycle_moped', 'car', 'goods_vehicle',
        'junction', 'collision', 'light', 'surface', 'pavement', 'weather', 'built_up', 'road_type', 'speed_limit', 'on_bridge', 'in_tunnel', 'road_works', 'temporary_closure', 'location_level', 'road', 'road_manager_kind', 'lon', 'lat',
        'road_users_known', 'obstacle', 'lighting', 'accident_type', 'place_segment_length_m', 'location_note', 'place_outside_municipality']      # fields of version 1.5.0; network.py keeps them behind the two fields of the link
USERS = ['pedestrian', 'bicycle', 'motorcycle_moped', 'car', 'goods_vehicle']
def known(d, some, every, ped):
    """A road user whose type is unknown in the source is not 'no bicycle': the flags are empty where no type is known. A crash that the source calls one with a pedestrian has a pedestrian."""
    d['road_users_known'] = np.select([every, some], ['all', 'some'], 'none')
    for k in USERS: d[k] = d[k].astype('Int8').where(some)
    d.loc[ped, 'pedestrian'] = 1; return d
def default_points(c, x, y):
    """Places that stand for a whole municipality in the Belgian files of 2022 and 2025. The source gives one point per municipality to crashes that it could not place, without a mark.
    Rule: one point (to the metre) of one municipality, more than 5 m from every road link, at most a quarter of its crashes at a junction (not asked of a point with five or more crashes in both years), two or more recorded classes of road (unknown counts as one), and
    used in both years and in no other year; or used in one of the two years only, by three or more crashes; or used in both years by five or more crashes of which at most one is of another year."""
    q = pq.read_table(RAW + 'nilu_adt_2026/belgium.parquet', columns=['geometry'])['geometry'].combine_chunks(); from pyproj import Transformer; T = Transformer.from_crs(WGS, L72, always_xy=True)
    tree = shapely.STRtree(shapely.transform(shapely.from_wkb(np.asarray(q.to_pylist(), object)), lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])))); k = np.flatnonzero(np.isfinite(x) & np.isfinite(y) & (np.abs(x) < 1e6))
    d = pd.DataFrame(dict(i=k, mc=c.CD_NIS.values[k], xr=np.round(x[k]), yr=np.round(y[k]), yy=c.DT_YEAR_COLLISION.astype(int).values[k], rt=c.CD_ROAD_TYPE.values[k], j=c.CD_CROSSWAY.values[k] == '1', x=x[k], y=y[k])); d['a'], d['b'] = d.yy == 2022, d.yy == 2025
    g = d.groupby(['mc', 'xr', 'yr']).agg(n=('i', 'size'), n22=('a', 'sum'), n25=('b', 'sum'), rt=('rt', 'nunique'), j=('j', 'mean'), x=('x', 'median'), y=('y', 'median')).reset_index(); g['other'] = g.n - g.n22 - g.n25; both = (g.n22 > 0) & (g.n25 > 0)
    g['rule'] = np.select([both & (g.other == 0), (g.other == 0) & (g.n >= 3), both & (g.n >= 5) & (g.other <= 1)], ['both years', 'one of the two years', 'both years and one crash of another year'], ''); g = g[(g.rule != '') & (g.rt >= 2) & ((g.j <= .25) | (g.rule == 'both years') & (g.n >= 5))].copy()      # the share at a junction does not matter for a point with five or more crashes in both years
    (_, _), e = (tree.query_nearest(shapely.points(g.x, g.y), return_distance=True, all_matches=False)); g['road_m'] = e; g = g[g.road_m > 5].copy(); d = d.merge(g[['mc', 'xr', 'yr']], on=['mc', 'xr', 'yr']); return d.i.values, g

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
        junction=c.CD_CROSSWAY.map({'1': 'yes', '2': 'no'}), collision=many('CD_COLLISION_TYPE', 'coll'), light=c.CD_LIGHT_CONDITION.map({'1': 'day', '2': 'twilight', '3': 'dark', '4': 'dark', '5': 'dark'}), lighting=c.CD_LIGHT_CONDITION.map({'3': 'street lights on', '4': 'no street lights', '5': 'street lights off'}), obstacle=c.CD_OBSTACLES.map({k: v for k, v in en['obst'].items() if k not in ('-1', '-3', '99')}),
        surface=many('CD_ROAD_CONDITION', 'surface'), weather=many('CD_WEATHER', 'weather'), built_up=c.CD_BUILD_UP_AREA.map({'1': 'yes', '2': 'no'}), road_type=many('CD_ROAD_TYPE', 'road'),
        road_works=c.CD_OBSTACLES.eq('55').astype('Int8').where(~c.CD_OBSTACLES.isin(['-1', '-3', '99'])), lon=lon, lat=lat))      # works count only as the obstacle; not recorded and unknown are empty
    no = ['99', '10', '11']; d = known(d, ~(u1.isin(no) & u2.isin(no)), u1.ne('99') & u2.ne('99'), c.CD_COLLISION_TYPE.eq('5'))      # 10 and 11: no second road user
    d['location_level'] = np.where(np.isfinite(lon), 'coordinates', 'none')
    a = pd.read_csv(RAW + 'map/be_awv_beheersegmenten.csv'); ag = shapely.force_2d(shapely.from_wkt(a.geometry)); rn = a.Ident8.str.upper().str[:5].values      # regional road or motorway within 30 m (Flanders)
    k = np.flatnonzero(np.isfinite(lon)); (i, j), q = shapely.STRtree(ag).query_nearest(shapely.points(x.values[k], y.values[k]), max_distance=30, return_distance=True, all_matches=True)
    z = pd.DataFrame(dict(i=i, r=rn[j], q=q)).sort_values(['i', 'q', 'r']).drop_duplicates('i'); d['road'] = None; d.loc[k[z.i.values], 'road'] = z.r.values; d.loc[k[z.i.values], 'road_manager_kind'] = 'region'
    i, g = default_points(c, x.values, y.values); d['location_note'] = None; d.loc[i, 'location_level'] = 'municipality'; d.loc[i, 'location_note'] = 'point that the source uses for the whole municipality, not the place of the crash'; d.loc[i, ['road', 'road_manager_kind']] = None      # the point stays, but no road is read from it
    g['lon'], g['lat'] = to_wgs(g.x, g.y, L72); g['municipality'] = g.mc.map(dict(zip(c.CD_NIS, d.municipality))); os.makedirs(OUT + 'compiled', exist_ok=True)
    g.sort_values(['n', 'mc'], ascending=[False, True]).assign(x=g.x.round(2), y=g.y.round(2), j=g.j.round(2), road_m=g.road_m.round(1)).rename(columns=dict(mc='municipality_code', x='x_lambert72', y='y_lambert72', n='crashes', n22='crashes_2022', n25='crashes_2025', other='crashes_other_years', rt='recorded_road_classes', j='share_at_junction', road_m='distance_to_road_link_m'))[['municipality_code', 'municipality', 'x_lambert72', 'y_lambert72', 'lon', 'lat', 'crashes', 'crashes_2022', 'crashes_2025', 'crashes_other_years', 'recorded_road_classes', 'share_at_junction', 'distance_to_road_link_m', 'rule']].to_csv(OUT + 'compiled/default_points_statbel.csv', index=False)
    print('default points', len(g), 'in', g.mc.nunique(), 'municipalities, crashes', len(i), g.rule.value_counts().to_dict())
    G = {f['properties']['NISCODE']: shapely.geometry.shape(f['geometry']) for f in json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json'))['municipalities']['features']}; o = np.full(len(d), None, object)      # outlines are at hand for Flanders only
    for n_, k in pd.Series(np.flatnonzero(np.isfinite(lon))).groupby(c.CD_NIS.values[np.isfinite(lon)]): 
        if n_ in G: shapely.prepare(G[n_]); o[k.values] = np.where(shapely.distance(G[n_], shapely.points(x.values[k.values], y.values[k.values])) > 500, 'yes', 'no')
    d['place_outside_municipality'] = o; print('more than 500 m outside the municipality', int((o == 'yes').sum()))
if cc == 'NL':
    z = zipfile.ZipFile(NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); P = '01-01-2026_31-12-2025/'
    use = ['VKL_NUMMER', 'JAAR_VKL', 'AP3_CODE', 'AOL_ID', 'NIVEAUKOP', 'WSE_ID', 'BEBKOM', 'MAXSNELHD', 'WVG_ID', 'WDK_ID', 'LGD_ID', 'WVL_ID', 'WGD_CODE_1', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3', 'WGD_CODE_2', 'FK_VELD5', 'GME_ID', 'GME_NAAM', 'DIENSTCODE', 'WVK_ID']
    pl = pd.read_csv(z.open(P + 'Netwerkgegevens/puntlocaties.txt'), dtype={'FK_VELD5': str}); pl = pl.drop_duplicates('FK_VELD5')
    pl = pl[~pl.FK_VELD5.str.startswith('XXX')].set_index('FK_VELD5')
    A_ = 'Ongevallengegevens/ongevallen.txt'; e = pd.read_csv(z.open(P + A_), usecols=['NIVEAUKOP', 'FK_VELD5'], dtype=str, keep_default_na=False); e = set(e.FK_VELD5[e.NIVEAUKOP.eq('E') & e.FK_VELD5.str.startswith('WVK')].str[3:].astype('int64'))      # segments on whose middle a crash is placed
    L = pd.concat([q[q.WVK_ID.isin(e)] for q in pd.read_csv(z.open(P + 'Netwerkgegevens/lijnlocaties.txt'), chunksize=3000000)], ignore_index=True).drop_duplicates(['WVK_ID', 'I_COORD']).sort_values(['WVK_ID', 'I_COORD']); seg = np.hypot(L.X_COORD.diff(), L.Y_COORD.diff()).where(L.WVK_ID.eq(L.WVK_ID.shift()), 0).groupby(L.WVK_ID.values).sum().round(1); del L, e; print('segments with a length', len(seg))
    road_user = {1, 11, 21, 22, 23, 24, 31, 41, 51, 61, 62, 63, 64, 65, 66, 71}; some, open_ = [], []      # 81 to 91 are objects and animals; 95 is an unknown vehicle that drove on
    kinds = {'pedestrian': {71}, 'bicycle': {64, 66}, 'motorcycle_moped': {31, 61, 62, 63}, 'car': {1}, 'goods_vehicle': {11, 21, 22, 23}}
    sets = {k: [] for k in kinds}
    wv = pd.concat([q for q in pd.read_csv(z.open(P + 'Netwerkgegevens/wegvakken.txt'), usecols=['WVK_ID', 'WVK_BEGDAT', 'WEGBEHSRT', 'WEGNUMMER', 'ROUTELTR'], dtype=str, keep_default_na=False, chunksize=400000)]).sort_values('WVK_BEGDAT').drop_duplicates('WVK_ID', keep='last').set_index('WVK_ID')
    for q in pd.read_csv(z.open(P + 'Ongevallengegevens/partijen.txt'), usecols=['VKL_NUMMER', 'OTE_ID'], chunksize=400000):
        some.append(q.VKL_NUMMER[q.OTE_ID.isin(road_user)].astype('int64').values); open_.append(q.VKL_NUMMER[q.OTE_ID.isna() | q.OTE_ID.eq(95)].astype('int64').values); q = q.dropna()
        for k, v in kinds.items(): sets[k].append(q.VKL_NUMMER[q.OTE_ID.isin(v)].astype('int64').values)
    sets = {k: np.unique(np.concatenate(v)) for k, v in sets.items()}; some, open_ = np.unique(np.concatenate(some)), np.unique(np.concatenate(open_))
    lev = {'H': 'hectometre post, one of several', 'K': 'junction, one of several', 'S': 'street', 'G': 'municipality'}; ex = {'JTE': 'junction', 'HTT': 'hectometre post', 'WVK': 'middle of road segment'}      # level E of the source: the object on which the crash is placed. H and K: the source chose one of several objects that fit
    wx = {'D': 'dry', 'R': 'rain', 'M': 'fog', 'S': 'snow or hail', 'H': 'strong gusts'}
    coll = {'0': 'unknown', '1': 'pedestrian', '2': 'parked vehicle', '3': 'animal', '4': 'fixed object', '5': 'loose object', '6': 'head-on', '7': 'from the side', '8': 'rear-end', '9': 'single vehicle'}
    L = []
    for c in pd.read_csv(z.open(P + 'Ongevallengegevens/ongevallen.txt'), usecols=use, dtype=str, keep_default_na=False, chunksize=150000):
        c = c.reset_index(drop=True); xy = pl.reindex(c.FK_VELD5); lon, lat = to_wgs(xy.X_COORD.values, xy.Y_COORD.values, RD)
        key = c.VKL_NUMMER.astype('int64').values; fl = {k: np.isin(key, v).astype('int8') for k, v in sets.items()}
        full = c[['WSE_ID', 'WDK_ID', 'WGD_CODE_1', 'WVL_ID']].ne('').any(axis=1)      # a crash with a short registration has no layout, surface, weather or lighting, and its circumstances are not recorded either: empty and not 0
        rd = wv.reindex(c.WVK_ID); code = lambda k, *cols: (lambda hit: hit.astype('Int8').where(hit | full))(c[list(cols)].isin([k]).any(axis=1))
        k_ = c.FK_VELD5.str[:3]; mid = c.NIVEAUKOP.eq('E') & k_.eq('WVK'); w1, w2 = c.WGD_CODE_1.map(wx), c.WGD_CODE_2.map(wx)
        L.append(small(known(pd.DataFrame(dict(crash_id='NL' + c.VKL_NUMMER, municipality_code='GM' + c.GME_ID.str.zfill(4), municipality=c.GME_NAAM, year=c.JAAR_VKL.astype('int16'), severity=c.AP3_CODE.map({'DOD': 'fatal', 'LET': 'injury, severity not published', 'UMS': 'damage only'}), **fl,
            junction=c.WSE_ID.map({'1': 'no', '2': 'no', '3': 'yes', '4': 'yes', '5': 'yes', '6': 'no', '7': 'no', '8': 'no'}), collision=c.AOL_ID.map(coll), light=c.LGD_ID.map({'1': 'day', '2': 'dark', '3': 'twilight'}), lighting=c.WVL_ID.map({'1': 'street lights on', '2': 'street lights off', '3': 'no street lights'}),
            surface=c.WDK_ID.map({'1': 'dry', '2': 'wet', '3': 'ice or snow'}), pavement=c.WVG_ID.map({'1': 'porous asphalt', '2': 'other asphalt', '3': 'concrete', '4': 'bricks', '5': 'unpaved', '6': 'gravel tiles', '7': 'wooden tiles'}),
            built_up=c.BEBKOM.map({'BI': 'yes', 'BU': 'no'}), road_type=np.where(c.DIENSTCODE != '', 'national road', None), speed_limit=pd.to_numeric(c.MAXSNELHD, errors='coerce').astype('Int16'),
            on_bridge=code('200', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3'), in_tunnel=code('280', 'BZD_ID_IF1', 'BZD_ID_IF2', 'BZD_ID_IF3'), road_works=code('330', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3'), temporary_closure=code('320', 'BZD_ID_TA1', 'BZD_ID_TA2', 'BZD_ID_TA3'),
            location_level=c.NIVEAUKOP.map(lev).where(c.NIVEAUKOP.ne('E'), k_.map(ex)), weather=w1.where(w2.isna(), w1 + '; ' + w2.fillna('')), place_segment_length_m=pd.to_numeric(c.FK_VELD5.str[3:].where(mid), errors='coerce').map(seg), road=rd.WEGNUMMER.replace('', None).values, road_manager_kind=rd.WEGBEHSRT.map({'R': 'national', 'P': 'province', 'G': 'municipality', 'W': 'water board', 'T': 'other'}).values, lon=lon, lat=lat)), np.isin(key, some), np.isin(key, some) & ~np.isin(key, open_), c.AOL_ID.eq('1'))))
    del pl, sets, wv
    d = pd.concat([q.astype({k: object for k in q.columns if str(q[k].dtype) == 'category'}) for q in L], ignore_index=True); del L; d = small(d)
if cc == 'DE':
    typ = {'1': 'driving accident', '2': 'turning off the road', '3': 'turning into or crossing a road', '4': 'pedestrian crossing the road', '5': 'stationary traffic', '6': 'moving along in the carriageway', '7': 'other'}      # UTYP1, the conflict that led to the crash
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
            collision=q.UART.map(art), accident_type=q.UTYP1.map(typ), road_users_known='all', light=g('ULICHTVERH', 'LICHT').map({'0': 'day', '1': 'twilight', '2': 'dark'}), surface=st.map({'0': 'dry', '1': 'wet', '2': 'ice or snow'}), location_level='coordinates', lon=lon, lat=lat)))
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
f_ = f'{OUT}data/crashes/{cc}.parquet'; K_ = ['crash_id', 'lon', 'lat', 'link_id', 'link_distance_m']; old = pq.read_table(f_, columns=K_) if os.path.exists(f_) and 'link_id' in pq.read_schema(f_).names and not os.path.exists(RAW + 'nilu_adt_2026/' + {'BE': 'belgium', 'NL': 'netherlands', 'DE': 'germany'}[cc] + '.parquet') else None
save(d[COLS], 'crashes', cc, ('nuts3', 'year'))
if old is not None:      # the source file of the road links is not at hand, so network.py cannot run: the link of a crash is kept when all crashes and places are the same
    n = pq.read_table(f_); assert all(old[k].combine_chunks().cast(n[k].type).equals(n[k].combine_chunks()) for k in K_[:3]), 'crashes or places changed: run network.py'
    for h, k in enumerate(K_[3:]): n = n.add_column(COLS.index('lat') + 1 + h, k, old[k])
    pq.write_table(n, f_, compression='zstd', row_group_size=50000); del n, old; print('links of the crashes kept')
print(d.groupby('year').size().to_dict(), 'no coordinates', int(d.lon.isna().sum()), 'no region', int(d.nuts3.isna().sum()))
print(d.severity.value_counts().to_dict())
