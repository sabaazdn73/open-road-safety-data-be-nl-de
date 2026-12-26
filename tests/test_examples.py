#!/usr/bin/env python
"""Run the scripts in examples/ on the files of this clone and compare what they print with the output kept beside them.

  python tests/test_examples.py            compare
  python tests/test_examples.py --write    write the output again, after the tables have changed
"""
import glob, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
for f in sorted(glob.glob(os.path.join(HERE, 'examples', '*.py'))):
    r = subprocess.run([sys.executable, f], env=dict(os.environ, BASE=HERE + '/', PYTHONIOENCODING='utf-8'), capture_output=True, text=True, encoding='utf-8'); t = f[:-3] + '.txt'; n = os.path.basename(f)
    if r.returncode: bad += 1; print(n, 'stopped:', r.stderr.strip().split('\n')[-1]); continue
    if '--write' in sys.argv: open(t, 'w', encoding='utf-8').write(r.stdout); print(n, 'written'); continue
    same = os.path.exists(t) and open(t, encoding='utf-8').read() == r.stdout; bad += not same; print(n, 'same output' if same else 'OTHER OUTPUT')
sys.exit(1 if bad else 0)
