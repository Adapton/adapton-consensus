"""Extend the ordinary replay with checkpoints, counters and failure boundaries."""
# Import runs the original controls first and retains each prefix on disk.
from check import (out, root, ml, read, run, cases, compare, alignment, ports,
                   lean_ports, sp, json, expect_failure)

native = {'ml':ports['ml'],'nativers':ports['nativers'],'nativelean':lean_ports['nativelean']}
fields = 'puts gets forces misses reevaluations reuses edgeSignals edgeAlignments alignedRepairs repairChecks'.split()

def counts(p):
    xs = list(map(int,p.read_text().splitlines()[1].split()))
    assert len(xs)==10 and min(xs)>=0
    return xs

def delta(a,b):
    xs = [x-y for x,y in zip(a,b)]
    assert min(xs)>=0
    return xs

def canonical(cp):
    def node(x):
        return None if x is None else compare.node_id(x)
    rows = [(node(row['before']),node(row['after']),row['kind'],row['relation'])
            for row in cp['comparisons']]
    return (cp['eventCount'],cp['previousEventCount'],node(cp['root']),sorted(rows,key=str))

def process(commands,flags):
    for file in commands:
        for k in ['ml','nativers']:
            run([*native[k],*flags],file.with_suffix('.'+k),file.read_text())
    sp.run([*native['nativelean'],*flags,*commands],cwd=root/'lean',check=True)

# Counts in a separate history-free run. Compare with all three direct
# counters in history mode, including the registration-free demand oracle.
performance=[]
for path in cases:
    file=out/('perf-'+path.name)
    file.write_text(path.read_text())
    performance.append(file)
process(performance,['--counts'])
initial=counts(out/'initial')
assert initial==[6]+[0]*9,initial
last=[initial for _ in alignment]
for path,file in zip(cases,performance):
    order,i=map(int,path.name.split('-'))
    step=alignment[order][i-1]
    target=counts(path.with_suffix('.control'))
    for k in native:
        for p in [path.with_suffix('.'+k),file.with_suffix('.'+k)]:
            assert counts(p)==target,(p,target,counts(p))
        p=file.with_suffix('.'+k)
        assert p.read_text().splitlines()[0].split()==cases[path][0]
        raw=compare.load_history(p)
        assert all(not raw.get(key) for key in ('events','nodes','edges','checkpoints'))
    d=delta(target,last[order])
    if step['eventBegin']==step['eventEnd']:
        assert not any(d)
    step['operations']=dict(zip(fields,d))
    last[order]=target

# Both orders must exercise partial cleaning, even if all ports regress together.
for script in alignment[2:]:
    for number, expected in [(6,1), (8,1), (11,0), (13,1), (15,2), (17,1)]:
        step = script[number-1]
        ops = step['operations']
        assert ops['reevaluations'] == ops['repairChecks'] == expected, (step,expected)
    assert script[9]['operations']['edgeSignals'] == 0  # obsolete input
    assert script[6]['error'] == 'released'
    assert script[-1]['demands'] == []
print('Ten counters matched in both modes. Setup',initial,'including setup',last,flush=True)

# The API exposes no per-root hook inside stabilize. Check only its final
# outer force. Do not call value or force again to obtain a checkpoint.
settled=[]
spans=[]
for order,script in enumerate(alignment):
    p=out/f'settled-{order}'
    lines=[]
    for step in script:
        lines.append(' '.join(str(v).lower() if isinstance(v,bool) else str(v) for v in step['command']))
        if step['demands']:
            lines.append('checkpoint '+step['demands'][-1][0])
    p.write_text('\n'.join(lines)+'\n')
    settled.append(p)
    spans.append(out/f'{order}-{len(script):02}')
process(settled,[])
for order,p in enumerate(settled):
    ref=None
    full=spans[order]
    for k in native:
        path=p.with_suffix('.'+k)
        words,hist=read(path)
        plain=full.with_suffix('.'+k)
        checkpoints=list(map(canonical,hist['checkpoints']))
        hist['checkpoints']=[]
        assert (words,hist)==read(plain) and counts(path)==counts(plain)
        if ref is None:
            ref=checkpoints
        assert ref==checkpoints,(k,next(((a,b) for a,b in zip(ref,checkpoints) if a!=b),None))
    roots={}
    requested=[step for step in alignment[order] if step['demands']]
    assert len(requested)==len(ref)
    for step,(at,prior,node,rows) in zip(requested,ref):
        name=step['demands'][-1][0]
        assert at==step['eventEnd'] and node[0]==name and prior==roots.get(name)
        assert len(rows)==6
        roots[name]=at
        step['checkpoint']=dict(eventCount=at,previousEventCount=prior,root=node,comparisons=rows)
    print('Checkpoints',order,len(ref),'site comparisons',sum(len(c[3]) for c in ref),flush=True)

