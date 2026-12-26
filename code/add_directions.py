# The counting place in the other direction of the same road: field opposite_site_id of count_sites, for the sources that count one direction. Runs after all scripts that write counting places.
# Usage: python add_directions.py
# INWEVA: named by the source (VBN_ID_TGN of the network of 2025). Loops of AWV: the other loop of the same road and kilometre. Verkeerscentrum, main carriageways: the segment between the same two places in reverse order, or the other direction of the same interchange. Flevoland: the same two crossings in reverse order, less than 100 m apart.
# Only pairs in which each place is the single match of the other
from common import *
from add_inweva import dbf, ADD
def pairs(own, other):
    """own and other: series of keys by place. The place whose own key is the key wanted by another one."""
    own, other = own.dropna(), other.dropna(); one = own[~own.duplicated(keep=False)]; m = other.map(pd.Series(one.index, one.values)).dropna(); return m[[m.get(b) == a and a != b for a, b in m.items()]]
def two(s, key):
    """Exactly two places with one key and another direction."""
    g = s.assign(k=key).dropna(subset=['k']); g = g[(g.groupby('k').direction.transform('nunique') == 2) & (g.groupby('k').direction.transform('size') == 2)].sort_values(['k', 'direction']); a = g.index.values; return pd.Series(np.stack([a[1::2], a[::2]], 1).ravel(), a) if len(a) else pd.Series(dtype=object)
for cc in ('BE', 'NL'):
    t = pd.read_parquet(f'{OUT}data/count_sites/{cc}.parquet').set_index('site_id', drop=False); s = t.assign(name=t.name.astype(object).fillna(''), road=t.road.astype(object).fillna(''), direction=t.direction.astype(object).fillna(''), src=t.source_id.astype(str)); L = []
    if cc == 'BE':
        a = s[s.src == 'awv_loops']; L.append(two(a, a.road + '|' + a.name)); v = s[(s.src == 'verkeerscentrum') & (s.road_part == 'main carriageway')]
        x = v.name.str.extract(r'^van (.+) tot (.+) richting .+$'); L.append(pairs(v.road + '|' + x[0] + '|' + x[1], v.road + '|' + x[1] + '|' + x[0])); x = v.name.str.extract(r'^complex (.+) richting (.+)$'); L.append(two(v.assign(direction=x[1]), v.road + '|' + x[0]))
    else:
        a = dbf(zipfile.ZipFile(ADD + 'INWEVA_2025.zip').read('INWEVA_2025/INWEVA_2025_netwerk/INWEVA2025.dbf'), 'utf-8'); k = a['VBN_ID_TGN'].ne(''); o = pd.Series(('NL-I' + a['VBN_ID_TGN'][k]).values, ('NL-I' + a['VBN_ID'][k]).values); o = o[o.index.isin(s.index) & o.isin(s.index)]; L.append(o[[o.get(b) == a_ for a_, b in o.items()]])
        f = s[s.src == 'flevoland_counts']; x = f.name.str.extract(r'^\S+ na (.+?) ri (.+?)(?: thv hmp .*)?$'); p = pairs(f.road + '|' + x[0] + '|' + x[1], f.road + '|' + x[1] + '|' + x[0]); L.append(p[np.hypot((f.lon[p.index].values - f.lon[p.values].values) * 67500, (f.lat[p.index].values - f.lat[p.values].values) * 111250) < 100])
    m = pd.concat([q for q in L if len(q)]); assert m.index.is_unique and (m.index == m.map(m).values).all(); print(cc, 'places with the other direction', s.src.reindex(m.index).value_counts().to_dict())
    extend('count_sites', cc, pd.DataFrame(dict(opposite_site_id=t.site_id.map(m).astype(object).values)), ['opposite_site_id'])
