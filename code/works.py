# Works on roads and bridges, one row per work, road and period.
# Usage: python works.py        (GIPOD is added by gipod.py)
from common import *
from persons import scrub, first_names, by_key
import csv, xml.etree.ElementTree as ET, datetime as dt
csv.field_size_limit(10**9)
COLS = ['work_id', 'country', 'nuts3', 'road', 'place', 'kind', 'action', 'source_type', 'description', 'owner', 'start', 'end', 'date_precision', 'status', 'closure', 'detour', 'mobile', 'site_key', 'gipod_id', 'structure_key', 'length_m', 'source_id', 'lon', 'lat', 'wkt', 'closure_basis', 'lanes_open', 'detour_for', 'status_source', 'kind_from_text', 'periods',
    'road_code', 'direction', 'closed_direction', 'carriageway_part', 'km_from', 'km_to', 'sections', 'phase', 'records', 'last_change', 'standard_detour', 'hindrance_class', 'hindrance_category', 'expected_delay', 'subject', 'hours_in_periods', 'closed_part']      # the second line: since version 1.8.0, closed_part since 2.0.1
def fin(d, cc):
    d['country'] = cc; d['nuts3'] = nuts3(pd.to_numeric(d.lon), pd.to_numeric(d.lat), cc)
    for k in COLS:
        if k not in d: d[k] = None
    for k, e in (('action', ['']), ('source_type', ['']), ('description', ['', '0']), ('structure_key', ['', 'Néant'])): d[k] = d[k].where(~d[k].isin(e))      # an empty text or a placeholder of the source is an empty cell
    d['gipod_id'] = d.gipod_id.map(lambda v: (';'.join(x for x in str(v).split(';') if x != '-1') or None) if v is not None and v == v else None)      # -1 stands for no number
    for k in ('lanes_open', 'periods', 'records', 'hindrance_class'): d[k] = pd.to_numeric(d[k]).astype('Int32')
    return d[COLS]
from pyproj import Transformer
T = Transformer.from_crs(L72, WGS, always_xy=True)
def to_line(g, tol=5):
    # simplified line in WGS 84 with five decimals
    if g is None or g.is_empty: return None
    g = shapely.simplify(g, tol)
    g = shapely.transform(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])).round(5))
    return shapely.to_wkt(g, rounding_precision=5)
def mid(g):
    ls = [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and l.length > 0]
    if not ls: return shapely.get_point(shapely.get_geometry(g, 0), 0) if g.geom_type.startswith('Multi') else g.representative_point()
    m = max(ls, key=lambda l: l.length); return m.interpolate(m.length / 2)

# Class of the object that the words of a record name. The type of AWV is often 'Andere' or a list of every object of the contract, and the feed of NDW has few types.
# A class is given only when the words point to one class: words for the pavement with a cycle path or a footpath and no carriageway mean the path, markings and temporary signs count only when nothing else is named.
OBJ = r'(?:brug|bruggen|viaduct|viaducten|tunnel|tunnels|duiker|duikers|kunstwerk|kunstwerken|onderdoorgang|ecoduct|\w*(?:fiets|voetgangers|spoor|weg|schelde|kanaal|bevrijdings|kennedy|liefkenshoek|beveren|rupel|leonard|tijsmans)(?:brug|bruggen|tunnel|tunnels))'
TK = dict(st=re.compile(r'brugdek|brug(?:gen)?voeg|voegovergang|brug(?:gen)?[ -]?(?:inspecti|onderhoud|herstel|renovati|leuning)|tunnel[ -]?(?:onderhoud|reinig|sluiting|afsluiting|wasbeurt|inspecti)|wasbeurt \w*tunnel|(?:herstel\w*|renovati?e\w*|vervang\w*|vernieuw\w*|onderhoud\w*|inspecti\w*|reinig\w*|afbraak|sloop|slopen|bouw|bouwen|aanleg|conserver\w*|nieuwe|renoveren|herbouw)[ :-]+(?:van |aan |in |de |het |een |nieuwe |periodiek |oude )*' + OBJ + r'\b'),
          pv=re.compile(r'asfalt(?!weg|straat|centrale)|\bkws\b|toplaag|toplagen|deklaag|deklagen|wegdek(?!sens)|punch-?\s?out|betonpla(?:at|ten)|betonverhard|overlaging|slemlaag|bestrijking|voegvulling|kasseien|(?:rijweg|rijbaan|wegverharding|verharding|rijvak)\w*\W+(?:\w+\W+){0,2}(?:herstel|vernieuw|verzak)|(?:herstel\w*|vernieuw\w*|verzak\w*|renovatie)\W+(?:\w+\W+){0,3}(?:rijweg|rijbaan|wegverharding|verharding|rijvak)\b'),
          cy=re.compile(r'fietspad|fietspaden|fietssnelweg|fiets- ?en voetpad|fietsstro'), ft=re.compile(r'voetpad|voetpaden|trottoir|stoep'), cw=re.compile(r'rijweg|rijbaan|rijvak|rijstro|wegdek|wegenis|heraanleg|herinricht|kruispunt|rotonde|bushalte|parkeer|n-wegen|toplaag|oversteek|oversteken|middeneiland|structureel onderhoud|bocht|afslag|zijstraat|gietasfalt|zuiger|slikker|ontsluiting|geleider|riolering'), nx=re.compile(r'(?:uitgezonderd|naast|langs|thv|t\.?h\.?v\.?|ter hoogte van|tussen|voor|vegen) (?:het |de )?(?:\w+ )?fietspad|huren van|vluchtheuvel|ladingverlies'),
          eq=re.compile(r'vangrail|geleiderail|geleideconstructi|afschermende constructi|obstakelbeveilig|camera|\banpr|\blussen\b|herslijp|detectielus|verlicht|lichtmast|led ?ombouw|son2led|relighting|\bmaai|snoei|\bbomen|\bbermen\b|straatkolk|\w*kolken\b|\bgracht(?:en)?\b|\bvri\b|verkeerslicht|flitspa|portiek|portaal|seinbrug|geluids(?:scherm|wand|werend)|\bmiv\b|\brvms\b|zwerfvuil|hoogspanningscabine|trajectcontrole|wegkant'), wk=re.compile(r'markering|belijning|verkeersborden|bebakening|(?:verticale|horizontale|vaste) signalisatie'))
