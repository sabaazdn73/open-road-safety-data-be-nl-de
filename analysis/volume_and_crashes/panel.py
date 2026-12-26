"""Poisson regression with section effects, standard errors clustered by road, and the data of the panel."""
import os, numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', '')
def load(cc):
    s = pd.read_parquet(f'{D}road_sections/{cc}.parquet'); y = pd.read_parquet(f'{D}road_section_years/{cc}.parquet'); s['inside'] = s.built_up_share.astype(float).ge(.5)
    s['cls'] = np.where(s.road_kind.astype(str).eq('motorway'), 'motorway', np.where(s.inside, 'inside built-up area', np.where(s.carriageways.eq(2) | s.road_kind.astype(str).eq('state road, no motorway'), 'outside, separate carriageways', 'outside, one carriageway')))
    keep = ['section_id', 'road', 'cls', 'road_kind', 'basis', 'length_m', 'max_speed', 'lanes', 'width_m', 'directions', 'carriageways', 'no_overlap', 'volume_2019', 'nuts3']; p = y.drop(columns=['country', 'nuts3']).merge(s[keep], on='section_id')
    for k in ('road', 'method', 'series', 'value_plausible', 'jump_check', 'no_overlap', 'nuts3'): p[k] = p[k].astype(object)
    for k in [c for c in p if c.startswith(('crashes_', 'injury_'))]: p[k] = p[k].astype(float)
    p['x'] = np.log(p.vehicles_per_day.astype(float).where(p.vehicles_per_day.astype(float) > 0)); p['cc'] = cc; p['road'] = p.road.astype(str); return s, p
def usable(p, min_len=160., years=None):
    q = p[p.x.notna() & p.crashes_injury.notna() & p.method.isin(['observed', 'permanent counter', 'observed, calculated by the source']) & p.value_plausible.eq('yes') & p.no_overlap.eq('yes') & p.length_m.ge(min_len)]
    if years is not None: q = q[q.year.isin(years)]
    q = q.copy(); q['unit'] = q.section_id + '|' + q.series.fillna('').astype(str); return q
def indep(X):
    """columns that are not a combination of the columns before them (the years of one series add up to the effect of the unit)"""
    keep, Q = [], np.zeros((len(X), 0))
    for k in range(X.shape[1]):
        v = X[:, k] - Q @ (Q.T @ X[:, k]); v = v - Q @ (Q.T @ v); n = np.linalg.norm(v)
        if n > 1e-7 * max(np.linalg.norm(X[:, k]), 1e-12) and n > 1e-9: keep.append(k); Q = np.c_[Q, v / n]
    return keep
def fe(q, y='crashes_injury', x=('x',), min_years=3, cluster='road', year=True, w=None, it=60):
    """slope of the change on the same section; returns dict with the slopes, covariance, and the numbers behind them"""
    q = q[q[y].notna()]; g = q.groupby('unit'); q = q[(g[y].transform('sum') > 0) & (g[y].transform('size') >= min_years)]
    if len(q) < 20 or q[y].sum() < 20: return None
    u = pd.factorize(q.unit)[0]; n = u.max() + 1; Y = q[y].values.astype(float); X = q[list(x)].values.astype(float); yr = q['year'].values
    if year: d = pd.get_dummies(pd.Series(yr), drop_first=True).values.astype(float); X = np.c_[X, d]
    X = X - (np.vstack([np.bincount(u, X[:, k], n) for k in range(X.shape[1])]).T / np.bincount(u, minlength=n)[:, None])[u]; X = X[:, indep(X)]; ys = np.bincount(u, Y, n); b = np.zeros(X.shape[1])
    for _ in range(it):
        e = np.exp(X @ b); a = ys / np.bincount(u, e, n); mu = a[u] * e; ms = np.bincount(u, mu, n); xb = np.vstack([np.bincount(u, mu * X[:, k], n) for k in range(X.shape[1])]).T / ms[:, None]; Z = X - xb[u]; H = (Z * mu[:, None]).T @ Z; s = Z.T @ (Y - mu); step = np.linalg.solve(H, s); b = b + step
        if np.abs(step).max() < 1e-9: break
    c = pd.factorize(q[cluster])[0]; G = c.max() + 1; S = np.vstack([np.bincount(c, Z[:, k] * (Y - mu), G) for k in range(X.shape[1])]).T; Hi = np.linalg.inv(H); V = Hi @ (S.T @ S) @ Hi * G / (G - 1); k = len(x)
    return dict(b=b[:k], V=V[:k, :k], se=np.sqrt(np.diag(V))[:k], se_poisson=np.sqrt(np.diag(Hi))[:k], n=len(q), units=n, clusters=G, crashes=Y.sum(), pearson=((Y - mu) ** 2 / mu).sum() / (len(Y) - n - X.shape[1]), info=H[0, 0] - (H[0, 1:] @ np.linalg.solve(H[1:, 1:], H[1:, 0]) if X.shape[1] > 1 else 0), mu=mu, q=q, Z=Z)
