# Volumes of the Dutch national roads, INWEVA 2012 to 2025 (Rijkswaterstaat, CC0): main carriageways, link roads of interchanges, on and off ramps. Reads the yearly files, takes the rows of rws_inweva out of count_sites, counts and counts_hourly, and adds them again.
# The hours of the day are read for the newest year only.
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

RAMP, LINK, ROUND = {'OPR', 'AFR'}, {'VBS', 'VBR', 'VBD', 'VBW', 'VBI', 'VBK'}, {'NRB', 'MRB', 'TRB', 'GRB'}      # codes of the kind of road: on ramp, off ramp; link roads; roundabouts. PST is the point where a ramp leaves or meets a carriageway
def part(a, b):
    """The part of the road of a section that is no main carriageway, from the kinds of road at its begin and its end, in the words that the counting places of Flanders use."""
    t = {a, b}; return 'on or off ramp' if t & RAMP else 'interchange' if t & LINK else 'roundabout' if a in ROUND else 'ramp or link road' if a == 'PST' else 'other'
def ends(a, b): return a if a == b or not b else b if not a else f'{a} to {b}'

def year(y):
    """Sections of one year with a volume, in two tables: main carriageways, and all others. Number of the section, road, side, line, volumes of all days, the kind of the values and the part of the road."""
    z = zipfile.ZipFile(f'{ADD}INWEVA_{y}.zip'); N = z.namelist(); day = lambda n: re.search('weekdag', n, re.I) and not re.search('uren', n, re.I)
    s = next(i for i in N if i.lower().endswith('.dbf') and (day(i) or y >= 2024)); a = dbf(z.read(s), 'utf-8' if y >= 2024 else 'latin1'); G = lines(z.read(s[:-3] + 'shp')); W = [sum(l.length for l in g) for g in G]
    if y < 2024:
        d = pd.read_excel(io.BytesIO(z.read(next(i for i in N if day(i) and i.lower().endswith(('xlsx', 'xls'))))), sheet_name=0); d.columns = [str(c).strip().lower().replace('-', '_') for c in d.columns]
        g = lambda *k: d[next(i for i in k if i in d)]; code = num(g('bron_al', 'bron')); ty, to = txt(g('baantype_van')), txt(g('baantype_naar'))
        t = pd.DataFrame(dict(seg=key(g('vias_baannr', 'baannr')), road=txt(g('wegnr_van')).str.replace(r'\.0$', '', regex=True).str.lstrip('0'), side=txt(g('ri_van')).map({'L': 'Li', 'R': 'Re'}).fillna(''), a=txt(g('traject_van')), b=txt(g('traject_naar')), letter=txt(g('hec_letter_van')),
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
        t = t.merge(pd.DataFrame(dict(seg=a['VBN_ID'], road=e('WEGNRHMP_B'), side=e('BPSZIJDE_B'), type=e('BNSUBSRT_B'), type_e=e('BNSUBSRT_E'), letter=e('HECTOLTR_B'), a=e('OMSTXT_B'), b=e('OMSTXT_E'), full=e('VBN_OMS_TX', 'VBNOMSTXT'), old=e('VIAS_BAAN', 'VIAS_BAAN_', 'VIAS_BN_ID'))).drop_duplicates('seg'), on='seg', how='left'); main = t.type.eq('HR'); ty, to = t.type.fillna(''), t.type_e.fillna('')
        q = pd.DataFrame(dict(seg=a['VBN_ID'], link=np.arange(len(G))))
    t['part'] = np.where(main, 'main carriageway', [part(a_, b_) for a_, b_ in zip(ty.fillna(''), to.fillna(''))]); t['kinds'] = [ends(a_, b_) for a_, b_ in zip(ty.fillna(''), to.fillna(''))]; t['letter'] = t.letter.fillna('')
    t = t[t.v > 0]; q = q[q.seg.isin(set(t.seg))]; L = q.groupby('seg').link.agg(lambda i: shapely.line_merge(shapely.MultiLineString([p for j in i for p in G[j]])))
    t['line'] = t.seg.map(L[~shapely.is_empty(L.values)]); n = int(t.line.isna().sum()); t = t[t.line.notna()].reset_index(drop=True); assert t.seg.is_unique, y
    longest = [x if x.geom_type == 'LineString' else max(x.geoms, key=lambda l: l.length) for x in t.line]; m = shapely.line_interpolate_point(longest, .5, normalized=True); t['x'], t['y'], t['length'] = shapely.get_x(m), shapely.get_y(m), shapely.length(t.line.values); t['year'] = y; k = t.part.eq('main carriageway')
    print(y, int(k.sum()), 'main carriageways with a volume,', n, 'sections left out because the shapefile has no line for them; others', t.part[~k].value_counts().to_dict(), flush=True); return t[k].reset_index(drop=True), t[~k].reset_index(drop=True)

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

def join(T):
    """One key for the years of a section. All years in one table, sorted by place and year, and the last year of each place with its line."""
    T[2025]['site'] = 'NL-I' + T[2025].seg
    for y in reversed(YEARS[1:]):
        m, n1, n2 = pairs(y, T); s = T[y - 1].seg.map(m).map(dict(zip(T[y].seg, T[y].site))); T[y - 1]['site'] = s.where(s.notna(), f'NL-I{y - 1}-' + T[y - 1].seg); assert T[y - 1].site.is_unique; print(y - 1, 'to', y, 'joined by the links of the source', n1, 'by line', n2, 'ends in', y - 1, int(s.isna().sum()), flush=True)
    A = pd.concat([T[y].drop(columns='line') for y in YEARS], ignore_index=True).sort_values(['site', 'year']).reset_index(drop=True); A[['a', 'b', 'side', 'road', 'letter']] = A[['a', 'b', 'side', 'road', 'letter']].fillna('')
    u = A.drop_duplicates('site', keep='last').reset_index(drop=True); L = {y: T[y].set_index('seg').line for y in YEARS}; u['line'] = [L[y][s] for y, s in zip(u.year, u.seg)]; u['lon'], u['lat'] = to_wgs(u.x, u.y, RD); return A, u

far = lambda a, b, f: (a > f * b) | (a * f < b)
def alone(A):
    """doubtful: more than three times above or below the median of the years of the place, and no year next to it within 20% (the year in which a place begins or ends is not tested: a road that was opened or handed over in that year); or more than twice above or below the years before and after, which agree within 20%"""
    g = A.groupby('site'); med, n = g.v.transform('median'), g.v.transform('size'); p, q = g.v.shift(1).where(g.year.shift(1) == A.year - 1), g.v.shift(-1).where(g.year.shift(-1) == A.year + 1)
    edge = p.isna() & (A.year > 2012) | q.isna() & (A.year < 2025); return (n >= 3) & ~edge & far(A.v, med, 3) & ~((p.notna() & ~far(A.v, p, 1.2)) | (q.notna() & ~far(A.v, q, 1.2))) | far(A.v, p, 2) & far(A.v, q, 2) & ~far(p, q, 1.2)

def against(A):
    """doubtful: a volume that was not observed and lies more than 1.7 times below that of the other direction of the same road in the same year, the limit that is used for the loops of AWV. The source names the section of the other direction (VBN_ID_TGN). Only sections that are one line for both directions: the same middle (20 m) and the same length (5%). With two carriageways the two sections do not always have the same ends"""
    a = dbf(zipfile.ZipFile(ADD + 'INWEVA_2025.zip').read('INWEVA_2025/INWEVA_2025_netwerk/INWEVA2025.dbf'), 'utf-8'); o = {'NL-I' + i: 'NL-I' + j for i, j, s in zip(a['VBN_ID'], a['VBN_ID_TGN'], a['BPSZIJDE_B']) if j and not s}
    k = A.set_index(['site', 'year'])[['v', 'x', 'y', 'length']]; w = k.reindex(pd.MultiIndex.from_arrays([A.site.map(o), A.year])); one = (np.hypot(w.x.values - A.x.values, w.y.values - A.y.values) < 20) & (np.abs(w.length.values / A.length.values - 1) < .05); return pd.Series(one & (w.v.values > 1.7 * A.v.values), A.index) & A.kind.ne('measured')

def hours(sites):
    """Mean volume per hour in 2025, for all days and for working days, with the fields of the loops of Flanders."""
    z = zipfile.ZipFile(ADD + 'INWEVA_2025.zip'); H = []
    for f, c, lab in (('weekdag', 'WK', 'all days'), ('werkdag', 'WR', 'working days')):
        d = pd.read_csv(io.BytesIO(z.read(f'INWEVA_2025/inweva_{f}_uren_2025DEC.csv')), sep=';', dtype=str); x = pd.DataFrame({f'h{i:02d}': num(d[f'AL_{i:02d}_{c}']) for i in range(24)}); d = pd.DataFrame(dict(site_id='NL-I' + txt(d.VBN_ID), year=2025, day_type=lab, days_counted=pd.array([pd.NA] * len(d), 'Int32'), t16=x[[f'h{i:02d}' for i in range(6, 22)]].sum(axis=1), t24=num(d[f'AL_E_{c}']), **x, source_id='rws_inweva', value_plausible=None))
        ok = d.site_id.isin(sites) & x.notna().all(axis=1) & (d.t24 > 0) & ((x.sum(axis=1) - d.t24).abs() <= np.maximum(24, .02 * d.t24)); print('hours,', lab, len(d), 'sections, kept', int(ok.sum())); H.append(d[ok])
    return pd.concat(H, ignore_index=True).sort_values(['site_id', 'day_type'], kind='stable')

if __name__ == '__main__':
    T, R = {}, {}
    for y in YEARS: T[y], R[y] = year(y)
    A, u = join(T); B, w_ = join(R); assert not set(A.site) & set(B.site)
    A['bad'], A['low'], B['bad'] = alone(A), against(A), alone(B); print('main carriageways, stand alone', int(A.bad.sum()), 'against the other direction', int((A.low & ~A.bad).sum()), 'of', len(A), '; other sections, stand alone', int(B.bad.sum()), 'of', len(B))
    # 0 heavy vehicles on a busy road. A16 Drechttunnel, every year from 2014 to 2025: lorries use the parallel carriageway, as the road manager confirms in 2024 and 2025. Elsewhere (A4 Beneluxtunnel, Terbregseplein, A15, A50, A59) the years before and after have 3% to 24% heavy vehicles: the model of the source divides them between two carriageways, and the value is doubtful. So are eight values without a proof in the volumes of the parallel carriageway, and a handful of heavy vehicles on a busy road
    zero = A.h.eq(0) & (A.v > 1000); open_ = zero & (A.year.astype(str) + ' ' + A.seg).isin(['2016 2049', '2013 1248087', '2014 1248131', '2015 845181', '2017 23921', '2018 23921', '2020 23921', '2019 75332']); run = zero & A.site.map(A[zero].groupby('site').year.max()).eq(2025) & (A.year >= 2014); split = zero & ~run & ~open_; few = (A.h > 0) & (A.h < .001 * A.v) & (A.v > 10000); print('0 heavy vehicles', int(zero.sum()), 'explained', int(run.sum()), 'divided by the model', int(split.sum()), 'not explained', int(open_.sum()), 'almost none', int(few.sum()))
    u['road'] = names(T, u); two = lambda a, b: a if not b or a == b else f'{a} - {b}'; named = lambda u, kind: [f if isinstance(f, str) and f else (' '.join(f'{r} {s} {l} {f'({k})' * bool(k)}'.split()) + (' ' + two(a, b) if a or b else '')).strip() for f, r, s, l, k, a, b in zip(u.full, u.road, u.side, u.letter if kind else [''] * len(u), u.kinds if kind else ['HR'] * len(u), u.a, u.b)]
    u['name'] = named(u, False)
    # The road of a ramp: the letter comes from the nearest main carriageway of the same year with the same number, at most 1 km away; else the number stands alone
    final = dict(zip(u.site, u.road)); w_['road'] = w_.road.str.replace(r'^B(?=\d)', '', regex=True); r_ = w_.road.copy(); k = w_[~w_.road.str.match('[A-Z]') & w_.road.ne('')]
    for (y, n), g in k.groupby(['year', 'road']):
        m = T[y][T[y].road.fillna('') == n]
        if len(m): i, j = shapely.STRtree(m.line.values).query_nearest(g.line.values, max_distance=1000, all_matches=False); r_[g.index[i]] = [final[s] for s in m.site.values[j]]
    w_['road'] = r_; w_['name'] = named(w_, True); print('ramps and link roads, road with a letter', int(w_.road.str.match('[A-Z]').sum()), 'number only', int(w_.road.str.match(r'\d').sum()), 'none', int(w_.road.eq('').sum()))
    o, w = pd.read_parquet(OUT + 'data/count_sites/NL.parquet'), pd.read_parquet(OUT + 'data/counts/NL.parquet')
    def table(u, main):
        s = pd.DataFrame(dict(site_id=u.site.values, country='NL', nuts3=nuts3(u.lon, u.lat, 'NL'), road=u.road.values, direction=(u.side + ' ' + (pd.Series('HR', u.index) if main else u.kinds)).str.strip().values, lon=u.lon.values, lat=u.lat.values, source_id='rws_inweva')); s.insert(3, 'name', u['name'].values); old = u.year.values < 2025; s['note'] = np.where(old, [f'not in the network of 2025; the place is that of {y}' for y in u.year], None); s['road_part'] = u.part.values; return s
    s = pd.concat([table(u, True), table(w_, False)], ignore_index=True); QH, QZ = 'heavy vehicles use the parallel carriageway', 'the source gives 0 heavy vehicles, not confirmed by the parallel carriageway'
    def values(A, bad, notes, wrong):
        return [pd.DataFrame(dict(site_id=A.site.values, year=A.year.values, quantity=lab, value=A[c].values.astype(float), period='mean of all days of the year', directions='one', method=A[k].map(HOW).values, value_plausible=np.where(bad | (wrong if c == 'h' else False), 'doubtful', 'yes'), note=notes[c])) for c, k, lab in (('v', 'kind', 'motor vehicles per day'), ('h', 'kindh', 'heavy vehicles per day'))]
    n0 = np.where(A.low & ~A.bad, 'more than 1.7 times below the other direction of the same road, and not observed', None); nh = np.select([run, split, open_, few], [QH, 'the model of the source puts all heavy vehicles on the parallel carriageway', QZ, 'almost no heavy vehicles, against other years or the road itself'], n0)
    z2 = B.h.eq(0) & (B.v > 1000); print('ramps and link roads without heavy vehicles at more than 1,000 vehicles', int(z2.sum()))
    v = values(A, A.bad | A.low, dict(v=n0, h=nh), open_ | split | few) + values(B, B.bad, dict(v=None, h=np.where(z2, 'the source gives 0 heavy vehicles', None)), z2)
    # More heavy vehicles than vehicles: nine values of the source
    for h, X in ((v[1], A), (v[3], B)): m = X.h.values > X.v.values; h.loc[m, 'value_plausible'] = 'doubtful'; h.loc[m, 'note'] = 'more heavy vehicles than vehicles'; print('more heavy vehicles than vehicles', int(m.sum()))
    v = pd.concat(v, ignore_index=True); v = v[v.value.notna()].merge(s[['site_id', 'nuts3', 'source_id']], on='site_id'); assert not v.duplicated(['site_id', 'year', 'quantity']).any()
    s = s.merge(v.groupby('site_id').agg(first_year=('year', 'min'), last_year=('year', 'max'), values=('value', 'size')).reset_index(), on='site_id'); obj = lambda a: a.astype({k: object for k in a if str(a[k].dtype) == 'category'})
    if 'road_part' not in o: o['road_part'] = None
    s['same_counter_as'] = s.site_id.map(o.set_index('site_id').same_counter_as)
    s = pd.concat([obj(o[o.source_id != 'rws_inweva']), s.reindex(columns=list(o.columns))], ignore_index=True); v = pd.concat([obj(w[w.source_id.astype(str) != 'rws_inweva']), v.reindex(columns=list(w.columns))], ignore_index=True)
    save(s.astype({'first_year': 'int16', 'last_year': 'int16'}), 'count_sites', 'NL'); save(tidy_counts(v), 'counts', 'NL', ('nuts3', 'site_id', 'year')); save(hours(set(s.site_id)), 'counts_hourly', 'NL', ('site_id', 'day_type'))
