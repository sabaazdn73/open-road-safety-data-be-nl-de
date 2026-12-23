# Works on roads and bridges, one row per work, road and period.
# Usage: python works.py        (GIPOD is added by gipod.py)
from common import *
import csv, xml.etree.ElementTree as ET, datetime as dt
csv.field_size_limit(10**9)
COLS = ['work_id', 'country', 'nuts3', 'road', 'place', 'kind', 'action', 'source_type', 'description', 'owner', 'start', 'end', 'date_precision', 'status', 'closure', 'detour', 'mobile', 'site_key', 'gipod_id', 'structure_key', 'length_m', 'source_id', 'lon', 'lat', 'wkt']
def fin(d, cc):
    d['country'] = cc; d['nuts3'] = nuts3(pd.to_numeric(d.lon), pd.to_numeric(d.lat), cc)
    for k in COLS:
        if k not in d: d[k] = None
    for k, e in (('action', ['']), ('source_type', ['']), ('description', ['', '0']), ('structure_key', ['', 'Néant'])): d[k] = d[k].where(~d[k].isin(e))      # an empty text or a placeholder of the source is an empty cell
    d['gipod_id'] = d.gipod_id.map(lambda v: (';'.join(x for x in str(v).split(';') if x != '-1') or None) if v is not None and v == v else None)      # -1 stands for no number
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

# 1. Flanders, regional roads and motorways (AWV) ---------------------------------------------------------------
ACT = [('(Her)aanleg', 'construction or renewal'), ('Structureel onderhoud', 'structural maintenance'), ('Herstelling', 'repair'), ('Opmetingen en inspecties', 'measurement or inspection'), ('Reiniging', 'cleaning')]
ST = {'Uitgevoerd': 'executed', 'InUitvoering': 'under way', 'ConcreetGepland': 'planned', 'ConcreetVoorUitvoering': 'planned', 'NietConcreetGepland': 'planned', 'InOpmaak': 'planned'}
groups = {}
for f in sorted(glob.glob(NEW + 'be_awv_flanders/Werf_Innames_part*.csv')):
    for x in csv.DictReader(open(f, encoding='utf-8')):
        if x['Status'] not in ST: continue
        groups.setdefault((x['Werf_ID'], x['Ident8'].upper()[:5], x['Inname_van_datum'][:16], x['Inname_tot_datum'][:16], x['Status']), []).append((x['Type'], x['Omschrijving'], x['Afdeling'], x['Innametypes'], x['Milderende_maatregelen'], x['GIPOD_ID'], shapely.to_wkb(shapely.simplify(shapely.from_wkt(x['geometry']), 2)) if x['geometry'] else None))
print('AWV groups', len(groups), flush=True)
R = []
for (w, rd, a, b, s), v in groups.items():
    t = v[0][0]; occ = {o.strip() for r in v for o in r[3].split(';') if o.strip()}; mea = ' '.join(r[4] for r in v)
    obj = t.split(' - ')[1] if ' - ' in t else t
    cw, sw = 'Rijbaan' in obj and 'in de rijbaan' not in obj.replace('Rijbaan', ''), 'Kunstwerken' in obj
    cw = bool(re.search('Rijbaan (incl|excl)', obj))
    kind = 'pavement and structure' if cw and sw else 'structure' if sw else 'pavement' if cw else 'cycle path' if 'Fietspaden' in obj else 'road equipment and roadside' if re.search('Signalisatie|VRI|Wegverlichting|constructies|Bermen|Bomen|grachten|kolken|Seinbruggen|Lussen', obj) else 'other'
    clo = 'full carriageway' if 'Volledige rijbaan' in occ else 'lanes' if any(re.fullmatch(r'(Rijstrook )?\d+(,\d+)*', o) for o in occ) else 'no carriageway lane' if occ - {'Mobiele werf'} else 'unknown'
    gs = [shapely.from_wkb(r[6]) for r in v if r[6]]; g = shapely.union_all(gs) if len(gs) > 1 else gs[0] if gs else None
    if g is not None and not g.is_empty: p = mid(g); px, py, wkt_, ln = p.x, p.y, to_line(g), g.length
    else: px = py = np.nan; wkt_ = ln = None
    R.append((w, rd or None, kind, next((e for n, e in ACT if t.startswith(n)), None), t, v[0][1], 'Agentschap Wegen en Verkeer, ' + v[0][2], a.replace('T', ' ') or None, b.replace('T', ' ') or None, ST[s], clo, 'yes' if 'Omleiding' in mea else 'not recorded', 'yes' if 'Mobiel' in t or 'Mobiele werf' in occ else 'no', ';'.join(sorted({r[5] for r in v if r[5]})) or None, ln, px, py, wkt_))
