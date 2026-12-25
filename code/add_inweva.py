# Volumes of the Dutch national roads, INWEVA 2012 to 2025 (Rijkswaterstaat, CC0). Reads the yearly files, takes the rows of rws_inweva out of count_sites and counts, and adds them again.
# Usage: python add_inweva.py (after add_counts.py, or on the published files)
from common import *
import io, struct
ADD, YEARS = RAW + 'added_2026_12/inweva/', range(2012, 2026)
HOW = {'measured': 'observed', 'derived': 'derived from other counters by the road manager', 'model': 'model of the road manager', 'corrected': 'corrected by the road manager', '': 'published by the road manager, kind of value not explained'}
# How a volume was obtained. 2012 to 2015: one code for the total and the classes of length (sheet omschrijving of the files), read here for the total and for the classes. 2016 to 2023: a code for the total and one for the classes.
OLD, OLDH = {0: 'measured', 1: 'measured', 2: 'measured', 3: 'derived', 4: 'derived', 5: 'model', 6: 'corrected'}, {0: 'measured', 1: 'derived', 2: 'model', 3: 'derived', 4: 'model', 5: 'model', 6: 'corrected'}
KIND = {0: 'measured', 1: 'derived', 2: 'model', 3: 'corrected', 4: 'corrected', 5: 'corrected'}
def quality(s):      # 2024 and 2025: a quality figure, 90 and more mainly counted, 80 to 90 mainly deduced from other counters, below 80 mainly floating car data; or the word correctie (product description of 2024)
    q = num(s); return np.where(txt(s).str.lower().eq('correctie'), 'corrected', np.where(q >= 90, 'measured', np.where(q >= 80, 'derived', np.where(q.notna(), 'model', ''))))
num = lambda s: pd.to_numeric(pd.Series(s).astype(str).str.strip().str.replace(',', '.', regex=False), errors='coerce')
def mend(v):
    """Names that the source stored with broken letters (HeilooÃ«r Tolweg)"""
    try: return v.encode('latin1').decode('utf-8') if isinstance(v, str) and 'Ã' in v else v
    except UnicodeError: return v
txt = lambda s: pd.Series(s).astype(str).str.strip().replace({'nan': '', 'None': ''}).map(mend)
key = lambda s: num(s).astype('Int64').astype(str)

def dbf(b, code='latin1'):
    n, h, r = struct.unpack('<IHH', b[4:12]); f, p = [], 32
    while b[p] != 13: f.append((b[p:p + 11].split(b'\0')[0].decode('latin1').upper(), b[p + 16])); p += 32
    a = np.frombuffer(b, dtype=np.dtype([('del', 'S1')] + [(f'{k}~{i}', f'S{w}') for i, (k, w) in enumerate(f)]), count=n, offset=h)
    return {k: pd.Series(np.char.strip(np.char.decode(a[f'{k}~{i}'], code, 'replace'))) for i, (k, w) in enumerate(f)}

def lines(b):
    """The lines of a shapefile, in RD coordinates, one list of parts per record."""
    p, out = 100, []
    while p < len(b):
        q = p + 8; p = q + 2 * struct.unpack('>I', b[p + 4:p + 8])[0]
        if struct.unpack('<I', b[q:q + 4])[0] not in (3, 13, 23): out.append([]); continue
        k, m = struct.unpack('<II', b[q + 36:q + 44]); s = list(struct.unpack(f'<{k}I', b[q + 44:q + 44 + 4 * k])) + [m]; xy = np.frombuffer(b, '<f8', 2 * m, q + 44 + 4 * k).reshape(-1, 2)
        out.append([shapely.LineString(xy[s[i]:s[i + 1]]) for i in range(k) if s[i + 1] - s[i] > 1])
    return out

def not_main_2017():
    """Numbers of the sections of 2017 that are no main carriageway."""
    z = zipfile.ZipFile(ADD + 'INWEVA_2017.zip'); d = pd.read_excel(io.BytesIO(z.read(next(i for i in z.namelist() if re.search('weekdag', i, re.I) and not re.search('uren', i, re.I) and i.lower().endswith('xlsx')))), sheet_name=0); d.columns = [str(c).strip().lower().replace('-', '_') for c in d.columns]; return set(key(d.vias_baannr[txt(d.baantype_van).ne('HR')]))