def text_kind(t, kind):
    t = (t or '').lower(); h = {k: bool(v.search(t)) for k, v in TK.items()}
    if h['pv'] and (h['cy'] or h['ft']) and not h['cw']: h['pv'] = False
    if h['nx'] or h['pv'] and re.search('parkeer|parking', t): return None
    if h['cy'] and h['cw'] or h['eq'] and not h['pv'] and re.search('kruispunt|heraanleg|herinricht', t) and re.search('aanpass|aanleg|herinricht', t): return None      # together with the carriageway, a junction or a crossing: no single class
    n = [c for k, c in (('st', 'structure'), ('pv', 'pavement'), ('eq', 'road equipment and roadside'), ('cy', 'cycle path')) if h[k]] or (['road equipment and roadside'] if h['wk'] and not h['ft'] else [])
    k = n[0] if len(n) == 1 else None
    if k == kind or (k, kind) == ('cycle path', 'structure') or (k, kind) == ('pavement', 'cycle path') and not h['cw']: return None      # no other class: the path can be the bridge, and asphalt can be that of the path
    return k

# Place of the works on the road, as the source gives it. The last digit of a road code is the direction: 1 where the kilometres rise, 2 where they fall. Digits 6 and 7 are 00 for the main carriageway.
# phase is free text of the agency: only numbers of phases, contracts and weeks, and months, are taken, because other texts can hold a name
PH = re.compile(r'(?i)(?:(?:fase|plan|zone|week|lot|f) ?)?\d{1,3}(?:[.,/+ -]{1,3}\d{1,3}){0,2} ?[a-z]?|fase [a-z]{1,2}|(?:KB|SWN|SWO|SOM)[/-]\d{3,5}|T\d\d/\d{4}(?:_\d)?|overige|januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december')
STD = {r['Route'] for r in csv.DictReader(open(NEW + 'be_awv_flanders/Standaardomleidingen.csv', encoding='utf-8')) if r['Route']}      # names of the standard detours of motorways, route_code in the table detours
post = lambda c, v: 47.2 if c == 'A0140002' and float(v) == 472 else float(v)      # one post of the source has lost its decimal point; it stands at kilometre 47.2
def on_road(v, full):
    co = [(x[7][:1].upper() + x[7][1:]) or None for x in v]; dr = lambda c: {'1': 'ascending', '2': 'descending'}.get(c[-1]) if c and len(c) >= 4 else None; both = lambda q: None if not q else 'both' if len(q) > 1 else q.pop()
    part = lambda q: None if not q else 'main and side' if len(q) > 1 else 'main' if True in q else 'side'; is_main = lambda c: {m[1] == '00' for m in [re.fullmatch(r'[A-Z]\d{4}(\d\d)\d', c or '')] if m}; pt = set().union(*(is_main(c) for c in co)); km = [post(c, x[a]) + float(x[a + 1]) / 1000 for c, x in zip(co, v) if x[8] and (len(pt) < 2 or (c or '')[5:7] == '00') for a in (8, 10)]      # works on the road and on a ramp: the kilometres of the road, because a ramp has a scale of its own that starts at 0
    return (';'.join(sorted({c for c in co if c})) or None, both({dr(c) for c in co} - {None}), both({dr(c) for c, x in zip(co, v) if 'Volledige rijbaan' in x[3]} - {None}) if full else None, part(pt),
        round(min(km), 3) if km else None, round(max(km), 3) if km else None, ' | '.join(sorted({f'{c}: {x[8]}{int(float(x[9])):+d} to {x[10]}{int(float(x[11])):+d}' for c, x in zip(co, v) if x[8]})) or None,
        '; '.join(sorted({x[12].strip() for x in v if PH.fullmatch(x[12].strip())})) or None, len(v), max(x[13] for x in v)[:10] or None, '; '.join(sorted({z for x in v for q in x[4].split(';') if q.strip().startswith('Omleidingen:') for z in (re.sub(r' \(\d+\)$', '', y.strip()) for y in q.strip()[12:].split(',')) if z in STD})) or None, part(set().union(*(is_main(c) for c, x in zip(co, v) if 'Volledige rijbaan' in x[3]))) if full else None)      # closed_part: the record can name a lane of the main carriageway and close only a ramp