del groups
d = pd.DataFrame(R, columns='site road kind action source_type description owner start end status closure detour mobile gipod_id length_m x y wkt'.split()); del R
d['lon'], d['lat'] = to_wgs(d.x, d.y, L72); d['length_m'] = pd.to_numeric(d.length_m).round(0); d['date_precision'] = np.where(d.start.notna(), 'minute, reserved period', None); d['site_key'] = 'AWV-' + d.site
d = d.sort_values(['site', 'start', 'road'], na_position='last').reset_index(drop=True); d['work_id'] = 'BE-A' + d.site + '-' + (d.groupby('site').cumcount() + 1).astype(str); d['source_id'] = 'awv_works'
parts = [fin(d, 'BE')]; del d
# 2. Wallonia, projects on regional roads and motorways, 2010 to 2018 --------------------------------------------
MO = {m: i + 1 for i, m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())}
KD = {'PMS - Raclage/Pose 2 couches': ('pavement', 'milling and two new layers'), 'PMS - Raclage/Pose 1 couche': ('pavement', 'milling and one new layer'), 'PMS - Enduisage': ('pavement', 'surface dressing'), 'Réhabilitation lourde': ('pavement', 'heavy rehabilitation'), 'Sécurisation': ('safety measure', 'safety improvement'), "Ouvrage d'art": ('structure', 'works on a structure'), 'Nouvelle voirie': ('other', 'new road')}
import calendar
def ym(y, m, last):
    y = str(y or '').strip(); k = MO.get(str(m or '').strip().lower())
    if not y.isdigit(): return None, None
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
        R.append(('BE-P' + re.sub(r'\D', '', k.split('/')[1]) + '-' + str(a['OBJECTID']), a['NUMERO_ROUTE'], kd[0], kd[1], a['NOM_TYPE'], (a['INTITULE'] or '').replace('_', "'"), s, e, ps, (a['NUMERO_BDOA'] or '').strip() or None, p.x if p else np.nan, p.y if p else np.nan, to_line(G) if G is not None and G.geom_type != 'Point' else None, G.length if G is not None and G.length else None, str(a['NUMERO'])))
d = pd.DataFrame(R, columns='work_id road kind action source_type description start end date_precision structure_key x y wkt length_m site_key'.split()); d['lon'], d['lat'] = to_wgs(d.x, d.y, L72); d['owner'] = 'SPW Mobilité et Infrastructures'; d['status'] = 'listed as project'; d['closure'] = 'unknown'; d['detour'] = 'not recorded'; d['source_id'] = 'wallonia_projects'; d['length_m'] = d.length_m.round(0)
parts.append(fin(d, 'BE'))
BE = pd.concat(parts, ignore_index=True); del parts; assert BE.work_id.is_unique
save(BE, 'works', 'BE', ('nuts3', 'start')); print(BE.groupby(['source_id', 'kind']).size().to_string()); print(BE.closure.value_counts().to_dict(), 'no place', int(BE.lon.isna().sum())); del BE

# 4. Netherlands, planned and current works (NDW, snapshot) -------------------------------------------------------
ns = {'sit': 'http://datex2.eu/schema/3/situation', 'com': 'http://datex2.eu/schema/3/common', 'loc': 'http://datex2.eu/schema/3/locationReferencing'}
XT = '{http://www.w3.org/2001/XMLSchema-instance}type'; R = []; loc = lambda t: t.split('}')[1]
for ev, s in ET.iterparse(gzip.open(NEW + 'nl_ndw/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz')):
    if s.tag != '{%s}situation' % ns['sit']: continue
    rec = s.findall('sit:situationRecord', ns); main = [r for r in rec if r.get(XT, '').split(':')[-1] in ('MaintenanceWorks', 'ConstructionWorks')]
    if main:
        m = main[0]; TX = lambda r, p: next((e.text for e in r.iterfind(p, ns) if e.text), None)
        com_ = [e.text for e in m.iterfind('sit:generalPublicComment/sit:comment/com:values/com:value', ns)]
        la, lo = TX(m, './/loc:latitude'), TX(m, './/loc:longitude')
        mg = {e.text for r in rec for e in r.iter() if loc(e.tag) == 'roadOrCarriagewayOrLaneManagementType' and e.text}
        rr = any(r.get(XT, '').endswith('ReroutingManagement') for r in rec)
        ty = next((e.text for e in m.iter() if loc(e.tag) in ('roadMaintenanceType', 'constructionWorkType') and e.text), None); sub = next((e.text for e in m.iter() if loc(e.tag) == 'subjectTypeOfWorks' and e.text), None)
        cl = next((e.text for e in m.iter() if loc(e.tag) == 'roadworkHindranceClass' and e.text), None)
        R.append((s.get('id'), TX(m, 'sit:source/com:sourceName/com:values/com:value'), TX(m, './/com:overallStartTime'), TX(m, './/com:overallEndTime'), TX(m, 'sit:cause/sit:causeDescription/com:values/com:value'), com_[0] if com_ else None, ty, sub, ';'.join(sorted(mg)), rr, cl, float(lo) if lo else np.nan, float(la) if la else np.nan, TX(m, './/loc:roadNumber') or TX(m, './/loc:roadName')))
    s.clear()