def year(y):
    """Main carriageways of one year: number of the section, road, side, line, volumes of all days and the kind of the values."""
    z = zipfile.ZipFile(f'{ADD}INWEVA_{y}.zip'); N = z.namelist(); day = lambda n: re.search('weekdag', n, re.I) and not re.search('uren', n, re.I)
    s = next(i for i in N if i.lower().endswith('.dbf') and (day(i) or y >= 2024)); a = dbf(z.read(s), 'utf-8' if y >= 2024 else 'latin1'); G = lines(z.read(s[:-3] + 'shp')); W = [sum(l.length for l in g) for g in G]
    if y < 2024:
        d = pd.read_excel(io.BytesIO(z.read(next(i for i in N if day(i) and i.lower().endswith(('xlsx', 'xls'))))), sheet_name=0); d.columns = [str(c).strip().lower().replace('-', '_') for c in d.columns]
        g = lambda *k: d[next(i for i in k if i in d)]; code = num(g('bron_al', 'bron')); ty, to = txt(g('baantype_van')), txt(g('baantype_naar'))
        t = pd.DataFrame(dict(seg=key(g('vias_baannr', 'baannr')), road=txt(g('wegnr_van')).str.replace(r'\.0$', '', regex=True).str.lstrip('0'), side=txt(g('ri_van')).map({'L': 'Li', 'R': 'Re'}).fillna(''), a=txt(g('traject_van')), b=txt(g('traject_naar')),
            v=num(g('etmaal_al')), h=num(g('etmaal_l2')) + num(g('etmaal_l3')), kind=code.map(OLD if y < 2016 else KIND).fillna(''), kindh=(code.map(OLDH) if y < 2016 else num(g('bron_l123')).map(KIND)).fillna('')))
        # Gescheiden stands for HR in 2021
        main = ty.eq('HR') | (y == 2021) & ty.eq('Gescheiden')
        k = [i for i in a if re.match(r'(BAANNR|VIAS)', i) and 'TGN' not in i]; k = k[:1] if y >= 2020 else k      # up to 2019 a road link names the section of each direction
        q = pd.concat([pd.DataFrame(dict(seg=key(a[c]), link=np.arange(len(G)))) for c in k], ignore_index=True).drop_duplicates()
        if y < 2015:      # sections that begin at a roundabout, or have no type: main carriageway where the road links below them are
            w = pd.Series(W)[q.link].values * txt(a['BAANSUBSRT']).eq('HR')[q.link].values; hr = pd.Series(w, q.seg.values).groupby(level=0).sum() / pd.Series(pd.Series(W)[q.link].values, q.seg.values).groupby(level=0).sum(); main |= ty.isin(['NRB', 'MRB']) & (t.seg.map(hr) > .5) | ty.fillna('').eq('') & to.eq('HR')
        if y == 2016:      # the type of 2016 is that of the road before the section; the link list of the source names the function of the section itself
            f = pd.read_excel(io.BytesIO(z.read(next(i for i in N if 'Baankoppeling' in i)))); f = f[f.BAANFUNCTIE.eq('Hoofdrijbaan')]; main = t.seg.isin(set(key(f.BAANNR_2016))) & ~(ty.isin(['PST', 'VBS', 'VBR', 'VBD', 'VBW', 'VBI']) & t.seg.isin(not_main_2017()))
    else:
        d = pd.read_csv(io.BytesIO(z.read(next(i for i in N if day(i) and i.lower().endswith('csv')))), sep=';', dtype=str); d.columns = [c.strip().strip('\ufeff').upper() for c in d.columns]
        t = pd.DataFrame(dict(seg=txt(d.VBN_ID), v=num(d.AL_E_WK), h=num(d.L2_E_WK) + num(d.L3_E_WK), kind=quality(d.KWAL_AL), kindh=quality(d.KWAL_VC)))
        e = lambda *o: next((txt(a[i]) for i in o if i in a), pd.Series('', index=a['VBN_ID'].index))
        t = t.merge(pd.DataFrame(dict(seg=a['VBN_ID'], road=e('WEGNRHMP_B'), side=e('BPSZIJDE_B'), type=e('BNSUBSRT_B'), a=e('OMSTXT_B'), b=e('OMSTXT_E'), full=e('VBN_OMS_TX', 'VBNOMSTXT'), old=e('VIAS_BAAN', 'VIAS_BAAN_', 'VIAS_BN_ID'))).drop_duplicates('seg'), on='seg', how='left'); main = t.type.eq('HR')
        q = pd.DataFrame(dict(seg=a['VBN_ID'], link=np.arange(len(G))))
    t = t[main & (t.v > 0)]; q = q[q.seg.isin(set(t.seg))]; L = q.groupby('seg').link.agg(lambda i: shapely.line_merge(shapely.MultiLineString([p for j in i for p in G[j]])))
    t['line'] = t.seg.map(L[~shapely.is_empty(L.values)]); n = int(t.line.isna().sum()); t = t[t.line.notna()].reset_index(drop=True); assert t.seg.is_unique, y
    longest = [x if x.geom_type == 'LineString' else max(x.geoms, key=lambda l: l.length) for x in t.line]; m = shapely.line_interpolate_point(longest, .5, normalized=True); t['x'], t['y'], t['length'] = shapely.get_x(m), shapely.get_y(m), shapely.length(t.line.values); t['year'] = y
    print(y, len(t), 'main carriageways with a volume,', n, 'left out because the shapefile has no line for them'); return t

