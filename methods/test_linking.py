"""Test 2 of METHODS.md: ways to find which records belong to one bridge, when the number of the structure is not used.

    python methods/test_linking.py            # writes result_linking.csv, result_linking_distance.csv, result_linking_outlines.csv and result_linking_belgium.csv

The list of BASt (Germany) gives every part of a bridge the number of its structure. The test hides this number, joins the parts from place, name, road, year and size,
and compares the groups with the number. Gradient boosting is tested on federal states that it did not learn from.
"""
import os, logging, warnings, numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import DBSCAN, HDBSCAN
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neighbors import BallTree
from rapidfuzz.distance import JaroWinkler
from rapidfuzz import fuzz
warnings.filterwarnings('ignore'); logging.getLogger('splink').setLevel(logging.ERROR)
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.environ.get('BASE') or os.path.join(HERE, '..'); R = 6371008.8
FAR = 300      # metres: only pairs up to this distance are compared; parts of one structure number that lie farther apart count as missed


def load():
    d = pd.read_parquet(os.path.join(BASE, 'data', 'bridges', 'DE.parquet'), columns=['bridge_id', 'source_id', 'nuts3', 'name', 'structure_kind', 'road_label', 'year_built', 'length_m', 'width_m', 'group_key', 'lon', 'lat'])
    d = d[d.source_id.astype(str).eq('bast_bridges') & d.lon.notna()].reset_index(drop=True); d['state'] = d.nuts3.astype(str).str[:3]
    for c in ('name', 'structure_kind', 'road_label'): d[c] = d[c].astype(object).where(d[c].notna(), None)
    d['truth'] = pd.factorize(d.group_key)[0]; return d


def pairs(d):
    X = np.radians(d[['lat', 'lon']].values.astype(float)); j, z = BallTree(X, metric='haversine').query_radius(X, r=FAR / R, return_distance=True); i = np.repeat(np.arange(len(d)), [len(a) for a in j]); p = pd.DataFrame(dict(i=i, j=np.concatenate(j), m=np.concatenate(z) * R)); p = p[p.i < p.j].reset_index(drop=True)
    a, b = d.iloc[p.i.values], d.iloc[p.j.values]; n = [(x or '', y or '') for x, y in zip(a.name.values, b.name.values)]
    p['name_set'] = [fuzz.token_set_ratio(x, y) if x and y else np.nan for x, y in n]; p['name_jw'] = [100 * JaroWinkler.similarity(x, y) if x and y else np.nan for x, y in n]
    p['road'] = np.where(a.road_label.isna().values | b.road_label.isna().values, np.nan, a.road_label.values == b.road_label.values).astype(float); p['kind'] = (a.structure_kind.values == b.structure_kind.values).astype(float)
    p['year'] = np.abs(a.year_built.astype(float).values - b.year_built.astype(float).values); p['length'] = np.abs(np.log((a.length_m.values + .1) / (b.length_m.values + .1))); p['width'] = np.abs(np.log((a.width_m.astype(float).values + .1) / (b.width_m.astype(float).values + .1)))
    p['same'] = a.truth.values == b.truth.values; p['state'] = a.state.values; return p


def groups(n, i, j): return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)[1]


def score(truth, g):
    """pairs: a pair of parts is right when both ways put it in one bridge. bcubed: the same for each part, so that a large group does not weigh more than a small one"""
    t = pd.DataFrame(dict(t=truth, g=g)); c = t.groupby(['t', 'g']).size(); ct, cg = t.groupby('t').size(), t.groupby('g').size(); f = lambda x: (x * (x - 1) / 2).sum(); tp, a, b = f(c), f(cg), f(ct); q = c.reset_index(name='n'); w = q.n ** 2
    P, Q = tp / max(a, 1), tp / max(b, 1); bp, br = (w / q.g.map(cg)).sum() / len(t), (w / q.t.map(ct)).sum() / len(t); k = c.reset_index(name='n'); k = k[(k.n == k.t.map(ct)) & (k.n == k.g.map(cg))]; exact = len(k) / len(ct); many = (k.n > 1).sum() / max((ct > 1).sum(), 1)
    return dict(precision=P, recall=Q, f1=2 * P * Q / max(P + Q, 1e-9), bcubed_f1=2 * bp * br / (bp + br), bridges_exactly_right=exact, bridges_with_several_parts_exactly_right=many)


