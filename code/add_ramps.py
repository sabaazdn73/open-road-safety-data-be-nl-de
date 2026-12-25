# Adds two sources to the counting places and counts of Belgium: the interchanges and the on and off ramps of the motorways (Vlaams Verkeerscentrum, per month from 2013)
# and the count files of the open layer Telposten of AWV (2013 to 2018). Runs after add_counts.py on the tables that are there; run again, it replaces its own rows.
# Usage: python add_ramps.py
from common import *
import csv
SRC = 'awv_telposten'; VP, SP = 'raw_be_nl_de/be_verkeerscentrum_ramps/verkeerscentrum_segments_ramps_2012_2026.json.gz', 'raw_be_nl_de/be_awv_telposten_2018/'
o, w = pd.read_parquet(OUT + 'data/count_sites/BE.parquet'), pd.read_parquet(OUT + 'data/counts/BE.parquet'); obj = lambda a: a.astype({k: object for k in a if str(a[k].dtype) == 'category'}); o, w = obj(o), obj(w)
NOTE = 'listed by the source as interchange in this month'; NOTE2 = 'listed by the source as on or off ramp in this month'
if 'road_part' in o: own = o.source_id.eq(SRC) | o.source_id.eq('verkeerscentrum') & o.road_part.isin(['interchange', 'on or off ramp']); w = w[~w.site_id.isin(o.site_id[own]) & w.note.ne(NOTE)]; o = o[~own]
# 1. Verkeerscentrum. Category 1: main carriageway (already there from counts.py), 2: interchange, 3: on or off ramp. Class 6: vehicles up to 6.9 m, 7: longer
j = json.loads(gzip.open(RAW + VP).read()); v = pd.DataFrame([r.split('|') for r in j['rows']], columns=['year', 'month', 'cls', 'cat', 'seg', 'value']).drop_duplicates()      # the service gives some months of 2024 twice, with the same values
v['value'] = v.value.astype(float); v[['year', 'month']] = v[['year', 'month']].astype(int); t = v.pivot(index=['cat', 'seg', 'year', 'month'], columns='cls', values='value'); print('months', len(t), 'without one of the two classes', int(t.isna().any(axis=1).sum()))
t = pd.DataFrame(dict(all=t['6'] + t['7'], long=t['7'])).reset_index(); old = o[o.source_id == 'verkeerscentrum'].site_id.str[4:]
m = t[t.cat == '1'].merge(w[(w.source_id == 'verkeerscentrum') & (w.quantity == 'motor vehicles per day')].assign(seg=lambda d: d.site_id.str[4:])[['seg', 'year', 'month', 'value']], on=['seg', 'year', 'month']); print('main carriageways, months in both readings', len(m), 'largest difference', (m['all'] - m.value).abs().max(), 'vehicles per day')
gg = {str(a): (b or '', c or '', g) for a, b, c, g in j['segments']}; V = json.load(open(RAW + 'verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json'))['geometry']
for lay in sorted(V, reverse=True):
    for f in V[lay]: gg.setdefault(str(f['id']), (f['code'] or '', f['name'] or '', f['g']))
