"""Replay every prefix through three engines. The input to a port contains no expected demands."""
import json
from pathlib import Path
import subprocess as sp
import sys

root = Path.cwd()
sys.path.insert(0, str(root/'tools'))
import compare

here = root/'experiments/standing'
out = root/'observer-out'
out.mkdir(exist_ok=True)
fixture = json.loads((here/'observer.json').read_text())
ml = root/'ml/_build/default/replay/observer.exe'
rust = root/'rs/target/debug/examples/observer'

def line(cmd):
    return ' '.join(str(x).lower() if isinstance(x,bool) else str(x) for x in cmd)+'\n'

def run(exe, path, commands):
    with path.open('w') as f:
        sp.run([exe],input=commands,text=True,stdout=f,check=True)

def read(path):
    words=path.read_text().splitlines()[0].split()
    hist=compare.normalized(path)
    raw=compare.load_history(path)
    hist['status']=[e['edge'].get('status') for e in raw['edges']]
    hist['checkpoints']=raw.get('checkpoints',[])
    return words,hist

cases={}
for order,script in enumerate(fixture['scripts']):
    assert script['initial']=={'branch':True,'left-input':2,'right-input':2}
    commands=explicit=''
    reads=[]
    expected=[]
    for i,step in enumerate(script['steps'],1):
        cmd=step['command']
        commands+=line(cmd)
        if cmd[0]=='put':
            explicit+=line(cmd)
        for name,value in step['demands']:
            explicit+=line(['force',name])
            expected.append(str(value))
        if cmd[0] in ('force','value'):
            reads.append(step['error'] or str(step['demands'][0][1]))
        path=out/f'{order}-{i:02}'
        path.write_text(commands)
        run(ml,path.with_suffix('.control'),explicit)
        run(ml,path.with_suffix('.ml'),commands)
        run(rust,path.with_suffix('.rs'),commands)
        cases[path]=(reads.copy(),expected.copy())
sp.run(['lake','env','lean','--run',here/'Observer.lean',*cases],cwd=root/'lean',check=True)
for path,(reads,expected) in cases.items():
    answers,ref=read(path.with_suffix('.control'))
    assert answers==expected,(path,answers,expected)
    for port in ['ml','rs','lean']:
        actual,hist=read(path.with_suffix('.'+port))
        assert actual==reads,(path,port,actual,reads)
        for k,xs in ref.items():
            ys=hist[k]
            if xs!=ys:
                j=next((j for j,(a,b) in enumerate(zip(xs,ys)) if a!=b),min(len(xs),len(ys)))
                raise AssertionError((path,port,k,j,xs[j:j+1],ys[j:j+1]))
    if path.name.endswith('-36'):
        print(path.name, 'reads',reads, {k:len(v) for k,v in ref.items()})
assert len(cases)==72
print('All 72 prefixes agree with explicit demands and expected reads.')
