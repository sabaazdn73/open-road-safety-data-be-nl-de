"""Test 3 of METHODS.md: four ways to find the road segment of a crash from its point, in the Netherlands and in Flanders.

    RAW=/path/to/raw python methods/test_points_to_lines.py [NL] [BE]            # writes result_points_to_lines.csv

Netherlands: the crash file (BRON) names the road segment of a crash away from a junction, and its point lies on the line of that segment. The test hides the number.
Flanders: the crash file names no segment. The test takes the crashes that the police recorded away from a junction and whose point lies on one line only; this line is the answer to be found.
The point is moved by a known distance in a random direction, and each way chooses among all lines of the network. Crashes at junctions are not in the test. The lines are not in this repository; SOURCE_FILES.md names
the files: the national road network of the Netherlands (WKD, layer Snelheden, Rijkswaterstaat, CC0) and the Wegenregister of Flanders. The second needs 3 GB of memory and 3 minutes.
"""
import os, sys, numpy as np, pandas as pd, shapely
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.environ.get('BASE') or os.path.join(HERE, '..'); RAW = os.environ.get('RAW', os.path.join(HERE, '..', 'raw')); LINES = os.path.join(RAW, 'added_2026_12', 'wkd', 'Snelheden.gpkg')
N, STEP, SHIFTS = 100000, 25000, (0, 2, 5, 10, 20)      # crashes, width of a band of the map in metres, metres of the shift
NEAR, GAP, FAR, SIGMA = 10., 10., 25., 5.               # the rule of code/add_links.py as it is used in Belgium (in the Netherlands it compares only lines of the same road or street); furthest line that counts; spread of the error of a place in the probabilistic way
table = lambda t, c, k: pd.read_parquet(os.path.join(BASE, 'data', t, c + '.parquet'), columns=k)


def names(c):
    """segment: code of its road number or, without one, of its street and municipality. The road number of Flanders has five characters, the rest is the carriageway"""
    s = table('road_segments', c, ['segment_id', 'road', 'street', 'municipality']); n = s.road.astype(object); n = (n.str[:5] if c == 'BE' else n).where(n.notna(), (s.street.astype(object) + ' | ' + s.municipality.astype(object)).where(s.street.notna())); k = pd.factorize(n)[0]; m = (k >= 0) & s.segment_id.str.startswith('NL-' if c == 'NL' else 'BE-F').values; return pd.Series(k[m], index=s.segment_id[m].str[3 if c == 'NL' else 4:].astype('int64'))


def netherlands():
    """points with their true segment, and a function that gives the lines between two values of y"""
    import pyogrio
    s = table('crash_segments', 'NL', ['crash_id', 'segment_id', 'rule']); s = s[s.rule.astype(object).eq('number')].sort_values('crash_id').sample(N, random_state=0); c = s.merge(table('crashes', 'NL', ['crash_id', 'lon', 'lat']), on='crash_id'); x, y = Transformer.from_crs(4326, 28992, always_xy=True).transform(c.lon.values, c.lat.values)
    def band(a, b): _, _, g, f = pyogrio.raw.read(LINES, columns=['WVK_ID'], bbox=(0, a, 300000, b)); return f[0], shapely.from_wkb(g)
    return pd.DataFrame(dict(x=x, y=y, truth=c.segment_id.str[3:].astype('int64').values)), band