def ppml(Y, X, off, c, it=80):
    """Poisson regression of a mean, robust covariance clustered by c"""
    X = np.asarray(X, float); Y = np.asarray(Y, float); off = np.asarray(off, float); b = np.zeros(X.shape[1]); b[0] = np.log(Y.sum() / np.exp(off).sum())
    for _ in range(it):
        mu = np.exp(np.clip(X @ b + off, -30, 30)); H = (X * mu[:, None]).T @ X; step = np.linalg.lstsq(H, X.T @ (Y - mu), rcond=None)[0]; m = np.abs(step).max(); b = b + step * min(1, 2 / max(m, 1e-9))
        if m < 1e-9: break
    c = pd.factorize(np.asarray(c))[0]; G = c.max() + 1; R = X * (Y - mu)[:, None]; S = np.vstack([np.bincount(c, R[:, k], G) for k in range(X.shape[1])]).T; Hi = np.linalg.pinv(H); return b, Hi @ (S.T @ S) @ Hi * G / (G - 1), mu, G
def lag_slopes(q, y='crashes_injury', lags=range(1, 9), x='x'):
    """Griliches and Hausman (1986), eq. 1.9 and 1.10: slope from pairs of years j apart, and the variance of the change of log volume at that distance (year effects removed)"""
    out = []; q = q[q[y].notna()]
    for j in lags:
        a = q[['unit', 'section_id', 'year', x, y, 'road', 'cls']]; b = a.copy(); b['year'] = b.year - j; m = a.merge(b, on=['unit', 'year'], suffixes=('_0', '_1')); m = m[(m[y + '_0'] + m[y + '_1']) > 0]
        if len(m) < 50: continue
        l = pd.concat([pd.DataFrame(dict(unit=m.unit + '@' + m.year.astype(str), year=m.year + d * j, x=m[f'{x}_{d}'], yy=m[f'{y}_{d}'], road=m.road_0, pair=m.year.astype(str) + '-' + str(d), cls=m.cls_0)) for d in (0, 1)]); l['year'] = l.pair     # one effect per pair of years
        dx = m[x + '_1'] - m[x + '_0']; r = fe(l.rename(columns={'yy': y}), y, min_years=2)
        if r is None: continue
        w = m[y + '_0'] + m[y + '_1']; e = dx - (dx * w).groupby(m.year).transform('sum') / w.groupby(m.year).transform('sum'); out.append((j, len(m), r['b'][0], r['se'][0], (w * e ** 2).sum() / w.sum()))
    return pd.DataFrame(out, columns=['lag', 'pairs', 'b', 'se', 'var_dx'])
def gh_line(t):
    """intercept (slope without error) and error variance from b_j = B - 2 B s2 / var_j, weighted by 1/se^2"""
    A = np.c_[np.ones(len(t)), -2 / t.var_dx]; w = 1 / t.se.values ** 2; M = (A * w[:, None]).T @ A; c = np.linalg.solve(M, A.T @ (w * t.b)); V = np.linalg.inv(M); return dict(B=c[0], se=np.sqrt(V[0, 0]), s2=c[1] / c[0] if c[0] else np.nan)
