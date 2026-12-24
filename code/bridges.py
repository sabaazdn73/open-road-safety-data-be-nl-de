# Bridges and other structures: one row per record of a source. Records of the same structure are joined later in clusters.py.
# Usage: python bridges.py
from common import *
from outlines import kerngis, CODE
COLS = ['bridge_id', 'country', 'nuts3', 'municipality', 'name', 'structure_kind', 'carries', 'crosses', 'roads_at_bridge', 'road_numbers', 'road_class', 'road_manager', 'owner', 'design', 'material', 'year_built', 'length_m', 'width_m', 'area_m2',
        'condition_value', 'condition_text', 'condition_scale', 'last_inspection', 'load_index', 'service_state', 'restriction', 'strengthening', 'increased_inspection', 'deferred_works', 'planned_works', 'source_id', 'source_key', 'group_key', 'lon', 'lat', 'structure_code', 'load_index_source', 'runs_beside', 'movable', 'position_doubtful', 'source_status', 'record_note']
txt = lambda s: s.astype(str).str.replace(r'\s+', ' ', regex=True).str.strip().replace({'None': None, 'nan': None, '': None, '-': None, '--': None})
# What crosses on a bridge of the waterway register stands only in its name (Dutch, also for Belgium and Germany) and its note. A bridge for road and rail together stays a road bridge.
RAIL = r'(?<!onder-)(?:spoorbrug|spoarbr|spoorbrêge|spoorweg-?brug|spoorweg-?viaduct|spoorviaduct|treinbrug|trambrug|metrobrug|tramm-bahn|eisenbahnbr|pont (?:du )?chemin de fer|pont-?rail)'
FOOT = r'fiets-?brug|fytsbr|rijwielbrug|voet-?brug|voetgangers|voet-,|fiets-|fietsers|loopbrug|hoogholt|passerelle|fu(?:ß|ss)g|gehweg|\bsteg\b'
def crossing(name, note=None):
    t = name.fillna('').astype(str).str.lower(); u = t + ' | ' + (note.fillna('').astype(str).str.lower() if note is not None else ''); both = t.str.contains('verkeers-/spoorbrug|voormalige spoorbrug')
    return np.select([t.str.contains(RAIL) & ~both, u.str.contains(FOOT)], ['rail bridge', 'foot or cycle bridge'], '')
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
    k = crossing(q['name'], q.note); return pd.DataFrame(dict(bridge_id=cc + '-FIS' + q.id.astype(str), name=txt(q['name']), municipality=txt(q.city) if cc == 'NL' else None, structure_kind=np.where(k != '', k, np.where(q.canopen == 'Yes', 'movable bridge over a waterway', 'bridge over a waterway')), movable=q.canopen.map({'Yes': 'yes', 'No': 'no'}), crosses='waterway', length_m=q.length, width_m=q.width, service_state=q.condition.map({'CONSTRUCTED': None, 'UNDER_CONSTRUCTION': 'under construction', 'PLANNED_CONSTRUCTION': 'planned', 'RUINED': 'ruined'}), source_id='rws_fis_bridges', source_key=q.id.astype(str), lon=q.lon, lat=q.lat))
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
mv = pd.DataFrame(dict(bridge_id='BE-M' + q.id__d_v_w_.astype(str), name=q.naam__kunstwerk, municipality=q.gemeente, structure_kind='movable road bridge', movable='yes', crosses='canal ' + q.waterweg, owner='De Vlaamse Waterweg', design=q.type_brug.map({'Ophaalbrug': 'bascule bridge', 'Draaibrug': 'swing bridge', 'Hefbrug': 'lift bridge'}).fillna(q.type_brug),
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
    KIND = {'Viaduc routier (+ de 4 travées - grande hauteur)': 'road bridge', 'Pont autoroutier': 'motorway bridge', 'Viaduc autoroutier': 'motorway bridge', 'Pont route': 'road bridge', 'Pont RAVeL': 'foot or cycle bridge', 'Passerelle pour piétons': 'foot or cycle bridge', 'Cyclostrade': 'foot or cycle bridge', 'Pont canal': 'canal bridge',
            'Pont rail': 'rail bridge', 'Viaduc rail (+ de 4 travées - grande hauteur)': 'rail bridge', 'Pont mixte Rail-RAVeL': 'rail bridge', 'Mur de soutènement': 'retaining wall', 'Aqueduc - Dalot - Buse': 'culvert', 'Passage supérieur à faune': 'wildlife crossing', 'Passage inférieur à faune': 'wildlife crossing', 'Tunnel pour piétons': 'tunnel', "Tunnel pour cours d'eau": 'culvert', 'Tunnel pour chemin de fer': 'tunnel'}
    STATE = {'En service': 'in service', 'En travaux': 'under works', 'Hors-service': 'out of service', 'Circulation interdite': 'closed to traffic', 'Circulation limitée': 'traffic limited'}
    MAT = {'Béton armé': 'reinforced concrete', 'Maçonnerie de pierres': 'stone masonry', 'Béton précontraint': 'prestressed concrete', 'Maçonnerie de briques': 'brick masonry', 'Maçonnerie': 'masonry', 'Buse métallique': 'steel pipe', 'Béton précontraint en usine (préfabriqué)': 'prestressed concrete, precast', 'Béton armé en éléments préfabriqués': 'reinforced concrete, precast', 'Béton': 'concrete', 'Métallique': 'steel', 'Mixte (poutre métallique - dalle en béton)': 'composite steel and concrete'}
    MAT.update({'Maçonnerie de pierres de taille': 'cut stone masonry', 'Poutres préfléchies (préflex - flextress)': 'composite, preflex beams', 'Métallique rivé': 'steel, riveted', 'Métallique soudé': 'steel, welded', 'Mixte enrobé': 'steel beams in concrete', 'Mixte (poutre métallique - dalle en bois)': 'steel beams, timber deck', 'Béton postcontraint': 'post-tensioned concrete', 'Terre armée': 'reinforced earth', 'Bois': 'timber', 'Aluminium': 'aluminium', 'Autres matériaux ': 'other', 'Autres matériaux': 'other', 'Béton projeté': 'sprayed concrete', 'Béton léger précontraint': 'prestressed lightweight concrete', 'PRV (Polyester renforcé de fibres de verre)': 'glass fibre reinforced polyester', 'Mixte soudé': 'composite steel and concrete, welded', 'Béton léger armé': 'reinforced lightweight concrete', 'Asbeste-ciment': 'asbestos cement', 'Mixte précontraint': 'composite, prestressed'})
    NOF = lambda n: next((v for k, v in (('PONT RAIL', 'rail bridge'), ('PASSERELLE', 'foot or cycle bridge'), ('MUR', 'retaining wall'), ('AQUEDUC', 'culvert'), ('BUSE', 'culvert'), ('PERTUIS', 'culvert'), ('DALOT', 'culvert'), ('PONT', 'bridge (kind not given)'), ('PONCEAU', 'bridge (kind not given)'), ('VIADUC', 'bridge (kind not given)')) if str(n).strip().upper().startswith(k)), 'other structure')      # 256 structures have no function in the source: the first word of the name says what they are
    lon, lat = to_wgs(q.COORD_X, q.COORD_Y, L72)
    wa = pd.DataFrame(dict(bridge_id='BE-S' + txt(q.NUM_BDOA), name=txt(q.NOM), municipality=txt(q.COMMUNE).str.title(), structure_kind=[KIND.get(v, 'tunnel' if 'Tunnel' in v else 'other structure') if isinstance(v, str) else NOF(n) for v, n in zip(q.FONCTION, q.NOM)], structure_code=txt(q.NUM_BDOA).str.replace(r'-\d+$', '', regex=True), carries=txt(q.NOM_VOIE_SUP), crosses=txt(q.NOM_VOIE_INF), owner=txt(q.DESC_GEST_PRINCIPAL),
        design=txt(q.TYPE_DE_STRUCTURE), material=q.MATERIAU.map(lambda v: MAT.get(v, v)), length_m=q.LONGUEUR, service_state=q.ETAT_DE_SERVICE.map(STATE), source_id='wallonia_bdoa', source_key=txt(q.NUM_BDOA), lon=lon, lat=lat))
BE = pd.concat([fin(x, 'BE') for x in (g, mv, fx, cv, wa, waterway('BE')) if x is not None], ignore_index=True)
save(BE, 'bridges', 'BE'); print(BE.source_id.value_counts().to_dict(), BE.service_state.value_counts().to_dict())

# Netherlands --------------------------------------------------------------------------------------------------
S = {'V': 'road bridge', 'BV': 'road bridge', 'BB': 'movable road bridge', 'F': 'road bridge', 'EC': 'wildlife crossing', 'AQ': 'canal bridge', 'OND': 'underpass', 'T': 'tunnel'}
q = kerngis(); q = q[q.part.isna()].reset_index(drop=True)      # piers, abutments and noise barriers are parts and stand in the table structures
lon, lat = to_wgs(q.x, q.y, RD); y = pd.to_numeric(q.year, errors='coerce'); o_ = q.text.str.lower(); n_ = q.name.fillna('').str.lower()      # 'Spoorviaduct' in this register is a road bridge over a railway, 'Fietstunnel' the road bridge over a cycle path
bad = q.name.str.contains('Nog in te winnen|Niet van toepassing|Geen informatie|ONBEKEND|Zie veld', na=True) | q.name.str.strip().str.lower().isin(['naam onbekend', 'onbekend', 'geen informatie', 'n.v.t.'])      # placeholders of the source
kd = np.select([o_.str.contains('kleinwild|wildtunnel|ecotunnel|cerviduct|faunavoorz|ecoduct'), q.soort.isin(['V', 'BV', 'BB', 'F']) & (o_.str.contains('vonder|vlonder|plankier|loopbrug|voetgangersbrug|fietsbrug|voetpad') | n_.str.contains('(?:fiets|voet|loop|voetgangers|wandel|rijwiel)-? ?(?:brug|viaduct)|brug fiets$|brug in het rijwielpad')), q.soort.isin(['V', 'BV', 'BB']) & (o_.isin(['spoorbrug', 'spoorviaduct']) | n_.str.contains('^spoorbrug|metroviaduct|viaduct in de trambaan|^viaduct tram$'))], ['wildlife crossing', 'foot or cycle bridge', 'rail bridge'], q.soort.map(S))
kg = pd.DataFrame(dict(bridge_id=q.bridge_id, name=txt(q.name.where(~bad)), structure_kind=kd, movable=np.where(q.soort == 'BB', 'yes', None), owner='Rijkswaterstaat register, manager code ' + q.mgr, year_built=y.where((y >= 1850) & (y <= 2026)), area_m2=q.area.round(0), source_id='rws_kerngis_structures', source_key=q.id, structure_code=q.structure_code, record_note=q.id_note, lon=lon, lat=lat))
j = json.load(open(NEW + 'nl_rws/nl_rws_state_of_infrastructure_and_bridges_2026-12-22.json'))
fi = waterway('NL')
L = j['layers']; A = {}
def add(layer, col, val):
    for r in L[layer]:
        if r.get('kw_type') and re.search('Brug|Viaduct|Tunnel|Onderdoorgang', r['kw_type']): x = A.setdefault(r['kw_code'], dict(name=r['kunstwerk'], kind=r['kw_type'], note=r['kw_omschr'], net=r['netwerk'], lon=r['lon'], lat=r['lat'])); x[col] = x.get(col) or val(r)
W = {'Gewichtsbeperking zwaar verkeer fietspad': 'weight limit on the cycle path', 'Gewichtsbeperking zwaar verkeer': 'weight limit for heavy traffic', 'Volledig afgesloten voor wegverkeer': 'closed to road traffic', 'Minder rijstroken beschikbaar': 'fewer lanes open', 'Snelheidsbeperking': 'speed limit', 'Gesloten voor gemotoriseerd verkeer ivm renovatie': 'closed to motor traffic, renovation', 'Exeptioneel / zwaar transport wordt geweerd': 'closed to exceptional heavy transport'}
def en(v):
    for a, b_ in W.items(): v = v.replace(a, b_)
    return v
# Every record holds the state fields of all maps, so each field is read from every layer. A map shows a structure under its number on that map only.
for layer in [k for m_ in ('kaart_1', 'kaart_2', 'werkzaamheden_hoofdwegennet', 'werkzaamheden_hoofdvaarwegennet', 'kaart_3b') for k in L if m_ in k]:
    for col, val in (('restriction', lambda r: en(r['sub1_hwn'] or '') or None), ('planned_works', lambda r: {'Vernieuwing': 'renewal', 'Onderhoud': 'maintenance'}.get(r['sub2'], 'large maintenance or renewal' if layer.startswith('kaart_2') else None)), ('deferred_works', lambda r: 'yes' if 'uitgestelde' in (r['sub3'] or '').lower() or layer.startswith('kaart_3a') else None),
                     ('increased_inspection', lambda r: 'yes' if 'verhoogd inspectie' in (r['sub3'] or '').lower() or layer.startswith('kaart_3b') else None), ('source_status', lambda r: 'finished ' + r['afgerond_datum'][:10] if r['afgerond_status'] == 'Afgerond' else None)): add(layer, col, val)
q = pd.DataFrame([dict(code=k, **v) for k, v in A.items()])
kr = crossing(q['name']); st = pd.DataFrame(dict(bridge_id='NL-R' + q.code, name=q['name'], structure_kind=np.where(kr == 'rail bridge', kr, q.kind.map({'Brug (vast)': 'road bridge', 'Brug (beweegbaar)': 'movable road bridge', 'Viaduct': 'road bridge', 'Tunnel': 'tunnel', 'Onderdoorgang': 'underpass'}).fillna('other structure')), movable=q.kind.map({'Brug (beweegbaar)': 'yes', 'Brug (vast)': 'no'}), structure_code=q.code.str.replace(r'^(\d\d[A-Z]-\d{3})(\d\d)$', r'\1-\2', regex=True).str.extract(CODE)[0], source_status=q.source_status, crosses=q.note, owner='Rijkswaterstaat', restriction=q.restriction, planned_works=q.planned_works, deferred_works=q.deferred_works, increased_inspection=q.increased_inspection, source_id='rws_state_of_infrastructure', source_key=q.code, lon=q.lon, lat=q.lat))
NL = pd.concat([fin(x, 'NL') for x in (kg, fi, st)], ignore_index=True)
save(NL, 'bridges', 'NL'); print(NL.source_id.value_counts().to_dict(), NL.restriction.value_counts().to_dict())

# Germany ------------------------------------------------------------------------------------------------------
# Two files of BASt. The csv of the Brueckenstatistik (state of March 2026) gives the mark, load index, year built, size, state of service, type and material. It has no places and no names.
# The layer at Esri gives place, name, municipality, roads, last main inspection, restriction and recalculation. It is an older state: the marks of parts whose inspection fell due in 2025 differ.
j = json.load(open(NEW + 'de_bast_bridges/de_bridges_bast_esri_2026-11.json')); q = pd.DataFrame(j['rows'], columns=j['cols']); q['k'] = txt(q.id_nr)
c = pd.read_csv(RAW + 'added_2026_12/Brueckenstatistik-csv.csv', dtype=str, encoding='utf-8'); c['k'] = txt(c.id_nr); assert c.k.is_unique and q.k.is_unique
q = q.merge(c.set_index('k').add_prefix('c_'), left_on='k', right_index=True, how='outer', indicator='src', sort=False); q = pd.concat([q[q.src != 'right_only'].set_index('k').loc[[x for x in txt(pd.Series([r_[1] for r_ in j['rows']]))]], q[q.src == 'right_only'].set_index('k')]).reset_index()
new = q.src.ne('left_only').values      # parts that are in the csv
def two(a, b): return q['c_' + a].where(new, q[b].astype(object).where(q[b].notna(), None))
q['bwnr'] = q.bwnr.astype(object).where(q.bwnr.notna(), q.c_bwnr).map(lambda v: str(int(float(v)))); q['baujahr'], q['laenge'], q['flaeche'], q['trag_l_idx'], q['teil_bw_stadium'], q['baustoffklasse'] = (two(*x) for x in (('baujahr', 'baujahr'), ('laenge', 'laenge'), ('flaeche', 'flaeche'), ('trag_l_idx', 'trag_l_idx'), ('stadium_text', 'teil_bw_stadium'), ('baustoffklasse', 'baustoffklasse')))
lon, lat = to_wgs(q.X, q.Y, UTM)
M = {'Beton/Stahlbeton': 'reinforced concrete', 'Spannbeton': 'prestressed concrete', 'Stahl/Leichtmetall': 'steel', 'Stahlverbund': 'composite steel and concrete', 'Stein': 'stone', 'Holz': 'timber', 'Sonstiger Baustoff': 'other'}
N = {'Nachrechnung durchgeführt - Ertüchtigungsmaßnahmen geplant': 'recalculated, strengthening planned', 'Nachrechnung durchgeführt - Ertüchtigungsmaßnahme nicht erforderlich': 'recalculated, no strengthening needed', 'Nachrechnung/Ertüchtigung noch nicht geplant': 'recalculation not planned yet', 'Nachrechnung entbehrlich - Ertüchtigungsmaßnahmen ohne Nachrechnung geplant': 'strengthening planned without recalculation', 'Nachrechnung geplant': 'recalculation planned',
     'Nachrechnung durchgeführt - Ertüchtigungsmaßnahme noch nicht geplant': 'recalculated, strengthening not planned yet', 'Nachrechnung entbehrlich - Ertüchtigungsmaßnahme nicht erforderlich': 'no recalculation and no strengthening needed', 'Nachrechnung beauftragt': 'recalculation ordered', 'Nachrechnung durchgeführt - alle Ertüchtigungsmaßnahmen abgeschlossen': 'recalculated, all strengthening completed',
     'Nachrechnung durchgeführt - umgehende/kurzfristige Ertüchtigungsmaßn. abgeschl.': 'recalculated, immediate and short-term strengthening completed', 'Nachrechnung entbehrlich - Teilbauwerk bereits ersetzt/beseitigt': 'no recalculation needed, part already replaced or removed',
     'Nachrechnung entbehrlich - alle Ertüchtigungsmaßnahmen abgeschlossen': 'no recalculation needed, all strengthening completed', 'Nachrechnung entbehrlich - Teilbauwerk abgestuft': 'no recalculation needed, part downgraded', 'Nachrechnung entbehrlich - umgehende/kurzfristige Ertüchtigungsmaßn. abgeschl.': 'no recalculation needed, immediate and short-term strengthening completed'}
T = {'Bauwerk unter Verkehr': 'in service', 'Bauwerk unter Verkehr, Erneuerung/Ersatzneubau in Planung': 'in service, renewal planned', 'Bauwerk unter Verkehr, Instandsetzung in Planung': 'in service, repair planned', 'Bauwerk unter Verkehr, Instandsetzung in der Ausführung': 'in service, repair under way', 'Bauwerk nicht unter Verkehr': 'not in service', 'Neubau fertig gestellt, nicht unter Verkehr': 'new, not in service yet',
     'Bauwerk unter Verkehr, Um- und Ausbau in Planung': 'in service, extension planned', 'Bauwerk nicht unter Verkehr, Bauwerkserhaltung erforderlich': 'not in service, maintenance needed', 'Bauwerk unter Verkehr, Erneuerung/Ersatzneubau in der Ausführung': 'in service, renewal under way',
     'BW nicht unter Verkehr, Instandsetzung in der Ausführung': 'not in service, repair under way', 'Bauwerk unter Verkehr, Um- und Ausbau in der Ausführung': 'in service, extension under way', 'BW unter Verkehr, Instandsetzung in der Ausführung, keine Umleitung erforderlich': 'in service, repair under way', 'BW nicht unter Verkehr, Erneuerung/Ersatzneubau in der Ausführung': 'not in service, renewal under way', 'BW nicht unter Verkehr, Ausführ. Erneuerung/Ersatz, örtl. Umleit. eigene Baulast': 'not in service, renewal under way', 'Maßnahme fertig gestellt, nicht unter Verkehr': 'measure finished, not in service yet',
     'Bauwerk unter Verkehr, Umstufung in der Vorbereitung': 'in service, reclassification in preparation', 'Bauwerk nicht unter Verkehr, Maßnahme der Bauwerkserhaltung in der Ausführung': 'not in service, maintenance under way', 'Bauwerk nicht unter Verkehr, Bauwerkserhaltung nicht erforderlich': 'not in service, no maintenance needed', 'BW nicht unter Verkehr, Um- und Ausbau in der Ausführung': 'not in service, extension under way'}
yb = pd.to_numeric(q.baujahr, errors='coerce'); zn = pd.to_numeric(q.zn, errors='coerce'); zn = zn.where((zn > 0) & (zn <= 40)); zn = zn.where(zn >= 10, zn * 10) / 10      # the layer gives 23 for 2.3 and 2 for 2.0
zn = pd.to_numeric(q.c_zustandsnote, errors='coerce').where(new, zn)
name = txt(q.bauwerksname)
# Parts that are only in the layer: it gives the width without its decimal sign (149 for 14.9 m, 1175 for 11.75 m). The factor 1, 0.1 or 0.01 that agrees best with area / length restores it. No width where no factor agrees within 30%.
br, ln_, fl = (pd.to_numeric(q[k], errors='coerce') for k in ('breite', 'laenge', 'flaeche')); est = (fl / ln_).where((fl > 0) & (ln_ > 0) & (br > 0)); S_ = np.array([1, .1, .01])
with np.errstate(divide='ignore', invalid='ignore'): dv = np.abs(np.log(br.values[:, None] * S_ / est.values[:, None]))
kk = np.argmin(np.nan_to_num(dv, nan=np.inf), axis=1); wd = pd.Series(np.where(dv[np.arange(len(q)), kk] < np.log(1.3), np.round(br.values * S_[kk], 2), np.nan), index=q.index); wd = pd.to_numeric(q.c_breite, errors='coerce').where(new, wd)
lp = pd.to_numeric(q.jahr_letzte_hauptpruefung, errors='coerce'); lp = lp.where(lp <= 2026)                                   # three parts have a year after 2026
up, un = txt(q.hoechst_sachverhalt_oben).fillna(''), txt(q.hoechst_sachverhalt_unten).fillna(''); beside = up.str.match(r'^\*?EO?:'); ti = txt(q.trag_l_idx); art = txt(q.c_bauwerksart_text).where(new, txt(q.teil_bw_bwart)); nm = name.fillna(''); part = nm.str.split('/').str[-1]      # E: the structure runs beside the road (a cycle path, a noise barrier, a pipe) and does not carry it
noise = nm.str.contains(r'LSW|LS-B|LS-Tr|Lärmsch|Laermsch|Schallsch') & (beside | up.eq('')) & (wd.le(3.5) | nm.str.contains('Lärmschutzgalerie'))
foot = up.str.contains(r'^\*?(?:E|O|EO): (?:G\+R|Gehweg|Radweg)\b') | ti.eq('GR') & ~up.str.match(r'^\*?O: [AB] ') | beside & wd.le(6) & part.str.contains(r'(?i)(?:rad|geh|fu(?:ß|ss)|gänger)[a-zäöü -]*(?:brücke|br\b|steg)|brücke (?:grw|rw|gw|g\+r|geh|rad)')
kind = np.select([noise, foot, art.fillna('').str.startswith('Rohr als Brücke')], ['noise barrier', 'foot or cycle bridge', 'pipe culvert'], 'road bridge')
typ = txt(q.konstruktion).where(txt(q.konstruktion).notna() & ~(new & txt(q.teil_bw_bwart).notna() & (txt(q.teil_bw_bwart) != art)), art)      # the layer describes the type in more detail; where the csv has another type, or the layer none, the type of the csv
# A part whose place lies far from the other parts of its structure number: farther than all parts together are long or wide (a stream under a road is wide), and at least 500 m. The largest group of parts that stand together counts as right; without a largest group every part is doubtful.
far = np.zeros(len(q), bool); ok_ = q.X.notna().values; ext = np.fmax(pd.to_numeric(q.laenge, errors='coerce').values, wd.values)
for i in pd.Series(np.flatnonzero(ok_)).groupby(q.bwnr.values[ok_]).agg(list):
    if len(i) < 2 or nm[i[0]].startswith(('LS-BW', 'LSW')): continue      # a noise barrier can be some kilometres long
    P_ = q.loc[i, ['X', 'Y']].astype(float).values; D_ = np.hypot(*(P_[:, None] - P_[None]).transpose(2, 0, 1)) <= max(500, np.nansum(ext[i])); g_ = np.arange(len(i))
    for _ in i: g_ = np.where(D_, g_[None], len(i)).min(1)
    z_ = np.bincount(g_, minlength=len(i))
    if (z_ > 0).sum() > 1: far[i] = (z_[g_] < z_.max()) if (z_ == z_.max()).sum() == 1 else True
de = pd.DataFrame(dict(bridge_id='DE-' + q.k, name=name, municipality=txt(q.ort), structure_kind=kind, carries=up.where(~beside & up.ne('')).str.replace(r'^\*?O:\s*', '', regex=True), runs_beside=up.where(beside).str.replace(r'^\*?EO?:\s*', '', regex=True), crosses=un.where(un.ne('')).str.replace(r'^\*?E?U:\s*', '', regex=True), owner=txt(q.amt), design=typ, material=q.baustoffklasse.map(M), year_built=yb.where((yb > 1500) & (yb <= 2026)),
    length_m=q.laenge, width_m=wd, area_m2=q.flaeche, structure_code=q.bwnr, load_index_source=ti, position_doubtful=np.where(far, 'yes', None), record_note=np.select([q.src.eq('left_only'), q.src.eq('right_only')], ['not in the file of BASt of March 2026: mark, size and state of the older layer', 'only in the file of BASt of March 2026: no place and no name'], None), condition_value=zn, condition_scale=np.where(zn.notna(), 'Zustandsnote, 1.0 very good to 4.0 insufficient', None), last_inspection=lp, load_index=ti.where(ti.isin(['I', 'II', 'III', 'IV', 'V'])),
    service_state=txt(q.teil_bw_stadium).map(lambda v: 'in service, renewal under way' if isinstance(v, str) and v.startswith('BW unter Verkehr, Erneuerung') else T.get(v, v)), restriction=np.where(q.sperrung_sv == 'ja', 'restriction for heavy traffic (field Sperrung SV; the source does not define it further)', None), strengthening=txt(q.status_der_nr).map(lambda v: N.get(v, v)), source_id='bast_bridges', source_key=q.k, group_key='DE-' + q.bwnr, lon=lon, lat=lat))
DE = pd.concat([fin(x, 'DE') for x in (de, waterway('DE'))], ignore_index=True); save(DE, 'bridges', 'DE')
print('no coordinates', int(DE.lon.isna().sum()), 'condition', DE.condition_value.describe().round(2).to_dict()); print(DE.condition_value.value_counts(bins=[0.9, 1.45, 1.95, 2.45, 2.95, 3.45, 4]).to_dict()); print(DE.bridge_id.is_unique, BE.bridge_id.is_unique, NL.bridge_id.is_unique)
