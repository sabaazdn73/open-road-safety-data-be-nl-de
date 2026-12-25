# Writes files.json (path, address, size, rows and SHA-256 of every Parquet file) and completes datapackage.json with the address, size and hash of each file.
# Runs after describe.py. Usage: python files_list.py
from common import *; import hashlib
U = 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/'
F = [dict(path=p[len(OUT):], url=U + p[len(OUT):], bytes=os.path.getsize(p), rows=pq.ParquetFile(p).metadata.num_rows, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in sorted(glob.glob(OUT + 'data/*/*.parquet')) + sorted(glob.glob(OUT + 'clusters/*.parquet')) + sorted(glob.glob(OUT + 'noncommercial/*.parquet'))]
for f in F:
    if f['path'].startswith('noncommercial/'): f['terms'] = 'only for use that is neither commercial nor advertising, see noncommercial/README.md'
open(OUT + 'files.json', 'w', encoding='utf8').write(json.dumps(F, indent=1, ensure_ascii=False) + '\n')
d = json.load(open(OUT + 'datapackage.json', encoding='utf8')); by = {f['path']: f for f in F}
d['licenses'] = [dict(name='CC-BY-4.0', title='Creative Commons Attribution 4.0, for the joins and the fields added in this dataset. Every source keeps its own terms, see CATALOGUE.csv and DATA_LICENCES.md. The files in noncommercial/ are only for use that is neither commercial nor advertising')]
d['description'] = 'Open records of bridges, road works, crashes, traffic counts, road links, limit signs, dangerous points, detours and pavement surface for Belgium, the Netherlands and Germany, in tables with the same fields per country and joined per bridge, road and region.'
for r in d['resources']: f = by[r['path']]; r['remote'], r['bytes'], r['hash'] = f['url'], f['bytes'], 'sha256:' + f['sha256']
open(OUT + 'datapackage.json', 'w', encoding='utf8').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print(len(F), 'files,', round(sum(f['bytes'] for f in F) / 1e6, 1), 'MB, largest', round(max(f['bytes'] for f in F) / 1e6, 1), 'MB;', len(d['resources']), 'resources in datapackage.json')
