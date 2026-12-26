# DATA_QUALITY.md and compiled/data_quality.csv: the quality of the files, measured, in the order of the elements of ISO 19157 (completeness, logical consistency, positional accuracy, thematic accuracy, temporal quality).
# It reads the Parquet files, datapackage.json (types, constraints, keys and relations) and FIELD_QUALITY.csv. No result is typed in here; the sentences around the numbers are.
# Usage: python quality_report.py (after describe.py). About ten minutes and 3 GB.
from common import *
import gc, pyarrow.compute as pc
J = json.load(open(OUT + 'datapackage.json', encoding='utf-8')); RES = {r['name']: r for r in J['resources'] if r['path'].endswith('.parquet')}; ROWS = []; CARD = {}; BAD = []; GAPS = []
def put(element, measure, table, country, count, total, note=''): ROWS.append(dict(element=element, measure=measure, table=table, country=country, count=int(count), of=int(total), percent=round(100 * count / total, 3) if total else None, note=note))
def name(p):
    q = p[:-8].split('/'); return (q[1], q[2]) if q[0] == 'data' else ('clusters/' + q[1][:-3], q[1][-2:]) if q[0] == 'clusters' else ('noncommercial/' + q[1], 'BE')
def col(p, *k): return pq.read_table(OUT + p, columns=list(k)).to_pandas(strings_to_categorical=False)
N = {r['name']: pq.read_metadata(OUT + r['path']).num_rows for r in RES.values()}
# 1. Every file against its own description ------------------------------------------------------------------------------------------------------
BOX = {'BE': (2.3, 6.5, 49.4, 51.6), 'NL': (3.2, 7.3, 50.7, 53.8), 'DE': (5.8, 15.1, 47.2, 55.2)}      # rectangle around each country, with some room for bridges and ferries at the border
VAL = {}
def values(p, k):
    if (p, k) not in VAL: VAL[p, k] = pd.Index(pq.read_table(OUT + p, columns=[k])[k].combine_chunks().to_pandas().dropna().unique()) if p.endswith('.parquet') else pd.Index(pd.read_csv(OUT + p, usecols=[k], dtype=str, keep_default_na=False)[k])
    return VAL[p, k]
