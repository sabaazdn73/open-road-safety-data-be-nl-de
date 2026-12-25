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
def load(table, a):
    import numpy as np, pandas as pd, pyarrow.parquet as pq
    d = 'clusters/%s_%s.parquet' if a.clusters else 'data/%s/%s.parquet'; have = [c for c in ('BE', 'NL', 'DE') if d % (table, c) in index()]; reg = code(a.region) if a.region else None
    if not have: sys.exit('no table %s. See the command tables.' % table)
    want = [c for c in have if (not a.country or c == a.country) and (not reg or reg[:2] == c)]
    if a.near and not a.country and not reg:
        x, y = a.near; r = rows('data/regions.csv'); m = a.m / 111000 + .02; want = [c for c in want if any(q['country'] == c and float(q['lon_min']) - 2 * m <= x <= float(q['lon_max']) + 2 * m and float(q['lat_min']) - m <= y <= float(q['lat_max']) + m for q in r)]
    if not (a.region or a.near or a.road or a.country): sys.exit('give --region, --near, --road or --country')
    out = []
    for c in want:
        p = fetch(d % (table, c)); col = pq.read_schema(p).names; q = pd.read_parquet(p, columns=[k for k in col if k != 'wkt'])
        if 'country' not in q: q.insert(0, 'country', c)
        if reg and len(reg) > 2: q = q[q.nuts3.astype(str).str.startswith(reg)]
        if a.road:
            if 'road' not in q: sys.exit('the table %s has no road number' % table)
            v = a.road.upper().replace(' ', ''); m = re.fullmatch(r'([ABNRT])(\d{1,3})', v); v2 = '%s%03d0' % (m.group(1), int(m.group(2))) if m else v; r = q.road.astype(str); q = q[r.isin([v, v2]) | (r.str.slice(0, 5) == v2) & (len(v2) == 5)]
        if a.near:
            x, y = map(np.radians, a.near); u, w = np.radians(q.lon.astype(float)), np.radians(q.lat.astype(float)); s = 2 * 6371008.8 * np.arcsin(np.sqrt(np.sin((w - y) / 2) ** 2 + np.cos(y) * np.cos(w) * np.sin((u - x) / 2) ** 2)); q = q.assign(distance_m=s.round(1))[s <= a.m].sort_values('distance_m')
        out.append(q)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()
def show(d, n):
    for r in d.head(n).to_dict('records'): print(json.dumps({k: (v.item() if hasattr(v, 'item') else v) for k, v in r.items() if v is not None and v == v and str(v) not in ('<NA>', 'None', '')}, ensure_ascii=False, default=str))
def main():
    p = argparse.ArgumentParser(description=__doc__); s = p.add_subparsers(dest='cmd', required=True); s.add_parser('tables')
    q = s.add_parser('fields'); q.add_argument('table'); q = s.add_parser('region'); q.add_argument('word'); q = s.add_parser('sources'); q.add_argument('ids', nargs='+'); q = s.add_parser('bridge'); q.add_argument('id')
    for c in ('get', 'count'):
        q = s.add_parser(c); q.add_argument('table'); q.add_argument('--region'); q.add_argument('--country', choices=['BE', 'NL', 'DE']); q.add_argument('--road'); q.add_argument('--near', nargs=2, type=float, metavar=('LON', 'LAT')); q.add_argument('--m', type=float, default=500); q.add_argument('--clusters', action='store_true')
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
    elif a.cmd == 'sources':
        for r in rows('CATALOGUE.csv'):
            if r['source_id'] in a.ids: print(json.dumps({k: r[k] for k in ('source_id', 'title', 'holder', 'period', 'licence', 'address')}, ensure_ascii=False))
    elif a.cmd == 'bridge':
        import pandas as pd
        m = re.fullmatch(r'BR-(BE|NL|DE)-\d{6}', a.id) or sys.exit('a bridge has a code such as BR-BE-000181'); h = pd.read_parquet(fetch('clusters/bridges_%s.parquet' % m.group(1))); h = h[h.cluster_id == a.id]
        if h.empty: sys.exit('no bridge ' + a.id)
        show(h, 1); n = pd.read_parquet(fetch('clusters/bridge_members_%s.parquet' % m.group(1))); n = n[n.cluster_id == a.id]; print('linked records:', json.dumps({'%s, %s' % k: int(v) for k, v in n.groupby(['table', 'relation'], observed=True).size().items()}, ensure_ascii=False))
    elif a.cmd == 'get':
        d = load(a.table, a); print('found', len(d), file=sys.stderr); show(d, a.limit)
        if a.out: d.to_csv(a.out, index=False); print('saved', a.out, file=sys.stderr)
        if 'source_id' in d and len(d): print('sources:', ', '.join(sorted(d.source_id.astype(str).unique())))
    else:
        d = load(a.table, a); bad = [k for k in a.by if k not in d]
        if bad: sys.exit('unknown field %s. Fields: %s' % (', '.join(bad), ', '.join(d.columns)))
        g = d.groupby(a.by, observed=True, dropna=False).size()
        for k, v in g.items(): print(' | '.join(map(str, k if isinstance(k, tuple) else (k,))), v)
        print('total', len(d))
if __name__ == '__main__':
    try: main()
    except urllib.error.URLError as e: sys.exit('the files could not be fetched: %s' % e)
