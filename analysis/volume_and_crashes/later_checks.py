"""Checks that were added in versions 2.0.1 and 2.0.2, after run.py and simulate.py.
Usage: python later_checks.py          writes results/later_checks.csv, about 6 minutes"""
from run import *
def resample(q, reps=600, seed=1):
    """the line through the pairs of years (panel.lag_slopes and gh_line) for whole roads drawn again: the slopes at the distances of 1 to 8 years come from the same sections and are not independent"""
    rng = np.random.default_rng(seed); parts = {r: t for r, t in q.groupby('road')}; roads = list(parts); B = []
    for _ in range(reps):
        L = []
        for i, r in enumerate(rng.choice(roads, len(roads))): t = parts[r].copy(); t['unit'] = t.unit + f'#{i}'; t['road'] = f'{r}#{i}'; L.append(t)
        try: B.append(gh_line(lag_slopes(pd.concat(L, ignore_index=True)))['B'])
        except Exception: pass
    return np.array(B)
def pairs_error(cc='DE', crs=25832, kind='motorway'):
    """error of one yearly volume from pairs of permanent counters in one section, with one estimated mean per pair (methods/test_sections.py), for one kind of road"""
    from pyproj import Transformer
    s = pd.read_parquet(f'{D}road_sections/{cc}.parquet'); s = s[s.basis.astype(str).eq('walked from the counter') & s.road_kind.astype(str).eq(kind)]; T = Transformer.from_crs(4326, crs, always_xy=True); s['px'], s['py'] = T.transform(s.lon.values, s.lat.values); part = pd.read_parquet(f'{D}road_section_segments/{cc}.parquet').astype({'link_id': object}).groupby('section_id').link_id.apply(set)
    a = s.assign(road=s.road.astype(str), directions=s.directions.astype(str))[['section_id', 'road', 'directions', 'px', 'py']]; p = a.merge(a, on=['road', 'directions'], suffixes=('', '_2')); p = p[(p.section_id < p.section_id_2) & (np.hypot(p.px - p.px_2, p.py - p.py_2) <= 8000)]; p = p[[bool(part[i] & part[j]) for i, j in zip(p.section_id, p.section_id_2)]]
    y = pd.read_parquet(f'{D}road_section_years/{cc}.parquet'); y = y[y.method.astype(str).isin(['observed', 'permanent counter', 'observed, calculated by the source']) & ~y.value_plausible.astype(str).isin(['no', 'doubtful'])][['section_id', 'year', 'vehicles_per_day']].dropna()
    w = p.merge(y, on='section_id').merge(y.rename(columns={'section_id': 'section_id_2', 'vehicles_per_day': 'v2'}), on=['section_id_2', 'year']); w['r'] = np.log(w.v2 / w.vehicles_per_day); g = w.groupby(['section_id', 'section_id_2']).r; w = w[g.transform('size') >= 3]; g = w.groupby(['section_id', 'section_id_2']).r; return g.ngroups, len(w), np.sqrt(((w.r - g.transform('mean')) ** 2).sum() / (len(w) - g.ngroups) / 2)