# 1. Flanders, regional roads and motorways (AWV) ---------------------------------------------------------------
ACT = [('(Her)aanleg', 'construction or renewal'), ('Structureel onderhoud', 'structural maintenance'), ('Herstelling', 'repair'), ('Opmetingen en inspecties', 'measurement or inspection'), ('Reiniging', 'cleaning')]
ST = {'Uitgevoerd': 'executed', 'InUitvoering': 'under way', 'ConcreetGepland': 'planned', 'ConcreetVoorUitvoering': 'planned', 'NietConcreetGepland': 'planned', 'InOpmaak': 'planned'}
groups = {}
for f in sorted(glob.glob(NEW + 'be_awv_flanders/Werf_Innames_part*.csv')):
    for x in csv.DictReader(open(f, encoding='utf-8')):
        if x['Status'] not in ST: continue
        groups.setdefault((x['Werf_ID'], x['Ident8'].upper()[:5].replace('.', '0'), x['Inname_van_datum'][:16], x['Inname_tot_datum'][:16], x['Status']), []).append((x['Type'], x['Omschrijving'], x['Afdeling'], x['Innametypes'], x['Milderende_maatregelen'], x['GIPOD_ID'], shapely.to_wkb(shapely.from_wkt(x['geometry'])) if x['geometry'] else None, x['Ident8'], x['Van_refpunt'], x['Van_afst'], x['Tot_refpunt'], x['Tot_afst'], x['Fase'], x['Gewijzigd_op']))
print('AWV groups', len(groups), flush=True)
R = []
for (w, rd, a, b, s), v in groups.items():
    t = v[0][0]; occ = {o.strip() for r in v for o in r[3].split(';') if o.strip()}; mea = ' '.join(r[4] for r in v)
    obj = t.split(' - ')[1] if ' - ' in t else t
    cw, sw = 'Rijbaan' in obj and 'in de rijbaan' not in obj.replace('Rijbaan', ''), 'Kunstwerken' in obj
    cw = bool(re.search('Rijbaan (incl|excl)', obj))
    kind = 'pavement and structure' if cw and sw else 'structure' if sw else 'pavement' if cw else 'cycle path' if 'Fietspaden' in obj else 'road equipment and roadside' if re.search('Signalisatie|VRI|Wegverlichting|constructies|Bermen|Bomen|grachten|kolken|Seinbruggen|Lussen', obj) else 'other'
    clo = 'full carriageway' if 'Volledige rijbaan' in occ else 'lanes' if any(re.fullmatch(r'(Rijstrook )?\d+(,\d+)*', o) for o in occ) else 'no carriageway lane' if occ - {'Mobiele werf'} else 'unknown'
    # narrowed lanes: the record names what is occupied, no lane is among it, and the only effect that it states for traffic is that the lanes are narrower
    if clo == 'no carriageway lane' and 'versmald' in mea and not re.search(r'Alternerend|tijdelijke lichten|bypass|Omleiding|Doorgang: \d+ rijstroken(?! versmald)', mea): clo = 'narrowed lanes'
    cb = None
    if clo == 'full carriageway' and 'Plaatselijk verkeer toegelaten' in mea: clo = 'closed except local traffic'
    elif clo in ('no carriageway lane', 'unknown') and 'Alternerend' in mea: clo, cb = 'lanes', 'measure only: alternating traffic'      # traffic of both directions shares one lane, and no occupied lane is named
    elif clo == 'unknown' and 'versmald' in mea and not re.search(r'tijdelijke lichten|bypass|Omleiding|Doorgang: \d+ rijstroken(?! versmald)', mea): clo, cb = 'narrowed lanes', 'measure only: narrowed lanes'
    lo = [int(n) for n in re.findall(r'Doorgang: (\d+) rijstroken', mea)]; om = ' '.join(q for r in v for q in r[4].split(';') if q.strip().startswith('Omleiding'))
    dfor = [n for n, h in (('all road users', 'alle' in om), ('motor vehicles', '<3,5t' in om or re.search(r'\w/\w', om)), ('goods vehicles', re.search(r'>\d', om) and '<3,5t' not in om), ('cyclists', 'fietsers' in om), ('pedestrians', 'voetgangers' in om)) if h]
    gr = [shapely.from_wkb(r[6]) for r in v if r[6]]; gs = [shapely.simplify(q, 2) for q in gr]; g = shapely.union_all(gs) if len(gs) > 1 else gs[0] if gs else None
    if g is not None and not g.is_empty:
        p = mid(g); px, py = p.x, p.y                      # the point of a record stays where it was in the versions before 1.5.0
        u_ = shapely.union_all(gr)
        if len(gr) > 1 or shapely.length(u_) < .99 * shapely.length(gr[0]): g = shapely.simplify(u_, 2)      # lines that lie on each other are one line only before they are simplified; simplified first, they were counted twice in the length. The line of one record can lie on itself
        wkt_, ln = to_line(g), g.length
    else:
        px = py = np.nan; wkt_ = ln = None
        if gr: xy = shapely.get_coordinates(gr[0])[0]; px, py = xy if np.abs(xy).max() > 1 else (np.nan, np.nan)      # a line of length zero is a place; nine records give the origin of the coordinate system, which is none
    R.append((w, rd or None, kind, next((e for n, e in ACT if t.startswith(n)), None), t, v[0][1], 'Agentschap Wegen en Verkeer, ' + v[0][2], a.replace('T', ' ') or None, b.replace('T', ' ') or None, ST[s], clo, 'yes' if 'Omleiding' in mea else 'not recorded', 'yes' if 'Mobiel' in t or 'Mobiele werf' in occ else 'no', ';'.join(sorted({r[5] for r in v if r[5]})) or None, ln, px, py, wkt_, min(lo) if lo else None, '; '.join(dfor) or None, s, text_kind(v[0][1], kind), cb, *on_road(v, clo in ('full carriageway', 'closed except local traffic'))))
