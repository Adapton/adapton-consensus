"""A shared standing checker with one ordinary, intermittently opened Problems panel."""
import json
from pathlib import Path
import subprocess as sp
import sys

root=Path.cwd()
sys.path.insert(0,str(root/'tools'))
import compare
import typecheck_ref

here=root/'experiments/standing'
out=root/'mixed-out'
out.mkdir(exist_ok=True)
standard=next(e for e in json.loads((root/'experiments.json').read_text()) if e['name']=='typecheck')
assert standard['edits']==[[0,'same'],[0,'new'],[0,'orig'],[4,'new'],[4,'orig'],[7,'same'],[7,'new']]
large=dict(shape='large',n=16,k=2,edits=standard['edits']+[[15,'new'],[0,'new'],[15,'orig'],[0,'orig'],[7,'orig']])
keys='puts gets forces misses reevaluations reuses edgeSignals edgeAlignments alignedRepairs repairChecks'.split()
clients={'ml':root/'ml/_build/default/replay/mixed.exe','rs':root/'rs/target/debug/examples/mixed'}
policies=['closed','occasional','always','early','pause']

def schedule(ex,policy,verify):
    rows=[]
    active=True
    for i in range(len(ex['edits'])+1):
        def emit(cmd):
            rows.append((i,cmd))
        if i==0:
            emit('observe')
        else:
            if policy=='pause' and i==3:
                emit('release')
                active=False
            j,k=ex['edits'][i-1]
            emit(f'edit {j} {k}')
            if policy=='early' and i in (2,5,7,10):
                emit('panel')
            emit('batch')
            if policy=='pause' and i==6:
                emit('observe')
                active=True
        if active and verify:
            emit('inspect')
        if policy=='always' or (policy in ('occasional','pause') and i in (0,2,5,7,10)) or (policy=='early' and i==0):
            emit('panel')
    return rows

def parse(file):
    raw=file.read_text()
    lines=raw[:raw.index('{')].strip().splitlines()
    rows=[]
    for line in lines:
        counts,ans=line.split('|')
        xs=list(map(int,counts.split(',')))
        assert len(xs)==10
        rows.append((xs,list(map(int,ans.split(','))) if ans else []))
    graph=compare.normalized(file)
    h=compare.load_history(file)
    graph['status']=[e['edge'].get('status') for e in h['edges']]
    def node(n):
        return None if n is None else compare.node_id(n)
    def site(r):
        return (node(r['before']),node(r['after']),r['kind'],r['relation'])
    graph['checkpoints']=[(c['eventCount'],c['previousEventCount'],node(c['root']),
                           sorted(map(site,c['comparisons']),key=str)) for c in h['checkpoints']]
    return dict(rows=rows,**graph)

def agree(a,b,label):
    for key,xs in a.items():
        ys=b[key]
        if xs!=ys:
            i=next((i for i,(x,y) in enumerate(zip(xs,ys)) if x!=y),min(len(xs),len(ys)))
            if key=='checkpoints' and i<min(len(xs),len(ys)):
                print('sites',str(list(set(xs[i][3])-set(ys[i][3])))[:400],str(list(set(ys[i][3])-set(xs[i][3])))[:400])
            raise AssertionError((label,key,i,str(xs[i:i+1])[:260],str(ys[i:i+1])[:260]))

def run(ex):
    oracle=typecheck_ref.expected(ex)
    plans={}
    for policy in policies:
        for mode in ['standing','manual','verify']:
            path=out/(ex['shape']+'-'+policy+'-'+mode)
            cmds=schedule(ex,policy,mode=='verify')
            plans[path]=cmds
            lines=[f"{ex['shape']} {ex['n']} {ex['k']} {mode}"]+[cmd for _,cmd in cmds]
            path.write_text('\n'.join(lines)+'\n')
            for name,exe in clients.items():
                with path.with_suffix('.'+name).open('w') as f:
                    sp.run([exe],input=path.read_text(),text=True,check=True,stdout=f)
    sp.run(['lake','env','lean','--run',here/'Mixed.lean',*plans],cwd=root/'lean',check=True)
    results={}
    for path,commands in plans.items():
        _,policy,mode=path.name.split('-')
        ref=parse(path.with_suffix('.ml'))
        for port in ('rs','lean'):
            agree(ref,parse(path.with_suffix('.'+port)),(path.name,port))
        if mode=='manual':
            agree(ref,parse(path.with_name(ex['shape']+'-'+policy+'-standing').with_suffix('.ml')),path.name)
        steps=[]
        rows=ref['rows']
        assert len(rows)==len(commands)+1
        cp=iter(ref['checkpoints'])
        live=False
        last={}
        for j,(i,cmd) in enumerate([(0,'setup')]+commands):
            totals,answer=rows[j]
            prev=rows[j-1][0] if j else [0]*10
            ops={k:x-y for k,x,y in zip(keys,totals,prev)}
            assert min(ops.values())>=0
            assert answer==(oracle[i] if cmd in ('inspect','panel') else []),(path,j,cmd,answer,oracle[i])
            row=dict(edit=i,command=cmd,operations=ops)
            if cmd in ('observe','release'):
                live=cmd=='observe'
            if cmd=='batch' and not live:
                assert not any(ops.values())
            if cmd in ('observe','panel') or (cmd=='batch' and live):
                end,prior,node,sites=next(cp)
                assert (node[0]=='problems')==(cmd=='panel') and prior==last.get(node[0])
                last[node[0]]=end
                row.update(eventEnd=end,previous=prior,changed=sum(r[3]=='changed' for r in sites))
            steps.append(row)
        assert next(cp,None) is None
        if mode=='standing':
            results[policy]=dict(steps=steps,totals=dict(zip(keys,rows[-1][0])),
                                 events=len(ref['events']),checkpoints=len(ref['checkpoints']))
            print(path.name,rows[-1][0],len(ref['events']),len(ref['checkpoints']),flush=True)
    return dict(program={k:ex[k] for k in ['shape','n','k','edits']},expected=oracle,policies=results)

data=[run(ex) for ex in (standard,large)]
(out/'mixed.json').write_text(json.dumps(data,indent=2)+'\n')
print('Mixed agreement passed for both programs and all five demand schedules.')
