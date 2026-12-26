# Which nodes of the road network are one junction? The rule used for Belgium, tested on the Netherlands, where the source numbers the nodes of one junction together.
# Usage: OUT=../ RAW=../raw/ python test_junctions.py (from methods/). Writes result_junctions.csv
import os, sys, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
from common import *
import add_junctions as J
r = J.lines('NL'); z = zipfile.ZipFile(J.NEW + 'nl_bron/01-01-2016_31-12-2025.zip'); u = pd.read_csv(z.open('01-01-2026_31-12-2025/Netwerkgegevens/juncties.txt'), usecols=['JTE_ID', 'SLE_TYPE', 'SLE_NUMMER'], dtype={'SLE_TYPE': str}).drop_duplicates('JTE_ID', keep='last').set_index('JTE_ID'); out = []
n2 = lambda k: int((k * (k - 1) // 2).sum())      # pairs of nodes in groups of size k
for join in (0, 5, 10, 15, 20, 25, 30, 40, 50):
    g, _ = J.group(r, join); q = u.reindex(pd.Series(g.index).str[4:].astype('int64').values); truth = pd.Series(np.where(q.SLE_TYPE.eq('K').values, q.SLE_NUMMER.fillna(0).astype('int64').values, -np.arange(1, len(g) + 1))); d = pd.DataFrame(dict(g=g.values, t=truth.values)); a, b, c = n2(d.g.value_counts()), n2(d.t.value_counts()), n2(d.groupby(['g', 't']).size())
    out.append(dict(join_m=join, nodes=len(d), groups=d.g.nunique(), groups_source=d.t.nunique(), pairs_rule=a, pairs_source=b, pairs_both=c, precision=round(c / a, 4), recall=round(c / b, 4), f1=round(2 * c / (a + b), 4)))
t = pd.DataFrame(out); t.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result_junctions.csv'), index=False); print(t.to_string())
