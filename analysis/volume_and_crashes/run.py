"""Volume exponent of injury crashes, between roads and on the same road, per country, class of road and road.
Usage: python run.py          writes results/*.csv, about 3 minutes. The source of each step is in README.md"""
import os, sys, numpy as np, pandas as pd
from scipy import stats, optimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from panel import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', '')
CLS = ['motorway', 'outside, separate carriageways', 'outside, one carriageway', 'inside built-up area']
SD = {'BE': .0195, 'DE': .0195, 'NL': .0195}      # error of one yearly volume (standard deviation of its logarithm). Germany: measured on pairs of permanent counters. Belgium and Dutch state roads: also loops in the road, no pairs in one section, so the German value is used
SDP = .0408                                       # counting places of Dutch provinces, measured on 42 pairs of places on one section

def tfe(*a, **k):
    """no result where the data of a small class do not fix every year effect"""
    try: return fe(*a, **k)
    except np.linalg.LinAlgError: print('no result:', len(a[0]), 'rows', a[0].cls.iloc[0], a[0].cc.iloc[0], k.get('y', a[1] if len(a) > 1 else '')); return None

def hybrid(q, y='crashes_injury', extra=(), min_years=3):
    """Bell and Jones (2015), eq. 12, in a Poisson model: slope of the deviation from the mean of the section (same road) and slope of that mean (between roads)"""
    q = q[q[y].notna()]; g = q.groupby('unit'); q = q[g[y].transform('size') >= min_years].copy(); m = q.groupby('unit').x.transform('mean'); d = pd.get_dummies(q.year, drop_first=True).values.astype(float)
    X = np.c_[np.ones(len(q)), q.x - m, m - m.mean(), d, q[list(extra)].values.astype(float) if extra else np.zeros((len(q), 0))]; X = X[:, indep(X)]
    off = np.log(q.length_m.astype(float) / 1000 * q.year.map(lambda v: 366 if v % 4 == 0 else 365)); b, V, mu, G = ppml(q[y], X, off, q.road); return dict(within=b[1], se_w=V[1, 1] ** .5, between=b[2], se_b=V[2, 2] ** .5, cov=V[1, 2], n=len(q), crashes=q[y].sum(), mu=mu, q=q)
def var_within(r):
    """variance of log volume on the same road after the effects of section and year, weighted as in the regression"""
    return r['info'] / r['mu'].sum()
def lam(r, cc, prov=False):
    """share of that variance which is not counting error: Griliches and Hausman (1986), eq. 1.4 for the estimator within units"""
    T = r['n'] / r['units']; s2 = (SDP if prov else SD[cc]) ** 2; return 1 - s2 * (1 - 1 / T) / var_within(r)
def pm(b, se):
    """random-effects mean with the variance of Paule and Mandel, and the interval of that variance by Q-profile (Veroniki et al. 2016)"""
    b, v = np.asarray(b, float), np.asarray(se, float) ** 2; k = len(b); Q = lambda t: ((b - (b / (v + t)).sum() / (1 / (v + t)).sum()) ** 2 / (v + t)).sum(); f = lambda c: 0. if Q(0) <= c else optimize.brentq(lambda t: Q(t) - c, 0, 1e4)
    t = f(k - 1); w = 1 / (v + t); return dict(mean=(b * w).sum() / w.sum(), se=w.sum() ** -.5, tau=t ** .5, tau_lo=f(stats.chi2.ppf(.975, k - 1)) ** .5, tau_hi=f(stats.chi2.ppf(.025, k - 1)) ** .5, Q=Q(0), p=stats.chi2.sf(Q(0), k - 1), k=k)
def cure(q, mu, x):
    """cumulative residuals along the volume with the band of two standard deviations (Cafiso et al. 2018, p. 132)"""
    o = np.argsort(np.asarray(x), kind='stable'); e = (q.values - mu)[o]; c = np.cumsum(e); s = np.cumsum(e ** 2); sd = np.sqrt(s * (1 - s / s[-1])); return np.asarray(x)[o], c, 2 * sd

def per_section(h, y='crashes_injury'):
    """crashes, expected crashes and mean log volume of each section, all years together"""
    g = h['q'].assign(mu=h['mu']).groupby('unit').agg(y=(y, 'sum'), mu=('mu', 'sum'), x=('x', 'mean')); return g.y, g.mu.values, g.x