for r in RES.values():
    p, n = r['path'], N[r['name']]; t, c = name(p); f = pq.ParquetFile(OUT + p); S_ = {x['name']: x for x in r['schema']['fields']}; card = CARD.setdefault((t, c), dict(rows=n)); order = f.schema_arrow.names == list(S_)
    if not n: continue
    k = r['schema'].get('primaryKey') or (r['schema'].get('uniqueKeys') or [[]])[0]; k = [k] if isinstance(k, str) else k
    if k: d = f.read(columns=k).to_pandas(); dup = int(d.duplicated().sum()); null = int(d.isna().any(axis=1).sum()) if len(k) == 1 else 0; put('completeness, commission', 'rows whose key occurs more than once', t, c, dup, n, ', '.join(k)); card['key'] = dup + null; del d
    viol = cells = blank = ruled = 0
    for x in S_.values():
        a = f.read(columns=[x['name']])[x['name']].combine_chunks(); q = x.get('constraints', {}); ok = a.drop_null() if a.null_count else a; cells += len(ok); v = 0; ruled += len(ok) if {'pattern', 'minimum', 'maximum'} & set(q) or ('enum' in q and not x.get('separator')) else 0
        if q.get('required'): v += a.null_count
        if len(ok):
            u = ok.dictionary if pa.types.is_dictionary(ok.type) else ok
            if pa.types.is_string(u.type) or pa.types.is_large_string(u.type):
                s = pd.Series(u.to_pandas().unique()) if len(u) < 3e6 else pd.Series(pc.unique(u).to_pandas()); bad = s[s.str.contains(r'^\s|\s$|[\x01-\x1f\x7f]|\x{FFFD}|¿|Ã', regex=True) | s.eq('')]; blank += int(pc.sum(pc.is_in(ok.cast(pa.string()), pa.array(list(bad), pa.string()))).as_py() or 0) if len(bad) else 0
                if 'enum' in q and not x.get('separator'): out = set(s) - set(q['enum']); v += int(pc.sum(pc.is_in(ok.cast(pa.string()), pa.array(sorted(out), pa.string()))).as_py() or 0) if out else 0
                if 'pattern' in q: out = s[~s.str.fullmatch(q['pattern'])]; v += int(pc.sum(pc.is_in(ok.cast(pa.string()), pa.array(list(out), pa.string()))).as_py() or 0) if len(out) else 0
            elif pa.types.is_integer(u.type) or pa.types.is_floating(u.type):
                lo, hi = (pc.min_max(ok).as_py()[z] for z in ('min', 'max'))
                if 'minimum' in q and lo < q['minimum']: v += int(pc.sum(pc.less(ok, q['minimum'])).as_py())
                if 'maximum' in q and hi > q['maximum']: v += int(pc.sum(pc.greater(ok, q['maximum'])).as_py())
        if v: BAD.append((p, x['name'], v))
        viol += v; del a, ok
    put('logical consistency, domain', 'cells outside the rules of datapackage.json (list of values, limits, form)', t, c, viol, ruled); put('logical consistency, format', 'text cells that are blank, start or end with a space, or hold a control character or the mark of a lost letter', t, c, blank, cells); card['domain'] = viol + blank; card['order'] = order
    if {'lon', 'lat'} <= set(S_):
        d = f.read(columns=['lon', 'lat']).to_pandas().astype(float); ok = d.lon.notna() & d.lat.notna(); b = BOX[c]; out = int((ok & ~(d.lon.between(b[0], b[1]) & d.lat.between(b[2], b[3]))).sum()); half = int((d.lon.notna() != d.lat.notna()).sum())
        put('completeness, omission', 'records without a place', t, c, n - ok.sum(), n); put('logical consistency, topology', 'places outside the rectangle around the country, or with one coordinate only', t, c, out + half, int(ok.sum())); card['place'] = ok.sum() / n; del d
    for q in r['schema'].get('foreignKeys', []):
        a, b = q['fields'], q['reference']['fields']; a, b = (z if isinstance(z, str) else z[0] for z in (a, b)); z = q['reference'].get('resource') or r['name']; tp = RES[z]['path'] if z in RES else next(w['path'] for w in J['resources'] if w['name'] == z)
        s = f.read(columns=[a])[a].combine_chunks().to_pandas().dropna(); s = s.astype(object) if str(s.dtype) == 'category' else s; miss = int((~s.isin(values(tp, b))).sum()); put('logical consistency, relations', f'values of {a} without a row in {z}', t, c, miss, len(s)); card['relations'] = card.get('relations', 0) + miss; card['n_relations'] = card.get('n_relations', 0) + 1; del s
        if len(VAL) > 6: VAL.clear()
    for q in r.get('relationsNotComplete', []) + r['schema'].get('relationsNotComplete', []): full = n - f.read(columns=[q['fields'][0]])[q['fields'][0]].null_count; GAPS.append((t, c, q['fields'][0], q['reference']['resource'], q['rowsWithoutMatch'], full)); put('logical consistency, relations', f"values of {q['fields'][0]} without a row in {q['reference']['resource']}", t, c, q['rowsWithoutMatch'], full); card['relations'] = card.get('relations', 0) + q['rowsWithoutMatch']; card['n_relations'] = card.get('n_relations', 0) + 1
    gc.collect()
