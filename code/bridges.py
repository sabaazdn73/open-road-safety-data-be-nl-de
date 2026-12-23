# Bridges and other structures: one row per record of a source. Records of the same structure are joined later in clusters.py.
# Usage: python bridges.py
from common import *
import csv; csv.field_size_limit(10**9)
COLS = ['bridge_id', 'country', 'nuts3', 'municipality', 'name', 'structure_kind', 'carries', 'crosses', 'roads_at_bridge', 'road_numbers', 'road_class', 'road_manager', 'owner', 'design', 'material', 'year_built', 'length_m', 'width_m', 'area_m2',
        'condition_value', 'condition_text', 'condition_scale', 'last_inspection', 'load_index', 'service_state', 'restriction', 'strengthening', 'increased_inspection', 'deferred_works', 'planned_works', 'source_id', 'source_key', 'group_key', 'lon', 'lat']
txt = lambda s: s.astype(str).str.replace(r'\s+', ' ', regex=True).str.strip().replace({'None': None, 'nan': None, '': None, '-': None, '--': None})
def fin(d, cc):
    d['country'] = cc; d['nuts3'] = nuts3(pd.to_numeric(d.lon), pd.to_numeric(d.lat), cc)
    for k in COLS:
        if k not in d: d[k] = None
    if cc == 'NL': far = d.municipality.eq('Vriescheloo') & (np.hypot((pd.to_numeric(d.lon) - 7.15) * 66.9, (pd.to_numeric(d.lat) - 53.08) * 110.5) > 20); d['municipality'] = d.municipality.where(~far)      # the fairway file gives this village to 19 bridges elsewhere in the country
    for k in ('length_m', 'width_m', 'area_m2'): d[k] = d[k].where(pd.to_numeric(d[k], errors='coerce') != 0)      # a size of zero is an empty cell
    for k in ('year_built', 'last_inspection'): d[k] = pd.to_numeric(d[k], errors='coerce').astype('Int16')
    for k in ('length_m', 'width_m', 'area_m2', 'condition_value'): d[k] = pd.to_numeric(d[k], errors='coerce')
    return d[COLS]
def centre(r):
    p = shapely.polygons(r); c = shapely.centroid(p); return c.x, c.y, shapely.area(p)

# The waterway register of Rijkswaterstaat also holds bridges over waterways in Belgium and Germany. Each record goes to the country of its place. Records at (10.1, 52.1), a place that 699 records share, have no usable place and are left out.
_q = pd.DataFrame(json.load(open(glob.glob(NEW + 'nl_rws/nl_rws_state_of_infrastructure_and_bridges_*.json')[0]))['bridges_fis']['rows']); _q = _q[~((_q.lon.round(4) == 10.1) & (_q.lat.round(4) == 52.1))].reset_index(drop=True)
_c = np.full(len(_q), None, object)
for cc_ in ('NL', 'BE', 'DE'): _m = np.array([v is None for v in _c]); _z = nuts3(_q.lon[_m], _q.lat[_m], cc_, tol_km=0.2); _c[np.flatnonzero(_m)[[v is not None for v in _z]]] = cc_
def waterway(cc):
    q = _q[_c == cc].reset_index(drop=True)
    return pd.DataFrame(dict(bridge_id=cc + '-FIS' + q.id.astype(str), name=txt(q.name), municipality=txt(q.city) if cc == 'NL' else None, structure_kind=np.where(q.canopen == 'Yes', 'movable bridge over a waterway', 'bridge over a waterway'), crosses='waterway', length_m=q.length, width_m=q.width, service_state=q.condition.map({'CONSTRUCTED': None, 'UNDER_CONSTRUCTION': 'under construction', 'PLANNED_CONSTRUCTION': 'planned', 'RUINED': 'ruined'}), source_id='rws_fis_bridges', source_key=q.id.astype(str), lon=q.lon, lat=q.lat))
print('waterway register', len(_q), pd.Series(_c).value_counts(dropna=False).to_dict())

