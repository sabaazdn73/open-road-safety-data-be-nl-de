# Names, classes and types of the roads that meet each bridge of Flanders in plan (over or under the bridge), from the road register and the segments of AWV.
# Writes two files into the folder build/ of the dataset, which is not published: roads_at_bridges.csv (one row per outline, read by bridges.py) and segments_at_bridges.csv (one row per outline and road segment, read by add_bridge_values.py).
from common import *
from register import segments, road_type
j = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json')); K = j['bridges_grb']['rows']; poly = np.array([shapely.make_valid(shapely.polygons(r[5])) for r in K]); oid = np.array([r[0] for r in K]); tree = shapely.STRtree(poly); R = []; n = 0
CAT = {'europese hoofdweg': 1, 'vlaamse hoofdweg': 2, 'regionale weg': 3, 'interlokale weg': 4, 'lokale ontsluitingsweg': 5, 'lokale weg': 6, 'lokale erftoegangsweg': 7}
FIELDS = ['objectId', 'linkerstraatnaam', 'rechterstraatnaam', 'wegcategorie', 'morfologischeWegklasse', 'labelWegbeheerder', 'wegsegmentstatus']
def meet(Q):      # the segments that run more than 2 m inside an outline
    geo = shapely.linestrings(np.concatenate([c for c, _ in Q]), indices=np.repeat(np.arange(len(Q)), [len(c) for c, _ in Q])); a, b = tree.query(geo, predicate='intersects'); ln = shapely.length(shapely.intersection(geo[a], poly[b])); m = ln > 2; a, b, ln = a[m], b[m], ln[m]
    d = pd.DataFrame([[p[k] for k in FIELDS] for p in (Q[i][1] for i in a)], columns=FIELDS); d['oidn'] = oid[b]; d['len'] = ln; R.append(d[d.wegsegmentstatus == 'in gebruik'])
Q = []
for i, c, p in segments():
    Q.append((c, p)); n += 1
    if len(Q) == 50000: meet(Q); Q = []
meet(Q); del Q
print('segments read', n); d = pd.concat(R, ignore_index=True); d['name'] = d.linkerstraatnaam.where(d.linkerstraatnaam.fillna('') != '', d.rechterstraatnaam); d['rank'] = d.wegcategorie.map(CAT).fillna(8); d['type'] = d.morfologischeWegklasse.map(road_type); assert d.type[d.morfologischeWegklasse.notna()].notna().all()
d = d.sort_values(['oidn', 'rank', 'len'], ascending=[True, True, False]); top = d.drop_duplicates('oidn').set_index('oidn')
nm = d[d.name.fillna('') != ''].drop_duplicates(['oidn', 'name']).groupby('oidn').name.agg('; '.join)
a = pd.read_csv(RAW + 'map/be_awv_beheersegmenten.csv'); g = shapely.from_wkt(a.geometry); i, k = tree.query(g, predicate='intersects'); z = pd.DataFrame(dict(oidn=oid[k], r=a.Ident8.str.upper().str[:5].values[i])).drop_duplicates().sort_values(['oidn', 'r']); rn = z.groupby('oidn').r.agg('; '.join)
o = pd.DataFrame(index=oid); o['roads_at_bridge'] = nm; o['road_numbers'] = rn; o['road_class'] = top.wegcategorie; o['road_manager'] = top.labelWegbeheerder; o['road_type'] = top.morfologischeWegklasse; o['road_types'] = d.groupby(['oidn', 'type']).len.sum().reset_index().sort_values(['oidn', 'len', 'type'], ascending=[True, False, True]).groupby('oidn').type.agg('; '.join)      # the type with most metres inside the outline first
o.index.name = 'oidn'; os.makedirs(BUILD, exist_ok=True); o.reset_index().to_csv(BUILD + 'roads_at_bridges.csv', index=False); print(o.notna().sum().to_dict()); print(o.dropna().head(4).to_string())
e = d[['oidn', 'objectId', 'len', 'type', 'name', 'wegcategorie', 'labelWegbeheerder']].rename(columns={'objectId': 'segment', 'len': 'metres_inside', 'name': 'street', 'wegcategorie': 'road_class', 'labelWegbeheerder': 'road_manager'}); e['metres_inside'] = e.metres_inside.round(1); assert not e.duplicated(['oidn', 'segment']).any(); e.sort_values(['oidn', 'metres_inside', 'segment'], ascending=[True, False, True]).to_csv(BUILD + 'segments_at_bridges.csv', index=False); print('segments at outlines', len(e), 'outlines', e.oidn.nunique())
