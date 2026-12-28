# Traffic counts: counting places and values, one long table per country. The loops of AWV are in add_loops.py, which runs after this script.
# Usage: python counts.py
from common import *
S, C = {k: [] for k in ('BE', 'NL', 'DE')}, {k: [] for k in ('BE', 'NL', 'DE')}
VC = ['site_id', 'year', 'month', 'day', 'quantity', 'value', 'period', 'directions', 'method', 'days_counted', 'value_plausible']
def as_before(d, t, c, key, sort):
    """The rows keep the order of the table that is there, so that two versions can be compared line by line. Without a table: sorted."""
    f = f'{OUT}data/{t}/{c}.parquet'
    if not os.path.exists(f): return d, sort
    k = lambda q: list(q[key].astype(object).where(q[key].notna(), None).itertuples(index=False, name=None)); o = {v: i for i, v in enumerate(k(pd.read_parquet(f, columns=key)))}; d = d.copy(); d.index = pd.Index([o.get(v, len(o)) for v in k(d)], name='before'); return d, ('before',)
def site(cc, **k): S[cc].append(pd.DataFrame(k))
def cnt(cc, **k): C[cc].append(pd.DataFrame(k).reindex(columns=VC))
# Verkeerscentrum 2013 to 2026
V = json.load(open(RAW + 'verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json')); gg = {}
for lay in sorted(V['geometry']):
    for f in V['geometry'][lay]: gg[str(f['id'])] = (f['code'] or '', f['name'] or '', f['g'])
used = {s for v in V['values'].values() for s, _ in v}; ids = [s for s in sorted(used) if s in gg]; p = [shapely.geometry.shape(gg[s][2]).buffer(0).representative_point() for s in ids]; lon, lat = to_wgs([a.x for a in p], [a.y for a in p], L72)
vr = lambda c: (lambda m: m[1][0] + m[1][1:].zfill(3) + '0' if m else '')(re.match(r'([ABNRE]\d+)', c))
site('BE', site_id=['BE-V' + s for s in ids], name=[gg[s][1] for s in ids], road=[vr(gg[s][0]) for s in ids], direction=[gg[s][0] for s in ids], lon=lon, lat=lat, source_id='verkeerscentrum'); ok = set(ids); R = []
for k, v in V['values'].items():
    vk, wc, yy, mm = k.split('_')
    R += [('BE-V' + s, int(yy), int(mm), 'motor vehicles per day' if vk == '8' else 'vehicles longer than 6.9 m per day', float(x)) for s, x in v if s in ok]