# Belgium ------------------------------------------------------------------------------------------------------
j = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json')); K = j['bridges_grb']['rows']
xya = np.array([centre(r[5]) for r in K]); lon, lat = to_wgs(xya[:, 0], xya[:, 1], L72)
g = pd.DataFrame(dict(bridge_id=['BE-V%06d' % r[0] for r in K], structure_kind='bridge (kind not given)', area_m2=xya[:, 2].round(0), source_id='grb_knw', source_key=[str(r[0]) for r in K], lon=lon, lat=lat)); g['group_key'] = g.bridge_id
ra = pd.read_csv(NEW + 'be_grb/roads_at_bridges.csv', dtype={'oidn': str}).set_index('oidn')       # made by roads_at_bridges.py
RC = {'europese hoofdweg': 'European main road', 'vlaamse hoofdweg': 'Flemish main road', 'regionale weg': 'regional road', 'interlokale weg': 'interlocal road', 'lokale ontsluitingsweg': 'local distributor road', 'lokale erftoegangsweg': 'local access road', 'lokale weg': 'local road'}
for k_, c_ in (('roads_at_bridge', 'roads_at_bridge'), ('road_numbers', 'road_numbers'), ('road_manager', 'road_manager')): g[k_] = g.source_key.map(ra[c_])
g['road_class'] = g.source_key.map(ra.road_class).map(RC); g['structure_kind'] = np.where(g.road_class.notna(), 'bridge at a road', 'bridge (kind not given)')
mun = gpd.GeoDataFrame.from_features(j['municipalities']['features'], crs=L72); mun['geometry'] = mun.geometry.simplify(5)
s = gpd.sjoin(gpd.GeoDataFrame(geometry=gpd.points_from_xy(xya[:, 0], xya[:, 1]), crs=L72), mun[['NAAM', 'geometry']], how='left', predicate='within'); g['municipality'] = s[~s.index.duplicated()].NAAM.values
m = json.load(open(NEW + 'be_mow/be_mow_points_bridges_2026-12-22.json'))['layers']
q = pd.DataFrame([x['p'] | dict(x=x['g']['coordinates'][0], y=x['g']['coordinates'][1]) for x in m['ato:overbruggen_beweegbare_bruggen']]); lon, lat = to_wgs(q.x, q.y, L72)
mv = pd.DataFrame(dict(bridge_id='BE-M' + q.id__d_v_w_.astype(str), name=q.naam__kunstwerk, municipality=q.gemeente, structure_kind='movable road bridge', crosses='canal ' + q.waterweg, owner='De Vlaamse Waterweg', design=q.type_brug.map({'Ophaalbrug': 'bascule bridge', 'Draaibrug': 'swing bridge', 'Hefbrug': 'lift bridge'}).fillna(q.type_brug),
    year_built=q.bouwjaar, condition_value=q.beoordeling.str[0], condition_text=q.beoordeling.str[4:].map({'goed': 'good', 'aanvaardbaar': 'acceptable', 'matig': 'moderate', 'slecht': 'poor'}), condition_scale='field beoordeling, 1 good to 4 poor, method not described on the layer', source_id='mow_movable_bridges', source_key=q.id__d_v_w_.astype(str), lon=lon, lat=lat))
q = pd.DataFrame([x['p'] | dict(x=x['g']['coordinates'][0], y=x['g']['coordinates'][1]) for x in m['ato:overbruggen_vaste_bruggen']]); lon, lat = to_wgs(q.x, q.y, L72)
fx = pd.DataFrame(dict(bridge_id='BE-F' + q.volgnr.astype(int).astype(str), name=q.naam, municipality=q.gemeente.str.title(), structure_kind='road bridge', owner=q.beheerder, length_m=q['l__m_'], width_m=q['b__m_'], planned_works='on the list of fixed bridges of the regional programme', source_id='mow_fixed_bridges', source_key=q.volgnr.astype(str), lon=lon, lat=lat))
cv = wa = None
if use('vr_2021_condition'):
    vr = pd.read_csv(NEW + 'be_vr2021/condition_classes_41_structures_july_2021.csv'); vr = vr.merge(pd.DataFrame(dict(structure_number=q.volgnr.astype(int), lon=fx.lon.values, lat=fx.lat.values)), on='structure_number')      # 27 of the 41 structures have coordinates in the layer of fixed bridges
    cv = pd.DataFrame(dict(bridge_id='BE-C' + vr.structure_number.astype(str), name=vr.name, municipality=vr.municipality.str.title(), structure_kind='road bridge', owner=vr.manager, condition_value=vr.condition_class_2021, condition_text=vr.condition_class_2021.map({1: 'very good', 2: 'acceptable', 3: 'moderate', 4: 'poor', 5: 'very poor'}), condition_scale='toestand, July 2021, 1 very good to 5 very poor', source_id='vr_2021_condition', source_key=vr.structure_number.astype(str), lon=vr.lon, lat=vr.lat)); print('condition classes 2021 with a place', len(cv))
