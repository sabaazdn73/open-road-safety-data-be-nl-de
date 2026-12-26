# Outlines of structures, read once here and used by bridges.py (records), clusters_bridges.py (distances to the outline) and add_network.py (piers, abutments and noise barriers).
from common import *
import csv; csv.field_size_limit(10**9)
CODE = r'(\d\d[A-Z]-\d{3,4}(?:-\d\d)?)'                       # structure code of Rijkswaterstaat: map sheet, complex, object. The first seven characters name the complex
PART = {'pijler': 'pier', 'landhoofd': 'abutment', 'geluidswering': 'noise barrier', 'poer': 'pile cap', 'fundering': 'foundation', 'schampkant': 'kerb', 'trap': 'stairs', 'muur': 'wall', 'heftoren': 'lift tower'}      # outlines that are a part of a bridge and not a bridge
def kerngis():
    """KernGIS droog, structures of the national roads of the Netherlands: one row per outline, with the bridge_id of the table bridges."""
    R = []
    for x in csv.DictReader(open(NEW + 'nl_rws/kunstwerken_vlakken.csv', encoding='utf-8')):
        if x['soort'] in ('V', 'BV', 'BB', 'F', 'EC', 'AQ', 'OND', 'T') and x['shape'].startswith(('POLYGON', 'MULTIPOLYGON')):
            p = shapely.from_wkt(x['shape']); c = p.centroid; R.append((x['gisobjid'], x['FID'].split('.')[-1], x['naam'], x['soort'], x['objecttekst'].strip(), x['topcode'].upper(), x['datumaanleg'][:4], x['beheerder'], x['eigenaar'], x['alias'].strip(), c.x, c.y, p.area, p))
    q = pd.DataFrame(R, columns='id fid name soort text code year mgr own alias x y area geometry'.split())
    # gisobjid is empty for 50 outlines, 0 for 8 and repeated for others. The first outline of an identifier keeps the plain key, every other one gets the number of the outline in the file.
    rep = q.id.duplicated(); q['bridge_id'] = 'NL-K' + q.id + np.where(rep, '-F' + q.fid, ''); q['id_note'] = np.where(q.id.isin(['', '0']), 'no identifier in the source', np.where(rep, 'identifier used more than once', None))
    twice = rep & q.assign(a=q.x.round(1), b=q.y.round(1), c=q.area.round(0)).duplicated(['a', 'b', 'c']); print('KernGIS outlines', len(q), 'without a key of their own', int(rep.sum()), 'of these the same outline a second time, left out', int(twice.sum())); q = q[~twice].reset_index(drop=True)
    q['structure_code'] = q.code.astype(str).str.extract(CODE)[0].astype(object); q['structure_code'] = q.structure_code.where(q.structure_code.notna(), None); q['part'] = q.text.str.lower().map(PART).astype(object); q['part'] = q.part.where(q.part.notna(), None); return q
def grb():
    """Outlines of the bridges of Flanders (GRB, layer KNW, type overbrugging): bridge_id and geometry."""
    K = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json'))['bridges_grb']['rows']; return pd.DataFrame(dict(bridge_id=['BE-V%06d' % r[0] for r in K], geometry=[shapely.make_valid(shapely.polygons(r[5])) for r in K]))