def splink_pairs(d, thresholds=(.95, .99, .999)):
    """probabilistic linkage after Fellegi and Sunter with the package Splink: the weights are estimated from the records without the true groups"""
    import splink, splink.comparison_library as cl, splink.comparison_level_library as cll
    from splink import Linker, SettingsCreator, block_on
    from splink.backends.duckdb import DuckDBAPI
    x = d[['bridge_id', 'name', 'road_label', 'structure_kind', 'year_built', 'length_m', 'lat', 'lon']].copy(); x['unique_id'] = np.arange(len(x)); k = 0.005
    x['c1'] = (np.floor(x.lat / k).astype(int).astype(str) + '_' + np.floor(x.lon / k / 1.6).astype(int).astype(str)); x['c2'] = (np.floor(x.lat / k + .5).astype(int).astype(str) + '_' + np.floor(x.lon / k / 1.6 + .5).astype(int).astype(str)); x['year_built'] = x.year_built.astype(float); x['c3'] = x.road_label.fillna('none') + '_' + x.year_built.astype(str)
    s = SettingsCreator(link_type='dedupe_only', blocking_rules_to_generate_predictions=[block_on('c1'), block_on('c2')], retain_matching_columns=False,
        comparisons=[cl.DistanceInKMAtThresholds('lat', 'lon', [0.005, 0.025, 0.075, 0.15]), cl.JaroWinklerAtThresholds('name', [0.95, 0.88, 0.7]), cl.ExactMatch('road_label'), cl.ExactMatch('structure_kind'), cl.ExactMatch('year_built'), cl.ExactMatch('length_m')])
    api = DuckDBAPI(); L = Linker(api.register(x.drop(columns='bridge_id')), s, log_level=40); t = L.training
    t.estimate_probability_two_random_records_match([block_on('name', 'c1')], recall=0.5); t.estimate_u_using_random_sampling(max_pairs=2e6, seed=1); t.estimate_parameters_using_expectation_maximisation(block_on('c1')); t.estimate_parameters_using_expectation_maximisation(block_on('c3'))
    p = L.inference.predict(threshold_match_probability=.5).as_pandas_dataframe(); return {c: (p.unique_id_l.values[m], p.unique_id_r.values[m]) for c in thresholds for m in [(p.match_probability >= c).values]}


def main():
    d = load(); p = pairs(d); n = len(d); F = ['m', 'name_set', 'name_jw', 'road', 'kind', 'year', 'length', 'width']; print(n, 'parts,', d.truth.nunique(), 'bridges,', len(p), 'pairs up to', FAR, 'm, of which', int(p.same.sum()), 'of one bridge'); G = {}
    G['no join at all'] = np.arange(n); q = p[p.m < 1]; G['same position'] = groups(n, q.i, q.j)
    q = p[(p.m <= 25) & p.kind.eq(1)]; G['fixed rule: same kind, at most 25 m apart'] = groups(n, q.i, q.j)
    X = np.radians(d[['lat', 'lon']].values.astype(float)); G['clustering: DBSCAN, 25 m'] = DBSCAN(eps=25 / R, min_samples=1, metric='haversine', algorithm='ball_tree').fit(X).labels_
    h = HDBSCAN(min_cluster_size=2, metric='haversine', algorithm='ball_tree', copy=True, allow_single_cluster=False).fit(X).labels_; G['clustering: HDBSCAN'] = np.where(h < 0, h.max() + 1 + np.arange(n), h)
    try:
        for c, (i, j) in splink_pairs(d).items():
            near = 2 * R * np.arcsin(np.sqrt(np.sin((X[i, 0] - X[j, 0]) / 2) ** 2 + np.cos(X[i, 0]) * np.cos(X[j, 0]) * np.sin((X[i, 1] - X[j, 1]) / 2) ** 2)) <= 25; G[f'probabilistic linkage: Fellegi and Sunter (Splink), probability at least {c}'] = groups(n, i, j); G[f'the same, only pairs at most 25 m apart, probability at least {c}'] = groups(n, i[near], j[near])
    except ImportError as e: print('Splink is not installed, this way is left out:', e)
    S = np.array(sorted(d.state.unique())); fold = {s: k % 5 for k, s in enumerate(d.state.value_counts().index)}; pr = np.zeros(len(p)); f = p.state.map(fold).values
    for k in range(5): m = f != k; c = HistGradientBoostingClassifier(random_state=0).fit(p.loc[m, F], p.same[m]); pr[~m] = c.predict_proba(p.loc[~m, F])[:, 1]
    q = p[pr > .5]; G['machine learning: gradient boosting, learned in other states'] = groups(n, q.i, q.j)
    q = p[(p.m <= 25) & p.kind.eq(1) & ((p.name_set >= 80) | p.name_set.isna())]; G['fixed rule with the name: same kind, at most 25 m apart, names alike'] = groups(n, q.i, q.j)
    out = []
    for w, g in G.items():
        r = dict(method=w, **score(d.truth.values, g)); s = [score(d.truth.values[k], g[k])['f1'] for k in (np.flatnonzero(d.state.values == s) for s in S)]; r['f1_lowest_state'], r['f1_highest_state'] = min(s), max(s); r['bridges_found'] = len(np.unique(g)); out.append(r)
    o = pd.DataFrame(out); o.to_csv(os.path.join(HERE, 'result_linking.csv'), index=False); print(o.round(3).to_string())
    o = pd.DataFrame([dict(register='BASt, Germany, a bridge is one structure number', metres=k, **score(d.truth.values, groups(n, q.i, q.j))) for k in (10, 15, 20, 25, 30, 40, 50, 75) for q in [p[(p.m <= k) & p.kind.eq(1)]]]); return pd.concat([o, dutch_parts()], ignore_index=True)