if use('wallonia_bdoa'):
    w = json.load(open(NEW + 'be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json'))['layers']
    q = pd.DataFrame([r['a'] for k in w if k.startswith('BDOA') for r in w[k]['rows']]); q = q.drop_duplicates('NUM_BDOA')
    KIND = {'Viaduc routier (+ de 4 travées - grande hauteur)': 'road bridge', 'Pont autoroutier': 'motorway bridge', 'Viaduc autoroutier': 'motorway bridge', 'Pont route': 'road bridge', 'Pont RAVeL': 'cycle or foot bridge', 'Passerelle pour piétons': 'cycle or foot bridge', 'Cyclostrade': 'cycle or foot bridge', 'Pont canal': 'canal bridge',
            'Pont rail': 'rail bridge', 'Viaduc rail (+ de 4 travées - grande hauteur)': 'rail bridge', 'Pont mixte Rail-RAVeL': 'rail bridge', 'Mur de soutènement': 'retaining wall', 'Aqueduc - Dalot - Buse': 'culvert', 'Passage supérieur à faune': 'wildlife crossing', 'Passage inférieur à faune': 'wildlife crossing', 'Tunnel pour piétons': 'tunnel', "Tunnel pour cours d'eau": 'culvert', 'Tunnel pour chemin de fer': 'tunnel'}
    STATE = {'En service': 'in service', 'En travaux': 'under works', 'Hors-service': 'out of service', 'Circulation interdite': 'closed to traffic', 'Circulation limitée': 'traffic limited'}
    MAT = {'Béton armé': 'reinforced concrete', 'Maçonnerie de pierres': 'stone masonry', 'Béton précontraint': 'prestressed concrete', 'Maçonnerie de briques': 'brick masonry', 'Maçonnerie': 'masonry', 'Buse métallique': 'steel pipe', 'Béton précontraint en usine (préfabriqué)': 'prestressed concrete, precast', 'Béton armé en éléments préfabriqués': 'reinforced concrete, precast', 'Béton': 'concrete', 'Métallique': 'steel', 'Mixte (poutre métallique - dalle en béton)': 'composite steel and concrete'}
    lon, lat = to_wgs(q.COORD_X, q.COORD_Y, L72)
    wa = pd.DataFrame(dict(bridge_id='BE-S' + txt(q.NUM_BDOA), name=txt(q.NOM), municipality=txt(q.COMMUNE).str.title(), structure_kind=q.FONCTION.map(lambda v: KIND.get(v, 'tunnel' if v and 'Tunnel' in v else 'other structure')), carries=txt(q.NOM_VOIE_SUP), crosses=txt(q.NOM_VOIE_INF), owner=txt(q.DESC_GEST_PRINCIPAL),
        design=txt(q.TYPE_DE_STRUCTURE), material=q.MATERIAU.map(lambda v: MAT.get(v, v)), length_m=q.LONGUEUR, service_state=q.ETAT_DE_SERVICE.map(STATE), source_id='wallonia_bdoa', source_key=txt(q.NUM_BDOA), lon=lon, lat=lat))
BE = pd.concat([fin(x, 'BE') for x in (g, mv, fx, cv, wa, waterway('BE')) if x is not None], ignore_index=True)
save(BE, 'bridges', 'BE'); print(BE.source_id.value_counts().to_dict(), BE.service_state.value_counts().to_dict())

