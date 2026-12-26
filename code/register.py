# The road register of Flanders (Wegenregister) as the other scripts read it: one record per segment, with its line, its nodes and its attributes. Used by roads_at_bridges.py, add_roads.py, add_segment_fields.py, add_works.py and add_links.py.
# The copy of the web service (WFS) of 16 December 2026 lacks 24 municipalities, among them Beringen, Lier, Ronse and Herent. They have moved to the new form of the register: the WFS and the API v2 do not hold them (v2 answers 404), only the API v3 does, and it gives no lanes and no width. The files of API, below, are read when they are there, each segment once:
#   wegsegmenten_v3_missing: the segments of the speed layer of AWV that the WFS lacks, read one by one on 25 December 2026.
#   wegsegmenten_v3_network: the rest of these municipalities (roads without a speed limit, paths), read from node to node on 26 December 2026: 30,658 segments at 38,045 nodes, 1,818 of them in neighbouring municipalities.
from common import *
try: import orjson as J_
except ImportError: J_ = json
NOCAR = {'wandel- of fietsweg, niet toegankelijk voor andere voertuigen', 'aardeweg', 'voetgangerszone', 'tramweg, niet toegankelijk voor andere voertuigen', 'veer'}      # not for motor vehicles, or not paved
# The API has a newer list of classes. 'op- of afrit' and 'in- of uitrit' are not divided further there and keep their name
SAME = {'pad': 'wandel- of fietsweg, niet toegankelijk voor andere voertuigen', 'fietspad': 'wandel- of fietsweg, niet toegankelijk voor andere voertuigen', 'bedding of baan voor openbaar vervoer': 'tramweg, niet toegankelijk voor andere voertuigen', 'private weg': 'privaatweg'}
TYPE = {'autosnelweg': 'motorway', 'weg met gescheiden rijbanen die geen autosnelweg is': 'separate carriageways, no motorway', 'weg bestaande uit één rijbaan': 'single carriageway', 'rotonde': 'roundabout', 'verkeersplein': 'traffic square', 'speciale verkeerssituatie': 'special traffic situation', 'parallelweg': 'parallel road', 'ventweg': 'service road', 'dienstweg': 'maintenance road', 'aardeweg': 'unpaved road', 'tramweg, niet toegankelijk voor andere voertuigen': 'tramway', 'voetgangerszone': 'pedestrian zone', 'veer': 'ferry'}
CLASS = {'europese hoofdweg': 'European main road', 'vlaamse hoofdweg': 'Flemish main road', 'regionale weg': 'regional road', 'interlokale weg': 'interlocal road', 'lokale ontsluitingsweg': 'local distributor road', 'lokale erftoegangsweg': 'local access road', 'lokale weg': 'local road'}
def road_type(v): return TYPE.get(v) or ('slip road' if str(v).startswith('op- of afrit') else 'foot or cycle path' if str(v).startswith('wandel- of fietsweg') else 'entrance of a car park or service' if str(v).startswith('in- of uitrit') else None)
def manager_type(code, label):
    c, l = str(code or ''), str(label or ''); return None if c.startswith('-') or not c else 'region' if c.startswith('AWV') or c == '02000' else 'private' if c == 'PARTIC' else 'province' if l.startswith('Provincie') else 'municipality' if l.startswith(('Gemeente', 'Stad ')) else 'state' if c == '01000' else 'other'
def street(p): a, b = p['linkerstraatnaam'] or '', p['rechterstraatnaam'] or ''; return (a if not b or a == b else b if not a else a + '; ' + b) or None      # the names of both sides, where they differ
def longest(parts, get):
    """The value that holds on most of the length. parts: records of the API with vanPositie and totPositie. The first one where two are equally long."""
    n = {}
    for a in parts or []: n[get(a)] = n.get(get(a), 0) + (a['totPositie'] or 0) - (a['vanPositie'] or 0)
    return max(n, key=n.get) if n else None
API = ('wegsegmenten_v3_missing_2026-12-25.json.gz', 'wegsegmenten_v3_network_2026-12-26.json.gz')
def api(have=()):
    """Segments of the API under the names of the web service. Left out: the numbers in have, segments that an earlier file holds, segments that are planned or have ended, and those in the old form."""
    from pyproj import Transformer; L08 = Transformer.from_crs('EPSG:3812', L72, always_xy=True); have = set(have)
    for x in (x for f in API if os.path.exists(RAW + 'wegenregister/' + f) for x in J_.loads(gzip.open(RAW + 'wegenregister/' + f).read())):
        if 'gone' in x or x['wegsegmentstatus'] != 'gerealiseerd' or not x['morfologie'] or x['i'] in have: continue      # without a class: a segment of a neighbouring municipality in the old form, which the web service has
        have.add(x['i'])
        c = np.array(x['g'].split(), float).reshape(-1, 2)
        if c[0, 0] > 300000: c = np.column_stack(L08.transform(c[:, 0], c[:, 1])).round(2)      # one record stands in Lambert 2008
        side = lambda k: [a for a in x['straatnaam'] or [] if a['kant'] in ('beide', k)]; name = lambda k: longest(side(k), lambda a: ((a['straatnaam'] or {}).get('geografischeNaam') or {}).get('spelling') or ''); m = longest(x['wegbeheerder'], lambda a: ((a['wegbeheerder'] or {}).get('code'), (a['wegbeheerder'] or {}).get('label'))) or (None, None); form = longest(x['morfologie'], lambda a: a['morfologie']); way = longest(x['verkeerstypeAuto'], lambda a: a['richting']); acc = longest(x['toegang'], lambda a: a['toegang'])
        yield x['i'], c.tolist(), dict(objectId=x['i'], beginknoopObjectId=int(x['b'][0]) if x['b'][0] else None, eindknoopObjectId=int(x['b'][1]) if x['b'][1] else None, wegsegmentstatus='in gebruik', morfologischeWegklasse=SAME.get(form, form), wegcategorie=longest(x['wegcategorie'], lambda a: a['wegcategorie']), linkerstraatnaam=name('links') or '', rechterstraatnaam=name('rechts') or '', toegangsbeperking=SAME.get(acc, acc), wegbeheerder=m[0], labelWegbeheerder=m[1], richtingAuto=way, api=True)
