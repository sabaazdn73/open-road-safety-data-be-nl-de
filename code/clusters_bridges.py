# Clusters: all records of one bridge, from every table, under one key.
# Usage: python clusters_bridges.py BE|NL|DE
# Rules (metres): records of the same bridge by the code of the structure, then by the distance to its outline (25, or 40 for a road bridge of the register with one outline only within that distance) or, where no outline is known, to its centre (75); link on the bridge 40, works on structures 60, other works 40, limit signs 100, crashes 100,
# counting places 1,000 (three nearest), dangerous points and safety measures 200, surface layer 30. Every relation is stored with its rule and its distance, so that a user can apply a stricter one.
# Links: the middle of the box of a link within 40 m of the centre, and links of long bridges by their line, see section 2.
from common import *
from outlines import kerngis, grb
from scipy.spatial import cKDTree
from pyproj import Transformer
import pyarrow.compute as pc
cc = sys.argv[1]; CRS = METRIC[cc]; T = Transformer.from_crs(WGS, CRS, always_xy=True)
def xy(d): x, y = T.transform(d.lon.astype(float).values, d.lat.astype(float).values); return np.column_stack([x, y])
def get(t, cols=None):
    p = f'{OUT}data/{t}/{cc}.parquet'
    if not os.path.exists(p): return None
    d = pd.read_parquet(p, columns=cols); return d[np.isfinite(d.lon.astype(float)) & np.isfinite(d.lat.astype(float))].reset_index(drop=True)
b = get('bridges'); P = xy(b); n = len(b)

# 1. which records are the same bridge ---------------------------------------------------------------------------
src, kd, nm = b.source_id.astype(str).values, b.structure_kind.fillna('').astype(str).values, b['name'].fillna('').astype(str)
traffic = np.select([kd == 'rail bridge', kd == 'foot or cycle bridge', kd == 'noise barrier'], ['rail', 'foot', 'noise'], 'road')      # a rail, foot or cycle bridge is never joined with the road bridge beside it
side = np.select([np.isin(kd, ['tunnel', 'underpass', 'canal bridge']), kd == 'wildlife crossing'], ['tunnel', 'wildlife'], 'bridge')      # nor a bridge with a tunnel, underpass or aqueduct
code = b.structure_code.where(b.structure_code.notna(), None).astype(object).values; par = np.arange(n); rel = np.where(b.group_key.notna() & (b.group_key != b.bridge_id), 'same identifier', 'own record').astype(object); dist = np.zeros(n)
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
anc = np.arange(n)      # the one record of each group that keeps the relation 'own record'
APART = {'NL-FIS33559', 'NL-FIS62763177', 'NL-K2102340977'}      # Muntingbrug and Mienscheerbrug: bridges of another road beside the Julianabrug (N7) and the Lettelberterdiepbrug (A7), read by eye on 28 December 2026
def join(i, j, r, d):      # puts record i in the group of record j. The rule and its distance go to the record that was still on its own
    if (b.bridge_id[i] in APART) != (b.bridge_id[j] in APART): return
    a, z = root(i), root(j)
    if a == z: return
    k, keep = (i, anc[z]) if rel[i] == 'own record' else (j, anc[a]) if rel[j] == 'own record' else (anc[max(a, z)], anc[min(a, z)])
    rel[k] = r; dist[k] = d; par[max(a, z)] = min(a, z); anc[min(a, z)] = keep
outl = {}      # outlines, in metres
if cc in ('NL', 'BE'):
    g_ = kerngis() if cc == 'NL' else grb(); g_ = dict(zip(g_.bridge_id, g_.geometry)); outl = {i: g_[x] for i, x in enumerate(b.bridge_id) if x in g_}; del g_
ok = np.array(sorted(outl), int); G = np.array([outl[i] for i in ok], object); tree = shapely.STRtree(G) if len(ok) else None
STOP = {'noord', 'zuid', 'oost', 'west', 'noordelijke', 'zuidelijke', 'oostelijke', 'westelijke', 'parallel', 'rijks', 'kanaal', 'binnen', 'buiten', 'nieuwe', 'oude', 'brug', 'spoor', 'viaduct', 'canal', 'autosnel', 'snel'}
def stems(*t):      # the words of names without endings such as -brug, -straat, -laan: Noorderlaan and Brug Antwerpen Noorderlaan share noorder
    return {w for x in t if isinstance(x, str) for w in (re.sub(r'(bruggen|brug|brêge|straat|steenweg|laan|weg|baan|kaai|dijk|viaduct|sluis|plein|dreef|lei)$', '', y) for y in re.findall(r'[^\W\d_]+', x.lower())) if len(w) >= 5 and w not in STOP}
word = [stems(x) | (stems(y) if isinstance(y, str) else set()) for x, y in zip(nm, b.roads_at_bridge)]
def near(s, r):      # outlines for the points of the records s: within r metres, or with the centre within 75 m when the names agree. The best one first: a point in the middle of an outline, then names that agree, then the distance to the outline in steps of 5 m (the points are not better), then the distance to its centre
    s = np.asarray(s); a, i = tree.query(shapely.points(P[s]), predicate='dwithin', distance=max(r, 75)); s, o = s[a], ok[i]; q = pd.DataFrame(dict(s=s, o=o, d=shapely.distance(shapely.points(P[s]), G[i]), c=np.hypot(*(P[s] - P[o]).T))); q['name'] = [bool(word[x] & word[y]) for x, y in zip(s, o)]
    q = q[(q.d <= r) | q.name & (q.c <= 75)].copy(); q['z'] = np.floor(q.d / 5); q['mid'] = (q.d <= 5) & (q.c <= 25); return q.sort_values(['s', 'mid', 'name', 'z', 'c'], ascending=[True, False, False, True, True], kind='stable').reset_index(drop=True)
OUTL = lambda r_: 'within 25 m of the outline' if r_.d <= 25 else 'nearest within 75 m'
def centre(s, a, r, name):      # joins each record of s to the nearest record of a within r metres of the same traffic
    for t_ in ('road', 'rail', 'foot'):
        s_, a_ = s[traffic[s] == t_], a[(traffic[a] == t_) & (side[a] == 'bridge')]
        if not len(s_) or not len(a_): continue
        d, i = cKDTree(P[a_]).query(P[s_], distance_upper_bound=r)
        for k in np.flatnonzero(np.isfinite(d)): join(s_[k], a_[i[k]], name, d[k])
of = lambda *x: np.flatnonzero(np.isin(src, x))
first_ = {}      # group: its register record nearest to the outline
def another(r_):      # the waterway register has one record per bridge: a second one more than 5 m from the outline is the bridge beside it (a parallel road). In Belgium the register repeats bridges of the border region, those carry the same name
    f = first_.setdefault(root(r_.o), r_.s); return f != r_.s and r_.d > 5 and not (cc == 'BE' and word[f] & word[r_.s])
fis = of('rws_fis_bridges')
if cc == 'DE':
    first = {}
    for i, k in enumerate(b.group_key):
        if k is None or k != k: continue
        if k in first: par[i] = first[k]
        else: first[k] = i
    centre(fis, of('bast_bridges'), 75, 'nearest within 75 m')
