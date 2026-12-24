# Road segments with their speed limit, width, lanes and restrictions: one row per segment of the road network.
# Netherlands: WKD road characteristics of Rijkswaterstaat on the national road database (NWB). Belgium: speed regimes derived by the Flemish road agency (AWV), regional roads of Wallonia (SPW), regional and local roads of Brussels.
# Usage: python add_roads.py [NL|BE]
from common import *
import pyogrio
ADD = RAW + 'added_2026_12/'
COL = ['segment_id', 'country', 'nuts3', 'municipality', 'road', 'street', 'road_class', 'manager_type', 'manager', 'max_speed', 'max_speed_lowest', 'max_speed_highest', 'max_speed_night', 'speed_basis', 'built_up_area', 'lanes', 'width_m', 'width_quality', 'narrowest_width_m', 'median_width_m', 'guard_rail', 'limit_total_mass_t', 'limit_axle_load_t', 'limit_height_m', 'limit_length_m', 'separate_carriageways', 'length_m', 'source_type', 'source_id', 'lon', 'lat']
def midpoint(g):
    g = shapely.force_2d(np.asarray(g)); m = shapely.line_interpolate_point(shapely.line_merge(g), .5, normalized=True); m = np.where(shapely.is_empty(m) | shapely.is_missing(m), shapely.centroid(g), m); return shapely.get_x(m), shapely.get_y(m)
def finish(d, cc):
    d = d[np.isfinite(d.lon.astype(float))].reindex(columns=COL).copy(); d['country'] = cc; d['nuts3'] = nuts3(d.lon, d.lat, cc); d['lon'] = d.lon.round(5); d['lat'] = d.lat.round(5); assert d.segment_id.is_unique
    for k in ('max_speed', 'max_speed_lowest', 'max_speed_highest', 'max_speed_night', 'lanes'): d[k] = pd.to_numeric(d[k]).round().astype('Int16')
    for k in ('width_m', 'narrowest_width_m', 'median_width_m', 'limit_total_mass_t', 'limit_axle_load_t', 'limit_height_m', 'limit_length_m', 'length_m'): d[k] = pd.to_numeric(d[k]).astype('float64').round(2)
    save(d, 'road_segments', cc, ('nuts3', 'segment_id'))
