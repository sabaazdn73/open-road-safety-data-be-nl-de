# Marks months of the Verkeerscentrum in which the volume of a motorway stretch breaks the balance with the stretch beside it for a year or more. The volumes themselves are not changed.
# Usage: python add_balance.py (after add_ramps.py, before add_traffic.py; run again, it gives the same result)
"""The number of a stretch names its two ends (BE-V<first end><second end, six digits>), so the stretches before and after it are known from the source.
Two conditions, both on the values of the source alone:
1. Out of line. The ratio of the volume to that of the stretches beside it (first those that share an end, then the nearest ones of the same road and direction within 15 km, four in all, with 36 months or more in common) differs by more than 20% from
   its own median over all months, for at least two of these stretches and at least three quarters of them. Twelve such months or more in one period, with gaps of at most two months.
2. Out of balance. In at least half of the months of that period the volume is more than 5% on the wrong side of a stretch that shares an end with it. Between two interchanges a road carries at least as much as inside the interchange next to it, between its exit and its entry;
   and after the first of two entries it carries at least as much as before it.
The period is extended at both ends while the ratio stays more than 10% off. Other months of the same stretch are marked where both conditions hold in the month itself.
Works or a new road can change the first condition. The second one holds for any traffic, unless vehicles leave or join the road between two ends that the source does not name, for example at a closure. A mark says that the volume needs a look and not that the counter was broken."""
from common import *
from pyproj import Transformer
NOTE = 'out of balance with the stretch beside it for a year or more'; ALL = 'motor vehicles per day'
def periods(f, least=12, gap=2):
    """first and last row of each run of true rows with at most gap false rows in between and at least least true ones"""
    k = np.flatnonzero(f); g = np.split(k, np.flatnonzero(np.diff(k) > gap + 1) + 1) if len(k) else []; return [(a[0], a[-1]) for a in g if len(a) >= least]
def find(s, v):
    """s: main carriageways of count_sites; v: their volumes per month. One row per period"""
    s = s.assign(a=s.site_id.str[4:-6].astype(int), b=s.site_id.str[-6:].astype(int), way=s.road.fillna('') + '|' + s.direction.fillna('').str.split('/').str[1].fillna('')); x, y = Transformer.from_crs(WGS, L72, always_xy=True).transform(s.lon.values, s.lat.values); s['x'], s['y'] = x, y
    P = v.pivot(index=['year', 'month'], columns='site_id', values='value'); P = np.log(P.where(P > 0)); s = s[s.site_id.isin(P.columns)].set_index('site_id', drop=False); last, first, same = (s.groupby(k).site_id.agg(list).to_dict() for k in ('b', 'a', 'way')); name = s.name.astype(object).fillna('').str.lower()
    between, inside = name.str.startswith('van '), name.str.startswith(('complex', 'parking', 'tussen')); two, one = name.str.contains('tussen beide opritten'), name.str.contains('tussen afrit en oprit'); R = []; n = 0
    for i in s.site_id:
        before, after = [k for k in last.get(s.a[i], []) if k != i], [k for k in first.get(s.b[i], []) if k != i]; touch = before + after; d = pd.Series(np.hypot(s.x[same[s.way[i]]] - s.x[i], s.y[same[s.way[i]]] - s.y[i])).drop([i, *touch], errors='ignore'); d = d[d <= 15000].sort_values(kind='stable')
        r = P[touch + list(d.index)].rsub(P[i], axis=0); r = r.loc[:, r.notna().sum() >= 36].iloc[:, :4]
        if r.shape[1] < 2: continue
        n += 1; e = r - r.median(); m = e.notna().sum(axis=1); mid = e.median(axis=1).values
        for sign in (-1, 1):
            far = (sign * e > np.log(1.2)).sum(axis=1)
            for p, q in periods(((far >= 2) & (far >= .75 * m)).values):
                # stretches that must carry less (sign -1) or more (sign 1) than this one
                rule = [k for k in touch if (between[i] and inside[k] if sign < 0 else inside[i] and between[k])] + [k for k in (before if sign < 0 else after) if (two[i] and one[k] if sign < 0 else one[i] and two[k])]
                off = (sign * P[rule].rsub(P[i], axis=0) > np.log(1.05)) if rule else None; wrong = off.iloc[p:q + 1].mean(axis=0).max() if rule else 0.
                while p > 0 and sign * mid[p - 1] > np.log(1.1): p -= 1
                while q < len(P) - 1 and sign * mid[q + 1] > np.log(1.1): q += 1
                more = [P.index[z] for z in np.flatnonzero(((far >= 2) & (far >= .75 * m)).values & off.any(axis=1).values) if not p <= z <= q] if wrong >= .5 else []
                R.append(dict(site_id=i, first=P.index[p], last=P.index[q], ratio=np.exp(np.nanmedian(mid[p:q + 1])), months_out_of_balance=wrong, marked=wrong >= .5, other_months=more))
    print('stretches compared', n, 'of', len(s)); return pd.DataFrame(R)
if __name__ == '__main__':
    s = pd.read_parquet(OUT + 'data/count_sites/BE.parquet'); s = s.astype({k: object for k in s if str(s[k].dtype) in ('category', 'str', 'string')}); s = s[s.source_id.eq('verkeerscentrum') & s.road_part.eq('main carriageway')]
    p = OUT + 'data/counts/BE.parquet'; w = pd.read_parquet(p, columns=['site_id', 'year', 'month', 'quantity', 'value', 'note', 'value_plausible']); w = w.astype({k: object for k in ('site_id', 'quantity', 'note', 'value_plausible')}); own = w.site_id.isin(s.site_id)
    old = w.note.fillna('').str.endswith(NOTE); w.loc[old, 'value_plausible'] = 'yes'; w.loc[old, 'note'] = [t[:-len(NOTE)].rstrip('; ') or None for t in w.note[old]]      # a second run starts from the state before the first
    f = find(s, w[own & w.quantity.eq(ALL)]); print(f.assign(ratio=f.ratio.round(2), months_out_of_balance=f.months_out_of_balance.round(2)).to_string()); k = w.year.astype(int) * 12 + w.month.astype(float); hit = np.zeros(len(w), bool)
    for q in f[f.marked].itertuples(): hit |= (w.site_id.eq(q.site_id) & k.between(q.first[0] * 12 + q.first[1], q.last[0] * 12 + q.last[1])).values | (w.site_id.eq(q.site_id) & k.isin([a * 12 + b for a, b in q.other_months])).values
    hit &= w.value_plausible.eq('yes').values      # a month that has a mark already keeps it as it is
    w.loc[hit, 'value_plausible'] = 'doubtful'; w.loc[hit, 'note'] = [f'{t}; {NOTE}' if isinstance(t, str) and t else NOTE for t in w.note[hit]]; print('values marked', int(hit.sum()), 'of', w.site_id[hit].nunique(), 'stretches')
    t = pq.read_table(p); vals = {'note': pa.array(w.note.where(w.note.notna(), None).tolist(), pa.string())}; c = t['value_plausible'].type; vals['value_plausible'] = pa.array(w.value_plausible.where(w.value_plausible.notna(), None).tolist(), pa.string()).dictionary_encode() if pa.types.is_dictionary(c) else pa.array(w.value_plausible.where(w.value_plausible.notna(), None).tolist(), c)
    for n, a in vals.items(): i = t.column_names.index(n); t = t.set_column(i, t.schema.field(i), a.cast(t.schema.field(i).type))
    pq.write_table(t, p, compression='zstd', row_group_size=50000)