def neighbours(q, s, km, k=2):
    """mean change of log volume of the nearest k other sections of the same road (and direction), as deviation from the mean of the unit"""
    P = s.set_index('section_id'); la = np.radians(P.lat.astype(float)); X = pd.DataFrame(dict(x=np.radians(P.lon.astype(float)) * np.cos(np.radians(51)) * 6371, y=la * 6371)); q = q.copy(); q['dx'] = q.x - q.groupby('unit').x.transform('mean'); T = q.pivot_table(index='section_id', columns=['series2', 'year'] if 'series2' in q else 'year', values='dx'); out = {}
    side = q.drop_duplicates('section_id').set_index('section_id'); grp = side.road + '|' + side.get('side', pd.Series('', index=side.index)).astype(str)
    for g, ids in grp.groupby(grp).groups.items():
        ids = list(ids)
        if len(ids) < 2: continue
        C = X.loc[ids].values; Dm = np.hypot(C[:, None, 0] - C[None, :, 0], C[:, None, 1] - C[None, :, 1]); V = T.loc[ids].values
        for i, a in enumerate(ids):
            o = [j for j in np.argsort(Dm[i]) if j != i and Dm[i, j] <= km]
            if not o: continue
            W = V[o]; ok = ~np.isnan(W); rank = np.cumsum(ok, 0); take = ok & (rank <= k); n = take.sum(0); out[a] = np.where(n > 0, np.where(take, W, 0).sum(0) / np.maximum(n, 1), np.nan)
    Z = pd.DataFrame.from_dict(out, orient='index', columns=T.columns); z = Z.stack(list(range(Z.columns.nlevels)), future_stack=True) if Z.columns.nlevels > 1 else Z.stack(); return z
def iv(q, z, y='crashes_injury', reps=200, seed=1, min_years=3):
    """slope with the change of volume that the neighbours also show (regression calibration on an outside instrument); interval by resampling roads"""
    d = q.copy(); d['z'] = [z.get((a, b), np.nan) for a, b in zip(d.section_id, d.year)]; d = d[d.z.notna() & d[y].notna()]; g = d.groupby('unit'); d = d[(g[y].transform('sum') > 0) & (g[y].transform('size') >= min_years)]
    def one(d):
        w = d.groupby('unit')[y].transform('mean'); dm = lambda v: v - (v * w).groupby(d.unit).transform('sum') / w.groupby(d.unit).transform('sum'); D = pd.get_dummies(d.cls.astype(str) + d.year.astype(str)).values.astype(float); A = np.c_[d.x, d.z, D]; A = np.c_[[dm(pd.Series(A[:, k], index=d.index)).values for k in range(A.shape[1])]].T; sw = np.sqrt(w.values)[:, None]; A = A * sw; N = A[:, 2:]; N = N[:, indep(N)]; res = A[:, :2] - N @ np.linalg.lstsq(N, A[:, :2], rcond=None)[0]; pi = (res[:, 0] @ res[:, 1]) / (res[:, 1] @ res[:, 1]); r2 = (res[:, 0] @ res[:, 1]) ** 2 / (res[:, 0] @ res[:, 0]) / (res[:, 1] @ res[:, 1]); e = d.copy(); e['xh'] = pi * e.z; f = fe(e, y, x=('xh',), min_years=1); o = fe(e, y, min_years=1); return f['b'][0], o['b'][0], pi, r2, f
    b = one(d); roads = d.road.unique(); rng = np.random.default_rng(seed); B = []; parts = {r: t for r, t in d.groupby('road')}
    for _ in range(reps):
        L = []
        for i, r in enumerate(rng.choice(roads, len(roads))): t = parts[r].copy(); t['unit'] = t.unit + f'#{i}'; t['road'] = f'{r}#{i}'; L.append(t)
        try: B.append(one(pd.concat(L, ignore_index=True))[:2])
        except Exception: pass
    B = np.array(B); return dict(b_iv=b[0], se_iv=B[:, 0].std(ddof=1), b_ols=b[1], se_ols=B[:, 1].std(ddof=1), first=b[2], r2=b[3], n=len(d), crashes=d[y].sum(), roads=len(roads), lo=np.quantile(B[:, 0], .025), hi=np.quantile(B[:, 0], .975))
