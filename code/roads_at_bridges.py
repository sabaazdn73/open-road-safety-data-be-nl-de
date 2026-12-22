# Names and classes of the roads that meet each bridge of Flanders in plan (over or under the bridge), from the road register and the segments of AWV.
from common import *
import pyogrio, warnings; warnings.filterwarnings('ignore')
j = json.load(open(NEW + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json')); K = j['bridges_grb']['rows']; poly = np.array([shapely.make_valid(shapely.polygons(r[5])) for r in K]); oid = np.array([r[0] for r in K]); tree = shapely.STRtree(poly); R = []; n = 0
CAT = {'europese hoofdweg': 1, 'vlaamse hoofdweg': 2, 'regionale weg': 3, 'interlokale weg': 4, 'lokale ontsluitingsweg': 5, 'lokale weg': 6, 'lokale erftoegangsweg': 7}
with pyogrio.raw.open_arrow('/vsigzip/' + RAW + 'wegenregister/Wegenregister_Wegsegment_WFS_2026-12-16.geojson.gz', batch_size=50000, columns=['linkerstraatnaam', 'rechterstraatnaam', 'wegcategorie', 'morfologischeWegklasse', 'labelWegbeheerder', 'wegsegmentstatus']) as (meta, stream):
    g = meta['geometry_name'] or 'wkb_geometry'
    for t in pa.RecordBatchReader.from_stream(stream) if hasattr(pa.RecordBatchReader, 'from_stream') else stream:
        q = pa.table(t) if not isinstance(t, pa.Table) else t; geo = shapely.from_wkb(np.asarray(q[g].combine_chunks().to_pylist() if hasattr(q[g], 'combine_chunks') else q[g].to_pylist(), object)); n += len(geo)
        a, b = tree.query(geo, predicate='intersects'); ln = shapely.length(shapely.intersection(geo[a], poly[b])); m = ln > 2; a, b, ln = a[m], b[m], ln[m]
        d = q.drop_columns([g]).to_pandas().iloc[a].reset_index(drop=True); d['oidn'] = oid[b]; d['len'] = ln; R.append(d[d.wegsegmentstatus == 'in gebruik'])
print('segments read', n); d = pd.concat(R, ignore_index=True); d['name'] = d.linkerstraatnaam.where(d.linkerstraatnaam.fillna('') != '', d.rechterstraatnaam); d['rank'] = d.wegcategorie.map(CAT).fillna(8)
d = d.sort_values(['oidn', 'rank', 'len'], ascending=[True, True, False]); top = d.drop_duplicates('oidn').set_index('oidn')
nm = d[d.name.fillna('') != ''].drop_duplicates(['oidn', 'name']).groupby('oidn').name.agg(lambda s: '; '.join(s.iloc[:3]))
a = pd.read_csv(RAW + 'map/be_awv_beheersegmenten.csv'); g = shapely.from_wkt(a.geometry); i, k = tree.query(g, predicate='intersects'); z = pd.DataFrame(dict(oidn=oid[k], r=a.Ident8.str.upper().str[:5].values[i])).drop_duplicates().sort_values(['oidn', 'r']); rn = z.groupby('oidn').r.agg('; '.join)
o = pd.DataFrame(index=oid); o['roads_at_bridge'] = nm; o['road_numbers'] = rn; o['road_class'] = top.wegcategorie; o['road_manager'] = top.labelWegbeheerder; o['road_type'] = top.morfologischeWegklasse
o.index.name = 'oidn'; o.reset_index().to_csv(NEW + 'be_grb/roads_at_bridges.csv', index=False); print(o.notna().sum().to_dict()); print(o.dropna().head(4).to_string())