def nl():
    W = ADD + 'wkd/'; R = lambda f, c, **k: pyogrio.read_dataframe(W + f + '.gpkg', columns=c, read_geometry=False, use_arrow=True, **k)
    c = ['WVK_ID', 'GME_NAAM', 'STT_NAAM', 'WEGNUMMER', 'WEGBEHSRT', 'WEGBEHNAAM', 'LENGTE', 'BST_CODE', 'MAXSHD', 'MAXSHD_ALT', 'VAN', 'NAAR', 'BETRWBHEID']; n = pyogrio.read_info(W + 'Snelheden.gpkg')['features']; P = []
    for i in range(0, n, 200000):      # the position of the middle of each part
        q = pyogrio.read_dataframe(W + 'Snelheden.gpkg', columns=c, skip_features=i, max_features=200000); q['x'], q['y'] = midpoint(q.geometry.values); P.append(q[c + ['x', 'y']].astype({k: 'category' for k in ('GME_NAAM', 'WEGBEHSRT', 'WEGBEHNAAM', 'BST_CODE', 'MAXSHD', 'BETRWBHEID')}))
    q = pd.concat([p.astype({k: object for k in p if str(p[k].dtype) == 'category'}) for p in P], ignore_index=True); del P; print('parts', len(q), 'segments', q.WVK_ID.nunique())
    q['v'] = pd.to_numeric(q.MAXSHD, errors='coerce'); q['part'] = (q.NAAR - q.VAN).clip(lower=0); q = q.sort_values(['WVK_ID', 'part'], ascending=[True, False], kind='stable')
    s = q.groupby(['WVK_ID', 'v']).part.sum().reset_index().sort_values(['WVK_ID', 'part', 'v'], ascending=[True, False, False]).drop_duplicates('WVK_ID').set_index('WVK_ID').v; r = q.groupby('WVK_ID').v.agg(['min', 'max']); night = q.groupby('WVK_ID').MAXSHD_ALT.max(); d = q.drop_duplicates('WVK_ID').set_index('WVK_ID'); del q
    MT = {'R': 'state', 'P': 'province', 'G': 'municipality', 'W': 'water authority', 'T': 'other'}
    o = pd.DataFrame(dict(municipality=d.GME_NAAM, road=d.WEGNUMMER, street=d.STT_NAAM, manager_type=d.WEGBEHSRT.map(MT), manager=d.WEGBEHNAAM, max_speed=s.reindex(d.index), max_speed_lowest=r['min'].reindex(d.index), max_speed_highest=r['max'].reindex(d.index), max_speed_night=night.reindex(d.index), speed_basis=('reliability ' + d.BETRWBHEID.astype(str) + ' in the source').where(s.reindex(d.index).notna()), length_m=d.LENGTE, source_type=d.BST_CODE, x=d.x, y=d.y), index=d.index); del d
    CAT = {'straat': 'street', 'stadshoofdweg': 'urban main road', 'verplicht fietspad': 'cycle path', 'lokale weg': 'local road', 'bromfietspad': 'cycle and moped path', 'regionale weg': 'regional road', 'erf': 'residential yard', 'voetpad': 'footpath', 'fietspad': 'cycle path', 'onverharde weg': 'unpaved road', 'verzorgingsplaats': 'service area', 'autosnelweg': 'motorway', 'onverplicht fietspad': 'cycle path', 'OV-verbinding': 'public transport lane', 'autoweg': 'expressway', 'fietsstraat': 'cycle street', 'ruiterpad': 'bridleway'}
    def main(f, cols, key):      # the value of the longest part
        t = R(f, ['WVK_ID', 'VAN', 'TOT'] + cols); t['part'] = t.TOT - t.VAN; t = t[t[key].notna()]; return t.sort_values(['WVK_ID', 'part'], ascending=[True, False], kind='stable').drop_duplicates('WVK_ID').set_index('WVK_ID')
    o['road_class'] = main('WKD_WEG_CATV2', ['WEG_CAT'], 'WEG_CAT').WEG_CAT.map(CAT).reindex(o.index)
    t = R('WKD_WEGBRDTV2', ['WVK_ID', 'VAN', 'TOT', 'BREEDTE', 'BETR']); t['b'] = pd.to_numeric(t.BREEDTE, errors='coerce'); t = t[t.b > 0].copy(); t['part'] = t.TOT - t.VAN; t = t.sort_values(['WVK_ID', 'part'], ascending=[True, False], kind='stable').drop_duplicates('WVK_ID').set_index('WVK_ID')
    o['width_m'] = t.b.reindex(o.index); o['width_quality'] = t.BETR.map({'zeer betrouwbaar': 'very reliable', 'betrouwbaar': 'reliable', 'minder betrouwbaar': 'less reliable'}).reindex(o.index); o['lanes'] = main('WKD_RIJ_DG_STR', ['RIJSTRKN'], 'RIJSTRKN').RIJSTRKN.reindex(o.index)
    t = R('WKD_KOM_BORDEN', ['WVK_ID', 'KOM_VAN', 'KOM_TOT']); t = (t.KOM_TOT - t.KOM_VAN).groupby(t.WVK_ID).sum().reindex(o.index).fillna(0); o['built_up_area'] = np.where(t >= .5 * o.length_m, 'yes', np.where(t > 0, 'partly', 'no'))
    for f, k in (('WKD_LASTBPV2', 'limit_total_mass_t'), ('WKD_ASLASTBPV2', 'limit_axle_load_t'), ('WKD_HOOGTEBPV2', 'limit_height_m'), ('WKD_LENGTEBPV2', 'limit_length_m')): t = R(f, ['WVK_ID', 'BEP_WAARDE']); v = pd.to_numeric(t.BEP_WAARDE, errors='coerce'); o[k] = v[v > 0].groupby(t.WVK_ID).min().reindex(o.index)
    t = R('WKD_WEGVRSMLV2', ['WVK_ID', 'BRDT_MIN']); v = pd.to_numeric(t.BRDT_MIN, errors='coerce'); o['narrowest_width_m'] = v[v > 0].groupby(t.WVK_ID).min().reindex(o.index); o['median_width_m'] = pd.to_numeric(main('WKD_MBERMBRV2', ['BREEDTE'], 'BREEDTE').BREEDTE, errors='coerce').reindex(o.index)
    t = R('WKD_GLDRAILSv2', ['WVK_ID', 'POSOMSCHR']).drop_duplicates().groupby('WVK_ID').POSOMSCHR.agg(lambda s: ' and '.join(sorted({'Buitenberm': 'outer verge', 'Middenberm': 'median'}[x] for x in s))); o['guard_rail'] = t.reindex(o.index)
    o['lon'], o['lat'] = to_wgs(o.x, o.y, RD); o['segment_id'] = 'NL-' + o.index.astype(str); o['source_id'] = 'rws_wkd'; finish(o, 'NL')
