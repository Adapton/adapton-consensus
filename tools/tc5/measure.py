"""Validate and group Report 005 measurements. Elapsed times are milliseconds."""
from pathlib import Path
from collections import defaultdict
from statistics import median
P=Path(__file__).resolve().parent
groups=defaultdict(list)
machines={}
for path in sorted(P.glob('*.log')):
    run,job=path.stem.split('-')
    lines=path.read_text().splitlines()
    assert lines[0].startswith('STATICS-MACHINE ') and lines[-1]=='SCOPE-PASS'
    machines[job]=lines[0][16:]
    for line in lines[1:]:
        if line=='SCOPE-PASS':continue
        assert line.startswith('SCOPE ')
        fields=dict(q.split('=') for q in line.split()[1:])
        def parse(k,v):
            if k=='kind':return v
            if v in ('true','false'):return v=='true'
            if '.' in v:return float(v)
            return int(v)
        r={k:parse(k,v) for k,v in fields.items()}
        r['body']='large' if r.pop('large') else 'small'
        r['job']=job
        r['run']=run
        r['history']=r['index']+r['direct']
        r['total']=r['history']+r['syntax']
        r['baseline']=r['ds']+r['syntax']
        groups[r['trial'],r['body'],r['size']].append(r)
shapes=['small','large']
sizes=[100,400,1000,2000,5000]
trials=sorted(set(k[0] for k in groups))
samples=[r for k,v in sorted(groups.items()) for r in v]
def pick(s,n,t,which='all'):
    return [r for r in groups[t,s,n] if which=='all' or which==r['structural'] or r['kind']==which]
def ms(s,n,k,which='all',fn=median):
    return median(fn([r[k] for r in pick(s,n,t,which)]) for t in trials)
def check():
    for s in shapes:
        for n in sizes:
            for t in trials:
                rows=groups[t,s,n]
                assert len(rows)==27 and sum(r['structural'] for r in rows)==7
                assert [r['step'] for r in rows]==list(range(27))
                assert all(r['ok'] and r['dsok'] for r in rows)
        for t in trials:
            g=groups[t,s,24]
            assert [r['step'] for r in g]==list(range(147))
            assert all(r['cold'] and r['ok'] and r['dsok'] for r in g)
    assert trials==[1,2] and len(samples)==1128 and len(machines)==12
    assert all(r['run']=='49951908505' and r['direct']+0.001>=r['layout'] for r in samples)
    from collections import Counter
    assert Counter(r['kind'] for r in samples if r['size']==24 and r['step']>=27)==dict(useRandom=112,deleteRandom=96,insertRandom=96,bindRandom=96,exchange=80)
if __name__=='__main__':
    import sys
    for k,rows in sorted(groups.items()):
        print(k,len(rows),sum(not r['ok'] for r in rows),sum(not r['dsok'] for r in rows),*[round(median(r['history'] for r in rows if r['structural']==x),2) for x in (True,False)])
    if '--check' in sys.argv:check()
