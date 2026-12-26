#!/usr/bin/env python
"""Writes views.sql and rules.sql from datapackage.json, so that the SQL always has the tables, keys and limits of the dataset. Run it after a table has changed.

    python sql/make_sql.py
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, '..', 'datapackage.json'), encoding='utf-8'))
q = lambda s: "'" + str(s).replace("'", "''") + "'"
n = lambda s: '"' + s + '"'
CLUSTER = {'bridges': 'bridge_clusters', 'roads': 'road_clusters'}      # clusters/bridges and data/bridges are different tables


def view(path):
    f = os.path.basename(path); c = re.match(r'(.+)_(BE|NL|DE)\.parquet$', f)
    if path.startswith('clusters/'): return CLUSTER.get(c[1], c[1])
    return path.split('/')[1] if path.startswith('data/') and path.endswith('.parquet') else {'CATALOGUE.csv': 'catalogue', 'code_lists.csv': 'code_lists', 'FIELD_QUALITY.csv': 'field_quality'}.get(f, os.path.splitext(f)[0])


def source(R):
    paths = [r['path'] for r in R]
    if paths[0].endswith('.csv'): return f"read_csv({q(paths[0])}, header = true, columns = {{" + ', '.join(f"{q(f['name'])}: {q({'integer': 'BIGINT', 'number': 'DOUBLE'}.get(f['type'], 'VARCHAR'))}" for f in R[0]['schema']['fields']) + '})'
    return "read_parquet([" + ', '.join(map(q, paths)) + "], union_by_name = true, filename = true)"


def main():
    T = {}
    for r in D['resources']: T.setdefault(view(r['path']), []).append(r)
    o = ['-- Views on the Parquet files, one per table, with the countries together. Written by make_sql.py from datapackage.json.', '-- Start DuckDB in the main folder of the repository:   duckdb roads.duckdb -f sql/views.sql', '-- A view reads the files when it is used. Nothing is copied, and roads.duckdb stays small.', '']
    for v, R in T.items():
        s = source(R); f = [x['name'] for r in R for x in r['schema']['fields']]
        head = '*' if s.startswith('read_csv') else '* EXCLUDE (filename)' if 'country' in f else r"regexp_extract(filename, '(BE|NL|DE)\.parquet', 1) AS country, * EXCLUDE (filename)" if '_' in os.path.basename(R[0]['path']) and v != R[0]['name'] or R[0]['path'].startswith('data/') else '* EXCLUDE (filename)'
        o += [f'CREATE OR REPLACE VIEW {n(v)} AS SELECT {head} FROM {s};', f"COMMENT ON VIEW {n(v)} IS {q(R[0].get('description') or '')};"]
    open(os.path.join(HERE, 'views.sql'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')

    P = {r['name']: r['path'] for r in D['resources']}; one = lambda p: f"read_csv({q(p)}, header = true, all_varchar = true)" if p.endswith('.csv') else f"read_parquet({q(p)})"; part = []
    for r in D['resources']:
        F, S, src = [], r['schema'], one(r['path']); csv = r['path'].endswith('.csv'); rule = lambda kind, field, cond: F.append(f"{{'rule': {q(kind)}, 'field': {q(field)}, 'breaking': count(*) FILTER (WHERE {cond})}}")
        key = S.get('primaryKey')
        if key: k = ', '.join(map(n, key)); F.append(f"{{'rule': 'key is unique', 'field': {q(', '.join(key))}, 'breaking': count(*) - count(DISTINCT ({k}))}}")
        c = re.search(r'(?:^|[/_])(BE|NL|DE)\.parquet$', r['path'])
        if c and any(f['name'] == 'country' for f in S['fields']): rule('is the country of the file', 'country', f"country IS DISTINCT FROM '{c[1]}'")
        for f in S['fields']:
            c, x = f.get('constraints', {}), n(f['name']); num = f'TRY_CAST({x} AS DOUBLE)' if csv else x
            if f['type'] in ('number', 'integer') and csv: rule('is a number', f['name'], f'{x} IS NOT NULL AND {num} IS NULL')
            if f['type'] == 'number' and not csv: rule('is a number', f['name'], f'isnan({x})')
            if c.get('required'): rule('is filled', f['name'], f'{x} IS NULL')
            if 'enum' in c: rule('is a value of the list', f['name'], f"{x} NOT IN ({', '.join(map(q, c['enum']))})")
            if 'minimum' in c: rule('is not below ' + str(c['minimum']), f['name'], f"{num} < {c['minimum']}")
            if 'maximum' in c: rule('is not above ' + str(c['maximum']), f['name'], f"{num} > {c['maximum']}")
            if 'pattern' in c: rule('has the form of the field', f['name'], f"NOT regexp_full_match({x}, {q(c['pattern'].strip('^$'))})")
        if F: part.append(f"SELECT {q(r['name'])} AS tbl, u.rule, u.field, u.breaking FROM (SELECT [\n  " + ',\n  '.join(F) + f"] AS l FROM {src}), unnest(l) AS t(u)")
        for k in S.get('foreignKeys', []):
            to = k['reference']['resource'] or r['name']; a, b = k['fields'], k['reference']['fields']; a, b = ([x] if isinstance(x, str) else x for x in (a, b))
            part.append(f"SELECT {q(r['name'])}, {q('points to a row of ' + to)}, {q(', '.join(a))}, count(*) FROM {src} AS a WHERE " + ' AND '.join(f'a.{n(x)} IS NOT NULL' for x in a) + f" AND NOT EXISTS (SELECT 1 FROM {one(P[to])} AS b WHERE " + ' AND '.join(f'b.{n(y)} = a.{n(x)}' for x, y in zip(a, b)) + ')')
    t = ['-- The rules of the tables as SQL: keys, filled fields, lists of values, limits and relations. Written by make_sql.py from datapackage.json.', '-- Each row of the table rules is one rule with the number of rows that break it. All are expected to be 0. More rules, on the meaning of the values, are in checks.sql.', '-- duckdb roads.duckdb -f sql/rules.sql', '', 'CREATE OR REPLACE TABLE rules (tbl VARCHAR, rule VARCHAR, field VARCHAR, breaking BIGINT);']
    t += [f'INSERT INTO rules {p};' for p in part]; t += ['', "SELECT count(*) AS rules, count(*) FILTER (WHERE breaking > 0) AS rules_broken FROM rules;", 'SELECT * FROM rules WHERE breaking > 0 ORDER BY breaking DESC;']
    open(os.path.join(HERE, 'rules.sql'), 'w', encoding='utf-8').write('\n'.join(t) + '\n'); print(len(T), 'views;', len(part), 'statements in rules.sql')


if __name__ == '__main__': main()
