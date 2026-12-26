#!/usr/bin/env python
"""Run the SQL files of this folder on the Parquet files of this clone.

    pip install duckdb
    python sql/run.py                 the database, the rules, the checks and the queries; compares the answers with queries.txt
    python sql/run.py --write         the same, and writes rules_summary.csv, checks.csv and queries.txt again, after the tables have changed
    python sql/run.py --copy FILE     a database that holds the rows and not only the views (about 820 MB), for work without the Parquet files. The two tables of the folder noncommercial/ are left out

roads.duckdb is written in the main folder of the repository. Exit code 0: no rule is broken and the answers are the same.
"""
import argparse, os, re, sys, time
import duckdb
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT)
text = lambda n: open(os.path.join('sql', n), encoding='utf-8').read()


def show(cur):
    """a result as a plain table: the same text with every version of the packages"""
    h = [x[0] for x in cur.description]; r = [['' if v is None else f'{v:,.10g}' if isinstance(v, float) else str(v) for v in q] for q in cur.fetchall()]; w = [max(len(a) for a in c) for c in zip(h, *r)]
    return '\n'.join('  '.join(v.ljust(k) for v, k in zip(q, w)).rstrip() for q in [h] + r)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--write', action='store_true'); p.add_argument('--copy'); p.add_argument('--db', default='roads.duckdb'); a = p.parse_args(); t = time.time()
    c = duckdb.connect(a.db); c.execute(text('views.sql')); views = [r[0] for r in c.execute('SELECT view_name FROM duckdb_views() WHERE NOT internal ORDER BY 1').fetchall()]; print(len(views), 'views')
    if a.copy:
        c.execute(f"ATTACH '{a.copy}' AS out")
        for v in [v for v in views if not v.startswith('wallonia_')]: c.execute(f'CREATE OR REPLACE TABLE out."{v}" AS SELECT * FROM "{v}"')
        c.execute('DETACH out'); print(a.copy, round(os.path.getsize(a.copy) / 1e6), 'MB')
    c.execute(text('rules.sql')); s = c.execute("SELECT CASE WHEN rule LIKE 'is not below%' THEN 'is not below its limit' WHEN rule LIKE 'is not above%' THEN 'is not above its limit' WHEN rule LIKE 'points to%' THEN 'points to a row of another table' ELSE rule END AS rule, count(*) AS rules, count(*) FILTER (WHERE breaking > 0) AS broken FROM rules GROUP BY 1 ORDER BY 1"); s = [[x[0] for x in s.description]] + s.fetchall(); print(*('  '.join(map(str, r)) for r in s), sep='\n'); bad = sum(r[2] for r in s[1:])
    for r in c.execute('SELECT * FROM rules WHERE breaking > 0 ORDER BY breaking DESC LIMIT 50').fetchall(): print('BROKEN', *r)
    k = c.execute(text('checks.sql')); k = [[x[0] for x in k.description]] + sorted(k.fetchall()); print(*('  '.join(map(str, r)) for r in k), sep='\n'); bad += sum(r[2] > 0 for r in k[1:]); out = []
    for q in re.split(r'\n(?=-- \d+\. )', text('queries.sql'))[1:]: out.append(q.split('\n')[0][3:] + '\n\n' + show(c.execute(q)) + '\n')
    out = '\n'.join(out); same = True
    if a.write:
        import csv
        for n, r in (('rules_summary.csv', s), ('checks.csv', k)): csv.writer(open(os.path.join('sql', n), 'w', newline='', encoding='utf-8'), lineterminator='\n').writerows(r)
        open('sql/queries.txt', 'w', encoding='utf-8').write(out)
    else: same = text('queries.txt') == out; print('queries.txt:', 'same answers' if same else 'OTHER ANSWERS')
    print(bad, 'rules broken;', round(time.time() - t), 's'); c.close(); return 0 if same and not bad else 1


if __name__ == '__main__': sys.exit(main())