def links(y, T):
    """The pairs (section of the year before, section of year y) that the source itself gives."""
    if y == 2024: return [(o.strip(), s) for s, o in zip(T[y].seg, T[y].old) for o in re.split('[,;]', o) if o.strip()]
    if y >= 2020: return [(s, s) for s in set(T[y].seg) & set(T[y - 1].seg)]
    z = zipfile.ZipFile(f'{ADD}INWEVA_{y}.zip'); n = [i for i in z.namelist() if 'Netwerkmutaties/' in i and i.lower().endswith('xlsx') and re.search('koppeling|Baannummers', i)]; assert len(n) == 1, n
    b = pd.read_excel(io.BytesIO(z.read(n[0])), sheet_name=None, header=None, dtype=object); s = {k: v.iloc[1:] for k, v in b.items()}; f = next(iter(s.values())); P = lambda p, q: [(i, j) for i, j in zip(key(p), key(q)) if '<NA>' not in (i, j)]
    if y == 2013: c, d = next(v for k, v in s.items() if k.startswith('C.')), next(v for k, v in s.items() if k.startswith('D.')); return P(c[0], c[0]) + P(d[5], d[6])
    if y == 2014: return [i for c in (3, 4, 5) if c in f for i in P(f[c], f[0])]
    return P(f[1], f[0]) if y == 2015 else P(f[0], f[1])

def common(a, b, far):
    """The share of two lines that they have in common, within far metres: the lower of the two shares."""
    return np.minimum(shapely.length(shapely.intersection(a, shapely.buffer(b, far, quad_segs=2))) / shapely.length(a), shapely.length(shapely.intersection(b, shapely.buffer(a, far, quad_segs=2))) / shapely.length(b))

def pairs(y, T):
    """Sections of the year before and of year y that are one place: first by the links of the source, where 80% of the lines agree; then the same side, the same length (10%) and 90% of the line."""
    a, b = T[y - 1], T[y]; ia, ib = pd.Series(a.index, index=a.seg), pd.Series(b.index, index=b.seg); w = pd.DataFrame(links(y, T), columns=['p', 'q']).drop_duplicates(); w = w[w.p.isin(ia.index) & w.q.isin(ib.index)]; w = pd.DataFrame(dict(i=ia[w.p].values, j=ib[w.q].values))
    def best(w, least, far, taken):
        w = w[~w.i.isin(taken.i) & ~w.j.isin(taken.j)].copy(); w['c'] = common(a.line.values[w.i], b.line.values[w.j], far); w['m'] = np.hypot(a.x.values[w.i] - b.x.values[w.j], a.y.values[w.i] - b.y.values[w.j]); w = w[w.c >= least].sort_values(['c', 'm'], ascending=[False, True], kind='stable')
        one = w.drop_duplicates('i').merge(w.drop_duplicates('j')[['i', 'j']]); return pd.concat([taken, one[['i', 'j']]])      # each is the best match of the other
    none = pd.DataFrame(dict(i=[], j=[]), dtype=int); r = best(w, .8, 15, none)
    if 2017 <= y <= 2019: v = sorted(set(ia.index) & set(ib.index)); r = best(pd.DataFrame(dict(i=ia[v].values, j=ib[v].values)), .8, 15, r)      # the numbers of VIAS stay; the volume of the year before in the files follows them
    n1 = len(r)
    i, j = shapely.STRtree(b.line.values).query(a.line.values, predicate='dwithin', distance=5); k = (a.side.values[i] == b.side.values[j]) & (np.abs(np.log(a.length.values[i] / b.length.values[j])) < np.log(1.1)); r = best(pd.DataFrame(dict(i=i[k], j=j[k])), .9, 5, r)
    return dict(zip(a.seg.values[r.i.astype(int)], b.seg.values[r.j.astype(int)])), n1, len(r) - n1