q = pd.DataFrame(R, columns='site_id year month quantity value'.split()).drop_duplicates(['site_id', 'year', 'month', 'quantity']); del R, V
# doubtful: a month with less than a tenth of the median volume of its year (segment closed or not measured), and a share of long vehicles below 0.5% at more than 5,000 vehicles per day (the length was not measured)
m_ = q.quantity.eq('motor vehicles per day'); a_ = q[m_].set_index(['site_id', 'year', 'month']).value; k_ = pd.MultiIndex.from_frame(q[['site_id', 'year', 'month']]); all_ = a_.reindex(k_).values; md = a_.groupby(level=[0, 1]).median().reindex(pd.MultiIndex.from_frame(q[['site_id', 'year']])).values
q['value_plausible'] = np.where(m_ & (q.value.values < .1 * md) | ~m_ & (q.value.values < .005 * all_) & (all_ > 5000), 'doubtful', 'yes'); print('Verkeerscentrum, doubtful volumes and long vehicles', int((q.value_plausible.eq('doubtful') & m_).sum()), int((q.value_plausible.eq('doubtful') & ~m_).sum()))
cnt('BE', site_id=q.site_id, year=q.year, month=q.month, quantity=q.quantity, value=q.value, period='mean of all days of the month', directions='one', method='observed, calculated by the source', value_plausible=q.value_plausible); del q
# Straatvinken 2019 to 2026
if use('straatvinken'):
    fr = pd.concat([pd.read_excel(f).assign(edition=int(re.search(r'SV(\d{4})', f)[1])) for f in sorted(glob.glob(RAW + 'straatvinken_2019_2026/raw/*.xls'))], ignore_index=True)
    def dec(v, k):
        s = repr(float(v)); s = s[:-2] if s.endswith('.0') else s
        if 'e' in s: s = str(int(float(v)))
        s = s.replace('.', ''); return float(s[:k] + '.' + s[k:])
    fr = fr[fr.latWGS84.notna() & fr.lonWGS84.notna()]; la = np.array([dec(v, 2) for v in fr.latWGS84]); lo = np.array([dec(v, 1) for v in fr.lonWGS84]); inside = (la > 50.6) & (la < 51.6) & (lo > 2.4) & (lo < 6.0); print('Straatvinken', len(fr), 'inside Flanders box', int(inside.sum()))
    fr, la, lo = fr[inside].reset_index(drop=True), la[inside], lo[inside]; sid = 'BE-S' + fr.edition.astype(str) + '_' + fr.IDsv.astype(str).str.replace(r'^SV\d+_?', '', regex=True); n = sid.groupby(sid).cumcount(); sid = sid + np.where(n > 0, 'b' + n.astype(str), '')
    site('BE', site_id=sid, name=fr.StreetName.astype(str).str.strip(), road='', direction='both', lon=lo.round(6), lat=la.round(6), source_id='straatvinken')
    for col, lab in (('mot', 'motor vehicles in 1 hour'), ('truck', 'lorries in 1 hour'), ('bus', 'buses and trams in 1 hour'), ('van', 'vans in 1 hour'), ('car', 'cars in 1 hour'), ('bike', 'cyclists in 1 hour'), ('walk', 'pedestrians in 1 hour')):
        cnt('BE', site_id=sid, year=fr.edition, month=5, day=fr.DateCount.dt.strftime('%Y-%m-%d'), quantity=lab, value=fr[['truck', 'bus', 'van', 'car']].sum(axis=1) if col == 'mot' else fr[col], period='17:00 to 18:00 on one Thursday', directions='both', method='observed by volunteers', days_counted=1)
# Telraam, all three countries, 13 October 2026, 7:00 to 19:00
J = json.load(open(RAW + 'map/telraam_be_nl_de_2026-10.json')); q = pd.DataFrame([x.split('|') for x in J['hours']], columns=J['fields'].split('|')); q[['day', 'utc_hour']] = q[['day', 'utc_hour']].astype(int); q[['cars', 'heavy']] = q[['cars', 'heavy']].astype(float)
w = q[(q.day == 13) & q.utc_hour.between(5, 16)].groupby('site').agg(n=('utc_hour', 'nunique'), car=('cars', 'sum'), heavy=('heavy', 'sum')); w = w[(w.n == 12) & w.index.isin(J['lines'])]
mid = {k: shapely.LineString(v).interpolate(.5, normalized=True) if len(v) > 1 else shapely.Point(v[0]) for k, v in J['lines'].items()}
lo, la = np.array([mid[k].x for k in w.index]), np.array([mid[k].y for k in w.index]); reg_ = regions(); tr = shapely.STRtree(reg_.geometry.values); cc = np.full(len(w), None, object); a, b = tr.query(shapely.points(lo, la), predicate='within'); cc[a] = reg_.country.values[b]
for c in ('BE', 'NL', 'DE'):
    m = cc == c; i = (c + '-T' + pd.Series(w.index[m])).values; site(c, site_id=i, name='', road='', direction='both', lon=lo[m].round(6), lat=la[m].round(6), source_id='telraam')
    for lab, v in (('motor vehicles in 12 hours', w.car[m] + w.heavy[m]), ('heavy vehicles in 12 hours', w.heavy[m])): cnt(c, value_plausible=np.where((w.car[m] + w.heavy[m]) == 0, 'doubtful', None), site_id=i, year=2026, month=10, day='2026-10-13', quantity=lab, value=v.round(0).values, period='7:00 to 19:00 on one Tuesday', directions='both', method='observed by sensor', days_counted=1)
# Netherlands: Zuid-Holland 2010 to 2025 (the national roads are in add_inweva.py)
def midline(l):
    l = l if isinstance(l[0][0], (int, float)) else max(l, key=len)
    return shapely.LineString(l).interpolate(.5, normalized=True) if len(l) > 1 else shapely.Point(l[0])
