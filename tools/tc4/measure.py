"""Validate the extracted benchmark records and summarize paired elapsed times."""
from pathlib import Path
from statistics import median
from collections import defaultdict
import sys
P=Path(__file__).resolve().parent
batches=defaultdict(list)
machines={}
for path in sorted(P.glob('*.log')):
    run,job=path.stem.split('-')
    lines=path.read_text().splitlines()
    assert lines[0].startswith('STATICS-MACHINE ') and lines[-1]=='INDEX-PASS'
    machines[job]=lines[0][16:]
    for line in lines[1:]:
        if line=='INDEX-PASS':continue
        assert line.startswith('IDX ')
        d=dict(t.split('=') for t in line.split()[1:])
        mode=d.pop('mode')
        shape={'true':'large','false':'small'}[d.pop('large')]
        n=int(d.pop('n'))
        a={k:(int(v) if k in ('step','pos') else float(v)) for k,v in d.items()}
        a['prepare']=a['edit']+a['index']
        a['repair']=a['route']+a['direct']
        a['all']=a['prepare']+a['repair']
        a['paired']=a['prepare']+a['ds']
        a['job']=job
        batches[run,shape,n,mode].append(a)
sizes=[100,400,1000,2000,5000]
shapes=['small','large']
modes=['full','table','trie']
runs=sorted(set(k[0] for k in batches))
def stat(s,n,m,key,fn=median):
    return median(fn([r[key] for r in batches[run,s,n,m]]) for run in runs)
for key,rows in sorted(batches.items()):
    assert [r['step'] for r in rows]==list(range(16))
    assert all(0<=r['pos']<key[2] for r in rows)
    if __name__=='__main__':
        print(*key,*(round(median([r[k] for r in rows]),3) for k in ('setup','index','edit','route','direct','ds','all','paired')))
def check():
    assert len(batches)==60 and len(runs)==2 and len(machines)==8
    assert all((r,s,n,m) in batches for r in runs for s in shapes for n in sizes for m in modes)
    for n in sizes:
        assert len({tuple(r['pos'] for r in rows) for key,rows in batches.items() if key[2]==n})==1
if __name__=='__main__' and '--check' in sys.argv:check()