r = t[t.cat != '1']; both = sorted(set(r.seg) & set(old)); r = r[r.seg.isin(gg) | r.seg.isin(both)]; print('segments of interchanges and ramps without a drawn place, left out', t[(t.cat != '1') & ~t.seg.isin(r.seg)].seg.nunique(), '; already there as main carriageway', len(both))
n = r[~r.seg.isin(both)]; part = n.sort_values(['year', 'month']).drop_duplicates('seg', keep='last').set_index('seg').cat.map({'2': 'interchange', '3': 'on or off ramp'}); ids = sorted(part.index)
p = [shapely.geometry.shape(gg[s][2]).buffer(0).representative_point() for s in ids]; lon, lat = to_wgs([a.x for a in p], [a.y for a in p], L72); vr = lambda c: (lambda q: q[1][0] + q[1][1:].zfill(3) + '0' if q else '')(re.match(r'([ABNRE]\d+)', c))
s1 = pd.DataFrame(dict(site_id=['BE-V' + s for s in ids], name=[gg[s][1] for s in ids], road=[vr(gg[s][0]) for s in ids], direction=[gg[s][0] for s in ids], lon=lon, lat=lat, source_id='verkeerscentrum', road_part=[part[s] for s in ids]))
have = set(zip(*w[w.source_id == 'verkeerscentrum'][['site_id', 'year', 'month']].astype({'year': int, 'month': 'Int64'}).values.T)); q = r[r.seg.isin(both)]; q = q[[('BE-V' + a, b, c) not in have for a, b, c in zip(q.seg, q.year, q.month)]]; print('months added to main carriageways that the source lists as interchange for some time', len(q))
k_ = n.cat.map({'2': 'interchange', '3': 'on or off ramp'}); other = k_.values != n.seg.map(part).values; print('months in which a place has another category than in its last month', int(other.sum()), 'places', n.seg[other].nunique())
q = pd.concat([n.assign(note=np.where(other, np.where(n.cat == '3', NOTE2, NOTE), None)), q.assign(note=NOTE)], ignore_index=True)
# doubtful: the rule of counts.py for the main carriageways, and a month without any vehicle
md = q.groupby(['seg', 'year'])['all'].transform('median'); bad = {'all': (q['all'] < .1 * md) | q['all'].eq(0), 'long': (q.long < .005 * q['all']) & (q['all'] > 5000)}
c1 = pd.concat([pd.DataFrame(dict(site_id='BE-V' + q.seg, year=q.year, month=q.month, quantity=lab, value=q[k].round(0), period='mean of all days of the month', directions='one', method='observed, calculated by the source', note=q.note, value_plausible=np.where(bad[k], 'doubtful', 'yes'), source_id='verkeerscentrum')) for k, lab in (('all', 'motor vehicles per day'), ('long', 'vehicles longer than 6.9 m per day'))], ignore_index=True); print('doubtful', {k: int(b.sum()) for k, b in bad.items()})
# 2. Telposten of AWV: 20 permanent loops per hour (2013 to 2016) and 37 posts of one or two weeks per quarter of an hour (2017 and 2018). The row "Assen" is the sum of the fifteen vehicle classes, so vehicles and not axles
# The files of the permanent loops write 0 for the hours in which a loop was out of order. A day with eight or more such hours is left out; the mean of the other days equals the yearly value that AWV gives itself
P = pd.read_parquet(OUT + 'data/reference_points/BE.parquet'); P = P[P.source_id.astype(str) == 'awv_reference_points']; P = {k: g for k, g in P.groupby(P.road.astype(str))}; S, C = [], []; loops = o[o.source_id == 'awv_loops'].set_index('site_id')
F = []
for f in json.load(open(RAW + SP + 'telposten.geojson'))['features']:
    a = f['properties']; g = re.match(r'(\S+) : ([\d.]+)(?: \(([-+]?[\d.]+)\))?', a['Gewestweg_met_bijhorend_referentiepunt']); F.append((a['Telpostnummer'], g[1], float(g[2]), a['Gewestweg_met_bijhorend_referentiepunt'], (a['Rijrichting'] or '').strip(), a['Publicatie'].split('/')[-1]))