if cc == 'BE':
    centre(of('mow_movable_bridges'), of('grb_knw'), 75, 'nearest within 75 m'); centre(of('mow_fixed_bridges'), of('grb_knw'), 75, 'nearest within 75 m'); centre(of('vr_2021_condition'), of('mow_fixed_bridges'), 5, 'nearest within 5 m')
    # The outlines do not say what crosses on them. A road bridge of another list settles it, otherwise the register record that lies nearest to the outline; records of other traffic look for the next outline or stay alone.
    use_ = {root(i): 'road' for i in of('mow_movable_bridges', 'mow_fixed_bridges') if rel[i] != 'own record'}
    for r_ in near(fis, 25).sort_values(['mid', 'name', 'z', 'c'], ascending=[False, False, True, True], kind='stable').itertuples():
        if rel[r_.s] == 'own record' and use_.setdefault(root(r_.o), traffic[r_.s]) == traffic[r_.s] and not another(r_): join(r_.s, r_.o, OUTL(r_), r_.d if r_.d <= 25 else r_.c)
    has = {root(i) for i in fis if rel[i] != 'own record'}      # a rough point of the register: one outline only within 40 m, and no register record on it yet
    q_ = near(fis[rel[fis] == 'own record'], 40).query('d <= 40')
    for r_ in q_[~q_.s.duplicated(keep=False) & (traffic[q_.s.values.astype(int)] == 'road')].itertuples():
        if root(r_.o) not in has and use_.setdefault(root(r_.o), traffic[r_.s]) == traffic[r_.s]: join(r_.s, r_.o, 'the only outline within 40 m', r_.d); print('40 m:', b.bridge_id[r_.s], nm[r_.s], round(r_.d, 1))
    w_ = of('wallonia_bdoa')
    if len(w_):      # regional structures of Wallonia, only where the file is there: the register by the centre, and the bridges on the language border by the outline
        centre(np.array([i for i in fis if rel[i] == 'own record'], int), w_, 75, 'nearest within 75 m')
        for r_ in near(w_[(side[w_] == 'bridge') & ~np.isin(kd[w_], ['culvert', 'retaining wall'])], 5).query('d <= 5').drop_duplicates('s').itertuples(): join(r_.s, r_.o, 'within 5 m of the outline', r_.d)
if cc == 'NL':
    full = np.array([isinstance(x, str) and x.count('-') == 2 for x in code]); cx = np.array([x[:7] if isinstance(x, str) else '' for x in code], object); no = np.array([int(x[4:7]) if x else 0 for x in cx])      # numbers under 100 are junctions and locks: several bridges under one number
    DIR = r'\b(noordelijke?|zuidelijke?|oostelijke?|westelijke?|noord|zuid|oost|west|hrl|hrr|links|rechts|midden|hoofdbaan|par\.? ?baan|parallelbaan|hb[nzowm]?|pb[nzowm]?|[nzowlr]|bc ?\d+|t/m)\b'
    base = nm.str.lower().str.replace(DIR, ' ', regex=True).str.replace(r'[^a-z0-9]', '', regex=True).values; low = nm.str.lower().str.replace(r'[^a-z0-9]', '', regex=True).values; GEN = {'', 'viaduct', 'brug', 'brugvast', 'brugbeweegbaar', 'tunnel', 'fietstunnel', 'spoorviaduct', 'spoorlijn', 'spoorbrug', 'vlonder', 'loopbrug', 'fietsbrug', 'ecoduct', 'onderdoorgang', 'duiker', 'spoorweg', 'voetgangersbrug', 'kw', 'fietspad', 'rijwielpad'}
    i, j = tree.query(G, predicate='dwithin', distance=200); m = i < j; i, j = i[m], j[m]; gap = shapely.distance(G[i], G[j]); i, j = ok[i], ok[j]; same = full[i] & full[j] & (code[i] == code[j]); cplx = (cx[i] != '') & (cx[i] == cx[j]); alike = (side[i] == side[j]) & (traffic[i] == traffic[j]); cd = np.hypot(*(P[i] - P[j]).T)
    name = (low[i] == low[j]) & (low[i] != ''); gen = np.array([x in GEN for x in low[i]]); other = (cx[i] != '') & (cx[j] != '') & (cx[i] != cx[j])
    deck = cplx & alike & (gap <= 15) & ((no[i] >= 100) | (base[i] == base[j]) & (base[i] != ''))
    called = name & alike & ~other & ((cd <= 60) & (~gen | (gap <= 15)) | (gap <= 1))
    for k in np.flatnonzero(same): join(j[k], i[k], 'same structure code', gap[k])
    for k in np.flatnonzero(deck): join(j[k], i[k], 'deck or part of the same structure, within 15 m', gap[k])
    for k in np.flatnonzero(called): join(j[k], i[k], 'same name within 60 m', cd[k])
    st = of('rws_state_of_infrastructure'); by = pd.Series(ok).groupby(code[ok]).agg(list).to_dict(); bx = pd.Series(ok).groupby(cx[ok]).agg(list).to_dict(); grp = pd.Series([root(k) for k in ok]); have = pd.Series(cx[ok]).groupby(grp.values).agg(set).to_dict()
    for s in st:
        for cand, r_, lim in ((by.get(code[s], []), 'same structure code', 1e9), ([k for k in bx.get(cx[s], []) if no[s] >= 100 and side[k] == side[s]], 'same complex, within 100 m of the outline', 100)):
            if cand and rel[s] == 'own record': d = shapely.distance(shapely.Point(P[s]), np.array([outl[k] for k in cand], object)); k = int(np.argmin(d)); join(s, cand[k], r_, d[k]) if d[k] <= lim else None
        if rel[s] == 'own record':
            for r_ in near([s], 25).query('d <= 25').itertuples():
                if side[r_.o] == side[s] and traffic[r_.o] == traffic[s] and not have.get(root(r_.o), {''}) - {''}: join(s, r_.o, 'within 25 m of the outline', r_.d); break
    for r_ in near(fis, 25).sort_values(['mid', 'name', 'z', 'c'], ascending=[False, False, True, True], kind='stable').itertuples():
        if rel[r_.s] == 'own record' and side[r_.o] == 'bridge' and (traffic[r_.o] == traffic[r_.s] or r_.d == 0 and low[r_.o] == low[r_.s] != '') and ('parallel' not in nm[r_.s].lower() or 'par' in nm[r_.o].lower()) and not another(r_): join(r_.s, r_.o, OUTL(r_), r_.d if r_.d <= 25 else r_.c)      # a bridge of the parallel road is not the bridge of the main road
    # Records of the state of the infrastructure without an outline: the nearest record of the waterway register, within 40 m, or within 100 m when the names agree
    words = lambda s: set(re.sub(r'[^a-z]+', ' ', re.sub(r'(brug|brêge|til)\b', ' ', s.lower())).split()) - {'de', 'het', 'in', 'over', 'van', 'the', 'nabij', 'te', 'sluis', 'noord', 'zuid', 'oost', 'west', 'oostelijke', 'westelijke', 'rw', 'a', 'n'}
    s_ = np.array([s for s in st if rel[s] == 'own record' and side[s] == 'bridge'], int)
    if len(s_):
        d, i = cKDTree(P[fis]).query(P[s_], k=4, distance_upper_bound=100)
        for a in range(len(s_)):
            for d_, i_ in zip(d[a], i[a]):
                if not np.isfinite(d_): break
                f = fis[i_]; held = {cx[k] for k in range(n) if root(k) == root(f) and cx[k]} if rel[f] != 'own record' else set()
                if traffic[f] == traffic[s_[a]] and not held - {cx[s_[a]]} and (d_ <= 40 or words(nm[f]) & words(nm[s_[a]])): join(s_[a], f, 'nearest within 100 m', d_); break