def dutch_parts():
    """the fixed rule on a second register: the outlines of the structures of Rijkswaterstaat (KernGIS), whose code is hidden. A code such as 07F-108-01 names a structure, its first two parts the complex"""
    d = pd.read_parquet(os.path.join(BASE, 'data', 'bridges', 'NL.parquet'), columns=['bridge_id', 'source_id', 'structure_kind', 'structure_code', 'lon', 'lat']); d = d[d.source_id.astype(str).eq('rws_kerngis_structures') & d.structure_code.notna() & d.lon.notna()].reset_index(drop=True); T = {'one structure code': pd.factorize(d.structure_code)[0], 'one complex': pd.factorize(d.structure_code.astype(str).str.split('-').str[:2].str.join('-'))[0]}; t = T['one structure code']; kind = d.structure_kind.astype(object).fillna('').values
    X = np.radians(d[['lat', 'lon']].values.astype(float)); j, z = BallTree(X, metric='haversine').query_radius(X, r=75 / R, return_distance=True); i = np.repeat(np.arange(len(d)), [len(a) for a in j]); j, z = np.concatenate(j), np.concatenate(z) * R; m = (i < j) & (kind[i] == kind[j]); i, j, z = i[m], j[m], z[m]; print(len(d), 'outlines,', len(np.unique(t)), 'codes,', int((np.bincount(t) > 1).sum()), 'with several outlines')
    return pd.DataFrame([dict(register=f'KernGIS, Netherlands, a bridge is {w}', metres=k, **score(v, groups(len(d), i[z <= k], j[z <= k]))) for w, v in T.items() for k in (10, 15, 20, 25, 30, 40, 50, 75)])


def outlines():
    """Second part: records of the state of the infrastructure (Netherlands, places rounded to about 10 m) and the outlines of KernGIS. Both have the code of Rijkswaterstaat, which the test hides. The first two parts of the code name the complex, the whole code the structure"""
    import shapely; from pyproj import Transformer
    rd = Transformer.from_crs(4326, 28992, always_xy=True); d = pd.read_parquet(os.path.join(BASE, 'data', 'bridges', 'NL.parquet'), columns=['bridge_id', 'source_id', 'structure_code', 'name', 'lon', 'lat']); o = pd.read_parquet(os.path.join(BASE, 'data', 'bridge_outlines', 'NL.parquet'), columns=['bridge_id', 'wkt']).merge(d, on='bridge_id'); o = o[o.wkt.notna()].reset_index(drop=True)
    G = shapely.transform(shapely.from_wkt(o.wkt.values), lambda c: np.c_[rd.transform(c[:, 0], c[:, 1])]); C = shapely.points(np.c_[rd.transform(o.lon.values, o.lat.values)]); two = lambda c: '-'.join(str(c).split('-')[:2]); s = d[d.source_id.astype(str).eq('rws_state_of_infrastructure') & d.structure_code.notna()]; s = s[s.structure_code.map(two).isin(set(o.structure_code.dropna().map(two)))].reset_index(drop=True)
    P = shapely.points(np.c_[rd.transform(s.lon.values, s.lat.values)]); K = o.structure_code.map(two).values; own = s.structure_code.astype(str).isin(set(o.structure_code.dropna().astype(str))).values; out = []
    low = lambda x: str(x or '').lower(); alike = lambda a, b: fuzz.token_set_ratio(low(a), low(b)) >= 80
    def best(f): return [f(k) for k in range(len(s))]
    def centre(k): z = shapely.distance(C, P[k]); j = z.argmin(); return j if z[j] <= 75 else None
    def line(k): z = shapely.distance(G, P[k]); j = z.argmin(); return j if z[j] <= 25 else centre(k)
    def named(k):
        z = shapely.distance(G, P[k]); c = np.flatnonzero((z <= 25) | (shapely.distance(C, P[k]) <= 75)); c = sorted(c, key=lambda j: (not alike(s.name[k], o.name[j]), z[j])); return c[0] if len(c) else None
    for w, f in (('nearest centre point, at most 75 m', centre), ('nearest outline at most 25 m, else nearest centre point', line), ('the same, an outline with the same name first (used in the dataset)', named)):
        g = best(f); a = np.array([x is not None for x in g]); ok = np.array([x is not None and K[x] == two(s.structure_code[k]) for k, x in enumerate(g)]); st = np.array([x is not None and str(o.structure_code[x]) == str(s.structure_code[k]) for k, x in enumerate(g)])
        out.append(dict(method=w, records=len(s), joined=a.mean(), right_complex_when_joined=ok.sum() / a.sum(), right_complex_of_all=ok.mean(), records_with_their_structure_code_among_the_outlines=int(own.sum()), of_these_joined=int((a & own).sum()), of_these_right_structure=int((st & own).sum())))
    o_ = pd.DataFrame(out); o_.to_csv(os.path.join(HERE, 'result_linking_outlines.csv'), index=False); print(o_.round(3).to_string())


