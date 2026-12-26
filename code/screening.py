"""Finds yearly traffic volumes that differ from the years beside them. Nothing is changed or deleted: the result is four fields of the table traffic_per_year.

jump_ratio   the volume divided by what the years beside it lead to expect
jump_check   no jump, one method (a rule), or two methods (the rule and an isolation forest)
jump_nearby  whether one of the three nearest counting places on the same road has the same change in the same years
jump_years   2: compared with a year before and a year after; 1: the first or last volume of the place, compared with one year

METHODS.md explains the choice, methods/test_error_detection.py measures it. The functions here are used by both.
"""
import os, numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest
LIMIT = np.log(1.25)      # a jump: a factor of 1.25 or more above both, or below both, of the years beside it (25% above or 20% below)
SHARE = 0.01              # share of the rows that the isolation forest flags
YEARS, LOWEST = 5, 100    # a place needs five years, and a volume of more than 100 vehicles per day
NEAR_KM, NEAR_N = 5, 3    # places on the same road that are compared: at most 5 km away, the nearest three that are not the opposite direction, the same counter or within 50 m
FIELDS = ['site_id', 'country', 'source_id', 'year', 'vehicles_per_day', 'opposite_site_id', 'same_counter_as', 'value_plausible', 'road', 'directions', 'lon', 'lat']


def load(base):
    d = pd.concat([pd.read_parquet(os.path.join(base, 'data', 'traffic_per_year', c + '.parquet'), columns=FIELDS) for c in ('BE', 'NL', 'DE')], ignore_index=True)
    return select(d)


def select(d):
    """rows that can be judged: a plausible volume of more than 100 vehicles per day at a place with at least five such years"""
    d = d[d.vehicles_per_day.gt(LOWEST) & ~d.value_plausible.astype(object).isin(['no', 'doubtful'])].copy(); d['source_id'] = d.source_id.astype(str)
    return d[d.groupby('site_id').year.transform('size') >= YEARS].sort_values(['site_id', 'year'], kind='stable').reset_index(drop=True)


def features(d, v):
    """each volume against its own place (r), the years beside it (prev, next), the other direction (opp) and the spread of the place (z), as natural logarithms"""
    x = pd.DataFrame(dict(site=d.site_id.values, year=d.year.values, src=d.source_id.values, l=np.log(v)))
    x['site_med'] = x.groupby('site').l.transform('median'); x['r'] = x.l - x.site_med
    x['r'] -= x.groupby(['src', 'year']).r.transform('median')      # without the change that all places of the source share in that year
    g = x.groupby('site').r; x['prev'] = x.r - g.shift(1); x['next'] = x.r - g.shift(-1)
    key = pd.Series(x.l.values, index=pd.MultiIndex.from_arrays([x.site, x.year])); o = pd.MultiIndex.from_arrays([d.opposite_site_id.astype(object).where(d.opposite_site_id.notna(), ''), d.year]); x['opp'] = x.l.values - key.reindex(o).values
    x['raw'] = np.exp(x.l - x.site_med); mad = (x.r - g.transform('median')).abs().groupby(x.site).transform('median'); x['z'] = 0.6745 * (x.r - g.transform('median')) / np.maximum(mad, 0.02)
    a, b = x.prev.fillna(x['next']), x['next'].fillna(x.prev); same = np.sign(a) == np.sign(b)
    x['size'] = np.where(same, np.minimum(a.abs(), b.abs()), 0) * np.sign(a); x['mean_step'] = (a + b) / 2; x['beside'] = x.prev.notna().astype(int) + x['next'].notna().astype(int); return x


def jump(x): return x['size'].abs().values > LIMIT


def matrix(x): return np.c_[x.r, x.prev.fillna(0), x['next'].fillna(0), x.opp.fillna(0), x.z.clip(-50, 50)]


def forest(x, seed=0):
    """score of an isolation forest: the higher, the easier a row is separated from the others"""
    F = matrix(x); return -IsolationForest(n_estimators=200, random_state=seed, n_jobs=-1).fit(F).score_samples(F)


def top(score, share=SHARE): return score >= np.quantile(score, 1 - share)


def places_nearby(d):
    """pairs of counting places of one source on one road, with the same directions, at most 5 km apart; the opposite direction and other names of the same counter are left out"""
    from scipy.spatial import cKDTree
    s = d.drop_duplicates('site_id'); s = s[s.road.notna() & s.lon.notna()].reset_index(drop=True); R = 6371.0088; a, b = np.radians(s.lon.values.astype(float)), np.radians(s.lat.values.astype(float)); P = np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)] * R; out = []
    for _, i in s.groupby(['source_id', 'road', s.directions.astype(str)], observed=True).groups.items():
        i = np.asarray(i)
        if len(i) < 2: continue
        q, j = cKDTree(P[i]).query(P[i], k=min(40, len(i)), distance_upper_bound=NEAR_KM); m = np.isfinite(q) & (j != np.arange(len(i))[:, None]); u = np.nonzero(m)[0]; out.append(pd.DataFrame(dict(a=i[u], b=i[j[m]], km=q[m])))
    p = pd.concat(out, ignore_index=True); f = lambda c: s[c].astype(object).where(s[c].notna(), '').values; opp, sam, sid = f('opposite_site_id'), f('same_counter_as'), s.site_id.astype(object).values; A, B = p.a.values, p.b.values
    p = p[(opp[A] != sid[B]) & (opp[B] != sid[A]) & (sam[A] != sid[B]) & (sam[B] != sid[A]) & (p.km.values > 0.05)]; p = p.sort_values(['a', 'km', 'b'], kind='stable'); p = p[p.groupby('a').cumcount() < NEAR_N]
    return pd.DataFrame(dict(site=sid[p.a.values], near=sid[p.b.values], km=p.km.values))


def nearby(x, pairs):
    """1: a place nearby has a change of the same sign and at least half the size in the same years; 0: it has these years and not this change; missing: no place nearby has them"""
    k = pd.MultiIndex.from_arrays([x.site, x.year]); g = x.groupby('site').year; py, ny = g.shift(1), g.shift(-1); S = pd.DataFrame(dict(prev=x.prev.values, nxt=x['next'].values, py=py.values, ny=ny.values), index=k)
    q = pd.DataFrame(dict(i=np.arange(len(x)), site=x.site.values, year=x.year.values, size=x['size'].values, prev=x.prev.values, nxt=x['next'].values, py=py.values, ny=ny.values)); q = q[np.abs(q['size']) > LIMIT].merge(pairs, on='site')
    o = S.reindex(pd.MultiIndex.from_arrays([q.near, q.year])).reset_index(drop=True); q = q.reset_index(drop=True); ok = np.ones(len(q), bool); hit = np.ones(len(q), bool)
    for c, y in (('prev', 'py'), ('nxt', 'ny')):
        has = q[c].notna(); ok &= ~has | (o[c].notna() & (o[y] == q[y])); hit &= ~has | ((np.sign(o[c]) == np.sign(q[c])) & (o[c].abs() >= q[c].abs() / 2))
    r = np.full(len(x), np.nan); q['hit'] = np.where(ok, hit & ok, np.nan); m = q.groupby('i').hit.max(); r[m.index.values] = m.values; return r