q = pd.DataFrame(R, columns='id owner start end cause text type subject management reroute hindrance lon lat road'.split()); print('NDW', len(q), q.type.value_counts().head(12).to_dict(), q.subject.value_counts().head(12).to_dict(), q.management.value_counts().head(12).to_dict())
br = q.text.fillna('').str.contains(r'brug|viaduct|kunstwerk|duiker|tunnel', case=False) & ~q.text.fillna('').str.contains(r'brugge\b|bruggenlaan|brugstraat|brugweg', case=False) | q.subject.fillna('').str.contains('bridge', case=False)
pv = q.type.fillna('').str.contains('resurfac|asphalt|pavement|roadSurface', case=False) | q.text.fillna('').str.contains('asfalt|deklaag|verharding|freez|frees', case=False) | q.subject.fillna('').str.contains('surface', case=False)
d = pd.DataFrame(dict(work_id='NL-' + q.id, road=q.road, kind=np.select([br & pv, br, pv], ['pavement and structure', 'structure', 'pavement'], 'other'), action=q.type, source_type=q.cause, description=q.text, owner=q.owner, start=q.start.str[:16].str.replace('T', ' '), end=q.end.str[:16].str.replace('T', ' '), date_precision='minute, UTC',
    status=np.where(q.end.notna() & (q.end.str[:10] < '2026-12-22'), 'period over', np.where(q.start.str[:10] > '2026-12-22', 'planned', 'under way')), closure=np.where(q.management.str.contains('roadClosed|carriagewayClosures'), 'full carriageway', np.where(q.management.str.contains('lane', case=False), 'lanes', 'unknown')), detour=np.where(q.reroute, 'yes', 'not recorded'), site_key=q.id, source_id='ndw_planned_works', lon=q.lon, lat=q.lat))
NL = fin(d, 'NL').drop_duplicates('work_id'); save(NL, 'works', 'NL', ('nuts3', 'start')); print(NL.kind.value_counts().to_dict(), NL.closure.value_counts().to_dict())

# 5. Germany, current and announced works on motorways (Autobahn API, snapshot) -----------------------------------
if use('autobahn_api'):
    A = json.load(open(NEW + 'de_autobahn/de_autobahn_works_closures_2026-12-22.json'))['items']; R = []
    D = lambda s: (lambda m: f'20{m[3]}-{m[2]}-{m[1]}' + (f' {m[4]}' if m[4] else '') if m else None)(re.search(r'(\d\d)\.(\d\d)\.(\d\d)(?: um (\d\d:\d\d))?', s))
    for x in A:
        t = x['description']; bg = next((D(l) for l in t if l.startswith('Beginn')), None); en = next((D(l) for l in t if l.startswith('Ende')), None); full = next((D(l) for l in t if 'Gesamtma' in l), None)
        ln = next((float(m[1].replace(',', '.')) for l in t for m in [re.search(r'Länge: ([\d,\.]+) ?km', l)] if m), None)
        R.append((x['identifier'], x['road'], x['title'], x['display_type'], bg or (x.get('startTimestamp') or '')[:16].replace('T', ' ') or None, full or en, x['isBlocked'], x['future'], ln * 1000 if ln else None, x['coordinate']['long'], x['coordinate']['lat']))
    q = pd.DataFrame(R, columns='id road title dtype start end blocked future length lon lat'.split()); print('Autobahn', len(q), q.dtype.value_counts().to_dict())
    br = q.title.str.contains(r'brücke|\bBW\b|Bauwerk|BWs\b|Tunnel|Überführung|Unterführung|Durchlass', case=False); pv = q.title.str.contains(r'Fahrbahn|Deckenern|Decke\b|Asphalt|Beton|Belag|Grunderneuerung|DE\b', case=False)
    d = pd.DataFrame(dict(work_id=['DE-' + str(i) for i in q.id.str.replace('--vi-', '-', regex=False)], road=q.road, kind=np.select([br & pv, br, pv], ['pavement and structure', 'structure', 'pavement'], 'other'), source_type=q.dtype, description=q.title, owner='Die Autobahn GmbH des Bundes', start=q.start, end=q.end, date_precision='minute', status=np.where(q.future, 'planned', 'under way'),
        closure=q.dtype.map({'CLOSURE_ENTRY_EXIT': 'slip road closed', 'CLOSURE': 'full carriageway', 'CLOSURE_LOAD_VZ_3_5': 'closed to vehicles over 3.5 t', 'CLOSURE_LOAD_VZ_16': 'closed to vehicles over 16 t'}).fillna('unknown'), detour='not recorded', site_key=q.id.str.split('--').str[0], length_m=q.length, source_id='autobahn_api', lon=pd.to_numeric(q.lon), lat=pd.to_numeric(q.lat)))
    DE = fin(d, 'DE').drop_duplicates('work_id'); save(DE, 'works', 'DE', ('nuts3', 'start')); print(DE.kind.value_counts().to_dict(), DE.closure.value_counts().to_dict())
else: save(NL.iloc[:0], 'works', 'DE', ('nuts3', 'start'))        # an empty table with the same fields