# Netherlands --------------------------------------------------------------------------------------------------
S = {'V': 'road bridge', 'BV': 'road bridge', 'BB': 'movable road bridge', 'F': 'road bridge', 'EC': 'wildlife crossing', 'AQ': 'canal bridge', 'OND': 'underpass', 'T': 'tunnel'}
R = []
for x in csv.DictReader(open(NEW + 'nl_rws/kunstwerken_vlakken.csv', encoding='utf-8')):
    if x['soort'] in S and x['shape'].startswith(('POLYGON', 'MULTIPOLYGON')):
        p = shapely.from_wkt(x['shape']); c = p.centroid; R.append((x['gisobjid'], x['naam'], x['soort'], x['objecttekst'], x['objectcode'], x['datumaanleg'][:4], x['beheerder'], c.x, c.y, p.area))
q = pd.DataFrame(R, columns='id name soort text code year mgr x y area'.split()); lon, lat = to_wgs(q.x, q.y, RD); y = pd.to_numeric(q.year, errors='coerce')
bad = q.name.str.contains('Nog in te winnen|Niet van toepassing|Geen informatie|ONBEKEND|Zie veld', na=True)
kg = pd.DataFrame(dict(bridge_id='NL-K' + q.id, name=txt(q.name.where(~bad)), structure_kind=q.soort.map(S), owner='Rijkswaterstaat register, manager code ' + q.mgr, year_built=y.where((y >= 1850) & (y <= 2026)), area_m2=q.area.round(0), source_id='rws_kerngis_structures', source_key=q.id, lon=lon, lat=lat))
kg = kg.drop_duplicates('bridge_id')
j = json.load(open(NEW + 'nl_rws/nl_rws_state_of_infrastructure_and_bridges_2026-12-22.json'))
fi = waterway('NL')
L = j['layers']; A = {}
def add(layer, col, val):
    for r in L[[k for k in L if k.startswith(layer)][0]]:
        if r.get('kw_type') and re.search('Brug|Viaduct|Tunnel|Onderdoorgang', r['kw_type']): A.setdefault(r['kw_code'], dict(name=r['kunstwerk'], kind=r['kw_type'], note=r['kw_omschr'], net=r['netwerk'], lon=r['lon'], lat=r['lat']))[col] = val(r)
W = {'Gewichtsbeperking zwaar verkeer fietspad': 'weight limit on the cycle path', 'Gewichtsbeperking zwaar verkeer': 'weight limit for heavy traffic', 'Volledig afgesloten voor wegverkeer': 'closed to road traffic', 'Minder rijstroken beschikbaar': 'fewer lanes open', 'Snelheidsbeperking': 'speed limit', 'Gesloten voor gemotoriseerd verkeer ivm renovatie': 'closed to motor traffic, renovation', 'Exeptioneel / zwaar transport wordt geweerd': 'closed to exceptional heavy transport'}
def en(v):
    for a, b_ in W.items(): v = v.replace(a, b_)
    return v
add('kaart_1', 'restriction', lambda r: en(r['sub1_hwn'] or '') or None)
add('kaart_2', 'planned_works', lambda r: {'Vernieuwing': 'renewal', 'Onderhoud': 'maintenance'}.get(r['sub2'], 'large maintenance or renewal'))
add('kaart_3a___uitgestelde_werkzaamheden_hoofdwegennet', 'deferred_works', lambda r: 'yes'); add('kaart_3a___uitgestelde_werkzaamheden_hoofdvaarwegennet', 'deferred_works', lambda r: 'yes'); add('kaart_3b', 'increased_inspection', lambda r: 'yes')
q = pd.DataFrame([dict(code=k, **v) for k, v in A.items()])
st = pd.DataFrame(dict(bridge_id='NL-R' + q.code, name=q.name, structure_kind=q.kind.map({'Brug (vast)': 'road bridge', 'Brug (beweegbaar)': 'movable road bridge', 'Viaduct': 'road bridge', 'Tunnel': 'tunnel', 'Onderdoorgang': 'underpass'}).fillna('other structure'), crosses=q.note, owner='Rijkswaterstaat', restriction=q.restriction, planned_works=q.planned_works, deferred_works=q.deferred_works, increased_inspection=q.increased_inspection, source_id='rws_state_of_infrastructure', source_key=q.code, lon=q.lon, lat=q.lat))
NL = pd.concat([fin(x, 'NL') for x in (kg, fi, st)], ignore_index=True)
save(NL, 'bridges', 'NL'); print(NL.source_id.value_counts().to_dict(), NL.restriction.value_counts().to_dict())

