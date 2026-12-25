#!/usr/bin/env python
"""Fetch tables of the dataset by address into data/ and clusters/, for use without a clone of the repository.

  python download.py                       all files (about 380 MB)
  python download.py crashes works         only these tables
  python download.py --country BE          only one country
  python download.py --clusters            only the cluster files
  python download.py noncommercial         the volumes on the roads of Wallonia, only for use that is neither commercial nor advertising
The files and their SHA-256 values are listed in files.json. A file that is already there with the right size is not fetched again.
Needs Python 3.8 or later, no packages.
"""
import argparse, hashlib, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tables', nargs='*'); p.add_argument('--country', choices=['BE', 'NL', 'DE']); p.add_argument('--clusters', action='store_true'); a = p.parse_args()
    files = json.load(open(os.path.join(HERE, 'files.json'), encoding='utf-8')); bad = []
    for f in files:
        part = f['path'].split('/'); table = part[1] if part[0] == 'data' else part[0]
        if part[0] == 'noncommercial' and 'noncommercial' not in a.tables: continue      # other terms, so only when asked for
        if a.clusters and part[0] != 'clusters': continue
        if a.tables and table not in a.tables: continue
        if a.country and a.country not in part[-1]: continue
        out = os.path.join(HERE, *part); os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.exists(out) and os.path.getsize(out) == f['bytes']: print('there  ', f['path']); continue
        print('fetch  ', f['path'], round(f['bytes'] / 1e6, 1), 'MB', flush=True)
        urllib.request.urlretrieve(f['url'], out + '.part')
        if hashlib.sha256(open(out + '.part', 'rb').read()).hexdigest() != f['sha256']: bad.append(f['path']); print('  the file differs from files.json, not kept'); os.remove(out + '.part'); continue
        os.replace(out + '.part', out)
    if bad: sys.exit('Not fetched correctly: ' + ', '.join(bad))
if __name__ == '__main__': main()