def names(T, u):
    """Road of each place. Up to 2023 the files give the administrative number without a letter. The road of the network of 2025 or 2024 on the same line comes first, then the number where only one road has it today."""
    N = pd.concat([T[2025], T[2024]]); N = N[N.road.str.fullmatch(r'[AN]\d+[a-z]?')]; one = N.groupby(N.road.str[1:]).road.agg(['nunique', 'first']); one = one['first'][one['nunique'] == 1].to_dict() | {'835': 'N35', '783': 'A73', '708': 'A208', '838': 'N50'}      # numbers of the administration that are not on signs
    u = u.assign(road=u.road.str.replace(r'^B(?=\d)', '', regex=True)); o = u[~u.road.str.match('[A-Z]')]; i, j = shapely.STRtree(N.line.values).query(o.line.values, predicate='dwithin', distance=10); g = pd.DataFrame(dict(i=i, road=N.road.values[j], c=shapely.length(shapely.intersection(o.line.values[i], shapely.buffer(N.line.values[j], 10, quad_segs=2))) / o.length.values[i]))
    g = g.groupby(['i', 'road']).c.sum().reset_index().sort_values('c', ascending=False, kind='stable').drop_duplicates('i'); g = g[g.c >= .8]; now = pd.Series(g.road.values, index=o.index[g.i]); same = now.str[1:].eq(o.road.reindex(now.index)) | o.road.reindex(now.index).isin(['835', '838', '783', '708', '15'])
    now = now[same]; end = N.x[N.road.eq('A18')].max() + 500; east = o.road.isin(['15', '18']) & (o.x > end); print('end of the A18', round(end), 'first of the N18', round(N.x[N.road.eq('N18')].min())); print('road from the present network', len(now), 'of', len(o)); r = u.road.copy(); r[o.index] = [now.get(k, 'N18' if e else one.get(v, v)) for k, v, e in zip(o.index, o.road, east)]
    r[o.index[o.road.eq('58') & (o.x < 35000) & (o.y < 380000)]] = 'N58'      # the road through Schoondijke, 12 km from the A58
    # numbers that the rule above would give to a motorway some kilometres away: the old road through Steenbergen and Halsteren (4), the N208 at Noordwijkerhout and the road at Maasvlakte (1)
    free = o.index[~o.index.isin(now.index)]; q = o.loc[free]; r[free[q.road.eq('4') & (q.year < 2015) & (q.y < 410000)]] = '4'; r[free[q.road.eq('208') & (q.y < 480000)]] = 'N208'; r[free[q.road.eq('1') & (q.x < 80000)]] = '1'; return r      # 15 or 18 east of the end of the A18 at Varsseveld is the N18