VAL.clear()
by = {}
for (t, c) in CARD: by.setdefault(t, []).append(c)
F_ = {(t, c): [(x['name'], x['type']) for x in r['schema']['fields']] for r in RES.values() for t, c in [name(r['path'])]}; same = sum(len({tuple(z[0] for z in F_[t, c]) for c in cs}) == 1 for t, cs in by.items() if len(cs) > 1); several = sum(len(cs) > 1 for cs in by.values())
# 2. Place: distances between two files -----------------------------------------------------------------------------------------------------
P_ = []
def dist(what, meaning, v, limit): v = pd.to_numeric(v, errors='coerce').dropna(); len(v) and P_.append((what, meaning, len(v), *(round(float(v.quantile(q)), 1) for q in (.5, .9, .95)), limit))
d = col('data/crashes/BE.parquet', 'link_distance_m', 'location_level'); dist('crashes, Belgium', 'place noted by the police to the nearest road of the traffic model', d.link_distance_m[d.location_level == 'coordinates'], '')
d = col('data/crashes/DE.parquet', 'link_distance_m'); dist('crashes, Germany', 'place noted by the police to the nearest road of the traffic model', d.link_distance_m, '')
for c, w in (('BE', 'Belgium'), ('NL', 'Netherlands')): d = col(f'data/count_site_segments/{c}.parquet', 'distance_m', 'site_id', 'rule'); d = d[d.rule.astype(str) != 'section list']; dist(f'counting places, {w}', 'place of the counter to its segment of the road register, nearest one; without the places whose segment the source itself names', d.groupby('site_id').distance_m.min(), '25 m')
d = col('data/works/BE.parquet', 'segment_distance_m', 'source_id'); dist('works, Belgium, AWV', 'place of the works to the nearest segment of the road register', d.segment_distance_m[d.source_id == 'awv_works'], '20 m')      # not GIPOD: its distance is measured from the outline of the works, which was drawn on the road
d = col('data/section_volume_segments/BE.parquet', 'distance_m', 'rule', 'main_section'); dist('volumes of main roads, Belgium', 'line of the section to the segment of the road register, rule on the line', d.distance_m[(d.rule == 'on the line') & (d.main_section == 'yes')], '5 m')
for c, w in (('BE', 'Belgium'), ('NL', 'Netherlands')): d = col(f'clusters/bridge_members_{c}.parquet', 'table', 'relation', 'distance_m'); dist(f'bridges, {w}', 'record of another list of bridges to the bridge that it was joined to', d.distance_m[(d.table == 'bridges') & d.relation.astype(str).str.contains('outline|nearest within 75')], '75 m')
# 3. Values: the same quantity in two files -------------------------------------------------------------------------------------------------------
T_ = []
def agree(what, meaning, ok, note=''): T_.append((what, meaning, int(len(ok)), round(100 * float(np.mean(ok)), 1) if len(ok) else None, note))
s = col('data/road_segments/NL.parquet', 'segment_id', 'max_speed', 'max_speed_lowest').set_index('segment_id'); g = col('data/crash_segments/NL.parquet', 'crash_id', 'segment_id', 'certain'); g = g[g.certain == 'yes']; d = col('data/crashes/NL.parquet', 'crash_id', 'speed_limit', 'year'); d = d[d.speed_limit.notna() & (d.year == 2025)].merge(g, on='crash_id'); d['m'], d['l'] = d.segment_id.map(s.max_speed), d.segment_id.map(s.max_speed_lowest); d = d[d.m.notna()]
agree('speed limit, Netherlands', 'limit noted with a crash of 2025 and limit of its segment in the road register, equal', ((d.speed_limit == d.m) | (d.speed_limit == d.l)).values, 'the register is of December 2026'); del s, g, d; gc.collect()
s = col('data/count_sites/BE.parquet', 'site_id', 'same_counter_as'); s = s[s.same_counter_as.notna()]; v = col('data/traffic_per_year/BE.parquet', 'site_id', 'year', 'vehicles_per_day').set_index(['site_id', 'year']).vehicles_per_day; R_ = []
for a, b in zip(s.site_id, s.same_counter_as):
    if a in v.index.get_level_values(0) and b in v.index.get_level_values(0): x, y = v[a], v[b]; j = x.index.intersection(y.index); R_ += [float(x[i_] / y[i_]) for i_ in j if x[i_] and y[i_]]