def main():
    U = {c: usable(P[c]) for c in P}; O = []; add = lambda check, country, cls, value, se=np.nan, lo=np.nan, hi=np.nan, note='': O.append(dict(check=check, country=country, cls=cls, value=value, se=se, lo=lo, hi=hi, note=note))
    for cc, cl in (('DE', 'motorway'), ('DE', 'outside, one carriageway'), ('BE', 'motorway')):
        q = U[cc][U[cc].cls.eq(cl)]; g = gh_line(lag_slopes(q)); B = resample(q); add('pairs of years, roads drawn again', cc, cl, g['B'], B.std(ddof=1), *np.quantile(B, [.025, .975]), 'negative variance of the counting error, no valid value' if g['s2'] < 0 else f'{len(B)} runs')
    n, k, e = pairs_error(); add('error of one yearly volume, pairs on motorways', 'DE', 'motorway', e, note=f'{n} pairs, {k} years')
    C = pd.read_csv(R + 'classes.csv').query("outcome == 'crashes_injury'").set_index(['country', 'cls'])
    for cc in ('BE', 'NL', 'DE'):      # the main results with the error of 2.15% in place of 1.95%
        for cl in CLS[:3]:
            if (cc, cl) not in C.index or (cc == 'NL' and cl == 'outside, one carriageway'): continue
            c = C.loc[(cc, cl)].to_dict(); l = 1 - (1 - c['reliability']) * (.0215 / .0195) ** 2; h = hybrid(U[cc][U[cc].cls.eq(cl)]); s = np.hypot(c['se_same'] / l, c['same'] / l ** 2 * .4 * (1 - l)); p = 2 * stats.t.sf(abs(c['same'] / l - c['between']) / np.sqrt(s ** 2 + c['se_between'] ** 2 - 2 * h['cov'] / l), c['roads'] - 1); add('same road, corrected with an error of 2.15%', cc, cl, c['same'] / l, s, note=f'p against the exponent between roads {p:.3f}')
    a, b = C.loc[('BE', 'motorway')], C.loc[('DE', 'motorway')]; d, s = b.same_corrected - a.same_corrected, np.hypot(a.se_corrected, b.se_corrected); add('difference between Belgium and Germany, same road', 'BE and DE', 'motorway', d, s, note=f'p {2 * stats.t.sf(d / s, a.roads - 1):.4f}, t distribution with {int(a.roads) - 1} degrees of freedom')
    rng = np.random.default_rng(7)      # simulate.py again, with the interval of the main table: t distribution, and 20% uncertainty of the counting error
    for cc, cl in (('DE', 'motorway'), ('BE', 'motorway')):
        q = U[cc][U[cc].cls.eq(cl)]; r = fe(q); q = r['q'].copy(); base = r['mu'] / np.exp(r['b'][0] * q.x.values); xm = q.groupby('unit').x.transform('mean').values; mu = base * np.exp(r['b'][0] * xm) * np.exp(q.x.values - xm); xt = q.x.values.copy(); T = []
        for _ in range(300):
            q['x'] = xt + rng.normal(0, SD[cc], len(q)); q['z'] = rng.poisson(mu); f = fe(q, 'z'); l = lam(f, cc); s = np.hypot(f['se'][0] / l, f['b'][0] / l ** 2 * .4 * (1 - l)); T.append((abs(f['b'][0] / l - 1) <= 1.96 * f['se'][0] / l, abs(f['b'][0] / l - 1) <= stats.t.ppf(.975, f['clusters'] - 1) * s))
        T = np.array(T).mean(0); add('simulation, share of intervals that hold the true exponent of 1', cc, cl, T[1], note=f'interval of the main table; {T[0]:.3f} with 1.96 standard errors')
    q = U['BE'][U['BE'].cls.eq('motorway')]; ten = ['BE-V1754003412', 'BE-V3381003809', 'BE-V3248002538', 'BE-V2533002539', 'BE-V2538001897', 'BE-V3719003724', 'BE-V3540005178', 'BE-V1517001523', 'BE-V4863005403', 'BE-V5099002946']      # METHODS.md, section 3
    for check, out in (('without the section between Wezembeek-Oppem and Tervuren (BE-V2301004959), corrected', ['BE-V2301004959']), ('without the stretches that do not fit the volumes of their ramps, corrected', ten)):
        g = q[~q.section_id.isin(out)]; r = fe(g); b, s, l = r['b'][0], r['se'][0], lam(r, 'BE'); s2 = np.hypot(s / l, b / l ** 2 * .4 * (1 - l)); t = stats.t.ppf(.975, r['clusters'] - 1); add(check, 'BE', 'motorway', b / l, s2, b / l - t * s2, b / l + t * s2, f'{r["units"]} sections; before the correction {b:.4f} ({s:.4f})')
    back = P['BE'].copy(); back['value_plausible'] = back.value_plausible.replace('doubtful', 'yes'); back = usable(back); back = back[back.cls.eq('motorway')]
    for check, g in (('years 2017 to 2021 only, before the correction', q[q.year.le(2021)]), ('years 2022 to 2025 only, before the correction', q[q.year.ge(2022)]), (f'with the {len(back) - len(q)} doubtful volumes put back, before the correction', back)):      # splits that were tried after the results
        r = fe(g); b, s = r['b'][0], r['se'][0]; t = stats.t.ppf(.975, r['clusters'] - 1); add(check, 'BE', 'motorway', b, s, b - t * s, b + t * s, f'{r["units"]} sections, {int(r["crashes"])} crashes')
    pd.DataFrame(O).round(4).to_csv(R + 'later_checks.csv', index=False); print(pd.DataFrame(O).round(4).to_string())
if __name__ == '__main__': main()
