#!/usr/bin/env python
"""Fetch tables of the dataset by address into data/ and clusters/, for use without a clone of the repository.

  python download.py                       all files (about 510 MB)
  python download.py --list                the tables with their countries and sizes
  python download.py crashes works         only these tables
  python download.py --country BE          only one country
  python download.py --clusters            only the cluster files; one of them by name: bridge_clusters, bridge_members, road_clusters, works_sites
  python download.py --tag v2.0.0          the files of one version, for work that others must be able to repeat. Without it: the newest version
  python download.py noncommercial         the volumes on the roads of Wallonia, only for use that is neither commercial nor advertising
The files and their SHA-256 values are listed in files.json, which is fetched when it is not there. A file that is already there with the right size is not fetched again.
The small files that extract.py needs (regions, catalogue, citation, meanings of the fields and values) are always fetched. Needs Python 3.8 or later, no packages.
"""
import argparse, hashlib, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/'
SMALL = ['data/regions.csv', 'data/region_groups.csv', 'CATALOGUE.csv', 'CITATION.cff', 'DATA_LICENCES.md', 'DATA_DICTIONARY.md', 'datapackage.json', 'code_lists.csv', 'FIELD_QUALITY.csv']; NAMES = {'bridges': 'bridge_clusters', 'roads': 'road_clusters'}
def table(path):
    """The name by which a file is asked for: the folder in data/, or the name of the cluster file, with names of their own where a table in data/ has the same name."""
    part = path.split('/'); stem = part[-1].rsplit('.', 1)[0]
    return part[1] if part[0] == 'data' else part[0] if part[0] != 'clusters' else NAMES.get(stem[:-3], stem[:-3])
def fetch(url, out):
    os.makedirs(os.path.dirname(out), exist_ok=True); urllib.request.urlretrieve(url, out + '.part'); return out + '.part'
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tables', nargs='*'); p.add_argument('--country', choices=['BE', 'NL', 'DE']); p.add_argument('--clusters', action='store_true'); p.add_argument('--list', action='store_true'); p.add_argument('--tag', default=None); a = p.parse_args()
    base = BASE + (a.tag or 'main') + '/'; f = os.path.join(HERE, 'files.json')
    if a.tag or not os.path.exists(f): os.replace(fetch(base + 'files.json', f), f)
    files = json.load(open(f, encoding='utf-8')); known = {}
    for x in files: known.setdefault(table(x['path']), []).append(x)
    if a.list:
        for t, L in known.items(): print(f'{t:24s}', '; '.join(f"{os.path.basename(x['path']).rsplit('.', 1)[0][-2:] if t != 'noncommercial' else os.path.basename(x['path'])} {x['rows']:,} rows {x['bytes'] / 1e6:.1f} MB" for x in L))
        return
    wrong = [t for t in a.tables if t not in known and t != 'clusters']
    if wrong: sys.exit(f'No table {", ".join(wrong)}. Tables: {", ".join(known)}')
    want = [x for x in files if (table(x['path']) in a.tables or 'clusters' in a.tables and x['path'].startswith('clusters/') if a.tables else not x['path'].startswith('noncommercial/'))      # noncommercial has other terms, so only when asked for
            and (not a.clusters or x['path'].startswith('clusters/')) and (not a.country or table(x['path']) == 'noncommercial' or x['path'].rsplit('.', 1)[0].endswith(a.country))]
    if not want: sys.exit('No file fits this choice. See python download.py --list')
    bad = []
    for path in SMALL + (['noncommercial/README.md'] if any(x['path'].startswith('noncommercial/') for x in want) else []):
        out = os.path.join(HERE, *path.split('/'))
        if a.tag or not os.path.exists(out): os.replace(fetch(base + path, out), out)
    for x in want:
        out = os.path.join(HERE, *x['path'].split('/'))
        if os.path.exists(out) and os.path.getsize(out) == x['bytes']: print('there  ', x['path']); continue
        print('fetch  ', x['path'], round(x['bytes'] / 1e6, 1), 'MB', flush=True); part = fetch(base + x['path'], out)
        if hashlib.sha256(open(part, 'rb').read()).hexdigest() != x['sha256']: bad.append(x['path']); print('  the file differs from files.json, not kept'); os.remove(part); continue
        os.replace(part, out)
    if bad: sys.exit('Not fetched correctly: ' + ', '.join(bad) + '. If files.json here is that of another version, delete it and start again.')
if __name__ == '__main__': main()