F = pd.DataFrame(F, columns='post road km text direction file'.split()); F['n'] = F.groupby([F.post.str[:2], 'road', 'km']).post.transform('size')
for x in F.itertuples():
    d = pd.read_csv(RAW + SP + x.file); short = 'Assen' in set(d.Type)
    if short: z = d.pivot(index='Datum', columns='Type', values='Waarde'); assert (z[[k for k in z if k.startswith('Type ')]].sum(axis=1) + z.Andere == z.Assen).all() or x.post
    d = d[d.Type.eq('Assen' if short else 'Intensiteit') & d.Waarde.notna()]; d['zero'] = d.Waarde.eq(0); day = d.groupby(d.Datum.str[:10]).agg(sum=('Waarde', 'sum'), size=('Waarde', 'size'), zero=('zero', 'sum')); day = day[(day['size'] == (96 if short else 24)) & (short | (day.zero < 8))]['sum']; y = day.groupby(day.index.str[:4].astype(int)).agg(['mean', 'size'])
    ident = x.road; same = f'BE-A1{int(x.post[4:]):04d}' if x.post.startswith('LI01') else None; same = same if same in loops.index else None; note = []
    if same: lo, la = loops.lon[same], loops.lat[same]
    else:
        g = P.get(ident); g = g if g is not None and (g.km - x.km).abs().min() <= .6 else P.get(ident[:-1] + ('1' if ident[-1] == '2' else '2')); assert g is not None and (g.km - x.km).abs().min() <= .6, x.text
        if g.road.iloc[0] != ident: note.append('place of the same kilometre on the other carriageway')
        i = (g.km - x.km).abs().idxmin(); lo, la = g.lon[i], g.lat[i]
    lanes = short and x.n > 1; part_ = 'ramp or link road' if ident[5:] not in ('001', '002') else 'lanes at a junction' if lanes else 'main carriageway'
    if lanes: note.append(f'one of {x.n} posts at this kilometre, each for a part of the lanes')
    S.append((f'BE-P{x.post}', x.text, ident[:5], x.direction, lo, la, SRC, part_, '; '.join(note) or None, same))
    C.append(pd.DataFrame(dict(site_id=f'BE-P{x.post}', year=y.index, quantity='motor vehicles per day', value=y['mean'].round(1).values, period='mean of the days counted in the year', directions='part of one direction' if lanes else 'one', method='observed', days_counted=y['size'].values, value_plausible=None, source_id=SRC)))
for c_ in C:      # a permanent loop: more than three times above or below the median of its years, the rule of counts.py for awv_loops
    if c_.site_id.iloc[0].startswith('BE-PLI'): md_ = c_.value.median(); c_['value_plausible'] = np.where((len(c_) >= 3) & ((c_.value > 3 * md_) | (c_.value * 3 < md_)), 'no', 'yes')
s2 = pd.DataFrame(S, columns='site_id name road direction lon lat source_id road_part note same_counter_as'.split()); c2 = pd.concat(C, ignore_index=True); print('posts of AWV', len(s2), s2.road_part.value_counts().to_dict(), 'the same counter as a loop in the table', int(s2.same_counter_as.notna().sum()))
k = c2.merge(s2[['site_id', 'same_counter_as']]).dropna(subset=['same_counter_as']).merge(w[(w.source_id == 'awv_loops') & w.value_plausible.isin(['yes'])][['site_id', 'year', 'value']], left_on=['same_counter_as', 'year'], right_on=['site_id', 'year'], suffixes=('', '_l')); k['r'] = k.value / k.value_l; print('years of the same counter in both sources', len(k), 'median ratio', round(k.r.median(), 3), 'within 10%', round((k.r.between(.9, 1.1)).mean(), 2)); print(k[~k.r.between(.9, 1.1)][['site_id', 'year', 'days_counted', 'value', 'value_l', 'r']].to_string())
s = pd.concat([s1, s2], ignore_index=True); s['country'] = 'BE'; s['nuts3'] = nuts3(s.lon, s.lat, 'BE'); c = pd.concat([c1, c2], ignore_index=True); nu = pd.concat([o[['site_id', 'nuts3']], s[['site_id', 'nuts3']]]).set_index('site_id').nuts3; c['nuts3'] = c.site_id.map(nu); print('places without a region', int(s.nuts3.isna().sum()))
if 'road_part' not in o: o['road_part'] = np.where(o.source_id.eq('verkeerscentrum'), 'main carriageway', None)
s = pd.concat([o, s.reindex(columns=list(o.columns))], ignore_index=True); c = pd.concat([w, c.reindex(columns=list(w.columns))], ignore_index=True); g = c.groupby('site_id').year.agg(['min', 'max', 'size']); s['first_year'], s['last_year'], s['values'] = (s.site_id.map(g[k]) for k in ('min', 'max', 'size'))
c['year'] = c.year.astype('int16')
for k in ('month', 'days_counted'): c[k] = pd.to_numeric(c[k]).round().astype('Int32')
assert s.site_id.is_unique and not c.duplicated(['site_id', 'year', 'month', 'day', 'quantity']).any()
save(s, 'count_sites', 'BE'); save(c, 'counts', 'BE', ('nuts3', 'site_id', 'year', 'month'))