# Span markers change event offsets. Keep them out of the baseline run.
timed=[]
for full in spans:
    p=out/('timed-'+full.name)
    p.write_text(full.read_text())
    timed.append(p)
process(timed,['--spans'])
for order,p in enumerate(timed):
    ref=None
    for k in native:
        path=p.with_suffix('.'+k)
        result=read(path)
        if ref is None:
            ref=result
        assert ref==result,(order,k,'span history')
        assert counts(path)==last[order] and result[0]==cases[spans[order]][0]
        raw=compare.load_history(path)['events']
        batches=[s for s in alignment[order] if s['command'][0]=='stabilize']
        markers=[(i,e) for i,e in enumerate(raw) if e['type'] in ('timeBegin','timeEnd')]
        assert len(markers)==2*len(batches)
        for j,s in enumerate(batches):
            (a,start),(b,end)=markers[2*j:2*j+2]
            assert (a,b)==(s['eventBegin']+2*j,s['eventEnd']+2*j+1)
            assert start['type']=='timeBegin' and end['type']=='timeEnd'
            assert start['span']==end['span']==s['command'][1]
            assert end['counts']==[s['operations'][f] for f in fields[:6]]
            s['spanCounts']=end['counts']
    print('Spans',order,len(batches),flush=True)

# Native rejection probes, each run in its own process.
def reject(label,commands,expected):
    p=out/label
    p.write_text(commands)
    for k,argv in native.items():
        args=[*argv,p] if k=='nativelean' else argv
        r=sp.run(args,cwd=root/'lean',input=commands,capture_output=True,text=True)
        msg=r.stdout+r.stderr
        assert r.returncode!=0 and expected[k] in msg,(label,k,msg)
    print('Rejected',label,flush=True)

ml_error='checkpoint requires a completed outer force'
base='observe g a left-root\n'
reject('no-demand','checkpoint left-root\n',dict(ml=ml_error,nativers='checkpoint requires a completed force',nativelean='checkpoint requires completed force'))
reject('wrong-root',base+'checkpoint right-root\n',dict(ml=ml_error,nativers='checkpoint root differs',nativelean='wrong checkpoint root'))
reject('duplicate',base+'checkpoint left-root\ncheckpoint left-root\n',dict(ml=ml_error,nativers='duplicate checkpoint',nativelean='duplicate checkpoint'))
expect_failure('read-failure','traps\nobserve g bad trap-left\nput branch false\nvalue bad\n','left-input')
# Separate fresh sessions in the SAME process. There are no successful
# visible reads in the first (failing) session. The second one must
# reproduce a full clean run, including history, counts and answers.
failures=[]
for n,label in enumerate(['register','batch-left','batch-right','read-failure',
                          'no-demand','wrong-root','duplicate']):
    failed=out/label
    clean=spans[n%2]
    again=out/('again-'+label)
    again.write_text(clean.read_text())
    reference=clean.with_suffix('.ml')
    for k,argv in native.items():
        args=[*argv,'--recover']
        if k=='nativelean':
            args.append(failed)
        args.append(again)
        p=sp.run(args,input=failed.read_text(),text=True,capture_output=True,cwd=root/'lean')
        assert p.returncode==0 and p.stderr,(label,k,p.stderr)
        expected='checkpoint' if n>=4 else ('right-input' if n==2 else 'left-input')
        assert expected in p.stderr,(label,k,p.stderr)
        result=again.with_suffix('.'+k)
        if k!='nativelean':
            result.write_text(p.stdout)
        assert read(result)==read(reference),(k,label,'post-reset history')
        assert counts(result)==counts(reference),(k,label,'post-reset counts')
    failures.append(dict(probe=label,cleanOrder=n%2,matched=list(native)))
    print('In-process restart matched',label,flush=True)
(out/'observer-audit.json').write_text(json.dumps(dict(setup=dict(zip(fields,initial)),scripts=alignment,restarts=failures),indent=2)+'\n')
print('Three native observer APIs agree on counters, spans, checkpoints and errors.')

import diamond
diamond.audit()