R_ = np.array(R_); agree('traffic volume, Belgium', 'the same counter and year in two files of the road agency, within 5%', (np.abs(R_ - 1) <= .05) if len(R_) else np.array([]))
q = {}
for c in ('BE', 'NL', 'DE'):
    d = col(f'data/traffic_per_year/{c}.parquet', 'site_id', 'year', 'vehicles_per_day', 'directions', 'value_plausible') if 'value_plausible' in pq.read_schema(f'{OUT}data/traffic_per_year/{c}.parquet').names else col(f'data/traffic_per_year/{c}.parquet', 'site_id', 'year', 'vehicles_per_day', 'directions')
    d = d.sort_values(['site_id', 'year']); r_ = d.vehicles_per_day / d.groupby('site_id').vehicles_per_day.shift(); r_ = r_[(d.year - d.groupby('site_id').year.shift()) == 1]; r_ = r_[np.isfinite(r_)]; agree(f"traffic volume, {dict(BE='Belgium', NL='Netherlands', DE='Germany')[c]}", 'volume of a place against its own year before, within 25%', ((r_ > 1 / 1.25) & (r_ < 1.25)).values, 'a real change counts as a difference as well')
for c, w in (('NL', 'Netherlands'), ('BE', 'Belgium')):
    d = col(f'clusters/bridges_{c}.parquet', 'year_built', 'year_built_other_list'); y = pd.to_numeric(d.year_built_other_list.astype('string').str.extract(r'(\d{4})')[0], errors='coerce'); d = d.assign(y=y)[d.year_built.notna() & y.notna()]
    if len(d) > 20: agree(f'year of construction, {w}', 'two lists of bridges, at most two years apart', ((d.year_built.astype(float) - d.y).abs() <= 2).values, 'only bridges with a year in both lists')
# 4. Time -----------------------------------------------------------------------------------------------------------------------------------------
Z_ = []
for c, w in (('BE', 'Belgium'), ('NL', 'Netherlands')):
    d = col(f'data/works/{c}.parquet', 'period_doubtful'); v = d.period_doubtful.value_counts(); Z_.append(f"works, {w}: {int(v.sum()):,} of {len(d):,} periods are marked in period_doubtful (" + ', '.join(f'{k} {n_:,}' for k, n_ in v.items() if n_) + ')'); put('temporal quality', 'periods of works marked as doubtful', 'works', c, v.sum(), len(d))
# 5. Marks of doubt --------------------------------------------------------------------------------------------------------------------------------
M_ = []
for r in RES.values():
    for x in r['schema']['fields']:
        if re.search('plausible|doubtful', x['name']):
            t, c = name(r['path']); v = pq.read_table(OUT + r['path'], columns=[x['name']])[x['name']].to_pandas().astype('object').value_counts(); v = {k: int(n_) for k, n_ in v.items() if str(k) != 'yes' or x['name'].endswith('doubtful')}
            if v and x['name'] != 'period_doubtful': M_.append((t, c, x['name'], v, N[r['name']])); put('thematic accuracy', f"rows marked in {x['name']}", t, c, sum(v.values()), N[r['name']], '; '.join(f'{k}: {n_}' for k, n_ in v.items()))
