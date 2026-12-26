#!/usr/bin/env python3
"""Look up the open road safety data of Belgium, the Netherlands and Germany. Commands: see SKILL.md. Needs pandas and pyarrow."""
import argparse, csv, hashlib, io, json, os, re, sys, unicodedata, urllib.request
BASE = os.environ.get('ROAD_DATA_BASE', 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/')
CACHE = os.environ.get('ROAD_DATA_CACHE', os.path.join(os.path.expanduser('~'), '.cache', 'open-road-safety-data'))
def get(path):
    with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={'User-Agent': 'open-road-safety-data-skill'}), timeout=300) as r: return r.read()
def index():
    if not hasattr(index, 'x'): index.x = {f['path']: f for f in json.loads(get('files.json'))}
    return index.x
def fetch(path):
    f = index().get(path)
    if f is None: sys.exit('no file %s. See the command tables.' % path)
    p = os.path.join(CACHE, *path.split('/')); same = lambda: hashlib.sha256(open(p, 'rb').read()).hexdigest() == f['sha256']
    if os.path.exists(p) and os.path.getsize(p) == f['bytes'] and same(): return p
    print('fetching %s, %.1f MB' % (path, f['bytes'] / 1e6), file=sys.stderr); os.makedirs(os.path.dirname(p), exist_ok=True); b = get(path)
    if hashlib.sha256(b).hexdigest() != f['sha256']: sys.exit('the file %s differs from files.json; try again later' % path)
    open(p, 'wb').write(b); return p
def rows(path): return list(csv.DictReader(io.StringIO(get(path).decode('utf-8'))))
def plain(s): return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))
def places(word):
    w = plain(word); a = [(r['code'], r['name'], r['search_words']) for r in rows('data/region_groups.csv')] + [(r['nuts3'], r['region'], '') for r in rows('data/regions.csv')]
    return [x for x in a if w == plain(x[0]) or w in plain(x[1]) or w in plain(x[2])]
def code(v):
    if re.fullmatch(r'[A-Z]{2}[0-9A-Z]{0,3}', v): return v
    h = places(v); short = [x for x in h if plain(re.sub(r'^(Prov\.|Arr\.) ', '', x[1])) == plain(v) or plain(v) in [plain(y.strip()) for y in x[2].split(';')]] or h
    if len(short) == 1: return short[0][0]
    sys.exit(('%s fits several regions, give the code: ' % v + '; '.join('%s %s' % x[:2] for x in short[:25])) if short else 'no region with the name %s; a municipality is not a region, use --near' % v)
# The rule for road numbers is that of code/extract.py in the repository: one spelling for every table
CC = ('BE', 'NL', 'DE'); ROAD_FIELDS = ('road', 'road_by_place', 'road_numbers', 'carries', 'road_above', 'road_below', 'road_on', 'road_under')
STATE_ONLY = {'708', '783', '835'}
# The European number is not in the files; it is on the signs of the motorways of Belgium
EUROPEAN = {'E17': ['A14'], 'E313': ['A13'], 'E314': ['A2'], 'E403': ['A17'], 'E411': ['A4'], 'E429': ['A8'], 'E19': ['A1', 'A7'], 'E25': ['A25', 'A26'], 'E34': ['A11', 'A21', 'N49'], 'E40': ['A3', 'A10', 'A18'], 'E42': ['A7', 'A15']}
def one_label(v, cc):
    """The spelling of a road number that is the same in every table: as on signs in Belgium (N80, A13, N12g, R1-1) and Germany (A45, B1, K7(SI)), the number alone in the Netherlands, where the letter differs between the sources."""
    v = str(v).strip()
    if cc == 'NL':
        if re.fullmatch(r'0\d|10', v): return None                              # Zuid-Holland numbers its waterways 01 to 10 in the same field: 10 is the Merwedekanaal and not the A10
        m = re.fullmatch(r'(state road |national |provincial )?([ANS]?)0*(\d{1,4})([a-zA-Z]?)', v)
        if not m: return None
        return 'state road ' + m[3] if m[3] in STATE_ONLY and not m[2] and m[1] != 'provincial ' else (m[2] if m[2] == 'S' else '') + m[3] + m[4].lower()
    if cc == 'DE': m = re.match(r'([ABLKS]) ?0*(\d+)([a-z]?)(\([A-ZÄÖÜ]+\))?', v); return ''.join(x or '' for x in m.groups()) if m else None
    m = re.fullmatch(r'([ABNRT])(\d{3})(\d)(\d{3})?', v)                       # Flanders: N0800, N0800001. The fourth digit is the letter behind the number (N0127 is N12g), on ring roads a number (R0011 is R1-1)
    if m: return m[1] + str(int(m[2])) + ('' if m[3] == '0' else '-' + m[3] if m[1] == 'R' else chr(96 + int(m[3])))
    m = re.fullmatch(r'([ABNR])(\d{3})(\d{3})', v)                             # Wallonia: N089031
    if m: return m[1] + str(int(m[2]))
    m = re.fullmatch(r'(R\d{1,2})([atAT])[12]', v)                               # new codes of the ring of Antwerp: R1a2
    if m: return m[1] + m[2].lower()
    m = re.fullmatch(r'([ABFNRT])0*(\d{1,3})([a-z]?)(_[A-Z])?', v)                 # N80, N080, N63a
    return m[1] + m[2] + m[3] if m else None