def flanders():
    os.environ.setdefault('OUT', os.path.join(os.path.abspath(BASE), '')); sys.path.insert(0, os.path.join(HERE, '..', 'code'))
    from register import segments, NOCAR
    I, L = [], []
    for i, xy, p in segments():
        if p['morfologischeWegklasse'] not in NOCAR: I.append(i); L.append(shapely.linestrings(xy))
    I = np.array(I, 'int64'); L = np.array(L, object); b = shapely.bounds(L); k = table('crashes', 'BE', ['crash_id', 'lon', 'lat', 'location_level', 'junction']); k = k[k.location_level.astype(object).eq('coordinates') & k.junction.astype(object).eq('no')].reset_index(drop=True); x, y = Transformer.from_crs(4326, 31370, always_xy=True).transform(k.lon.values, k.lat.values); P = shapely.points(x, y)
    p, j = shapely.STRtree(L).query(P, predicate='dwithin', distance=.2); q = pd.DataFrame(dict(p=p, s=I[j])).drop_duplicates(); q = q[~q.p.duplicated(keep=False)]; print('Flanders:', len(k), 'crashes away from a junction with a place of their own,', len(q), 'on one line only,', len(I), 'lines'); q = q.sort_values('p').sample(min(N, len(q)), random_state=0)
    def band(a, z): m = (b[:, 3] >= a) & (b[:, 1] <= z); return I[m], L[m]
    return pd.DataFrame(dict(x=x[q.p.values], y=y[q.p.values], truth=q.s.values)), band


def choose(p, seg, g, truth, road):
    """for each point the segments within 40 m with their distance, and what each way answers: the segment, or 0 for no answer. truth is used only for the name of the road in the last way"""
    i, j = shapely.STRtree(g).query(p, predicate='dwithin', distance=40.); q = pd.DataFrame(dict(p=i, s=seg[j], d=shapely.distance(p[i], g[j]))).sort_values(['p', 'd', 's']).drop_duplicates(['p', 's']); f = q.drop_duplicates('p').set_index('p'); d1 = f.d.reindex(q.p).values
    alone = q[q.d <= d1 + GAP].groupby('p').size(); w = np.exp(-q.d ** 2 / (2 * SIGMA ** 2)); top = (np.exp(-f.d ** 2 / (2 * SIGMA ** 2)) / w.groupby(q.p).sum()).reindex(f.index); k = np.arange(len(p)); s = f.s.reindex(k).fillna(0).astype('int64').values; d = f.d.reindex(k).values
    a, b = road.reindex(truth).values[q.p], road.reindex(q.s).values; o = q[(q.d <= FAR) & (a == b)].drop_duplicates('p').set_index('p').s.reindex(k).fillna(0).astype('int64').values
    return {'nearest line, at most 25 m': np.where(d <= FAR, s, 0), 'nearest line, only where no other line is near (used in the dataset)': np.where((d <= NEAR) & (alone.reindex(k).values == 1), s, 0), 'probability from the distances, at least 0.95': np.where((d <= FAR) & (top.reindex(k).values >= .95), s, 0), 'nearest line of the same road or street, at most 25 m': o}


def test(cc):
    c, band = {'NL': netherlands, 'BE': flanders}[cc](); road = names(cc); r = np.random.default_rng(0); a = r.uniform(0, 2 * np.pi, len(c)); out = {}
    for lo in np.arange(np.floor(c.y.min() / STEP) * STEP, c.y.max() + 1, STEP):
        m = np.flatnonzero((c.y >= lo) & (c.y < lo + STEP))
        if not len(m): continue
        f, g = band(lo - 100, lo + STEP + 100)
        for h in SHIFTS:
            for w, v in choose(shapely.points(c.x.values[m] + h * np.cos(a[m]), c.y.values[m] + h * np.sin(a[m])), f, g, c.truth.values[m], road).items(): out.setdefault((h, w), np.zeros(len(c), 'int64'))[m] = v
        del g, f
    t = c.truth.values; print(cc, 'crashes whose segment has a road number or a street:', round(road.reindex(t).notna().mean(), 3)); return pd.DataFrame([dict(country=cc, shift_m=h, method=w, crashes=len(t), answered=(v > 0).mean(), right_when_answered=(v == t)[v > 0].mean(), right_of_all=(v == t).mean()) for (h, w), v in out.items()])


def main():
    o = pd.concat([test(c) for c in (sys.argv[1:] or ['NL', 'BE'])]).round(5); print(o.round(3).to_string()); f = os.path.join(HERE, 'result_points_to_lines.csv')
    if len(sys.argv) > 1 and os.path.exists(f): p = pd.read_csv(f); o = pd.concat([p[~p.country.isin(sys.argv[1:])], o]) if 'country' in p else o
    o.to_csv(f, index=False)


if __name__ == '__main__': main()