fq = pd.read_csv(OUT + 'FIELD_QUALITY.csv', dtype=str, keep_default_na=False); lev = fq.reliability.value_counts().to_dict(); off = pd.read_csv(OUT + 'compiled/official_totals.csv')
R = pd.DataFrame(ROWS); R.to_csv(OUT + 'compiled/data_quality.csv', index=False)
# The page ----------------------------------------------------------------------------------------------------------------------------------------
sm = lambda e, m=None: R[(R.element == e) & (R.measure.str.startswith(m) if m else True)]; tot = lambda q: (int(q['count'].sum()), int(q.of.sum())); I = lambda n: f'{n:,}'; NAME = dict(BE='Belgium', NL='Netherlands', DE='Germany')
key, dom, form, rel, top = (tot(sm(*a)) for a in (('completeness, commission',), ('logical consistency, domain',), ('logical consistency, format',), ('logical consistency, relations', 'values'), ('logical consistency, topology',)))
L = ['# Quality of the data', '', f"What was measured on the files of version {J['version']}. The order is that of the elements of quality of ISO 19157, the standard for the quality of geographic data. This is a report of the maintainer and not a certificate of a third party. The results are written by code/quality_report.py; one row per measure, table and country is in [compiled/data_quality.csv](compiled/data_quality.csv). What a user has to know before a figure is used is in [LIMITS.md](LIMITS.md), and the same per field in [FIELD_QUALITY.csv](FIELD_QUALITY.csv).", '',
 '## Result in short', '', '| Element | Measure | Result |', '|---|---|---|',
 f'| Completeness, commission | rows whose key occurs more than once in its file | {I(key[0])} of {I(key[1])} |', f"| Completeness, omission | injury crashes against the official totals | Belgium {' to '.join(sorted({f'{x:.1f}%' for x in (off[off.country == 'BE'].percent.min(), off[off.country == 'BE'].percent.max())}))} (2017 to 2025), Germany {off[(off.country == 'DE') & (off.year >= 2020)].percent.min()}% to {off[(off.country == 'DE') & (off.year >= 2020)].percent.max()}% (2020 to 2025) |",
 f'| Logical consistency, concept | tables with the same fields in the same order in each country | {same} of {several} |', f'| Logical consistency, domain | filled cells outside their list of values, limits or form, in the fields that have such a rule | {I(dom[0])} of {I(dom[1])} |', f'| Logical consistency, format | blank text, spaces at the ends, control characters, letters that the source lost | {I(form[0])} of {I(form[1])} |',
 f'| Logical consistency, relations | references between tables without a target, over all {int(R.element.eq('logical consistency, relations').sum())} relations | {I(rel[0])} of {I(rel[1])}, all in the {len(GAPS)} relations of the table below |', f'| Logical consistency, topology | places outside the rectangle around the country | {I(top[0])} of {I(top[1])} |', '| Positional accuracy | distances between two files | see the table below |', '| Thematic accuracy | the same quantity in two files | see the table below |', f"| Temporal quality | works with a period that cannot be right or used | {I(sum(int(x['count']) for x in ROWS if x['element'] == 'temporal quality'))} of {I(sum(int(x['of']) for x in ROWS if x['element'] == 'temporal quality'))}, marked |", '',
 'The rules behind the domain and the relations are those of [datapackage.json](datapackage.json), which describes each file after the Data Package standard, version 2. The limits and forms are logical ones and were set apart from the data. The lists of values were taken from the files, so this test shows that each value is known and has a meaning in [code_lists.csv](code_lists.csv), and not that it is right for its record. `python tests/test_schema.py` repeats the tests of types, rules, keys and relations on your copy. datapackage.json names a relation as a foreign key where every filled cell has its row, and the others in relationsNotComplete with the number of rows that have none.', '',
 *(['### Relations with gaps', '', 'Each of these rows is usable without the relation.', '', '| Table | Country | Field | Refers to | Rows without a target | Of |', '|---|---|---|---|---|---|'] + [f'| {a} | {b} | {k} | {z} | {I(n_)} | {I(m_)} |' for a, b, k, z, n_, m_ in GAPS] + ['', '- transport_routes: the source names segments of another state of the road register. The records keep their line, network and limits.', '- clusters/bridge_segments: paths, unpaved roads and tramways that meet a bridge. road_segments holds roads for motor vehicles only (field in_road_segments).', '- street_counts: sensors that did not count on 13 October 2026, the day of the table counts.', '- bridge_closures: one closure names two bridges in one cell, separated by a semicolon; both exist.', ''] if GAPS else []),
 '## Completeness', '', '### Against the official totals', '', 'Official totals were compared for crashes only. The figures were read on 26 December 2026 on the pages that [compiled/official_totals.csv](compiled/official_totals.csv) names.', '', '| Year | Belgium, injury crashes | here | Germany, injury crashes | here | Netherlands, persons killed (CBS) | registered in BRON |', '|---|---|---|---|---|---|---|']