P, S = {}, {}
for cc in ('BE', 'NL', 'DE'): S[cc], P[cc] = load(cc)
def main():
    os.makedirs(R, exist_ok=True); U = {c: usable(P[c]) for c in P}; OUTC = ['crashes_injury', 'injury_one_vehicle', 'injury_rear_end', 'crashes_damage_only']; T, C, K = [], [], []
    # 1. per country and class
    for cc in U:
        for cl in CLS[:3]:
            q = U[cc][U[cc].cls.eq(cl)]; prov = cc == 'NL' and cl == 'outside, one carriageway'
            for y in OUTC:
                if y == 'crashes_damage_only' and cc != 'NL': continue
                r = tfe(q, y); h = hybrid(q, y) if r is not None else None
                if r is None or r['crashes'] < 50: continue
                l = lam(r, cc, prov); G = r['clusters']; r2 = tfe(q[~q.year.isin([2020, 2021])], y); b, s = r['b'][0], r['se'][0]
                T.append(dict(country=cc, cls=cl, outcome=y, sections=r['units'], sections_between=h['q'].unit.nunique(), crashes_between=int(h['crashes']), roads=r['clusters'], crashes=int(r['crashes']), between=h['between'], se_between=h['se_b'], same=b, se_same=s, sd_volume=var_within(r) ** .5, reliability=l, same_corrected=b / l, se_corrected=np.hypot(s / l, b / l ** 2 * .4 * (1 - l)), p_equal=2 * stats.t.sf(abs(b / l - h['between']) / np.sqrt((s / l) ** 2 + (b / l ** 2 * .4 * (1 - l)) ** 2 + h['se_b'] ** 2 - 2 * h['cov'] / l), G - 1), same_without_2020_21=r2['b'][0] if r2 else np.nan, se_without_2020_21=r2['se'][0] if r2 else np.nan, dispersion=r['pearson']))
                if y == 'crashes_injury': x, c, s2 = cure(*per_section(h, y)); K.append(pd.DataFrame(dict(country=cc, cls=cl, volume=np.exp(x), cumulative=c, two_sd=s2)))
    T = pd.DataFrame(T); T.round(4).to_csv(R + 'classes.csv', index=False); K = pd.concat(K); K['inside'] = K.cumulative.abs() <= K.two_sd; K.round(2).to_csv(R + 'cumulative_residuals.csv', index=False)
    K.groupby(['country', 'cls'], sort=False).agg(sections=('inside', 'size'), inside_band=('inside', 'mean')).round(3).reset_index().to_csv(R + 'cumulative_residuals_share.csv', index=False)
    # 2. all lengths, and only volumes without a flagged jump
    for name, q0 in (('sections of any length', {c: usable(P[c], 0) for c in P}), ('without years with a flagged jump', {c: U[c][~U[c].jump_check.astype(str).isin(['one method', 'two methods'])] for c in U}), ('length 500 m or more', {c: usable(P[c], 500) for c in P}), ('without sections whose volume varies more than twofold', {c: U[c][U[c].groupby('unit').x.transform(lambda v: v.max() - v.min()) < np.log(2)] for c in U}), ('without sections whose volume varies more than 1.5 times', {c: U[c][U[c].groupby('unit').x.transform(lambda v: v.max() - v.min()) < np.log(1.5)] for c in U}), ('without the ring roads R0 and R1', {'BE': U['BE'][~U['BE'].road.isin(['R0000', 'R0010'])]}), ('without 2020 and 2021', {c: U[c][~U[c].year.isin([2020, 2021])] for c in U})):
        for cc in q0:
            for cl in CLS[:3]:
                r = tfe(q0[cc][q0[cc].cls.eq(cl)]); 
                if r and r['crashes'] >= 100: C.append(dict(check=name, country=cc, cls=cl, sections=r['units'], crashes=int(r['crashes']), same=r['b'][0], se=r['se'][0], same_corrected=r['b'][0] / lam(r, cc, cc == 'NL' and cl == 'outside, one carriageway'), se_corrected=r['se'][0] / lam(r, cc, cc == 'NL' and cl == 'outside, one carriageway')))
    # how much the assumed counting error matters: motorway pairs only (1.1%), all German pairs (1.95%), 3%
    Z = []
    for cc in U:
        for cl in CLS[:3]:
            r = tfe(U[cc][U[cc].cls.eq(cl)])
            if r is None or r['crashes'] < 1000: continue
            for e0 in (0., .011, .0195, .03): l = 1 - e0 ** 2 * (1 - r['units'] / r['n']) / var_within(r); Z.append(dict(country=cc, cls=cl, counting_error_percent=100 * e0, reliability=l, same=r['b'][0] / l, se=r['se'][0] / l))
    pd.DataFrame(Z).round(4).to_csv(R + 'counting_error.csv', index=False)
    # between roads with the features of the section in the model (speed limit; lanes where the source gives them)
    H, K2 = [], []
    for cc in U:
        for cl in CLS[:3]:
            q = U[cc][U[cc].cls.eq(cl)].copy(); q['v10'] = q.max_speed.astype(float) / 10; q['ll'] = np.log(q.lanes.astype(float).where(q.lanes.astype(float) > 0)); X = ['v10'] + (['ll'] if q.ll.notna().mean() > .9 else []); q = q[q[X].notna().all(axis=1)]
            if q.crashes_injury.sum() < 100: continue
            h = hybrid(q, extra=X); x, c, s2 = cure(*per_section(h)); H.append(dict(country=cc, cls=cl, features=' and '.join({'v10': 'speed limit', 'll': 'lanes'}[k] for k in X), crashes=int(h['crashes']), between=h['between'], se=h['se_b'], inside_band=(np.abs(c) <= s2).mean()))
    pd.DataFrame(H).round(4).to_csv(R + 'between_with_features.csv', index=False)
    # 3. Germany: year effects per state; Belgium: per province
    for cc, n in (('DE', 3), ('BE', 4), ('NL', 4)):
        for cl in CLS[:3]:
            q = U[cc][U[cc].cls.eq(cl)].copy(); q['g'] = q.nuts3.astype(str).str[:n]; q = q[q.groupby(['g', 'year']).crashes_injury.transform('sum') > 0]; D = pd.get_dummies(q.g + '|' + q.year.astype(str)).astype(float); D.columns = [f'd{i}' for i in range(D.shape[1])]; q = pd.concat([q.reset_index(drop=True), D.reset_index(drop=True)], axis=1)
            try: r = tfe(q, x=('x', *D.columns), year=False)
            except Exception as e: print('year per area', cc, cl, type(e).__name__); r = None
            if r and r['crashes'] >= 100: C.append(dict(check={'DE': 'year effects per state', 'BE': 'year effects per province', 'NL': 'year effects per province'}[cc], country=cc, cls=cl, sections=r['units'], crashes=int(r['crashes']), same=r['b'][0], se=r['se'][0], same_corrected=r['b'][0] / lam(r, cc, cc == 'NL' and cl == 'outside, one carriageway'), se_corrected=r['se'][0] / lam(r, cc, cc == 'NL' and cl == 'outside, one carriageway')))
    h = hybrid(U['BE'][U['BE'].cls.eq('motorway') & ~U['BE'].road.isin(['R0000', 'R0010'])]); C.append(dict(check='without the ring roads R0 and R1, between roads', country='BE', cls='motorway', sections=h['q'].unit.nunique(), crashes=int(h['crashes']), between=h['between'], se_between=h['se_b']))
    pd.DataFrame(C).round(4).to_csv(R + 'checks.csv', index=False)
    # one exponent or several: changes within 10% of the median of the section, and what lies beyond them (not planned, added after an independent check)
    B = []
    for cc in U:
        for cl in CLS[:3]:
            q = U[cc][U[cc].cls.eq(cl)].copy(); v = q.x - q.groupby('unit').x.transform('median'); q['small'] = v.clip(-.1, .1); q['falls'] = (v + .1).clip(upper=0); q['rises'] = (v - .1).clip(lower=0); r = tfe(q, x=('small', 'falls', 'rises'))
            if r is None or r['crashes'] < 1000: continue
            z = (r['b'][0] - r['b'][1]) / np.sqrt(r['V'][0, 0] + r['V'][1, 1] - 2 * r['V'][0, 1]); B.append(dict(country=cc, cls=cl, crashes=int(r['crashes']), **{f'{k}{s}': float(w[i]) for i, k in enumerate(('small', 'falls', 'rises')) for s, w in (('', r['b']), ('_se', r['se']))}, p_small_equal_falls=2 * stats.t.sf(abs(z), r['clusters'] - 1)))
    pd.DataFrame(B).round(4).to_csv(R + 'size_of_change.csv', index=False)
    # 4. Griliches and Hausman: slopes from pairs of years 1 to 8 apart
    L, G = [], []
    for cc in U:
        for cl in CLS[:3]:
            t = lag_slopes(U[cc][U[cc].cls.eq(cl)])
            if len(t) < 4: continue
            g = gh_line(t); L.append(t.assign(country=cc, cls=cl)); G.append(dict(country=cc, cls=cl, slope_without_error=g['B'], se=g['se'], sd_error=np.sqrt(g['s2'] / 2) if g['s2'] and g['s2'] > 0 else np.nan))
    pd.concat(L).round(5).to_csv(R + 'lags.csv', index=False); pd.DataFrame(G).round(4).to_csv(R + 'lags_line.csv', index=False)
    # 5. the three countries together
    M = []
    for y in ('crashes_injury', 'injury_one_vehicle', 'injury_rear_end'):
        q = T[T.outcome.eq(y) & T.cls.eq('motorway')]
        for a, b, s in (('between roads', q.between, q.se_between), ('same road, corrected', q.same_corrected, q.se_corrected)): M.append(dict(countries='all three', cls='motorway', outcome=y, slope=a, **pm(b, s))); m2 = q.country.isin(['BE', 'DE']); M.append(dict(countries='Belgium and Germany', cls='motorway', outcome=y, slope=a, **pm(b[m2], s[m2])))
    pd.DataFrame(M).round(4).to_csv(R + 'three_countries.csv', index=False)
    # 6. every road
    W = []
    for cc in U:
        for cl in CLS[:3]:
            q = U[cc][U[cc].cls.eq(cl)]; c0 = T[(T.country == cc) & (T.cls == cl) & T.outcome.eq('crashes_injury')]
            if not len(c0): continue
            full = tfe(q); e = full['q'].assign(mu=full['mu']); b0, l0 = full['b'][0], c0.reliability.iloc[0]; yr = {}      # the year effects of the class are kept, the slope of the road is free
            e['base'] = e.mu / np.exp(b0 * e.x); rows = []
            for road, t in e.groupby('road'):
                a = q[q.road == road]; first, last = a[a.year.isin([2017, 2018, 2019])], a[a.year.isin([2023, 2024, 2025])]; f = first.groupby('unit').agg(v=('vehicles_per_day', 'mean'), c=('crashes_injury', 'mean'), l=('length_m', 'first')); g = last.groupby('unit').agg(v=('vehicles_per_day', 'mean'), c=('crashes_injury', 'mean')); j = f.join(g, lsuffix='0', rsuffix='1', how='inner')
                o = dict(country=cc, road=road, cls=cl, sections=a.section_id.nunique(), km=a.drop_duplicates('section_id').length_m.sum() / 1000, years=a.year.nunique(), injury_crashes=int(a.crashes_injury.sum()), billion_vehicle_km=a.million_vehicle_km.sum() / 1000, volume_change_percent=100 * ((j.v1 * j.l).sum() / (j.v0 * j.l).sum() - 1) if len(j) else np.nan, crash_change_percent=100 * (j.c1.sum() / j.c0.sum() - 1) if len(j) and j.c0.sum() > 0 else np.nan)
                u = pd.factorize(t.unit)[0]; n = u.max() + 1; Y = t.crashes_injury.values; ys = np.bincount(u, Y, n); b = b0
                for _ in range(80):
                    w = t.base.values * np.exp(b * t.x.values); mu = (ys / np.bincount(u, w, n))[u] * w; ms = np.bincount(u, mu, n); z = t.x.values - (np.bincount(u, mu * t.x.values, n) / ms)[u]; H = (mu * z * z).sum(); s = (z * (Y - mu)).sum()
                    if H < 1e-9: break
                    st = np.clip(s / H, -1, 1); b += st
                    if abs(st) < 1e-9: break
                if H > .15 and Y.sum() >= 10 and abs(b) < 30: o.update(slope=b / l0, se=np.sqrt(max(full['pearson'], 1) / H) / l0)
                rows.append(o)
            r = pd.DataFrame(rows); ok = r['slope'].notna() if 'slope' in r else pd.Series(False, index=r.index)
            if ok.sum() >= 3: m = pm(r.slope[ok], r.se[ok]); k = m['tau'] ** 2 / (m['tau'] ** 2 + r.se ** 2); r['slope_shrunk'] = m['mean'] + k * (r.slope - m['mean']); r['se_shrunk'] = np.sqrt(k * r.se ** 2 + (1 - k) ** 2 * m['se'] ** 2); r['tau_of_class'] = m['tau']; r['mean_of_class'] = m['mean']; r['p_roads_alike'] = m['p']
            W.append(r)
    W = pd.concat(W); W['crashes_per_billion_vehicle_km'] = W.injury_crashes / W.billion_vehicle_km; W.round(4).to_csv(R + 'roads.csv', index=False)
    W[W.slope.notna()].groupby(['country', 'cls'], sort=False).agg(roads=('slope', 'size'), mean=('mean_of_class', 'first'), tau=('tau_of_class', 'first'), p_alike=('p_roads_alike', 'first')).round(3).reset_index().to_csv(R + 'roads_spread.csv', index=False)
    # 7. regional roads of Flanders: one volume, so between roads only
    s = S['BE']; s = s[~s.road.astype(str).isin(['R0000', 'R0010'])]      # the ring roads of Brussels and Antwerp carry the traffic of motorways
    s = s[s.volume_2019.notna() & s.directions.astype(str).eq('both') & s.no_overlap.astype(str).eq('yes') & s.length_m.ge(160) & s.volume_2019.gt(0)]; y = P['BE']; y = y[y.year.isin([2017, 2018, 2019])].groupby('section_id')[['crashes_injury', 'injury_one_vehicle', 'injury_rear_end', 'injury_pedestrian_or_bicycle', 'injury_at_junction']].sum(); y['between_junctions'] = y.crashes_injury - y.injury_at_junction; q = s.drop(columns=['crashes_injury']).merge(y, left_on='section_id', right_index=True); O = []
    for cl in CLS[1:]:
        for o in y.columns:
            t = q[q.cls.eq(cl)]; x = np.log(t.volume_2019.astype(float)); b, V, mu, G = ppml(t[o], np.c_[np.ones(len(t)), x - x.mean()], np.log(t.length_m.astype(float) / 1000), t.road.astype(str)); O.append(dict(country='BE', cls=cl, outcome=o, sections=len(t), roads=G, crashes=int(t[o].sum()), between=b[1], se_between=V[1, 1] ** .5))
    pd.DataFrame(O).round(3).to_csv(R + 'belgium_regional_between.csv', index=False)
    # 8. the change of volume that the nearest counting places on the same road also show, as an instrument
    I = []
    for cc, cl, y in (('BE', 'motorway', 'crashes_injury'), ('DE', 'motorway', 'crashes_injury'), ('NL', 'motorway', 'crashes_injury'), ('NL', 'motorway', 'crashes_damage_only'), ('DE', 'outside, one carriageway', 'crashes_injury')):
        u = usable(P[cc]); u = u[u.cls.eq(cl)].copy(); u['x'] = u.x
        if cc == 'NL': u['series2'] = u.series.fillna(''); u['side'] = ''
        try: z = neighbours(u, S[cc], 15); z = {(i[0], i[-1]): v for i, v in z.dropna().items()}; r = iv(u, z, y, reps=200); I.append(dict(country=cc, cls=cl, outcome=y, **{k: r[k] for k in ('b_iv', 'se_iv', 'b_ols', 'se_ols', 'first', 'r2', 'n', 'crashes', 'roads', 'lo', 'hi')}))
        except Exception as e: print('instrument', cc, cl, y, type(e).__name__, e)
    pd.DataFrame(I).round(4).to_csv(R + 'instrument.csv', index=False)
    return U, T
if __name__ == '__main__': main()