unknown0 = lambda v, all_: v.where(~(v.eq(0) & (all_ > 1000)))      # no heavy vehicle on a road with more than 1,000 vehicles per day: the source uses 0 for not known
q = pd.read_csv(RAW + 'map/nl_zuid_holland_meetvakken_2010_2025.csv', dtype=str); zm = {r[0]: midline(r[5]) for r in json.load(open(RAW + 'map/zh_map.json'))}; k_ = q.Meetpunt.where(q.Meetpunt.isin(zm) & ~q.Meetpunt.duplicated()); q['key'] = k_.where(k_.notna(), q.Meetpunt_tekst.where(~q.Meetpunt_tekst.isin(k_.dropna()))); q = q[q.key.notna() & q.Meetpunt_tekst.isin(zm)].drop_duplicates('key')      # the line belongs to Meetpunt_tekst; the key stays Meetpunt where the versions before 1.5.0 had it
site('NL', site_id=('NL-Z' + q.key).values, name=q.Wegvak_hmp_oplopend.values, road=q.Wegnummer.values, direction='both', lon=[zm[k].x for k in q.Meetpunt_tekst], lat=[zm[k].y for k in q.Meetpunt_tekst], source_id='zuid_holland_counts')
for y in range(2010, 2026):
    if f'totaal_{y}' in q: v = pd.to_numeric(q[f'totaal_{y}'], errors='coerce'); m = v > 0; a_, b_ = (pd.to_numeric(q[f'{k}_{y}'], errors='coerce') for k in ('heen', 'terug')); w_ = (a_ > 0) & (b_ > 0) & ((v - a_ - b_).abs() > .05 * v); cnt('NL', site_id='NL-Z' + q.key[m], year=y, quantity='motor vehicles per day', value=v[m].round(0), period='mean of all days of the week', directions='both', method='observed', value_plausible=np.where(w_[m], 'doubtful', None))      # doubtful: the total is not the sum of the two directions
# Germany: census of North Rhine-Westphalia 2021
q = pd.DataFrame(json.load(open(RAW + 'map/nrw_map.json')), columns='id road cls dtv sv method line'.split()); q = q[q.dtv > 0]; q = q.assign(n=q.groupby('id').cumcount()); i = 'DE-N' + q.id.astype(str) + np.where(q.n > 0, '-' + (q.n + 1).astype(str), ''); p = [midline(x) for x in q.line]
site('DE', site_id=i.values, name='', road=q.road.values, direction='both', lon=[a.x for a in p], lat=[a.y for a in p], source_id='nrw_census_2021')
for col, lab in (('dtv', 'motor vehicles per day'), ('sv', 'heavy vehicles per day')): cnt('DE', site_id=i, year=2021, quantity=lab, value=unknown0(q[col], q.dtv), period='mean of all days of the year', directions='both', method=q.method.map({'a': 'permanent counter', 'm': 'manual count', 't': 'temporary counter'}))
for c in S:
    s = pd.concat(S[c], ignore_index=True)
    for k in ('name', 'road', 'direction'): s[k] = s[k].where(s[k].fillna('') != '')      # no text is an empty cell
    s.insert(1, 'country', c); s.insert(2, 'nuts3', nuts3(s.lon, s.lat, c)); assert s.site_id.is_unique, c
    v = pd.concat(C[c], ignore_index=True); v = v[v.value.notna()]; v['month'] = pd.to_numeric(v.month).astype('Int8'); v['year'] = v.year.astype('int16'); v['days_counted'] = pd.to_numeric(v.days_counted).where(lambda x: x != 0).astype('Int32'); v = v.merge(s[['site_id', 'nuts3', 'source_id']], on='site_id')      # a mean over 0 days: the number of days is not known
    v = tidy_counts(v)
    s = s.merge(v.groupby('site_id').agg(first_year=('year', 'min'), last_year=('year', 'max'), values=('value', 'size')).reset_index(), on='site_id', how='left').astype({'first_year': 'int16', 'last_year': 'int16'}); s, a_ = as_before(s, 'count_sites', c, ['site_id'], ('nuts3',)); v, b_ = as_before(v, 'counts', c, ['site_id', 'year', 'month', 'quantity'], ('nuts3', 'site_id', 'year')); save(s, 'count_sites', c, a_); save(v, 'counts', c, b_); print(s.source_id.value_counts().to_dict())