def road_labels(v, cc): return [x for x in (one_label(p, cc) for p in re.split(r'\s*[;,/]\s*', str(v))) if x]      # a field can name several roads: A0130; N0190
def asked_roads(text):
    """{country: label} for the road that a user types."""
    v = re.sub(r'\s+', ' ', text.strip()); v = v if re.match(r'(?i)(state road|national|provincial) ', v) else v.replace(' ', ''); v = v[0].upper() + v[1:] if re.match(r'[a-z]\d', v) else v
    if re.fullmatch(r'[ABNRT]\d{4}(\d{3})?|[ABNR]\d{6}', v): return {'BE': one_label(v, 'BE')}
    if v in EUROPEAN:
        if len(EUROPEAN[v]) > 1: sys.exit('The %s runs over several national roads of Belgium, among them %s. Give one of them.' % (v, ', '.join(EUROPEAN[v])))
        print('The %s is the %s of Belgium.' % (v, EUROPEAN[v][0]), file=sys.stderr); return {'BE': EUROPEAN[v][0]}
    return {c: one_label(v, c) for c in CC if one_label(v, c)}
def names(v): return {plain(p).strip() for p in re.split(r'[,/()]', str(v)) if p.strip()}
def load(table, a):
    import pandas as pd, pyarrow.parquet as pq
    d = 'clusters/%s_%s.parquet' if a.clusters else 'data/%s/%s.parquet'; have = [c for c in CC if d % (table, c) in index()]; reg = code(a.region) if a.region else None
    if not have: sys.exit('no table %s. See the command tables.' % table)
    want = [c for c in have if (not a.country or c == a.country) and (not reg or reg[:2] == c)]
    if a.municipality and table != 'bridges': want = [c for c in want if c != 'DE'] or want      # no other German table names the municipality
    if a.near and not a.country and not reg:
        x, y = a.near; r = rows('data/regions.csv'); m = a.m / 111000 + .02; want = [c for c in want if any(q['country'] == c and float(q['lon_min']) - 2 * m <= x <= float(q['lon_max']) + 2 * m and float(q['lat_min']) - m <= y <= float(q['lat_max']) + m for q in r)]
    if not (a.region or a.near or a.road or a.country or a.municipality): sys.exit('give --region, --near, --road, --municipality or --country')
    if a.road:                                                                 # one number can be a road in each country
        road = {c: v for c, v in asked_roads(a.road).items() if c in want}
        if not road: sys.exit('%s is not read as the number of a road%s. Examples: N80, A2, B1, 002. Of the European numbers only those of Belgium are known (E313).' % (a.road, ' in ' + a.country if a.country else ''))
        hit = [c for c in road if len(road) > 1 and any(road[c] == one_label(v, c) for v in pd.read_parquet(fetch('clusters/roads_%s.parquet' % c), columns=['road']).road.dropna())]
        if len(hit) > 1: sys.exit('%s is a road in %s. Add --country.' % (a.road, ' and in '.join(hit)))
        want = hit or list(road)
    out, why = [], []
    for c in want:
        p = fetch(d % (table, c)); col = pq.read_schema(p).names; keep = [k for k in col if k != 'wkt']; flt = None
        if a.road:
            k = [k for k in ROAD_FIELDS if k in col]
            if not k and 'site_id' in col:                                     # values of the counting places on the road
                s = pd.read_parquet(fetch('data/count_sites/%s.parquet' % c), columns=['site_id', 'road']); flt = [('site_id', 'in', list(s.site_id[[road[c] == one_label(v, c) for v in s.road]]))]
            elif not k: sys.exit('the table %s has no road number. Use --near or --region' % table)
            else:
                v = {q: [x for x in pq.read_table(p, columns=[q])[q].combine_chunks().unique().to_pylist() if x is not None and road[c] in road_labels(x, c)] for q in k}; flt = [[(q, 'in', x)] for q, x in v.items() if x]
                if not flt: continue
        if a.municipality:
            if 'municipality' not in col: sys.exit('the table %s has no municipality for %s. Use --near' % (table, c))
            v = [x for x in pq.read_table(p, columns=['municipality'])['municipality'].combine_chunks().unique().to_pylist() if x is not None and plain(a.municipality) in names(x)]
            if not v: continue
            m = ('municipality', 'in', v); flt = [m] if not flt else [q + [m] for q in flt] if isinstance(flt[0], list) else flt + [m]
        q = pd.read_parquet(p, columns=keep, filters=flt)
        if 'country' not in q: q.insert(0, 'country', c)
        if reg and len(reg) > 2: q = q[q.nuts3.astype(str).str.startswith(reg)] if 'nuts3' in q else sys.exit('the table %s has no region' % table)
        if a.near:
            if 'lon' not in q: sys.exit('the table %s has no coordinates. For counts look up count_sites first' % table)
            import numpy as np
            x, y = map(np.radians, a.near); u, w = np.radians(q.lon.astype(float)), np.radians(q.lat.astype(float)); s = 2 * 6371008.8 * np.arcsin(np.sqrt(np.sin((w - y) / 2) ** 2 + np.cos(y) * np.cos(w) * np.sin((u - x) / 2) ** 2)); q = q.assign(distance_m=s.round(1))[s <= a.m].sort_values('distance_m')
        if a.year:
            y0, y1 = a.year[0], a.year[-1]; k = next((k for k in ('year', 'list_year', 'survey_year') if k in q), None); num = lambda s: pd.to_numeric(s.astype(object).astype(str).str[:4], errors='coerce')
            if k: q = q[num(q[k]).between(y0, y1)]
            elif 'first_year' in q: q = q[(num(q.first_year) <= y1) & (num(q.last_year) >= y0)]
            elif 'start' in q: q = q[(num(q.start) <= y1) & ((num(q.end) >= y0) | num(q.end).isna())]      # a period that touches the years
            else: sys.exit('the table %s has no year' % table)
        out.append(q)
    r = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    if r.empty: print('nothing found in %s %s' % (table, ', '.join(want) or 'of this country') + ('. In NUTS 2024 Utrecht is NL35 and Zuid-Holland is NL36' if reg and reg[:4] in ('NL31', 'NL33') else ''), file=sys.stderr)
    return r