g = {(a, b): (int(o), p) for a, b, o, p in zip(off.country, off.year, off.official_value, off.percent)}
for y in range(2017, 2026): L.append(f'| {y} | ' + ' | '.join(f'{I(g[c, y][0])} | {g[c, y][1]}%' if (c, y) in g else 'not read | ' for c in ('BE', 'DE', 'NL')) + ' |')
L += ['', 'Germany: the source, the Unfallatlas, holds only crashes with a place, and some states are missing before 2020. Netherlands: the police do not register every crash, least of all those without a motor vehicle, so the number of registered injury crashes is lower than the number that happened; no official total of injury crashes is published. The difference is a property of the sources and not of this dataset.', '',
 '### Tables by country', '', 'Place: records with coordinates. Key: rows with a key that is not unique or is empty. Rules: cells that break a rule of the schema or of the text form. Relations: references without a target, over all relations of the table.', '', '| Table | Country | Rows | With a place | Key | Rules | Relations |', '|---|---|---|---|---|---|---|']
for (t, c), q in CARD.items():
    if q['rows']: L.append(f"| {t} | {c} | {I(q['rows'])} | {'by join' if 'place' not in q else format(100 * q['place'], '.1f') + '%'} | {q.get('key', 'none')} | {I(q['domain'])} | " + (f"{I(q['relations'])} in {q['n_relations']}" if 'relations' in q else 'none') + ' |')
L += ['', 'By join: the table takes its place from another table (count_sites, crashes or the bridge). How full each field is stands in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).', '',
 '## Accuracy of the place', '', 'No survey was made. The table shows how far places lie from the objects of another file that they should lie on. It holds the error of both files and the width of the road.', '', '| Records | Distance measured | Records measured | Median, m | 90%, m | 95%, m | Join up to |', '|---|---|---|---|---|---|---|'] + [f"| {a} | {b} | {I(n_)} | {x} | {y} | {z} | {l or 'no limit'} |" for a, b, n_, x, y, z, l in P_] + ['', 'Netherlands, crashes: the source places a crash on an object of the road network and not on a coordinate. Its manual gives an accuracy of 200 m for roads with hectometre posts. The field location_level says what each point stands for.', '',
 '## Accuracy of the values', '', '| Quantity | Comparison | Pairs | Agreement | Note |', '|---|---|---|---|---|'] + [f"| {a} | {b} | {I(n_)} | {p}% | {o} |" for a, b, n_, p, o in T_ if n_] + ['', f"[FIELD_QUALITY.csv](FIELD_QUALITY.csv) gives the evidence per field. Its {len(fq):,} rows have these levels: " + ', '.join(f'{k} {n_}' for k, n_ in lev.items() if k) + '. The levels are explained in [RESEARCH_USE.md](RESEARCH_USE.md#reliability-of-a-field).', '',
 'Values that look wrong are marked and not changed. Filter on these fields first:', '', '| Table | Country | Field | Rows marked | Of |', '|---|---|---|---|---|'] + [f"| {t} | {c} | {k} | " + ', '.join(f'{a} {n_:,}' for a, n_ in v.items()) + f' | {n:,} |' for t, c, k, v, n in M_] + ['',
 '## Time', ''] + [f'- {z}' for z in Z_] + ['- First and last year of each table: [compiled/tables_overview.csv](compiled/tables_overview.csv). Breaks inside a series, with their size: [compiled/series_breaks.csv](compiled/series_breaks.csv).', '- The registers of roads, bridges, signs and pavement are the state of December 2026. They do not prove the state in the year of a crash.', '',
 '## What was not measured', '', '- The place of a crash, a sign or a bridge against a measurement in the field.', '- The class of severity against hospital records. The holders do this in their own reports.', '- Fields whose reliability is registered or derived without a second source; FIELD_QUALITY.csv says so in the column evidence.', '- Regions that a source does not cover, see [LIMITS.md](LIMITS.md).', '']
open(OUT + 'DATA_QUALITY.md', 'w', encoding='utf-8').write('\n'.join(L)); print('\n'.join(L[4:22])); print('broken rules', BAD[:40])