key = np.array([root(i) for i in range(n)]).astype(object); key0 = key.copy(); nsplit = 0
# Parts with one identifier that lie far apart (a wrong place in the source, or a long structure with parts in a row) do not share one centre. They become separate clusters. The identifier stays in structure_number.
def comp(p, r):
    par = list(range(len(p)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in cKDTree(p).query_pairs(r): par[root(j)] = root(i)
    return pd.factorize(np.array([root(i) for i in range(len(p))]))[0]
for idx in pd.Series(np.arange(n)).groupby(pd.factorize(key)[0]).agg(list) if cc == 'DE' else []:
    if len(idx) < 2 or np.hypot(*(P[idx] - P[idx].mean(0)).T).max() <= 150: continue
    lab = comp(P[idx], 200)
    if lab.max() > 0:
        nsplit += 1
        for i_, l_ in zip(idx, lab):
            if l_ > 0: key[i_] = f'{key[i_]}#{l_ + 1}'
print('identifier groups split by distance', nsplit)
u = pd.factorize(key)[0]; m = u.max() + 1
# Codes. A cluster keeps the lowest code that its records had in version 1.4.0 and that no other cluster has taken; of two clusters with records of one old code the one with the outline or most of the records keeps it. New clusters of version 1.5.0 get numbers from 12,001 (Belgium), 8,001 (Netherlands) and 42,001 (Germany) and keep them; later ones follow. No code is used again for another bridge: bridge_codes_1.5.0.parquet holds every code given since 1.4.0, and the new codes of a version are added to it before the next one is built.
old = pd.read_parquet(OUT + 'compiled/bridge_codes_1.4.0.parquet'); old = old[old.cluster_id.str[3:5] == cc].set_index('record_id').cluster_id; oc = b.bridge_id.map(old).values; main = ~np.isin(src, ['rws_fis_bridges', 'rws_state_of_infrastructure', 'vr_2021_condition', 'mow_fixed_bridges', 'mow_movable_bridges'])
z = pd.DataFrame(dict(u=u, oc=oc, main=main))[pd.notna(oc)].groupby(['oc', 'u']).main.agg(['sum', 'size']).reset_index().sort_values(['oc', 'sum', 'size', 'u'], ascending=[True, False, False, True]); cid = np.full(m, None, object)
for k, g_ in z.groupby('oc', sort=True).u:
    for x in g_:
        if cid[x] is None: cid[x] = k; break
priv = (pd.Series(src == "wallonia_bdoa").groupby(u).min()).values; new_ = [x for x in range(m) if cid[x] is None]; top = {'BE': 12000, 'NL': 8000, 'DE': 42000}[cc]; assert old.str[6:].astype(int).max() <= top; new_.sort(key=lambda x: priv[x])
o5 = pd.read_parquet(OUT + 'compiled/bridge_codes_1.5.0.parquet'); o5 = o5[o5.cluster_id.str[3:5] == cc].set_index('record_id').cluster_id; c5 = pd.Series(b.bridge_id.map(o5).values).groupby(u).min(); taken = set()
for x in new_:
    if isinstance(c5[x], str) and c5[x] not in taken: cid[x] = c5[x]; taken.add(c5[x])
rest = [x for x in new_ if cid[x] is None]; top = max([top] + o5.str[6:].astype(int).tolist())
for i, x in enumerate(rest): cid[x] = f'BR-{cc}-{top + i + 1:06d}'
o_ = np.argsort(cid.astype(str), kind='stable'); inv = np.empty(m, int); inv[o_] = np.arange(m); u = inv[u]; cid = cid[o_].astype(str); kg0 = pd.Series(b.group_key.astype(object).values); split = kg0.groupby(u).first().map(pd.Series(u).groupby(kg0.values).nunique()).values > 1 if cc == 'DE' else np.zeros(m, bool)
C = np.column_stack([pd.Series(P[:, k]).groupby(u).mean().values for k in (0, 1)])
t_ = pd.DataFrame(dict(old_code=oc, new_code=cid[u], rel=rel, src=src))[pd.notna(oc)]; t_ = t_[t_.old_code != t_.new_code]; live = set(cid); g_ = t_.groupby(['old_code', 'new_code'], sort=True); W_ = {'same structure code': 'same structure code', 'deck or part of the same structure, within 15 m': 'deck or part of the same structure'}
L_ = [(k[0], k[1], ('joined: ' + next((W_[x] for x in v.rel if x in W_), 'records of one bridge')) if k[0] not in live else 'a record moved to the new code, the old code stays with the other records: ' + '; '.join(sorted(set(v.src)))) for k, v in g_]
gone = sorted(set(old) - set(oc[pd.notna(oc)])); L_ += [(k, '', 'the cluster held only piers, abutments or a noise barrier, now in the table structures') for k in gone]
f_ = OUT + 'clusters/bridge_codes_1.4_to_1.5.csv'; os.makedirs(OUT + 'clusters', exist_ok=True); q = pd.DataFrame(L_, columns=['old_code', 'new_code', 'reason']); q.insert(1, 'still_used', np.where(q.old_code.isin(live), 'yes', 'no')); e = pd.read_csv(f_, dtype=str, keep_default_na=False) if os.path.exists(f_) else q[:0]; pd.concat([e[e.old_code.str[3:5] != cc], q])[['old_code', 'new_code', 'reason', 'still_used']].sort_values(['old_code', 'new_code']).to_csv(f_, index=False)
print('records', n, 'bridges', m, 'codes of 1.4.0 not used any more', len(set(old) - live), 'new codes', len(new_), flush=True)
# Groups of neighbouring decks and parts of one structure that are clusters of their own ----------------------------
cp = np.arange(m)
def croot(i):
    while cp[i] != i: cp[i] = cp[cp[i]]; i = cp[i]
    return i
def group(a, z):
    for x, y in zip(a, z): x, y = croot(x), croot(y); cp[max(x, y)] = min(x, y)
if len(ok):
    i, j = tree.query(G, predicate='dwithin', distance=15 if cc == 'NL' else 10); w_ = i < j; i, j = i[w_], j[w_]
    if cc == 'NL': w_ = (cx[ok[i]] != '') & (cx[ok[i]] == cx[ok[j]])
    else:      # Flanders: outlines at most 10 m apart that run in about the same direction (20 degrees) and share one of the first three streets or a road number, or touch end to end (pieces of one outline; an outline that touches the side of a viaduct is another bridge)
        def az(p): q = shapely.get_coordinates(shapely.oriented_envelope(p)); v = q[1] - q[0], q[2] - q[1]; v = v[0] if np.hypot(*v[0]) >= np.hypot(*v[1]) else v[1]; return np.degrees(np.arctan2(v[1], v[0])) % 180
        def lap(p, q):      # overlap of two outlines along the axis of the larger one, as a share of the length of the smaller one
            p, q = (p, q) if p.area >= q.area else (q, p); v = np.radians(az(p)); s, t = (shapely.get_coordinates(k) @ [np.cos(v), np.sin(v)] for k in (p, q)); return max(0, min(s.max(), t.max()) - max(s.min(), t.min())) / max(np.ptp(t), .01)
        A_ = {k: az(G[k]) for k in set(i) | set(j)}; S_ = [set('; '.join(x for x in v if isinstance(x, str)).split('; ')) - {''} for v in zip(b.roads_at_bridge[ok].map(lambda r_: '; '.join(r_.split('; ')[:3]) if isinstance(r_, str) else r_), b.road_numbers[ok])]; w_ = np.array([(bool(S_[x] & S_[y]) or shapely.distance(G[x], G[y]) <= .1 and lap(G[x], G[y]) <= .3) and min(abs(A_[x] - A_[y]), 180 - abs(A_[x] - A_[y])) <= 20 for x, y in zip(i, j)], bool)
    if cc == 'BE': w_ = w_ & ~((cid[u[ok[i]]] == 'BR-BE-000713') & (cid[u[ok[j]]] == 'BR-BE-000714') | (cid[u[ok[i]]] == 'BR-BE-000714') & (cid[u[ok[j]]] == 'BR-BE-000713'))      # left apart: they share a street since the register was completed, but nobody has looked at this group on a drawing, as was done for the 99 others
    group(u[ok[i[w_]]], u[ok[j[w_]]])
if cc == 'DE':
    q = pd.DataFrame(dict(k=b.group_key, u=u))[(src == 'bast_bridges') & b.position_doubtful.isna().values].drop_duplicates().sort_values('u'); q['f'] = q.groupby('k').u.transform('first'); group(q.u, q.f)
if len(of('wallonia_bdoa')): q = pd.DataFrame(dict(k=code, u=u))[src == 'wallonia_bdoa'].sort_values('u'); q['f'] = q.groupby('k').u.transform('first'); group(q.u, q.f)
complex_id = cid[[croot(i) for i in range(m)]]
# Parts of the German file without a place belong to the cluster of their structure number (the one with most parts)
ul = pd.read_parquet(f'{OUT}data/bridges/{cc}.parquet'); ul = ul[ul.lon.isna() & ul.group_key.notna()]; q = pd.DataFrame(dict(k=b.group_key, u=u)).dropna().value_counts().reset_index().drop_duplicates('k').set_index('k').u if cc == 'DE' else pd.Series(dtype=int); ul = ul[ul.group_key.isin(q.index)]
if len(ul): b = pd.concat([b, ul], ignore_index=True); u = np.r_[u, ul.group_key.map(q).values.astype(int)]; rel = np.r_[rel, ['same identifier'] * len(ul)]; dist = np.r_[dist, np.full(len(ul), np.nan)]; print('parts without a place attached by their number', len(ul))
if cc == 'NL':      # outlines joined by a code or as a deck: the distance is that to the nearest other outline of the cluster
    mates = pd.Series(range(len(ok))).groupby(u[ok]).agg(list)
    for k, i in enumerate(ok):
        if rel[i] in ('same structure code', 'deck or part of the same structure, within 15 m'): z_ = [x for x in mates[u[i]] if x != k]; dist[i] = shapely.distance(G[k], G[z_]).min() if z_ else dist[i]
M = [pd.DataFrame(dict(c=u, theme='structure', table='bridges', record_id=b.bridge_id, relation=rel, distance_m=dist))]
def radius(d, idc, table, theme, r, knn=None, mask=None):
    if d is None or not len(d): return None
    if mask is not None: d = d[mask].reset_index(drop=True)
    if not len(d): return None
    t = cKDTree(xy(d))
    if knn:      # places at one point are taken in the order of their code, so that the choice does not depend on the order of the rows
        q, i = t.query(C, k=min(4 * knn, max(2, len(d))), distance_upper_bound=r); a, j = np.nonzero(np.isfinite(q)); z = pd.DataFrame(dict(a=a, i=i[a, j], q=q[a, j])); z['w'], z['k'] = z.q.round(1), d[idc].astype(str).values[z.i]
        z = z.sort_values(['a', 'w', 'k']); z = z[z.groupby('a').cumcount() < knn]; a, i, q = z.a.values, z.i.values, z.q.values
    else:
        h = t.query_ball_point(C, r); a = np.repeat(np.arange(m), [len(v) for v in h]); i = np.fromiter((x for v in h for x in v), dtype='int64', count=len(a)); q = np.hypot(*(C[a] - t.data[i]).T)
    M.append(pd.DataFrame(dict(c=a, theme=theme, table=table, record_id=d[idc].astype(str).values[i], relation=f'within {r} m' + (f', {knn} nearest' if knn else ''), distance_m=q))); return pd.DataFrame(dict(c=a, i=i, d=q)), d

# 2. modelled traffic on the bridge ------------------------------------------------------------------------------
l = pd.read_parquet(f'{OUT}data/links/{cc}.parquet', columns=['link_id', 'osm_category', 'light_per_day', 'heavy_per_day', 'bridge', 'length_m', 'crashes_injury', 'lon', 'lat']); l = l[l.bridge == 'yes'].reset_index(drop=True); l['link_id'] = l.link_id.astype(str)
r = radius(l, 'link_id', 'links', 'modelled traffic', 40); out = pd.DataFrame(index=np.arange(m))
# The box of a long link has its middle far from the bridge. So the lines of the source are read too, and a link whose line passes within 40 m of the centre is added when it runs along the bridge. With an outline: at least half of the link, or of the length of the outline, lies inside the outline (3 m wider).
# Without an outline: the line passes within 20 m and the class of the road fits the class of the road on the bridge and the link is at most ten times as long as the bridge (Germany), or it passes within 10 m where the class is not known. On bridges with an outline these limits were right for about nine of ten links. Only for road bridges
FITS = {'motorway': 'motorway trunk', 'federal road': 'motorway trunk primary secondary', 'state road': 'primary secondary tertiary', 'district road': 'secondary tertiary unclassified', 'municipal road': 'primary secondary tertiary unclassified residential living_street'}
def lines(ids):
    f = pq.ParquetFile(RAW + 'nilu_adt_2026/' + {'BE': 'belgium', 'NL': 'netherlands', 'DE': 'germany'}[cc] + '.parquet'); v = pa.array(ids.astype('int64')); R = {}
    for i in range(f.metadata.num_row_groups): t = f.read_row_group(i, columns=['id', 'geometry']); t = t.filter(pc.is_in(t['id'].cast(pa.int64()), value_set=v)); R.update(zip(t['id'].to_pylist(), t['geometry'].to_pylist()))
    return shapely.transform(shapely.from_wkb([R[int(i)] for i in ids]), lambda c_: np.column_stack(T.transform(c_[:, 0], c_[:, 1])))
def long_side(p): k = shapely.get_coordinates(shapely.oriented_envelope(p)); return max(np.hypot(*(k[1] - k[0])), np.hypot(*(k[2] - k[1])))
q, d = r; g = lines(d.link_id.values); a, i = shapely.STRtree(g).query(shapely.points(C), predicate='dwithin', distance=40); z = pd.DataFrame(dict(c=a, i=i)); z['d'] = shapely.distance(shapely.points(C[a]), g[i]); z = z[~pd.MultiIndex.from_frame(z[['c', 'i']]).isin(pd.MultiIndex.from_frame(q[['c', 'i']]))]
src_ = b.source_id.astype(str).values; road_ = pd.Series((traffic == 'road') & (side == 'bridge') & ~np.isin(kd, ['culvert', 'pipe culvert', 'retaining wall'])).groupby(u[:n]).min(); z = z[z.c.map(road_).values.astype(bool)].reset_index(drop=True); ou = pd.Series(G, dtype=object).groupby(u[ok]).agg(lambda v: shapely.union_all(v.values)) if len(ok) else pd.Series(dtype=object); on_ = b.road_on_class.astype(object).groupby(u).agg(lambda v: ' '.join(FITS.get(x, 'none') for x in v.dropna().unique())).where(lambda v: v.ne('') | ~pd.Series(src_ == 'bast_bridges').groupby(u).max(), 'none'); size_ = pd.to_numeric(b.length_m, errors='coerce').groupby(u).max()
def along(c_, i_, d_):
    if c_ in ou.index: o_ = ou[c_]; return 'line within 40 m, along the outline' if shapely.length(shapely.intersection(g[i_], shapely.buffer(o_, 3))) >= .5 * min(shapely.length(g[i_]), long_side(o_)) else None
    if on_[c_]: return 'line within 20 m, class of the road fits' if d_ <= 20 and shapely.length(g[i_]) <= 10 * size_[c_] and str(d.osm_category[i_]).replace('_link', '') in on_[c_].split() else None
    return 'line within 10 m' if d_ <= 10 else None
z['relation'] = [along(*x) for x in zip(z.c, z.i, z.d)]; z = z[z.relation.notna()].reset_index(drop=True); M.append(pd.DataFrame(dict(c=z.c, theme='modelled traffic', table='links', record_id=d.link_id.values[z.i], relation=z.relation, distance_m=z.d))); print('links added by their line', z.relation.value_counts().to_dict(), 'bridges', z.c.nunique(), 'of these without a link before', int((~z.c.drop_duplicates().isin(q.c)).sum())); r = pd.concat([q, z[['c', 'i', 'd']]], ignore_index=True), d; del g
if r:
    q, d = r; q['t'] = (d.light_per_day + d.heavy_per_day).values[q.i]; out['bridge_links'] = q.groupby('c').size(); out['crashes_injury_on_bridge_links'] = pd.Series(d.crashes_injury.values[q.i]).groupby(q.c.values).sum(); out['crashes_injury_on_bridge_links'] = out.crashes_injury_on_bridge_links.astype('Int32')      # crashes whose nearest road link, within 30 m, is a link on this bridge
    q = q.sort_values(['c', 't', 'd'], ascending=[True, False, True]); g = q.drop_duplicates('c').set_index('c')      # the link with most traffic stands for the road
    for k in ('link_id', 'osm_category', 'light_per_day', 'heavy_per_day'): out['model_' + k] = pd.Series(d[k].astype(object if k in ('link_id', 'osm_category') else 'Int64').values[g.i], index=g.index)
# 3. crashes -----------------------------------------------------------------------------------------------------
k_ = pq.read_schema(f'{OUT}data/crashes/{cc}.parquet').names; c = get('crashes', [k for k in ('crash_id', 'severity', 'lon', 'lat', 'on_bridge', 'location_level', 'place_segment_length_m') if k in k_])
if 'place_segment_length_m' not in c: c['place_segment_length_m'] = np.nan      # files before version 1.5.0
c = c[~c.location_level.astype(str).isin(['street', 'municipality']) & ~(c.place_segment_length_m > 200).fillna(False).astype(bool)].reset_index(drop=True)      # left out: crashes placed only on a street or a municipality, and those on the middle of a segment longer than 200 m, which can have happened more than 100 m from there
r = radius(c, 'crash_id', 'crashes', 'crash', 100)
if r:
    q, d = r; s = d.severity.astype(str).values[q.i]; q['inj'] = s != 'damage only'; q['fat'] = s == 'fatal'; q['dam'] = s == 'damage only'
    g = q.groupby('c').agg(crashes_injury_100m=('inj', 'sum'), crashes_fatal_100m=('fat', 'sum'), crashes_damage_only_100m=('dam', 'sum'))
    if cc == 'NL': q['ob'] = (d.on_bridge == 1).values[q.i]; g['crashes_marked_on_bridge'] = q.groupby('c').ob.sum()
    out = out.join(g)
    for k in g: out[k] = out[k].fillna(0).astype('int32')
    if cc != 'NL': out['crashes_damage_only_100m'] = pd.array([pd.NA] * len(out), dtype='Int32')      # the sources of Belgium and Germany hold no crashes with damage only
# Number of years that the crash fields add up. Germany: by state, because the states joined the file in different years
if cc == 'DE': y_ = pd.read_parquet(f'{OUT}data/crashes/DE.parquet', columns=['municipality_code', 'year']); y_ = y_.year.groupby(y_.municipality_code.astype(str).str[:2]).nunique(); STATE = dict(zip('DEF DE6 DE9 DE5 DEA DE7 DEB DE1 DE2 DEC DE3 DE4 DE8 DED DEE DEG'.split(), [f'{i:02d}' for i in range(1, 17)])); crash_years = lambda n3: n3.astype(object).map(lambda v: y_.get(STATE.get(str(v)[:3])))
else: y_ = pd.read_parquet(f'{OUT}data/crashes/{cc}.parquet', columns=['year']).year.nunique(); crash_years = lambda n3: pd.Series(y_, n3.index)
del c, r
# 4. counting places ---------------------------------------------------------------------------------------------
s = in_network(get('count_sites')).reset_index(drop=True); va = pd.read_parquet(f'{OUT}data/counts/{cc}.parquet'); va = va[~va.value_plausible.astype(object).isin(['no', 'doubtful'])] if 'value_plausible' in va else va
v = last_volume(cc); r = radius(s[s.site_id.isin(v.index)].reset_index(drop=True), 'site_id', 'count_sites', 'traffic count', 1000, knn=3)      # places with a volume per day in traffic_per_year
if r:
    q, d = r; q['site'] = d.site_id.astype(str).values[q.i]; q['w'] = q.d.round(1); q = q.sort_values(['c', 'w', 'site']).drop_duplicates('c').set_index('c')
    out['nearest_count_site'] = q.site; out['nearest_count_m'] = q.d.round(0)
    for k_, f_ in (('vehicles_per_day', 'vehicles_per_day'), ('year', 'year'), ('directions', 'directions'), ('road', 'road'), ('heavy_per_day', 'heavy_per_day'), ('vehicles_per_day_both', 'vehicles_per_day_both')): out['nearest_count_' + k_] = q.site.map(v[f_])
    out['nearest_count_year'] = out.nearest_count_year.astype('Int16')
vs = va[va.quantity.isin(['motor vehicles in 1 hour', 'motor vehicles in 12 hours'])].sort_values(['site_id', 'year']).drop_duplicates('site_id', keep='last').set_index('site_id')      # counts of one hour or one day, mostly on municipal streets
r = radius(s[s.site_id.isin(vs.index)].reset_index(drop=True), 'site_id', 'count_sites', 'short traffic count', 300, knn=3)
if r:
    q, d = r; q['site'] = d.site_id.values[q.i]; q['y'] = q.site.map(vs.year).values; q = q.sort_values(['c', 'd', 'y'], ascending=[True, True, False]).drop_duplicates('c').set_index('c')
    out['nearest_short_count_site'] = q.site; out['nearest_short_count_m'] = q.d.round(0); out['nearest_short_count_value'] = q.site.map(vs.value).round(0); out['nearest_short_count_quantity'] = q.site.map(vs.quantity.astype(str)); out['nearest_short_count_year'] = q.site.map(vs.year).astype('Int16')
# 5. signs, dangerous points, measures, surface ------------------------------------------------------------------
sg_ = get('limit_signs')
if sg_ is not None: sg_['road_name'] = [label(a, cc) or (b_ if isinstance(b_, str) else None) for a, b_ in zip(sg_.road.astype(object), sg_.street.astype(object))]      # the number of the road, or the street where it has none
r = radius(sg_, 'sign_id', 'limit_signs', 'restriction', 100)
if r:
    q, d = r; q['lim'], q['v'], q['ok'] = d.limit.values[q.i], d.value.values[q.i], d.value_plausible.values[q.i] == 'yes'; q['key'] = d.sign_id.astype(str).values[q.i]
    for n_, k_, f_ in (('total mass', 'mass_limit_sign', 'mass_limit_sign_t'), ('height', 'height_limit_sign', 'height_limit_sign_m')):      # the lowest plausible value within 100 m, and of two signs with that value the nearer one
        z = q[(q.lim == n_) & q.ok].sort_values(['c', 'v', 'd', 'key']).drop_duplicates('c').set_index('c'); out[f_] = z.v; out[k_ + '_distance_m'] = z.d.round(0); at_ = d.iloc[z.i.values]; out[k_ + '_road'] = pd.Series(at_.road_name.values, z.index); out[k_ + '_manager'] = pd.Series(at_.manager.astype(object).values, z.index)
radius(get('dangerous_points'), 'point_id', 'dangerous_points', 'hazard list', 200); radius(get('safety_measures'), 'measure_id', 'safety_measures', 'safety measure', 200)
sf = get('pavement_surface'); sf = sf[sf.road_part.isna() | sf.road_part.isin(['carriageway', 'junction', 'roundabout', 'slip road'])].reset_index(drop=True) if sf is not None and 'road_part' in sf else sf      # a cycle path or a verge does not stand for the road on the bridge
r = radius(sf, 'surface_id', 'pavement_surface', 'pavement', 30)
if r:
    q, d = r; q['s'] = d.surface.values[q.i]; q['y'] = pd.to_numeric(d.laid.str[:4], errors='coerce').values[q.i]; q['o'] = (d.on_structure == 'yes').values[q.i] if 'on_structure' in d else False
    g = q.sort_values(['c', 'o', 'd'], ascending=[True, False, True]).drop_duplicates('c').set_index('c'); out['surface'] = g.s; out['surface_laid'] = g.y.astype('Int16')
# 6. works -------------------------------------------------------------------------------------------------------
w = pd.read_parquet(f'{OUT}data/works/{cc}.parquet', columns=['work_id', 'kind', 'closure', 'structure_key', 'site_key', 'start', 'end', 'source_id', 'lon', 'lat', 'wkt', 'action', 'description', 'status']); w = w[w.lon.notna() & (w.kind.ne('road equipment and roadside') | w.closure.eq('full carriageway'))].reset_index(drop=True)
struct = w.kind.str.contains('structure').values; W = []
centres = shapely.points(C); ct = shapely.STRtree(centres)
for at in range(0, len(w), 20000):      # in parts, because the lines of all works need much memory
    v = w.iloc[at:at + 20000]; has = v.wkt.notna().values; geo = np.array([None] * len(v), object); geo[has] = shapely.from_wkt(v.wkt[has].values); geo[~has] = shapely.points(v.lon[~has].astype(float), v.lat[~has].astype(float))
    geo = shapely.transform(geo, lambda c_: np.column_stack(T.transform(c_[:, 0], c_[:, 1]))); L = shapely.length(geo); st_ = struct[at:at + 20000]
    for name, sel, r_ in (('works on a structure', st_ & ((L <= 1500) | (v.kind.values == 'structure')), 60), ('other works at the bridge', ~st_ & (L <= 5000), 40)):
        k = np.flatnonzero(sel)
        if len(k): i, a = ct.query(geo[k], predicate='dwithin', distance=r_); W.append(pd.DataFrame(dict(c=a, theme='works', table='works', record_id=v.work_id.values[k[i]], relation=f'{name}, within {r_} m', distance_m=shapely.distance(centres[a], geo[k[i]]), i=at + k[i])))
norm = lambda s: re.sub(r'\W', '', str(s)).lstrip('0')                                          # exact identifiers, stronger than distance
if cc == 'BE':
    lut = {**{str(i_): c_ for i_, c_ in zip(b.bridge_id, u)}, **{'BE-S' + str(i_): c_ for i_, c_ in zip(b.source_key[b.source_id == 'wallonia_bdoa'], u[b.source_id == 'wallonia_bdoa'])}}
    h = [(lut[x], i_) for i_, sk in enumerate(w.structure_key) if isinstance(sk, str) for x in {sk, 'BE-S' + sk.strip()} if x in lut]
    if h: h = np.array(h); W.append(pd.DataFrame(dict(c=h[:, 0], theme='works', table='works', record_id=w.work_id.values[h[:, 1]], relation='same identifier', distance_m=0.0, i=h[:, 1])))
if W:
    q = pd.concat(W, ignore_index=True).sort_values(['c', 'i', 'distance_m']).drop_duplicates(['c', 'i']); M.append(q.drop(columns='i'))
    q['st'] = q.relation.str.startswith(('works on', 'same')); q['cl'] = w.closure.eq('full carriageway').values[q.i]; q['insp'] = inspection(w).values[q.i]; q['s'] = w.start.astype(str).str[:10].values[q.i]
    g = q.groupby('c').agg(works=('i', 'size'), works_on_structure=('st', 'sum'), works_full_closure=('cl', 'sum')); z = q[q.st & (q.s <= '2026-12-22')].assign(status=lambda d_: w.status.astype(object).values[d_.i], rank=lambda d_: d_.status.eq('executed') * -1).sort_values(['c', 's', 'rank'], ascending=[True, False, True], kind='stable'); a = z[~z.insp].drop_duplicates('c').set_index('c'); g['last_works_on_structure'], g['last_works_status'] = a.s, a.status      # works that change the structure: no inspection, measurement or cleaning
    g['works_inspection'] = q[q.st & q.insp].groupby('c').size(); g['last_inspection_works'] = z[z.insp].groupby('c').s.max(); out = out.join(g)
    for k in ('works', 'works_on_structure', 'works_full_closure', 'works_inspection'): out[k] = out[k].fillna(0).astype('int32')
    d = get('detours')
    if d is not None:
        d = d[d.site_key.notna()]; q['site'] = w.site_key.values[q.i]; z = q[q.st][['c', 'site']].drop_duplicates().merge(d[['site_key', 'detour_id']], left_on='site', right_on='site_key'); M.append(pd.DataFrame(dict(c=z.c, theme='detour', table='detours', record_id=z.detour_id, relation='same works site', distance_m=np.nan))); out['detour_lines'] = z.groupby('c').size()
# 7. one row per bridge ------------------------------------------------------------------------------------------
mem = pd.concat(M, ignore_index=True); order = {'grb_knw': 5, 'rws_kerngis_structures': 4, 'rws_fis_bridges': 3}; LI = {v: i for i, v in enumerate(['I', 'II', 'III', 'IV', 'V'])}
bs = b.assign(c=u, o=b.source_id.map(order).fillna(1)).sort_values(['c', 'o'], kind='stable')
own = {}      # the list that each value comes from
def best(k, d=None): q = d if d is not None else bs[bs[k].notna()].drop_duplicates('c').set_index('c'); own[k] = q.source_id.astype(str); return q[k]
head = pd.DataFrame(dict(cluster_id=cid, country=cc)); 
for k in ('nuts3', 'municipality', 'name', 'structure_kind', 'carries', 'crosses', 'roads_at_bridge', 'road_numbers', 'owner', 'design', 'material', 'year_built', 'length_m', 'width_m', 'load_index', 'service_state', 'restriction', 'strengthening', 'increased_inspection', 'deferred_works', 'planned_works', 'last_inspection'): head[k] = best(k)
if cc == 'DE':      # several parts: size, year, type, material and state of service are those of the longest part, not of the first one
    bl = bs.assign(ln=-pd.to_numeric(bs.length_m, errors='coerce').fillna(0) * (bs.source_id.astype(str) == 'bast_bridges')).sort_values(['c', 'ln'], kind='stable'); lp = bl.drop_duplicates('c').set_index('c')
    for k in ('length_m', 'width_m', 'year_built', 'design', 'material', 'service_state'): head[k] = lp[k].where(lp[k].notna(), head[k]); own[k] = lp.source_id.astype(str).where(lp[k].notna(), own[k])
head['last_inspection'] = bs[bs.last_inspection.notna()].groupby('c').last_inspection.max()      # the newest inspection among the parts
w_ = bs[bs.condition_value.notna()].sort_values(['c', 'condition_value'], ascending=[True, False]).drop_duplicates('c').set_index('c')          # several parts: the worst mark
for k in ('condition_value', 'condition_text', 'condition_scale'): head[k] = best(k, w_)
GENERAL = ['bridge over a waterway', 'movable bridge over a waterway', 'bridge at a road', 'bridge (kind not given)']; NOBRIDGE = ['tunnel', 'underpass', 'canal bridge', 'wildlife crossing', 'culvert', 'retaining wall', 'other structure', 'noise barrier']
k_ = bs[bs.structure_kind.notna()].assign(z=lambda d: d.structure_kind.eq('noise barrier')).sort_values(['c', 'z'], kind='stable').drop_duplicates('c').set_index('c')      # a noise barrier beside a bridge does not name the bridge
sp = bs[bs.structure_kind.notna() & ~bs.structure_kind.isin(GENERAL + NOBRIDGE)].drop_duplicates('c').set_index('c'); g_ = k_.index[k_.structure_kind.isin(GENERAL)].intersection(sp.index); k_ = pd.concat([k_.drop(g_), sp.loc[g_]]).sort_index(); head['structure_kind'] = best('structure_kind', k_); head['structure_kind'] = head.structure_kind.fillna('bridge (kind not given)')      # a list that names the traffic says more than the waterway register or the reference map
STEP = ['recalculation not planned yet', 'recalculation planned', 'recalculation ordered', 'recalculated, strengthening not planned yet', 'recalculated, strengthening planned', 'strengthening planned without recalculation']; known = set(bs.strengthening.dropna().astype(str)); print('states of strengthening', sorted(known))
if cc == 'DE': assert set(STEP) <= known; head['strengthening'] = best('strengthening', bs[bs.strengthening.notna()].assign(z=lambda d: d.strengthening.astype(str).map({v: i for i, v in enumerate(STEP)}).fillna(9)).sort_values(['c', 'z'], kind='stable').drop_duplicates('c').set_index('c'))      # the least advanced state among the parts
head['load_index'] = bs[bs.load_index.notna()].assign(i=lambda d: d.load_index.astype(object).map(LI)).sort_values(['c', 'i'], ascending=[True, False]).drop_duplicates('c').set_index('c').load_index      # the worst part, as for the mark
head['parts'] = pd.Series(u).value_counts().sort_index().values
GRP = {'culvert': 'culvert', 'retaining wall': 'retaining wall', 'tunnel': 'tunnel or underpass', 'underpass': 'tunnel or underpass', 'wildlife crossing': 'wildlife crossing', 'other structure': 'other structure', 'noise barrier': 'other structure'}
head.insert(2, 'structure_group', head.structure_kind.map(GRP).fillna('bridge').values); k0 = pd.Series(b.structure_code.astype(object).values).groupby(u).agg(lambda v: '; '.join(sorted(set(v.dropna()))) or None); head['structure_number'] = k0.values; head['parts_elsewhere'] = np.where(split, 'yes', None)
head['lon'], head['lat'] = to_wgs(C[:, 0], C[:, 1], CRS); head = head.join(out); head['complex_id'] = complex_id
# Fields of version 1.8.0. They stand behind the older ones
if cc == 'BE': z = bs[bs.municipality.notna()].assign(z=lambda d: d.source_id.astype(str).eq('rws_fis_bridges')).sort_values(['c', 'z'], kind='stable').drop_duplicates('c').set_index('c'); head['municipality'] = best('municipality', z)      # the register point can lie on the other bank
any_yes = lambda k: bs[bs[k].eq('yes')].groupby('c').size().gt(0).map({True: 'yes'}); every = lambda k: bs[bs[k].notna()].groupby('c')[k].agg(lambda v: '; '.join(sorted(set(v.astype(str)))))
water = bs[bs.source_id.astype(str).isin(['rws_fis_bridges', 'mow_movable_bridges'])].c.unique(); head['over_waterway'] = np.where(head.index.isin(water), 'yes', None)
head['movable'] = any_yes('movable'); head['movable'] = head.movable.where(head.movable.notna(), pd.Series('no', bs[bs.movable.notna()].c.unique())); head['area_m2'] = bs[bs.area_m2.notna()].groupby('c').area_m2.sum()
for k in ('place', 'manager', 'manager_code', 'file_office', 'description', 'road_manager', 'road_class', 'road_types_at_bridge', 'road_on_class', 'road_under_class', 'crosses_from_name', 'district', 'maintenance_depot'): head[k] = best(k)
for k in ('type_class', 'superstructure_material', 'spans', 'mean_span_m', 'year_substructure', 'federal_road_position', 'federal_road_kind', 'network_section', 'station_m'): head[k] = lp[k] if cc == 'DE' else None      # as for the length: those of the longest part
head['priority_network'], head['on_bast_list'], head['position_doubtful'], head['load_index_source'], head['runs_beside'] = any_yes('priority_network'), any_yes('on_bast_list'), any_yes('position_doubtful'), every('load_index_source'), every('runs_beside')
z = bs[bs.owner.notna() | bs.owner_code.notna()].drop_duplicates('c').set_index('c'); head['owner'], head['owner_code'] = z.owner, z.owner_code      # name and code of one record
z = bs[bs.doubt.notna()].drop_duplicates('c').set_index('c').doubt; head['doubt'] = z.where(z.ne('outline under 10 m2') | (head.area_m2.reindex(z.index) < 10))
head['crash_years'] = pd.to_numeric(crash_years(head.nuts3)).astype('Int8'); head['road_km'] = None
if cc == 'BE':      # the nearest kilometre post of each road number at the bridge, within 150 m; posts of ramps only where the road has no other, because a ramp has a scale of its own
    rp = get('reference_points'); rp = rp[(rp.source_id.astype(str) == 'awv_reference_points') & (rp.km < 300)]; rp = rp[(rp.road.str[5:7] == '00') | ~rp.road.str[:5].isin(set(rp.road.str[:5][rp.road.str[5:7] == '00']))]; X = xy(rp); RP = {k: (cKDTree(X[v]), rp.km.values[v]) for k, v in rp.groupby(rp.road.str[:5].values).indices.items()}
    def km(v, p):
        L_ = [(k, *RP[k][0].query(p)) for k in (v.split('; ') if isinstance(v, str) else []) if k in RP]; return '; '.join(f'{k} {RP[k][1][i_]:.1f}' for k, d_, i_ in L_ if d_ <= 150) or None
    head['road_km'] = [km(v, p) for v, p in zip(head.road_numbers, C)]
two = bs.groupby('c').source_id.nunique(); two = two.index[two > 1]; v_ = pd.DataFrame(own).reindex(two)[[k for k in own if k not in ('nuts3', 'condition_text', 'condition_scale', 'owner_code', 'manager_code')]].stack().dropna().rename('s').rename_axis(['c', 'k']).reset_index(); v_ = v_.groupby(['c', 's']).k.agg(', '.join).reset_index(); head['value_sources'] = (v_.s + ': ' + v_.k).groupby(v_.c).agg('; '.join)
# The order of the fields is the same in every country: first those of 1.7.0, also where a country has no value, then the new ones
OLD = 'cluster_id country structure_group nuts3 municipality name structure_kind carries crosses roads_at_bridge road_numbers owner design material year_built length_m width_m load_index service_state restriction strengthening increased_inspection deferred_works planned_works last_inspection condition_value condition_text condition_scale parts structure_number parts_elsewhere lon lat bridge_links crashes_injury_on_bridge_links model_link_id model_osm_category model_light_per_day model_heavy_per_day crashes_injury_100m crashes_fatal_100m crashes_damage_only_100m nearest_count_site nearest_count_m nearest_count_vehicles_per_day nearest_count_year nearest_count_directions nearest_short_count_site nearest_short_count_m nearest_short_count_value nearest_short_count_quantity nearest_short_count_year mass_limit_sign_t height_limit_sign_m surface surface_laid works works_on_structure works_full_closure last_works_on_structure detour_lines sources n_sources themes n_themes n_records crashes_marked_on_bridge complex_id'.split()
src = mem.merge(pd.concat([b[['bridge_id', 'source_id']].rename(columns={'bridge_id': 'record_id'})]), on='record_id', how='left')
SRC = {'links': 'nilu_adt', 'crashes': {'BE': 'statbel_crashes', 'NL': 'bron', 'DE': 'unfallatlas'}[cc], 'dangerous_points': 'mow_dangerous_points', 'safety_measures': 'awv_small_measures', 'detours': 'awv_local_detours', 'limit_signs': {'BE': 'awv_signs', 'NL': 'ndw_signs', 'DE': ''}[cc], 'pavement_surface': {'BE': 'awv_surface_layer_2019', 'NL': 'rws_surface_layer', 'DE': ''}[cc]}
src['source_id'] = src.source_id.where(src.source_id.notna(), src.table.map(SRC)); k = src.table == 'works'; src.loc[k, 'source_id'] = src.record_id[k].map(w.set_index('work_id').source_id); k = src.table == 'count_sites'; src.loc[k, 'source_id'] = src.record_id[k].map(s.set_index('site_id').source_id)
for t_, i_ in (('limit_signs', 'sign_id'), ('dangerous_points', 'point_id'), ('pavement_surface', 'surface_id'), ('detours', 'detour_id'), ('safety_measures', 'measure_id')):      # tables with more than one source: the source of the record itself
    k = src.table == t_
    if k.any(): d = pd.read_parquet(f'{OUT}data/{t_}/{cc}.parquet', columns=[i_, 'source_id']); src.loc[k, 'source_id'] = src.record_id[k].map(d.drop_duplicates(i_).set_index(i_).source_id.astype(str)).values
sg = src[['c', 'source_id']].drop_duplicates(); head['sources'] = sg.sort_values(['c', 'source_id']).groupby('c').source_id.agg('; '.join); head['n_sources'] = sg.groupby('c').size(); tg = mem[['c', 'theme']].drop_duplicates(); head['themes'] = tg.sort_values(['c', 'theme']).groupby('c').theme.agg('; '.join); head['n_themes'] = tg.groupby('c').size(); head['n_records'] = mem.groupby('c').size()
os.makedirs(OUT + 'clusters', exist_ok=True); head = head.reindex(columns=OLD + [k for k in head if k not in OLD]); head.to_parquet(f'{OUT}clusters/bridges_{cc}.parquet', index=False, compression='zstd')
mem.insert(0, 'cluster_id', cid[mem.c.values]); mem['distance_m'] = mem.distance_m.round(1); mem = mem.drop(columns='c').sort_values(['cluster_id', 'theme', 'distance_m']); 
for k in ('theme', 'table', 'relation'): mem[k] = mem[k].astype('category')
pq.write_table(pa.Table.from_pandas(mem, preserve_index=False), f'{OUT}clusters/bridge_members_{cc}.parquet', compression='zstd', row_group_size=100000)
print(cc, 'clusters', len(head), 'members', len(mem)); print(mem.theme.value_counts().to_dict()); print('sources per bridge', head.n_sources.describe().round(1).to_dict()); print('themes per bridge', head.n_themes.value_counts().sort_index().to_dict())
print(head[head.n_sources == head.n_sources.max()].head(3)[['cluster_id', 'name', 'municipality', 'sources']].to_string())
