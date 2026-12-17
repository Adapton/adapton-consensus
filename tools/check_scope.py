"""Cross-check the eleven semantic snapshots and fault-test a consensus run."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

import compare
from scope_ref import source, expected

root = Path(__file__).resolve().parents[1]
ex = next(e for e in json.loads((root/'experiments.json').read_text()) if e['kind'] == 'scope')
trace = json.loads((root/'tools/tc789/scope-candidate.json').read_text())
ids = [None, 'A', 'B', 'C', 'Y', 'Z']
for row, snapshot in zip(expected(ex), trace, strict=True):
    live = []
    for i in range(0, len(row), 4):
        tag, a, b, code = row[i:i+4]
        if tag:
            uid, name, _, count = source[str(tag)]
            live.append([ids[uid], name, [['x', ids[t]] for t in [a,b][:count]], code])
    assert live == snapshot['expected'], snapshot['after']

run = Path(sys.argv[1])/ex['name']
assert compare.compare(ex, run)[0]
with TemporaryDirectory() as folder:
    for impl in ('ocaml','rust','lean'):
        shutil.copy(run/(impl+'.json'), folder)
        lines = (run/(impl+'.out')).read_text().splitlines()
        row = json.loads(lines[1].removeprefix('OUT '))
        assert row[8:12] == [4,2,2,0]
        row[9] = 1  # Stale first use. The second use and type code remain correct.
        lines[1] = 'OUT ' + json.dumps(row)
        (Path(folder)/(impl+'.out')).write_text('\n'.join(lines)+'\n')
    # Even if all three make the same mistake, the independent oracle rejects it.
    assert not compare.compare(ex, folder)[0]
print('All snapshots match. A shared stale target fails comparison.')