del groups
d = pd.DataFrame(R, columns='site road kind action source_type description owner start end status closure detour mobile gipod_id length_m x y wkt lanes_open detour_for status_source kind_from_text closure_basis road_code direction closed_direction carriageway_part km_from km_to sections phase records last_change standard_detour closed_part'.split()); del R
d['lon'], d['lat'] = to_wgs(d.x, d.y, L72); d['length_m'] = pd.to_numeric(d.length_m).round(0); d['date_precision'] = np.where(d.start.notna(), 'minute, reserved period', None); d['site_key'] = 'AWV-' + d.site
d = d.sort_values(['site', 'start', 'road'], na_position='last').reset_index(drop=True); d['work_id'] = 'BE-A' + d.site + '-' + (d.groupby('site').cumcount() + 1).astype(str); d['source_id'] = 'awv_works'
d['road'] = d.road.replace(NEW_ROADS)
d['description'] = d.description.map(scrub).map(scrub)      # names, telephone numbers and logins of persons; the second time finds a name beside a removed number
k = d.work_id.isin(['BE-A' + i for i in '36871-1 37040-1 40221-1 41263-1 46565-1 48634-1 53277-1 54230-1 55183-1 55184-1'.split()]); d['description'] = d.description.mask(k, d.description.map(first_names).str.replace(r'(?<=vragen naar )[a-z]+', '[removed]', regex=True))      # ten records that were read
d['description'] = d.description.mask(d.work_id.eq('BE-A51598-1'), d.description.str.replace(r'(?<=Gistel )\([^)]*\)', '[removed]', regex=True))
d['description'] = [by_key(i_, t_) for i_, t_ in zip(d.work_id, d.description)]
parts = [fin(d, 'BE')]; del d
# 2. Wallonia, projects on regional roads and motorways, 2010 to 2018 --------------------------------------------
MO = {m: i + 1 for i, m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())}
KD = {'PMS - Raclage/Pose 2 couches': ('pavement', 'milling and two new layers'), 'PMS - Raclage/Pose 1 couche': ('pavement', 'milling and one new layer'), 'PMS - Enduisage': ('pavement', 'surface dressing'), 'Réhabilitation lourde': ('pavement', 'heavy rehabilitation'), 'Sécurisation': ('safety measure', 'safety improvement'), "Ouvrage d'art": ('structure', 'works on a structure'), 'Nouvelle voirie': ('other', 'new road')}
import calendar
MO['aout'] = 8                                             # written without its accent in six cells; 'Aout Septembre' is a range, of which an end takes the last month
def ym(y, m, last):
    y = str(y or '').strip(); m = str(m or '').strip().lower(); k = [MO[w] for w in m.split() if w in MO]; k = k[-1 if last else 0] if k else None
    if not y.isdigit() or m == 'en cours': return None, None      # 'En cours' (going on) is not an end
    if not k: return y + ('-12-31' if last else '-01-01'), 'year'
    return f'{y}-{k:02d}-' + (f'{calendar.monthrange(int(y), k)[1]:02d}' if last else '01'), 'month'