# Germany ------------------------------------------------------------------------------------------------------
j = json.load(open(NEW + 'de_bast_bridges/de_bridges_bast_esri_2026-11.json')); q = pd.DataFrame(j['rows'], columns=j['cols']); q = q[q.X.notna() | True].reset_index(drop=True)
lon, lat = to_wgs(q.X, q.Y, UTM)
M = {'Beton/Stahlbeton': 'reinforced concrete', 'Spannbeton': 'prestressed concrete', 'Stahl/Leichtmetall': 'steel', 'Stahlverbund': 'composite steel and concrete', 'Stein': 'stone', 'Holz': 'timber', 'Sonstiger Baustoff': 'other'}
N = {'Nachrechnung durchgeführt - Ertüchtigungsmaßnahmen geplant': 'recalculated, strengthening planned', 'Nachrechnung durchgeführt - Ertüchtigungsmaßnahme nicht erforderlich': 'recalculated, no strengthening needed', 'Nachrechnung/Ertüchtigung noch nicht geplant': 'recalculation not planned yet', 'Nachrechnung entbehrlich - Ertüchtigungsmaßnahmen ohne Nachrechnung geplant': 'strengthening planned without recalculation', 'Nachrechnung geplant': 'recalculation planned',
     'Nachrechnung durchgeführt - Ertüchtigungsmaßnahme noch nicht geplant': 'recalculated, strengthening not planned yet', 'Nachrechnung entbehrlich - Ertüchtigungsmaßnahme nicht erforderlich': 'no recalculation and no strengthening needed', 'Nachrechnung beauftragt': 'recalculation ordered', 'Nachrechnung durchgeführt - alle Ertüchtigungsmaßnahmen abgeschlossen': 'recalculated, all strengthening completed',
     'Nachrechnung durchgeführt - umgehende/kurzfristige Ertüchtigungsmaßn. abgeschl.': 'recalculated, immediate and short-term strengthening completed', 'Nachrechnung entbehrlich - Teilbauwerk bereits ersetzt/beseitigt': 'no recalculation needed, part already replaced or removed',
     'Nachrechnung entbehrlich - alle Ertüchtigungsmaßnahmen abgeschlossen': 'no recalculation needed, all strengthening completed', 'Nachrechnung entbehrlich - Teilbauwerk abgestuft': 'no recalculation needed, part downgraded', 'Nachrechnung entbehrlich - umgehende/kurzfristige Ertüchtigungsmaßn. abgeschl.': 'no recalculation needed, immediate and short-term strengthening completed'}
T = {'Bauwerk unter Verkehr': 'in service', 'Bauwerk unter Verkehr, Erneuerung/Ersatzneubau in Planung': 'in service, renewal planned', 'Bauwerk unter Verkehr, Instandsetzung in Planung': 'in service, repair planned', 'Bauwerk unter Verkehr, Instandsetzung in der Ausführung': 'in service, repair under way', 'Bauwerk nicht unter Verkehr': 'not in service', 'Neubau fertig gestellt, nicht unter Verkehr': 'new, not in service yet',
     'Bauwerk unter Verkehr, Um- und Ausbau in Planung': 'in service, extension planned', 'Bauwerk nicht unter Verkehr, Bauwerkserhaltung erforderlich': 'not in service, maintenance needed', 'Bauwerk unter Verkehr, Erneuerung/Ersatzneubau in der Ausführung': 'in service, renewal under way',
     'BW nicht unter Verkehr, Instandsetzung in der Ausführung': 'not in service, repair under way', 'Bauwerk unter Verkehr, Um- und Ausbau in der Ausführung': 'in service, extension under way', 'BW unter Verkehr, Instandsetzung in der Ausführung, keine Umleitung erforderlich': 'in service, repair under way', 'BW nicht unter Verkehr, Erneuerung/Ersatzneubau in der Ausführung': 'not in service, renewal under way', 'Maßnahme fertig gestellt, nicht unter Verkehr': 'measure finished, not in service yet',
     'Bauwerk unter Verkehr, Umstufung in der Vorbereitung': 'in service, reclassification in preparation', 'Bauwerk nicht unter Verkehr, Maßnahme der Bauwerkserhaltung in der Ausführung': 'not in service, maintenance under way', 'Bauwerk nicht unter Verkehr, Bauwerkserhaltung nicht erforderlich': 'not in service, no maintenance needed', 'BW nicht unter Verkehr, Um- und Ausbau in der Ausführung': 'not in service, extension under way'}