def be():
    s = json.load(open(ADD + 'awv_speed_cycle_refs_2026-12-24.json')); q = pd.DataFrame(s['speed'], columns=s['speed_fields']); del s; q = q[q.speed.notna()]; part = q.drop_duplicates(['segment', 'x', 'y', 'length', 'speed', 'sign'])
    m = part.groupby(['segment', 'speed']).length.sum().reset_index().sort_values(['segment', 'length', 'speed'], ascending=[True, False, False]).drop_duplicates('segment'); q = q.merge(m[['segment', 'speed']], on=['segment', 'speed'], how='inner').sort_values(['segment', 'length'], ascending=[True, False], kind='stable').drop_duplicates('segment'); r = part.groupby('segment').speed.agg(['min', 'max']).reindex(q.segment); L = part.drop_duplicates(['segment', 'x', 'y', 'length']).groupby('segment').length.sum().reindex(q.segment); z = q.zone.fillna('')
    lon, lat = to_wgs(q.x, q.y, L72); g = q.sign.fillna('')
    F = pd.DataFrame(dict(segment_id='BE-F' + q.segment.astype(str), road=q.ident8, max_speed=q.speed, max_speed_lowest=r['min'].values, max_speed_highest=r['max'].values, speed_basis=np.where(g != '', 'derived by the source, sign ' + g, 'derived by the source, no sign named'), built_up_area=np.where(z.str.contains('BebouwdeKom'), 'yes', 'no'), road_class=np.where(q.motorway == 1, 'motorway', np.where(z.str.contains('Woonerf'), 'residential yard', None)), separate_carriageways=np.where(q.separate == 1, 'yes', 'no'), length_m=L.values, source_type=z.where(z != '', None).values, source_id='awv_speed', lon=lon, lat=lat))
    w = json.load(open(ADD + 'wallonia_network_2026-12-24.json'))['layers']; A = []
    for k, cl in (('4', 'motorway'), ('5', 'ring road'), ('6', 'regional road')):
        for f in w['RES_ROUTIER_REGIONAL/' + k]:
            g = shapely.MultiLineString(f['g']['l']); a = shapely.line_interpolate_point(shapely.line_merge(g), .5, normalized=True); p = f['p']; a = g.centroid if a is None or a.is_empty else a; A.append((f'BE-W{k}-{p["OBJECTID"]}', p['NUMERO_ROUTE'], p['NOM_ROUTE'], cl, p['SOUS_TYPE_DESC'], p['LONGUEUR_GESTION'], a.x, a.y))
    W = pd.DataFrame(A, columns=['segment_id', 'road', 'street', 'road_class', 'source_type', 'length_m', 'x', 'y']); W['lon'], W['lat'] = to_wgs(W.x, W.y, L72); W['manager_type'] = 'region'; W['manager'] = 'SPW Mobilité et Infrastructures'; W['source_id'] = 'wallonia_network'
    b = pd.read_csv(ADD + 'brr_segments_speed.csv', low_memory=False); x, y = midpoint(shapely.from_wkt(b.geom)); lon, lat = to_wgs(x, y, L72); v = b.speed.where(b.speed.isin([30, 50, 70, 90, 100, 120])); n = b.left_lanes.clip(lower=0) + b.right_lanes.clip(lower=0)
    B = pd.DataFrame(dict(segment_id='BE-B' + b.gid.astype(str), max_speed=v, max_speed_lowest=v, max_speed_highest=v, speed_basis=np.where(v.notna(), 'stated by the source', None), lanes=n.where((n > 0) & (b.left_lanes >= 0) & (b.right_lanes >= 0)), manager_type=b.admin.map({'REG': 'region', 'MUN': 'municipality', 'IBGE': 'other', 'VLA': 'other', 'PRIV': 'other', 'STIB': 'other'}), manager=b.admin.map({'REG': 'Brussels Mobility'}), length_m=b['length'], source_type=b.typology, source_id='brussels_segments', lon=lon, lat=lat)); print(b.admin.value_counts(dropna=False).to_dict(), 'lanes known', int(B.lanes.notna().sum()))
    print(len(F), len(W), len(B)); d = pd.concat([F, W, B], ignore_index=True); finish(d, 'BE')
if __name__ == '__main__':
    for c in sys.argv[1:] or ('NL', 'BE'): {'NL': nl, 'BE': be}[c]()