W = json.load(open(NEW + 'be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json'))['layers']; R = []
for k in W:
    if not k.startswith('RES'): continue
    for r in W[k]['rows']:
        a, g = r['a'], r['g'] or {}
        G = shapely.MultiLineString([p for p in g['paths'] if len(p) > 1]) if g.get('paths') else shapely.Point(g['x'], g['y']) if 'x' in g and isinstance(g['x'], (int, float)) else None
        p = mid(G) if G is not None and not G.is_empty else None
        s, ps = ym(a['ANNEE_DEBUT'], a['MOIS_DEBUT'], 0); e, pe = ym(a['ANNEE_FIN'], a['MOIS_FIN'], 1); kd = KD[a['NOM_TYPE']]
        R.append(('BE-P' + re.sub(r'\D', '', k.split('/')[1]) + '-' + str(a['OBJECTID']), a['NUMERO_ROUTE'], kd[0], kd[1], a['NOM_TYPE'], (a['INTITULE'] or '').replace('_', "'"), s, e, ps, (a['NUMERO_BDOA'] or '').strip() or None, p.x if p else np.nan, p.y if p else np.nan, to_line(G) if G is not None and G.geom_type != 'Point' else None, G.length if G is not None and G.length else None, str(a['NUMERO']), {'+': 'ascending', '-': 'descending', '+/-': 'both'}.get(str(a['CODE_SENS']).strip()), *(round(float(a.get(z, a.get('CUMULEE'))) / 1000, 3) for z in ('CUMULEE_DEBUT', 'CUMULEE_FIN'))))
d = pd.DataFrame(R, columns='work_id road kind action source_type description start end date_precision structure_key x y wkt length_m site_key direction km_from km_to'.split()); d[['km_from', 'km_to']] = np.sort(d[['km_from', 'km_to']], axis=1); d['lon'], d['lat'] = to_wgs(d.x, d.y, L72); d['owner'] = 'SPW Mobilité et Infrastructures'; d['status'] = 'listed as project'; d['closure'] = 'unknown'; d['detour'] = 'not recorded'; d['source_id'] = 'wallonia_projects'; d['length_m'] = d.length_m.round(0)
parts.append(fin(d, 'BE'))
BE = pd.concat(parts, ignore_index=True); del parts; assert BE.work_id.is_unique
save(BE, 'works', 'BE', ('nuts3', 'start')); print(BE.groupby(['source_id', 'kind']).size().to_string()); print(BE.closure.value_counts().to_dict(), 'no place', int(BE.lon.isna().sum())); del BE

# 4. Netherlands, planned and current works (NDW, snapshot) -------------------------------------------------------
# The effect on traffic comes from the management records of the feed, with the vehicles and the carriageway to which they apply. Only where they name none it is read from the warning text.
SLIP = {'entrySlipRoad', 'exitSlipRoad', 'connectingCarriageway'}
def nl_closure(M, warn):
    full = [m for m in M if m[0] & {'roadClosed', 'carriagewayClosures'}]; one = 'dicht in een richting' in warn and 'dicht in beide richtingen' not in warn
    cars = [m for m in full if not m[1] or m[1] & CARS]
    if cars: return ('slip road closed', 'management record') if all(m[2] and m[2] <= SLIP for m in cars) else ('one direction closed', 'management record and warning text') if one else ('full carriageway', 'management record')
    if any(m[1] & {'lorry', 'bus', 'constructionOrMaintenanceVehicle'} for m in full): return 'closed to goods vehicles', 'management record'
    k = {t for m in M for t in m[0]}
    if k & {'laneClosures', 'lanesDeviated'}: return 'no carriageway lane' if {v for m in M for v in m[3]} == {'0'} else 'lanes', 'management record'      # the feed counts the lanes that are closed; where it counts none, the hard shoulder is taken or the lanes are shifted
    if 'narrowLanes' in k: return 'narrowed lanes', 'management record'
    if full: return 'cycle path closed', 'management record'      # cyclists and mopeds, in some records also agricultural vehicles
    t = ' '.join(warn.split())
    if 'eg dicht in beide richtingen' in t: return 'full carriageway', 'warning text'
    if 'eg dicht in een richting' in t: return 'one direction closed', 'warning text'
    for z in re.split(r'[.,|](?:\s|$)', t):                   # the sentence that says what is closed; the next ones name the detour
        a = re.search(r'\b(?:dicht|afgesloten|afsluiting van)\b', z, re.I); b = re.search(r'\b(?:toerit|afrit|oprit|verbindingsweg|verbindingsboog)\b', z, re.I)
        if not a or re.search(r'parallelbaan|rijstro|buis|voetpad|fietspad|trottoir|parkeer|ventweg|gedeelte|bouwweg', z, re.I) or not re.search(r'\b[AN]\d{1,3}(?:\b|HR)', z, re.I) and not re.fullmatch(r'De toerit is afgesloten', z.strip()): continue
        if b and (b.start() < a.start() or 'fgesloten' in z[:12] or 'fsluiting' in z[:12]): return 'slip road closed', 'warning text'
        if a.group().lower() != 'afsluiting van': return 'one direction closed' if re.search(r'\brichting\b|\blinks\b|\brechts\b|\bvanuit\b', z, re.I) else 'full carriageway', 'warning text'
    if 'Verminderd aantal rijstroken' in t: return 'lanes', 'warning text'
    # sentences without a road number: a tunnel, a ring road or a numbered slip road
    if re.search(r'^Afrit \d+ \([^)]*\) dicht|\btoerit \(\d+\) \w+ afgesloten', t): return 'slip road closed', 'warning text'
    if re.search(r'^(?:Buitenring|Binnenring) [\w-]+ is afgesloten|tunnel is dicht in de richting|tunnelbuis vanuit \w+ is dicht', t): return 'one direction closed', 'warning text'
    if re.search(r'^\w+tunnel dicht\b|tunnel\w* [\w ]*zijn voor alle verkeer dicht', t): return 'full carriageway', 'warning text'
    return 'unknown', None