yb = pd.to_numeric(q.baujahr, errors='coerce'); zn = pd.to_numeric(q.zn, errors='coerce'); zn = zn.where((zn > 0) & (zn <= 40)); zn = zn.where(zn >= 10, zn * 10) / 10      # the file gives 23 for 2.3 and 2 for 2.0
name = txt(q.bauwerksname)
# The file gives the width without its decimal sign (149 for 14.9 m, 1175 for 11.75 m). The factor 1, 0.1 or 0.01 that agrees best with area / length restores it. No width where no factor agrees within 30%.
br, ln_, fl = (pd.to_numeric(q[k], errors='coerce') for k in ('breite', 'laenge', 'flaeche')); est = (fl / ln_).where((fl > 0) & (ln_ > 0) & (br > 0)); S_ = np.array([1, .1, .01])
with np.errstate(divide='ignore', invalid='ignore'): dv = np.abs(np.log(br.values[:, None] * S_ / est.values[:, None]))
kk = np.argmin(np.nan_to_num(dv, nan=np.inf), axis=1); wd = pd.Series(np.where(dv[np.arange(len(q)), kk] < np.log(1.3), np.round(br.values * S_[kk], 2), np.nan), index=q.index)
lp = pd.to_numeric(q.jahr_letzte_hauptpruefung, errors='coerce'); lp = lp.where(lp <= 2026)                                   # three parts have a year after 2026
de = pd.DataFrame(dict(bridge_id='DE-' + txt(q.id_nr), name=name, municipality=txt(q.ort), structure_kind='road bridge', carries=txt(q.hoechst_sachverhalt_oben).str.replace(r'^\*?O:\s*', '', regex=True), crosses=txt(q.hoechst_sachverhalt_unten).str.replace(r'^\*?U:\s*', '', regex=True), owner=txt(q.amt), design=txt(q.konstruktion), material=q.baustoffklasse.map(M), year_built=yb.where((yb > 1500) & (yb <= 2026)),
    length_m=q.laenge, width_m=wd, area_m2=q.flaeche, condition_value=zn, condition_scale=np.where(zn.notna(), 'Zustandsnote, 1.0 very good to 4.0 insufficient', None), last_inspection=lp, load_index=txt(q.trag_l_idx).where(txt(q.trag_l_idx).isin(['I', 'II', 'III', 'IV', 'V'])),
    service_state=txt(q.teil_bw_stadium).map(lambda v: 'in service, renewal under way' if isinstance(v, str) and v.startswith('BW unter Verkehr, Erneuerung') else T.get(v, v)), restriction=np.where(q.sperrung_sv == 'ja', 'restriction for heavy traffic (field Sperrung SV; the source does not define it further)', None), strengthening=txt(q.status_der_nr).map(lambda v: N.get(v, v)), source_id='bast_bridges', source_key=txt(q.id_nr), group_key='DE-' + q.bwnr.astype(str), lon=lon, lat=lat))
DE = pd.concat([fin(x, 'DE') for x in (de, waterway('DE'))], ignore_index=True); save(DE, 'bridges', 'DE')
print('no coordinates', int(DE.lon.isna().sum()), 'condition', DE.condition_value.describe().round(2).to_dict()); print(DE.condition_value.value_counts(bins=[0.9, 1.45, 1.95, 2.45, 2.95, 3.45, 4]).to_dict()); print(DE.bridge_id.is_unique, BE.bridge_id.is_unique, NL.bridge_id.is_unique)