def show(d, n):
    for r in d.head(n).to_dict('records'): print(json.dumps({k: (v.item() if hasattr(v, 'item') else v) for k, v in r.items() if v is not None and v == v and str(v) not in ('<NA>', 'None', '')}, ensure_ascii=False, default=str))
def main():
    p = argparse.ArgumentParser(description=__doc__); s = p.add_subparsers(dest='cmd', required=True); s.add_parser('tables')
    q = s.add_parser('fields'); q.add_argument('table'); q = s.add_parser('region'); q.add_argument('word'); q = s.add_parser('name'); q.add_argument('word'); q.add_argument('--country', choices=CC); q = s.add_parser('sources'); q.add_argument('ids', nargs='+'); q = s.add_parser('bridge'); q.add_argument('id')
    for c in ('get', 'count'):
        q = s.add_parser(c); q.add_argument('table'); q.add_argument('--region'); q.add_argument('--country', choices=['BE', 'NL', 'DE']); q.add_argument('--road'); q.add_argument('--municipality'); q.add_argument('--year', nargs='+', type=int); q.add_argument('--near', nargs=2, type=float, metavar=('LON', 'LAT')); q.add_argument('--m', type=float, default=500); q.add_argument('--clusters', action='store_true')
        if c == 'get': q.add_argument('--limit', type=int, default=10); q.add_argument('--out')
        else: q.add_argument('--by', nargs='+', required=True)
    a = p.parse_args()
    if a.cmd == 'tables':
        k = {}
        for f in (x for x in index().values() if not x['path'].startswith('noncommercial')): t, c = re.match(r'(?:data/(\w+)/(\w\w)|clusters/(\w+)_(\w\w))\.parquet', f['path']).group(1, 2) if f['path'].startswith('data') else re.match(r'clusters/(\w+)_(\w\w)\.parquet', f['path']).groups(); k.setdefault(('' if f['path'].startswith('data') else 'clusters: ') + t, []).append('%s %s rows %.1f MB' % (c, format(f['rows'], ','), f['bytes'] / 1e6))
        for t, v in k.items(): print('%-30s %s' % (t, '; '.join(v)))
        print(re.search(r'Version \d[^\n]*', get('README.md').decode('utf-8')).group(0))
    elif a.cmd == 'fields':
        t = get('DATA_DICTIONARY.md').decode('utf-8'); m = re.search(r'(?ms)^##+ %s(?:_<country>)?\n(.*?)(?=^##+ |\Z)' % re.escape(a.table), t); print(m.group(1).strip() if m else 'no table ' + a.table)
    elif a.cmd == 'region': print('\n'.join('%s  %s' % x[:2] for x in places(a.word)) or 'no region with this word')
    elif a.cmd == 'name':
        import pandas as pd
        n = 0
        for c in ([a.country] if a.country else CC):
            h = pd.read_parquet(fetch('clusters/bridges_%s.parquet' % c), columns=['cluster_id', 'name', 'municipality', 'structure_kind', 'year_built', 'lon', 'lat']); h = h[[isinstance(v, str) and plain(a.word) in plain(v) for v in h.name]]; show(h, 25); n += len(h)
        print('bridges with this word in the name', n)
    elif a.cmd == 'sources':
        for r in rows('CATALOGUE.csv'):
            if r['source_id'] in a.ids: print(json.dumps({k: r[k] for k in ('source_id', 'title', 'holder', 'period', 'licence', 'address')}, ensure_ascii=False))
    elif a.cmd == 'bridge':
        import pandas as pd
        m = re.fullmatch(r'BR-(BE|NL|DE)-\d{6}', a.id) or sys.exit('a bridge has a code such as BR-BE-000181'); h = pd.read_parquet(fetch('clusters/bridges_%s.parquet' % m.group(1))); h = h[h.cluster_id == a.id]
        if h.empty: sys.exit('no bridge ' + a.id)
        show(h, 1); n = pd.read_parquet(fetch('clusters/bridge_members_%s.parquet' % m.group(1))); n = n[n.cluster_id == a.id]; print('linked records:', json.dumps({'%s, %s' % k: int(v) for k, v in n.groupby(['table', 'relation'], observed=True).size().items()}, ensure_ascii=False))
        for t, k in (('structures', 'nearest_bridge_cluster'), ('bridge_condition', 'cluster_id'), ('bridge_closures', 'bridge_cluster')):      # tables that name the bridge in a field of their own
            if 'data/%s/%s.parquet' % (t, m.group(1)) in index(): d = pd.read_parquet(fetch('data/%s/%s.parquet' % (t, m.group(1)))); d = d[[a.id in str(v).split('; ') for v in d[k]]]; print('rows of %s:' % t, len(d)); show(d.drop(columns='wkt', errors='ignore'), 5)
    elif a.cmd == 'get':
        d = load(a.table, a); print('found', len(d), file=sys.stderr); show(d, a.limit)
        if a.out: d.to_csv(a.out, index=False); print('saved', a.out, file=sys.stderr)
        if 'source_id' in d and len(d): print('sources:', ', '.join(sorted(d.source_id.astype(str).unique())))
    else:
        d = load(a.table, a); bad = [k for k in a.by if k not in d and len(d)]
        if bad: sys.exit('unknown field %s. Fields: %s' % (', '.join(bad), ', '.join(d.columns)))
        for k, v in (d.groupby(a.by, observed=True, dropna=False).size().items() if len(d) else []): print(' | '.join(map(str, k if isinstance(k, tuple) else (k,))), v)
        print('total', len(d))
if __name__ == '__main__':
    try: main()
    except urllib.error.URLError as e: sys.exit('the files could not be fetched: %s' % e)