ORD = ['all road users', 'motor vehicles', 'goods vehicles', 'other vehicles', 'cyclists']
EFF, BAND = {'roadClosed', 'carriagewayClosures', 'laneClosures', 'lanesDeviated', 'narrowLanes'}, {'negligible': 'negligible', 'upToTenMinutes': 'up to 10 minutes', 'betweenTenMinutesAndThirtyMinutes': '10 to 30 minutes', 'betweenThirtyMinutesAndOneHour': '30 to 60 minutes'}
RDT = Transformer.from_crs(WGS, RD, always_xy=True); words = lambda t: re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', t).lower() if isinstance(t, str) else None
def nl_line(rs):
    # the lines of the records in metres (RD) and degrees. A line with a straight piece of more than 10 km is a mistake of the feed (one work)
    A = [np.array(e.text.split(), float).reshape(-1, 2)[:, ::-1] for r in rs for e in r.iter() if e.tag.endswith('}posList') and e.text]; A = [(np.column_stack(RDT.transform(a[:, 0], a[:, 1])), a) for a in A if len(a) > 1]; A = [(m, a) for m, a in A if np.hypot(*np.diff(m, axis=0).T).max() < 10000]
    if not A: return None, None
    return round(shapely.length(shapely.union_all([shapely.LineString(m) for m, a in A]))), shapely.to_wkt(shapely.simplify(shapely.union_all([shapely.LineString(a) for m, a in A]), 5e-5), rounding_precision=5)
ns = {'sit': 'http://datex2.eu/schema/3/situation', 'com': 'http://datex2.eu/schema/3/common', 'loc': 'http://datex2.eu/schema/3/locationReferencing'}
XT = '{http://www.w3.org/2001/XMLSchema-instance}type'; R = []; loc = lambda t: t.split('}')[1]
for ev, s in ET.iterparse(gzip.open(NEW + 'nl_ndw/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz')):
    if s.tag != '{%s}situation' % ns['sit']: continue
    rec = s.findall('sit:situationRecord', ns); main = [r for r in rec if r.get(XT, '').split(':')[-1] in ('MaintenanceWorks', 'ConstructionWorks')]
    if main:
        m = main[0]; TX = lambda r, p: next((e.text for e in r.iterfind(p, ns) if e.text), None)
        com_ = [e.text for e in m.iterfind('sit:generalPublicComment/sit:comment/com:values/com:value', ns)]
        la, lo = TX(m, './/loc:latitude'), TX(m, './/loc:longitude')
        if not la:                                              # works along a road give a line and no point: the middle of its longest part
            L = max((e.text.split() for e in m.iter() if loc(e.tag) == 'posList' and e.text), key=len, default=None)
            if L:
                c_ = np.array(L, float).reshape(-1, 2)[:, ::-1]; p = shapely.LineString(c_).interpolate(.5, normalized=True); t_ = np.hypot(*np.diff(c_, axis=0).T); i_ = min(np.searchsorted(np.cumsum(t_), t_.sum() / 2), len(t_) - 1)
                if t_[i_] < .1: lo, la = p.x, p.y                # one line jumps 96 km, and its middle lies on no road
        tx = lambda r, n: {e.text.strip() for e in r.iter() if loc(e.tag) == n and e.text and e.text.strip()}
        M = [(tx(r, 'roadOrCarriagewayOrLaneManagementType'), tx(r, 'vehicleType'), tx(r, 'carriageway'), tx(r, 'numberOfLanesRestricted')) for r in rec if r.get(XT, '').endswith('RoadOrCarriagewayOrLaneManagement')]; mg = {t for q in M for t in q[0]}
        warn = ' | '.join(e.text for g in m.iterfind('sit:generalPublicComment', ns) if g.findtext('sit:commentType', '', ns) == 'warning' for e in g.iterfind('sit:comment/com:values/com:value', ns) if e.text)
        rr = [for_whom(tx(r, 'vehicleType')) for r in rec if r.get(XT, '').endswith('ReroutingManagement')]
        ty = next((e.text for e in m.iter() if loc(e.tag) in ('roadMaintenanceType', 'constructionWorkType') and e.text), None); sub = next((e.text for e in m.iter() if loc(e.tag) == 'subjectTypeOfWorks' and e.text), None)
        cl = next((e.text for e in m.iter() if loc(e.tag) == 'roadworkHindranceClass' and e.text), None); one = lambda n: next((e.text.strip() for e in m.iter() if loc(e.tag) == n and e.text and e.text.strip()), None)
        ln_, wk_ = nl_line([r for r in rec if r.get(XT, '').endswith('RoadOrCarriagewayOrLaneManagement') and tx(r, 'roadOrCarriagewayOrLaneManagementType') & EFF])      # the closure; where the feed draws none, the works
        if wk_ is None: ln_, wk_ = nl_line([m])
        cp = {z == 'mainCarriageway' for r in [m] + [r for r in rec if r.get(XT, '').endswith('RoadOrCarriagewayOrLaneManagement')] for z in tx(r, 'carriageway')}; pe = list(zip(*([e.text for e in m.iter() if loc(e.tag) == n and e.text] for n in ('startOfPeriod', 'endOfPeriod'))))
        R.append((s.get('id'), TX(m, 'sit:source/com:sourceName/com:values/com:value'), TX(m, './/com:overallStartTime'), TX(m, './/com:overallEndTime'), TX(m, 'sit:cause/sit:causeDescription/com:values/com:value'), com_[0] if com_ else None, ty, sub, ';'.join(sorted(mg)), '; '.join(k for k in ORD if k in rr), cl, float(lo) if lo else np.nan, float(la) if la else np.nan, TX(m, './/loc:roadNumber') or TX(m, './/loc:roadName'), *nl_closure(M, warn), ';'.join(sorted(tx(m, 'roadworkStatus'))), len(m.findall('.//com:validPeriod', ns)), warn, ln_, wk_, {'mobile': 'yes', 'stationary': 'no'}.get(one('mobilityType')), None if not cp else 'main and side' if len(cp) > 1 else 'main' if True in cp else 'side', (one('situationRecordVersionTime') or '')[:10] or None, cl[-1] if cl else None, (one('roadworkHindranceCategory') or '')[-1:] or None, BAND.get(one('delayBand')), round(sum((pd.Timestamp(b) - pd.Timestamp(a)).total_seconds() for a, b in pe) / 3600, 1) if pe else None))
    s.clear()