def joined(parts):
    """one line from the parts of a segment, in the direction of the first part. A part can occur twice, once per direction of travel"""
    import shapely
    g = shapely.line_merge(shapely.union_all(list(parts)))
    if shapely.get_type_id(g) == 1:
        a, b = (shapely.line_locate_point(g, shapely.get_point(parts.iloc[0], k)) for k in (0, -1)); g = shapely.reverse(g) if a > b else g
    return g

def dutch_lines(where=None, step=20000):
    """segment_id and line (RD) of the Dutch road segments. The speed file of WKD has one row per part of a segment with a limit of its own (1.1% of the segments have several): the parts are joined in the direction of the segment."""
    import pyogrio, shapely, pandas as pd
    p = RAW + 'added_2026_12/wkd/Snelheden.gpkg'; L = []
    for box in ([None] if where else [(0, a, 300000, a + step) for a in range(300000, 640000, step)]):
        _, fid, g, f = pyogrio.raw.read(p, columns=['WVK_ID'], return_fids=True, **(dict(where=where) if where else dict(bbox=box))); L.append(pd.DataFrame(dict(fid=fid, id=f[0], g=shapely.force_2d(shapely.from_wkb(g)))))
    d = pd.concat(L, ignore_index=True).drop_duplicates('fid'); parts, i = shapely.get_parts(d.g.values, return_index=True); d = pd.DataFrame(dict(id=d.id.values[i], g=parts)); n = d.id.value_counts(); one = d.id.map(n).eq(1); m = d[~one].groupby('id').g.apply(joined).reset_index(); left = shapely.get_type_id(m.g.values) == 5; m.loc[left, 'g'] = [max(shapely.get_parts(x), key=shapely.length) for x in m.g[left]]; print('Dutch segments of several parts', len(m), 'whose parts do not form one line', int(left.sum()))
    o = pd.concat([d[one], m], ignore_index=True); o['segment_id'] = 'NL-' + o.id.astype('int64').astype(str); return o[['segment_id', 'g']]

def segments():
    """Yields number of the segment, coordinates (Belgian Lambert 72) and attributes under the names of the web service."""
    have = set()
    with gzip.open(glob.glob(RAW + 'wegenregister/Wegenregister_Wegsegment_WFS_*.geojson.gz')[0], 'rb') as f:
        for l in f:
            if l.startswith(b'{"type":"Feature",'): q = J_.loads(l.rstrip().rstrip(b',')); p = q['properties']; have.add(p['objectId']); yield p['objectId'], [c[:2] for c in q['geometry']['coordinates']], p
    yield from api(have)

# Lanes and width of the main roads, from the API of the register (v2), read one by one. A record: {"i": number, "s": status, "br": [[from, to, width in m]], "r": [[from, to, lanes, direction]]}, or {"i": number, "gone": 410}. from and to are metres along the line. -8 and -9 mean unknown or not applicable.
def most(parts, value):
    """Cuts the segment at every start and end of a part, asks value(parts that cover the piece) and returns the answer that holds on most of the length."""
    cut = sorted({x for p in parts for x in p[:2]}); n = {}
    for a, b in zip(cut, cut[1:]):
        v = value([p for p in parts if p[0] <= a and p[1] >= b]); n[v] = n.get(v, 0) + b - a
    return max(n, key=n.get) if n else None
def width(cover): return cover[0][2] if cover and cover[0][2] > 0 else None
def lanes(cover):
    """Lanes of the carriageway as a whole; where the register gives them by direction, the two directions added, and nothing where one of them is unknown."""
    whole = [p[2] for p in cover if p[3].startswith('onafhankelijk')]; sides = [p[2] for p in cover if not p[3].startswith('onafhankelijk')]
    if whole and whole[0] > 0: return whole[0]
    return sum(sides) or None if sides and min(sides) >= 0 else None
def lanes_and_width():
    """One row per main road segment in use: lanes and width_m."""
    with gzip.open(RAW + 'wegenregister/wegsegmenten_v2_main_roads_2026-12-25.json.gz') as f: X = J_.loads(f.read())
    o = pd.DataFrame([(x['i'], most(x['r'], lanes), most(x['br'], width)) for x in X if 'gone' not in x and x['s'] == 'in gebruik'], columns=['segment', 'lanes', 'width_m']); assert o.segment.is_unique
    return o.astype({'lanes': 'Int16', 'width_m': float}).set_index('segment')
