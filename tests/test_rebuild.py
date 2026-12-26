#!/usr/bin/env python
"""Small test of the rebuild: makes some tables again from their source files, in a temporary folder, and compares every value with the published files.

  RAW=/path/to/raw python tests/test_rebuild.py        about half a minute, 0.4 GB of memory, 60 MB of disk

Source files needed under RAW, 16 MB: boundaries/nuts3_2024_be_de_nl_lu.geojson, raw_be_nl_de/be_major_roads_noise_2021/ (the unpacked geopackage) and
raw_be_nl_de/be_wallonia_traffic/ (two workbooks). Addresses and SHA-256 values: source_checksums.csv. The clone is only read.
Later steps of the build add fields to these tables (add_labels.py and harmonise.py), so the test compares the fields that the step itself makes. Exit code 0: every value is equal.
"""
import os, shutil, subprocess, sys, tempfile, time
import pyarrow.parquet as pq
from compare_build import differences
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = [('add_volumes.py', ['data/section_volumes/BE', 'noncommercial/wallonia_section_volumes', 'noncommercial/wallonia_section_volumes_month_2025']),
         ('compiled_tables.py', ['data/bridge_closures/BE', 'data/pavement_works/BE'])]
NEEDS = ['data/reference_points', 'data/detours', 'data/works', 'clusters', 'compiled', 'CATALOGUE.csv']      # published files that these steps read
def main():
    if not os.environ.get('RAW'): sys.exit('Set RAW to the folder of the source files, see SOURCE_FILES.md')
    tmp = tempfile.mkdtemp(prefix='rebuild_'); out = os.path.join(tmp, 'out'); bad = 0
    try:
        shutil.copytree(os.path.join(SRC, 'code'), os.path.join(tmp, 'code'), ignore=shutil.ignore_patterns('__pycache__'))
        for p in NEEDS: a, b = os.path.join(SRC, *p.split('/')), os.path.join(out, *p.split('/')); os.makedirs(os.path.dirname(b), exist_ok=True); (shutil.copytree if os.path.isdir(a) else shutil.copy)(a, b)
        for step, files in STEPS:
            t = time.time(); r = subprocess.run([sys.executable, step], cwd=os.path.join(tmp, 'code'), env=dict(os.environ, OUT=out), capture_output=True, text=True); print(f'{step}: exit code {r.returncode}, {time.time() - t:.0f} s', flush=True)
            if r.returncode: print(r.stderr[-1500:]); bad += 1; continue
            for f in files:
                new, old = (os.path.join(d, *f.split('/')) + '.parquet' for d in (out, SRC)); x, y = pq.read_schema(old).names, pq.read_schema(new).names; d = f'fields {sorted(set(y) - set(x))} are not in the published file' if set(y) - set(x) else differences(old, new, shared=True); bad += bool(d); k = [c for c in x if c not in y]
                print(f'  {f}: {pq.ParquetFile(new).metadata.num_rows:,} rows,', 'every value equal' if not d else f'different: {d}', f'(added by later steps: {", ".join(k)})' if k else '')
    finally: shutil.rmtree(tmp)
    return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