q = pd.DataFrame(R, columns='id owner start end cause text type subject management reroute hindrance lon lat road closure closure_basis feed_status periods warn length wkt mobile part changed hclass hcat delay hours'.split()); print('NDW', len(q), q.type.value_counts().head(12).to_dict(), q.subject.value_counts().head(12).to_dict(), q.management.value_counts().head(12).to_dict())
br = q.text.fillna('').str.contains(r'brug|viaduct|kunstwerk|duiker|tunnel', case=False) & ~q.text.fillna('').str.contains(r'brugge\b|bruggenlaan|brugstraat|brugweg', case=False) | q.subject.fillna('').str.contains('bridge', case=False)
pv = q.type.fillna('').str.contains('resurfac|asphalt|pavement|roadSurface', case=False) | q.text.fillna('').str.contains('asfalt|deklaag|verharding|freez|frees', case=False) | q.subject.fillna('').str.contains('surface', case=False)
ACT = dict(maintenanceWork='maintenance', overheadWorks='overhead works', resurfacingWork='resurfacing', installationWork='installation', roadworks='road works', constructionWork='construction', roadsideWork='works beside the road', treeAndVegetationCuttingWork='tree and vegetation cutting', repairWork='repair', roadMarkingWork='road marking', grassCuttingWork='grass cutting', roadWideningWork='road widening', sweepingOfRoad='sweeping')      # terms of the feed in plain English
d = pd.DataFrame(dict(work_id='NL-' + q.id, road=q.road, kind=np.select([br & pv, br, pv], ['pavement and structure', 'structure', 'pavement'], 'other'), action=q.type.map(ACT).fillna(q.type), source_type=q.cause, description=q.text, owner=q.owner, start=q.start.str[:16].str.replace('T', ' '), end=q.end.str[:16].str.replace('T', ' '), date_precision='minute, UTC',
    status=np.where(q.end.notna() & (q.end.str[:10] < '2026-12-22'), 'period over', np.where(q.start.str[:10] > '2026-12-22', 'planned', 'under way')), closure=q.closure, detour=np.where(q.reroute != '', 'yes', 'not recorded'), site_key=q.id, source_id='ndw_planned_works', lon=q.lon, lat=q.lat,
    closure_basis=q.closure_basis, detour_for=q.reroute.replace('', None), status_source=q.feed_status, periods=pd.array(q.periods.where(q.periods > 0), dtype='Int32'),
    length_m=q.length, wkt=q.wkt, mobile=q.mobile, carriageway_part=q.part, last_change=q.changed, hindrance_class=q.hclass, hindrance_category=q.hcat, expected_delay=q.delay, subject=q.subject.map(words), hours_in_periods=q.hours))
d['kind_from_text'] = [text_kind(c, k) for c, k in zip(q.cause.fillna(''), d.kind)]      # from the cause only: the description holds names of streets, and the warnings tell who is hindered, not what is done
for k in ('description', 'source_type'): d[k] = d[k].str.replace(r'(project van) [A-Z]\w+ [A-Z]\w+', r'\1 [removed]', regex=True).str.replace(r'\bP [A-Z][a-z]+ [A-Z](?= \(|$)', '[removed]', regex=True)      # a person
NL = fin(d, 'NL').drop_duplicates('work_id'); NL['description'] = [by_key(i_, t_) for i_, t_ in zip(NL.work_id, NL.description)]; NL['source_type'] = [by_key(i_ + ' source_type', t_) for i_, t_ in zip(NL.work_id, NL.source_type)]; save(NL, 'works', 'NL', ('nuts3', 'start')); print(NL.kind.value_counts().to_dict(), NL.closure.value_counts().to_dict())

