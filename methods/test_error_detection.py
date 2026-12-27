"""Test 1 of METHODS.md: ways to find a wrong yearly traffic volume.

    python methods/test_error_detection.py            # writes result_error_detection.csv, result_error_share.csv, result_error_limits.csv and result_error_years.csv
    python methods/test_error_detection.py --years    # only the last one

Known errors are put into the yearly volumes of the counting places of the three countries, because the true errors of a source are not known.
Every way sees the same table and does not see which rows were changed. The limits are fixed before the test and are not fitted to it.
The extended isolation forest needs the package isotree and is left out when it is not installed.
"""
import os, sys, numpy as np, pandas as pd
from sklearn.metrics import average_precision_score
from sklearn.neighbors import NearestNeighbors
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.environ.get('BASE') or os.path.join(HERE, '..'); RUNS = int(os.environ.get('RUNS', 20)); sys.path.insert(0, os.path.join(HERE, '..', 'code'))
import screening as S
try: import isotree
except ImportError: isotree = None
KINDS = ['one direction in place of two (half)', 'both directions in place of one (double)', 'factor of ten', 'two digits changed places', 'value of another place']


def inject(d, rng, share):
    v = d.vehicles_per_day.values.astype(float).copy(); n = len(v); e = rng.choice(n, int(round(share * n)), replace=False); kind = np.full(n, -1); kind[e] = np.arange(len(e)) % len(KINDS); u = rng.random(n) < .5
    v[kind == 0] /= 2; v[kind == 1] *= 2; m = kind == 2; v[m] = np.where(u[m], v[m] * 10, v[m] / 10)
    for i in np.flatnonzero(kind == 3):      # two neighbouring digits that differ, the first of them among the first two digits
        s = str(int(round(v[i]))); c = [k for k in range(min(2, len(s) - 1)) if s[k] != s[k + 1] and not (k == 0 and s[1] == '0')]
        if not c: kind[i] = -1; continue
        k = c[int(rng.integers(len(c)))]; v[i] = float(s[:k] + s[k + 1] + s[k] + s[k + 2:])
    src = d.source_id.values; group = {q: np.flatnonzero(src == q) for q in np.unique(src)}
    for i in np.flatnonzero(kind == 4): v[i] = d.vehicles_per_day.values[rng.choice(group[src[i]])]
    kind[(kind >= 0) & (np.abs(np.log(v / d.vehicles_per_day.values)) < np.log(1.1))] = -1      # a change of less than 10% is no error that a user would notice
    return np.where(kind >= 0, v, d.vehicles_per_day.values), kind


def inject_years(d, rng, share, years):
    """errors that last: one factor (half, double, ten times more or less) on a run of neighbouring volumes of one place. The rows changed are the same share of all rows for every length of the run"""
    v = d.vehicles_per_day.values.astype(float).copy(); n = len(v); kind = np.full(n, -1); site = d.site_id.values; t = 0
    for i in rng.permutation(n - years + 1):      # the rows are in order of place and year
        if t >= round(share * n): break
        j = slice(i, i + years)
        if site[i] != site[i + years - 1] or (kind[j] >= 0).any(): continue
        k = int(rng.integers(3)); f = (.5, 2, 10 if rng.random() < .5 else .1)[k]; v[j] *= f; kind[j] = k; t += years
    return v, kind