def belgium():
    """Third part: records of the waterway register and of the lists of fixed and movable bridges (Belgium) and the outlines of the reference map. They have no code in common. The names of some records hold the number of a road, which no rule uses: the outline that a rule finds is right when it lies at this road"""
    import re, ast, shapely; from pyproj import Transformer
    src = open(os.path.join(BASE, 'code', 'extract.py'), encoding='utf-8').read(); EU = ast.literal_eval(re.search(r'^EUROPEAN = (\{.*\})$', src, re.M)[1]); l72 = Transformer.from_crs(4326, 31370, always_xy=True); full = lambda k: f'{k[0]}{int(k[1:]):03d}0'      # European number: the Belgian numbers of its roads
    d = pd.read_parquet(os.path.join(BASE, 'data', 'bridges', 'BE.parquet'), columns=['bridge_id', 'source_id', 'name', 'road_numbers', 'lon', 'lat']); o = d[d.source_id.astype(str).eq('grb_knw')].merge(pd.read_parquet(os.path.join(BASE, 'data', 'bridge_outlines', 'BE.parquet'), columns=['bridge_id', 'wkt']), on='bridge_id'); o = o[o.wkt.notna()].reset_index(drop=True)
    s = d[d.source_id.astype(str).ne('grb_knw') & d.name.notna()].copy(); s['no'] = [{full(y) for k, n in re.findall(r'\b([NARE]) ?(\d{1,3})\b', x) for y in (EU.get(k + n, []) if k == 'E' else [k + n])} for x in s.name.astype(str)]; s = s[s.no.map(len) > 0].reset_index(drop=True)
    G = shapely.transform(shapely.from_wkt(o.wkt.values), lambda c: np.c_[l72.transform(c[:, 0], c[:, 1])]); C = shapely.points(np.c_[l72.transform(o.lon.values, o.lat.values)]); P = shapely.points(np.c_[l72.transform(s.lon.values, s.lat.values)]); m = pd.read_parquet(os.path.join(BASE, 'clusters', 'bridge_members_BE.parquet'), columns=['cluster_id', 'table', 'record_id']); m = m[m.table.astype(str).eq('bridges')].astype(str).drop_duplicates('record_id').set_index('record_id').cluster_id
    def centre(k): z = shapely.distance(C, P[k]); j = z.argmin(); return [j] if z[j] <= 75 else []
    def line(k): z = shapely.distance(G, P[k]); j = z.argmin(); return [j] if z[j] <= 25 else centre(k)
    row = o.groupby(o.bridge_id.astype(str).map(m)).indices; used = lambda k: list(row.get(m.get(str(s.bridge_id[k])), [])); num = [{x.strip()[:5] for x in str(v or '').split(';')} - {'', 'None', 'nan'} for v in o.road_numbers.astype(object).where(o.road_numbers.notna(), None)]; out = []
    for w, f in (('nearest centre point, at most 75 m', centre), ('nearest outline at most 25 m, else nearest centre point', line), ('rules used in the dataset', used)):
        g = [set().union(*[num[j] for j in f(k)]) if f(k) else None for k in range(len(s))]; a = np.array([x is not None for x in g]); has = np.array([bool(x) for x in g]); ok = np.array([bool(x) and bool(x & n) for x, n in zip(g, s.no)]); out.append(dict(method=w, records=len(s), joined=a.mean(), joined_to_an_outline_with_a_road_number=int(has.sum()), right=int(ok.sum()), right_share=ok.sum() / has.sum()))
        if f is used: print('not right:', [(s.name[k], sorted(g[k])) for k in np.flatnonzero(has & ~ok)])
    o_ = pd.DataFrame(out); o_.to_csv(os.path.join(HERE, 'result_linking_belgium.csv'), index=False); print(o_.round(3).to_string())


if __name__ == '__main__': o = main(); o.to_csv(os.path.join(HERE, 'result_linking_distance.csv'), index=False); print(o.round(3).to_string()); outlines(); belgium()