# 5. Germany, current and announced works on motorways (Autobahn API, snapshot) -----------------------------------
if use('autobahn_api'):
    A = json.load(open(NEW + 'de_autobahn/de_autobahn_works_closures_2026-12-22.json'))['items']; R = []
    D = lambda s: (lambda m: f'20{m[3]}-{m[2]}-{m[1]}' + (f' {m[4]}' if m[4] else '') if m else None)(re.search(r'(\d\d)\.(\d\d)\.(\d\d)(?: um (\d\d:\d\d))?', s))
    for x in A:
        t = x['description']; bg = next((D(l) for l in t if l.startswith('Beginn')), None); en = next((D(l) for l in t if l.startswith('Ende')), None); full = next((D(l) for l in t if 'Gesamtma' in l), None)
        ln = next((float(m[1].replace(',', '.')) for l in t for m in [re.search(r'Länge: ([\d,\.]+) ?km', l)] if m), None)
        # short works and most closures have no line 'Beginn' but a list of periods: '05.01.27 20:00 bis zum 06.01.27 05:00 Uhr' or '23.12.26 von 07:00 bis 16:00 Uhr'
        per = [(f'20{a[2]}-{a[1]}-{a[0]} {a[3]}', f'20{a[6]}-{a[5]}-{a[4]} {a[7]}') for l in t for a in re.findall(r'(\d\d)\.(\d\d)\.(\d\d) (\d\d:\d\d) bis zum (\d\d)\.(\d\d)\.(\d\d) (\d\d:\d\d)', l)] + [(f'20{a[2]}-{a[1]}-{a[0]} {a[3]}', f'20{a[2]}-{a[1]}-{a[0]} {a[4]}') for l in t for a in re.findall(r'(\d\d)\.(\d\d)\.(\d\d) von (\d\d:\d\d) bis (\d\d:\d\d)', l)]
        if per: bg, en = bg or min(p[0] for p in per), en or max(p[1] for p in per)
        # the end is that of the present phase; the end of the whole project is a field of its own
        R.append((x['identifier'], x['road'], x['title'], x['display_type'], bg or (x.get('startTimestamp') or '')[:16].replace('T', ' ') or None, en or full, full, len(per) or None, next((l.strip() for l in reversed(t) if l.strip()), ''), x['isBlocked'], x['future'], ln * 1000 if ln else None, x['coordinate']['long'], x['coordinate']['lat']))
    q = pd.DataFrame(R, columns='id road title dtype start end project_end periods text blocked future length lon lat'.split()); print('Autobahn', len(q), q.dtype.value_counts().to_dict())
    tt = q.title + ' | ' + q.text                             # the title is often the name of the section only; the last line of the text says what is done
    br = tt.str.contains(r'(?<!zeichen)(?<!schilder)brück|\bBW ?\w*\d|\bBW\b|Bauwerk|\bTB\b|tunnel|Überführung|Unterführung|Durchlass|Durchläss|Fahrbahnüberg', case=False)
    pv = tt.str.contains(r'(?<!neben der )(?<!neben )(?<!richtungs)Fahrbahn(?!absenk|verbreit|überg|teiler|markier)|Deckenern|Deckensan|Deckschicht|Decke\b|Asphalt(?!misch)|Beton(?!schutz|gleit)|Belag|Grunderneuerung|Grundhaft|Oberbau', case=False) | tt.str.contains(r'\bDE\b')
    d = pd.DataFrame(dict(work_id=['DE-' + str(i) for i in q.id.str.replace('--vi-', '-', regex=False)], road=q.road, kind=np.select([br & pv, br, pv], ['pavement and structure', 'structure', 'pavement'], 'other'), source_type=q.dtype, description=q.title, owner='Die Autobahn GmbH des Bundes', start=q.start, end=q.end, date_precision='minute', status=np.where(q.future, 'planned', 'under way'),
        closure=q.dtype.map({'CLOSURE_ENTRY_EXIT': 'slip road closed', 'CLOSURE': 'full carriageway', 'CLOSURE_LOAD_VZ_3_5': 'closed to vehicles over 3.5 t', 'CLOSURE_LOAD_VZ_16': 'closed to vehicles over 16 t'}).fillna('unknown'), detour='not recorded', site_key=q.id.str.split('--').str[0], length_m=q.length, source_id='autobahn_api', lon=pd.to_numeric(q.lon), lat=pd.to_numeric(q.lat), periods=pd.array(pd.to_numeric(q.periods), dtype='Int32'), status_source=np.where(q.future, 'future', 'current')))
    DE = fin(d, 'DE'); DE['project_end'] = q.project_end.values; DE = DE.drop_duplicates('work_id'); save(DE, 'works', 'DE', ('nuts3', 'start')); print(DE.kind.value_counts().to_dict(), DE.closure.value_counts().to_dict())
else: save(NL.iloc[:0], 'works', 'DE', ('nuts3', 'start'))        # an empty table with the same fields