def lasting(d, pairs):
    t = []
    for years in (1, 2, 3, 5):
        for s in range(max(RUNS // 4, 1)):
            v, kind = inject_years(d, np.random.default_rng(2000 + s), S.SHARE, years); x = S.features(d, v); W, _ = ways(x, s, pairs, every=False); t += [dict(years_of_an_error=years, run=s, method=w, **score(p, kind >= 0)) for w, p in W.items()]
    t = pd.DataFrame(t); t.round(5).to_csv(os.path.join(HERE, 'result_error_years.csv'), index=False); print(t.groupby(['years_of_an_error', 'method'], sort=False)[['precision', 'recall', 'f1']].mean().round(3).to_string())


def plausible(x):
    """the rules of the field value_plausible: more than twice above or below the years before and after, which agree within 20%; or more than three times above or below the median of the place and not within 20% of a year beside it. The first and the last year are not judged"""
    far = lambda a, b, f: np.abs(a - b) > np.log(f); g = x.groupby('site').l; p, q = g.shift(1), g.shift(-1); return ((far(x.l, p, 2) & far(x.l, q, 2) & (np.sign(x.l - p) == np.sign(x.l - q)) & ~far(p, q, 1.2)) | (far(x.l, x.site_med, 3) & far(x.l, p, 1.2) & far(x.l, q, 1.2) & (np.sign(x.l - p) == np.sign(x.l - q)))).values


def ways(x, seed, pairs=None, every=True):
    """what each way flags (W) and, where it has one, its score for each row (P)"""
    f = S.forest(x, seed); a = S.jump(x); W = {}; P = {}
    if every:
        W['rules of the field value_plausible'] = plausible(x)
        W['robust statistics (modified z-score)'] = ((x.z.abs() > 3.5) & (x.r.abs() > S.LIMIT)).values; P['robust statistics (modified z-score)'] = x.z.abs().values
    W['rule on the years beside it'] = a; P['rule on the years beside it'] = x['size'].abs().values
    if every:
        F = S.matrix(x); F = F / np.array([np.subtract(*np.quantile(c[c != 0], [.75, .25])) for c in F.T]); k = NearestNeighbors(n_neighbors=21, n_jobs=-1).fit(F).kneighbors(F)[0][:, 1:].mean(1); W['k nearest neighbours'] = S.top(k); P['k nearest neighbours'] = k
        if isotree is not None: e = isotree.IsolationForest(ndim=2, ntrees=200, sample_size=256, max_depth=8, missing_action='fail', random_seed=seed + 1, nthreads=-1).fit(S.matrix(x)).predict(S.matrix(x)); W['extended isolation forest'] = S.top(e); P['extended isolation forest'] = e
    W['isolation forest'] = S.top(f); P['isolation forest'] = f; W['rule and isolation forest agree'] = a & S.top(f)
    if pairs is not None: W['the two agree, and no place nearby has the same change'] = a & S.top(f) & (S.nearby(x, pairs) != 1)
    return W, P


def score(p, bad):
    tp = int((p & bad).sum()); r = dict(errors=int(bad.sum()), flagged=int(p.sum()), precision=tp / max(p.sum(), 1), recall=tp / bad.sum(), false_per_1000=1000 * (p & ~bad).sum() / (~bad).sum()); r['f1'] = 2 * r['precision'] * r['recall'] / max(r['precision'] + r['recall'], 1e-9); return r


def main():
    d = S.load(BASE); pairs = S.places_nearby(d)
    if '--years' in sys.argv: return lasting(d, pairs)
    print(len(d), 'rows,', d.site_id.nunique(), 'places,', d.groupby('country').size().to_dict(), '; places with another one nearby:', pairs.site.nunique()); out = []; near = []; sides = []; limits = []; places = []
    for s in range(RUNS):
        v, kind = inject(d, np.random.default_rng(s), S.SHARE); x = S.features(d, v); bad = kind >= 0; W, P = ways(x, s, pairs)
        for w, p in W.items():
            r = dict(run=s, method=w, **score(p, bad)); r['average_precision'] = average_precision_score(bad, np.nan_to_num(P[w])) if w in P else np.nan; r['f1_when_1_percent_is_flagged'] = score(S.top(np.nan_to_num(P[w])), bad)['f1'] if w in P else np.nan      # the same number of rows for every way, so that the choice of a limit does not decide
            for k, name in enumerate(KINDS): r['recall: ' + name] = float(p[kind == k].mean())
            out.append(r)
        p = W['the two agree, and no place nearby has the same change']; two = x.beside.values == 2; sides += [dict(run=s, years_beside=k, rows=int(m.sum()), **score(p[m], bad[m])) for k, m in ((2, two), (1, ~two))]; places += [dict(run=s, country=k, rows=int(m.sum()), **score(p[m], bad[m])) for k in ('BE', 'NL', 'DE') for m in [d.country.values == k]]
        limits += [dict(run=s, factor=c, **score(x['size'].abs().values > np.log(c), bad)) for c in (1.15, 1.25, 1.5, 1.6, 2)]
        n = S.nearby(x, pairs); j = S.jump(x); near.append(dict(run=s, errors_with_a_place_nearby=int((bad & j & ~np.isnan(n)).sum()), errors_that_seem_confirmed=int((bad & j & (n == 1)).sum())))
    o = pd.DataFrame(out); o.round(5).to_csv(os.path.join(HERE, 'result_error_detection.csv'), index=False); g = o.drop(columns='run').groupby('method', sort=False); print(g.mean().round(3).T.to_string()); print('spread between runs (standard deviation)'); print(g[['precision', 'recall', 'f1']].std().round(4).to_string()); n = pd.DataFrame(near); print('errors that a place nearby seems to confirm:', n.errors_that_seem_confirmed.sum(), 'of', n.errors_with_a_place_nearby.sum())
    k = pd.concat([pd.DataFrame(limits).assign(part='rule on the years beside it, by its factor'), pd.DataFrame(sides).assign(part='method in use, by the number of years beside the volume'), pd.DataFrame(places).assign(part='method in use, by country')]); k.round(5).to_csv(os.path.join(HERE, 'result_error_limits.csv'), index=False); print(k.groupby(['part', 'factor', 'years_beside', 'country'], dropna=False)[['precision', 'recall', 'f1', 'errors']].mean().round(3).to_string())
    t = []
    for share in (.0025, .005, .01, .02, .05):      # the true share of errors is not known, so the choice of 1% is tested against other shares
        for s in range(max(RUNS // 4, 1)):
            v, kind = inject(d, np.random.default_rng(1000 + s), share); x = S.features(d, v); W, _ = ways(x, s, pairs, every=False); W['rule on the years beside it, factor 1.6, and no place nearby has the same change'] = (x['size'].abs().values > np.log(1.6)) & (S.nearby(x, pairs) != 1); t += [dict(share_of_errors=share, run=s, method=w, **score(p, kind >= 0)) for w, p in W.items()]
    t = pd.DataFrame(t); t.round(5).to_csv(os.path.join(HERE, 'result_error_share.csv'), index=False); print(t.groupby(['share_of_errors', 'method'], sort=False)[['precision', 'recall', 'f1', 'false_per_1000']].mean().round(3).to_string())
    lasting(d, pairs)
    x = S.features(d, d.vehicles_per_day.values.astype(float)); j = S.jump(x); f = S.top(S.forest(x)); n = S.nearby(x, pairs); r = pd.DataFrame(dict(country=d.country.values, j=j, both=j & f, near=np.where(j, n, np.nan))); print('the data as published: rows, jumps by the rule, by both ways, with a place nearby, confirmed there'); print(r.groupby('country').agg(rows=('j', 'size'), rule=('j', 'sum'), both=('both', 'sum'), with_near=('near', 'count'), confirmed=('near', 'sum')).to_string()); b = r[r.both]; print('one year beside:', int((j & (x.beside.values == 1)).sum()), 'of the jumps,', int((j & f & (x.beside.values == 1)).sum()), 'of those of both ways,', int((x.beside.values == 1).sum()), 'of the rows'); print('of the rows flagged by both ways:', b.near.count(), 'with a place nearby,', b.near.sum(), 'confirmed')


if __name__ == '__main__': main()
