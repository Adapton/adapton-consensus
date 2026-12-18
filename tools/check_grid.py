"""Run bounded history fixtures against one or more built Core engines."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import compare
import grid

FIXTURE = grid.ROOT/'standard/grid.json'


def fingerprint(path):
    h = compare.load_history(path)
    normal = dict(events=list(map(compare.event,h['events'])),
                  nodes=list(map(compare.node,h['nodes'])),
                  edges=[compare.edge(x,True) for x in h['edges']])
    if not all(normal.values()) or any(e[-1] is None for e in normal['edges']):
        raise ValueError(f'{path}: incomplete history or missing edge status')
    raw = json.dumps(normal,separators=(',',':')).encode()
    return dict(counts=list(map(len,normal.values())),sha256=hashlib.sha256(raw).hexdigest())


def run_case(job):
    case,commands,out,expected = job
    name = case[0]
    tape, oracle = grid.compile_case(case)
    result = None
    with tempfile.TemporaryDirectory(dir=out,prefix=name+'-') as tmp:
        src = Path(tmp)/'program'
        src.write_text(tape)
        for port,(cmd,cwd) in commands.items():
            path = Path(tmp)/(port+'.json')
            try:
                output = subprocess.check_output([*cmd,src,path],cwd=cwd,text=True)
            except subprocess.CalledProcessError as e:
                raise RuntimeError(f'{name} {port}: {e.stdout[-1000:]}') from e
            rows = [json.loads(l[4:]) for l in output.splitlines() if l.startswith('OUT ')]
            if len(rows)!=len(oracle):
                raise ValueError(f'{name} {port}: got {len(rows)} demands, expected {len(oracle)}')
            for i,(got,want) in enumerate(zip(rows,oracle)):
                if got!=want or any(type(x)!=int for x in got):
                    raise ValueError(f'{name} {port} demand {i}: {got} != {want}')
            actual = fingerprint(path)
            if expected is not None and actual!=expected or result is not None and actual!=result:
                raise ValueError(f'{name} {port}: {actual} differs from {expected or result}')
            result = actual
            if out:
                (out/f'{name}.{port}.json').write_text(json.dumps(actual)+'\n')
    print(f'{name}: {len(oracle)} demands, {result["counts"]}',flush=True)
    return name,result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for port in ('ocaml','rust','lean'):
        parser.add_argument('--'+port,type=Path,help='path to the regular consensus binary')
    parser.add_argument('--record',action='store_true',help='write a new fixture after all three agree')
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--fixture',type=Path)
    parser.add_argument('--fanout',action='store_true',help='run the proposed wide trie suite')
    a = parser.parse_args()
    commands = {}
    for port,binary,tc in [('ocaml',a.ocaml,'typecheck.exe'),('rust',a.rust,'typecheck')]:
        if binary:
            commands[port]=([binary.absolute().with_name(tc),'grid'],None)
    if a.lean:
        commands['lean']=(['lake','env','lean','-s65536','--run',grid.ROOT/'drivers/lean/Grid.lean'],
                          a.lean.absolute().parents[3])
    if not commands or (a.record and len(commands)!=3):
        parser.error('select a Core port, or all three for --record')
    if a.out:
        a.out=a.out.resolve()
        a.out.mkdir(exist_ok=True,parents=True)
    fixture = a.fixture or (FIXTURE.with_name('fanout.json') if a.fanout else FIXTURE)
    cases = list(grid.fanout_cases() if a.fanout else grid.cases())
    count, demands = (12, 332) if a.fanout else (155, 4499)
    if len(set(c[0] for c in cases))!=count or sum(c[-1] for c in cases)!=demands:
        raise ValueError('incomplete grid')
    fixtures={} if a.record else json.loads(fixture.read_text())
    if not a.record and (not all(isinstance(v,dict) for v in fixtures.values()) or set(fixtures)!={c[0] for c in cases}):
        raise ValueError('fixture set differs')
    with ProcessPoolExecutor(a.jobs) as pool:
        results=dict(pool.map(run_case,[(c,commands,a.out,None if a.record else fixtures[c[0]]) for c in cases]))
    if a.record:
        fixture.write_text(json.dumps(results,sort_keys=True,indent=1)+'\n')
    print(f'{", ".join(commands)}: {count} histories, {demands} demands per port passed')


if __name__=='__main__':
    main()