if __name__ == '__main__':
    T = {y: year(y) for y in YEARS}; T[2025]['site'] = 'NL-I' + T[2025].seg
    for y in reversed(YEARS[1:]):
        m, n1, n2 = pairs(y, T); s = T[y - 1].seg.map(m).map(dict(zip(T[y].seg, T[y].site))); T[y - 1]['site'] = s.where(s.notna(), f'NL-I{y - 1}-' + T[y - 1].seg); assert T[y - 1].site.is_unique; print(y - 1, 'to', y, 'joined by the links of the source', n1, 'by line', n2, 'ends in', y - 1, int(s.isna().sum()))
    A = pd.concat([T[y].drop(columns='line') for y in YEARS], ignore_index=True).sort_values(['site', 'year']).reset_index(drop=True); A[['a', 'b', 'side', 'road']] = A[['a', 'b', 'side', 'road']].fillna('')
    # doubtful: more than three times above or below the median of the years of the place, and no year next to it within 20% (the year in which a place begins or ends is not tested: a road that was opened or handed over in that year); or more than twice above or below the years before and after, which agree within 20%
    g = A.groupby('site'); med, n = g.v.transform('median'), g.v.transform('size'); p, q = g.v.shift(1).where(g.year.shift(1) == A.year - 1), g.v.shift(-1).where(g.year.shift(-1) == A.year + 1); far = lambda a, b, f: (a > f * b) | (a * f < b)
    edge = p.isna() & (A.year > 2012) | q.isna() & (A.year < 2025); A['bad'] = (n >= 3) & ~edge & far(A.v, med, 3) & ~((p.notna() & ~far(A.v, p, 1.2)) | (q.notna() & ~far(A.v, q, 1.2))) | far(A.v, p, 2) & far(A.v, q, 2) & ~far(p, q, 1.2); print('doubtful', int(A.bad.sum()), 'of', len(A))
    # 0 heavy vehicles on a busy road. A16 Drechttunnel, every year from 2014 to 2025: lorries use the parallel carriageway, as the road manager confirms in 2024 and 2025. Elsewhere (A4 Beneluxtunnel, Terbregseplein, A15, A50, A59) the years before and after have 3% to 24% heavy vehicles: the model of the source divides them between two carriageways, and the value is doubtful. So are eight values without a proof in the volumes of the parallel carriageway, and a handful of heavy vehicles on a busy road
    zero = A.h.eq(0) & (A.v > 1000); open_ = zero & (A.year.astype(str) + ' ' + A.seg).isin(['2016 2049', '2013 1248087', '2014 1248131', '2015 845181', '2017 23921', '2018 23921', '2020 23921', '2019 75332']); run = zero & A.site.map(A[zero].groupby('site').year.max()).eq(2025) & (A.year >= 2014); split = zero & ~run & ~open_; few = (A.h > 0) & (A.h < .001 * A.v) & (A.v > 10000); print('0 heavy vehicles', int(zero.sum()), 'explained', int(run.sum()), 'divided by the model', int(split.sum()), 'not explained', int(open_.sum()), 'almost none', int(few.sum()))
    u = A.drop_duplicates('site', keep='last').reset_index(drop=True); u['line'] = [T[y].set_index('seg').line[s] for y, s in zip(u.year, u.seg)]; u['lon'], u['lat'] = to_wgs(u.x, u.y, RD); u['road'] = names(T, u); join = lambda a, b: a if not b or a == b else f'{a} - {b}'
    u['name'] = [f if isinstance(f, str) and f else (f'{r} {s} (HR)'.replace('  ', ' ') + (' ' + join(a, b) if a or b else '')).strip() for f, r, s, a, b in zip(u.full, u.road, u.side, u.a, u.b)]
    o, w = pd.read_parquet(OUT + 'data/count_sites/NL.parquet'), pd.read_parquet(OUT + 'data/counts/NL.parquet')
    s = pd.DataFrame(dict(site_id=u.site.values, country='NL', nuts3=nuts3(u.lon, u.lat, 'NL'), name=u.name.values, road=u.road.values, direction=(u.side + ' HR').str.strip().values, lon=u.lon.values, lat=u.lat.values, source_id='rws_inweva'))
    s['note'] = np.where(u.year.values < 2025, [f'not in the network of 2025; the place is that of {y}' for y in u.year], None)
    v = [pd.DataFrame(dict(site_id=A.site.values, year=A.year.values, quantity=lab, value=A[c].values.astype(float), period='mean of all days of the year', directions='one', method=A[k].map(HOW).values, value_plausible=np.where(A.bad | (open_ | split | few if c == 'h' else False), 'doubtful', 'yes'),
        note=np.select([run, split, open_, few], ['heavy vehicles use the parallel carriageway', 'the model of the source puts all heavy vehicles on the parallel carriageway', 'the source gives 0 heavy vehicles, not confirmed by the parallel carriageway', 'almost no heavy vehicles, against other years or the road itself'], None) if c == 'h' else None)) for c, k, lab in (('v', 'kind', 'motor vehicles per day'), ('h', 'kindh', 'heavy vehicles per day'))]
    v = pd.concat(v, ignore_index=True); v = v[v.value.notna()].merge(s[['site_id', 'nuts3', 'source_id']], on='site_id'); assert not v.duplicated(['site_id', 'year', 'quantity']).any()
    s = s.merge(v.groupby('site_id').agg(first_year=('year', 'min'), last_year=('year', 'max'), values=('value', 'size')).reset_index(), on='site_id')
    obj = lambda a: a.astype({k: object for k in a if str(a[k].dtype) == 'category'}); same = o.set_index('site_id').same_counter_as; s['same_counter_as'] = s.site_id.map(same)
    s = pd.concat([obj(o[o.source_id != 'rws_inweva']), s.reindex(columns=list(o.columns))], ignore_index=True); v = pd.concat([obj(w[w.source_id.astype(str) != 'rws_inweva']), v.reindex(columns=list(w.columns))], ignore_index=True)
    v['year'] = v.year.astype('int16')
    for k in ('month', 'days_counted'): v[k] = pd.to_numeric(v[k]).round().astype('Int32')
    save(s, 'count_sites', 'NL'); save(v, 'counts', 'NL', ('nuts3', 'site_id', 'year'))
