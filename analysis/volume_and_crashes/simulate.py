"""Check of the method: simulated crashes with a known exponent on the real volumes.
Usage: python simulate.py          writes results/simulation.csv, about 1 minute"""
from run import *
def main(reps=300):
    rng = np.random.default_rng(7); O = []; U = {c: usable(P[c]) for c in P}
    for cc, cl, B in (('DE', 'motorway', 1.), ('DE', 'motorway', .5), ('BE', 'motorway', 1.), ('DE', 'outside, one carriageway', 1.), ('NL', 'motorway', 1.)):
        q = U[cc][U[cc].cls.eq(cl)]; r = fe(q); q = r['q'].copy(); base = r['mu'] / np.exp(r['b'][0] * q.x.values); xm = q.groupby('unit').x.transform('mean').values; mu = base * np.exp(r['b'][0] * xm) * np.exp(B * (q.x.values - xm)); xt = q.x.values.copy(); T = []
        for _ in range(reps):
            q['x'] = xt + rng.normal(0, SD[cc], len(q)); q['z'] = rng.poisson(mu); a = fe(q, 'z'); l = lam(a, cc); T.append((a['b'][0], a['se'][0], a['b'][0] / l, a['se'][0] / l))
        T = np.array(T); c = lambda i: (np.abs(T[:, i] - B) <= 1.96 * T[:, i + 1]).mean(); O.append(dict(country=cc, cls=cl, true=B, found=T[:, 0].mean(), sd=T[:, 0].std(), cover95=c(0), corrected=T[:, 2].mean(), sd_corrected=T[:, 2].std(), cover95_corrected=c(2)))
    pd.DataFrame(O).round(4).to_csv(R + 'simulation.csv', index=False)
if __name__ == '__main__': main()
