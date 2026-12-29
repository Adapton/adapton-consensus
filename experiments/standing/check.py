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
# Keep the two normative v9 scripts byte-for-byte unchanged.
from observer import replay
assert len(fixture['scripts']) == 2
for a,b in [('left-root','right-root'),('right-root','left-root')]:
    fixture['scripts'].append(replay(a,b,race=True))
ml = root/'ml/_build/default/replay/observer.exe'
rust = root/'rs/target/debug/examples/observer'

def line(cmd):
    return ' '.join(str(x).lower() if isinstance(x,bool) else str(x) for x in cmd)+'\n'

def run(exe, path, commands):
    with path.open('w') as f:
        sp.run(exe if isinstance(exe,list) else [exe],input=commands,text=True,stdout=f,check=True)

def read(path):
    words=path.read_text().splitlines()[0].split()
    hist=compare.normalized(path)
    raw=compare.load_history(path)
    hist['status']=[e['edge'].get('status') for e in raw['edges']]
    hist['checkpoints']=raw.get('checkpoints',[])
    return words,hist

lean=['lake','env','lean','--run',here/'Observer.lean']
ports={'ml':[ml],'rs':[rust],'nativers':[rust,'--native']}
lean_ports={'lean':lean,'nativelean':lean+['--native']}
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
        for port,argv in ports.items():
            run(argv,path.with_suffix('.'+port),commands)
        cases[path]=(reads.copy(),expected.copy())
for argv in lean_ports.values():
    sp.run([*argv,*cases],cwd=root/'lean',check=True)
# Store graph event boundaries separately. The ordinary history alone does
# not distinguish a released handle, a rejected read or an empty batch.
initial=out/'initial'
run(ml,initial,'')
_,base=read(initial)
previous=[base for _ in fixture["scripts"]]
alignment=[[] for _ in previous]
for path,(reads,expected) in cases.items():
    answers,ref=read(path.with_suffix('.control'))
    assert answers==expected,(path,answers,expected)
    for port in [*ports,*lean_ports]:
        actual,hist=read(path.with_suffix('.'+port))
        assert actual==reads,(path,port,actual,reads)
        for k,xs in ref.items():
            ys=hist[k]
            if xs!=ys:
                j=next((j for j,(a,b) in enumerate(zip(xs,ys)) if a!=b),min(len(xs),len(ys)))
                raise AssertionError((path,port,k,j,xs[j:j+1],ys[j:j+1]))
    order,i=map(int,path.name.split('-'))
    step=fixture['scripts'][order]['steps'][i-1]
    before=previous[order]
    begin=len(before['events'])
    end=len(ref['events'])
    assert before['events']==ref['events'][:begin],path
    silent=step['command'][0]!='put' and not step['demands']
    if silent:
        assert before==ref,(path,'unexpected graph activity')
    else:
        assert end>begin,(path,'missing graph events')
    alignment[order].append({**step,'eventBegin':begin,'eventEnd':end})
    previous[order]=ref
    if i == len(fixture['scripts'][order]['steps']):
        print(path.name, 'reads',reads, {k:len(v) for k,v in ref.items()})
assert list(map(len,alignment)) == [36,36,19,19]
for script in alignment[:2]:
    assert sum(a['eventBegin']==a['eventEnd'] for a in script)==10
    print('Boundaries',[(a['eventBegin'],a['eventEnd']) for a in script])
(out/'observer-commands.json').write_text(json.dumps(alignment,indent=2)+'\n')
print('All 72 v9 and 38 experimental prefixes agree with explicit demands and expected reads.')

# A force aimed at a cell is rejected by all three engines. Trigger it
# only after registration for the two ordered batch failures.
def expect_failure(label,commands,cell):
    path=out/label
    path.write_text(commands)
    for port,argv in {**ports,**lean_ports}.items():
        if port in lean_ports:
            argv=[*argv,path]
        p=sp.run(argv,cwd=root/'lean',text=True,input=commands,capture_output=True)
        msg=p.stdout+p.stderr
        if p.returncode==0 or 'force of' not in msg or cell not in msg or 'a cell' not in msg:
            raise AssertionError((label,port,p.returncode,msg))
    print(label,'all five drivers rejected force of',cell)

expect_failure('register','traps\nput branch false\nobserve g bad trap-left\n','left-input')
for first,second in [('left','right'),('right','left')]:
    commands=('traps\nobserve g ok left-root\n'
              f'observe g bad trap-{first}\nobserve g later trap-{second}\n'
              'put branch false\nstabilize g\n')
    expect_failure('batch-'+first,commands,first+'-input')

# Recovery uses a new process. No partial history or retained state is
# claimed to survive a failed engine operation.
clean=out/'restart'
clean.write_text('observe g ok left-root\nvalue ok\n')
for port,exe in ports.items():
    run(exe,clean.with_suffix('.'+port),clean.read_text())
for argv in lean_ports.values():
    sp.run([*argv,clean],cwd=root/'lean',check=True)
answer,history=read(clean.with_suffix('.ml'))
assert answer==['3']
assert all(read(clean.with_suffix('.'+p))==(answer,history) for p in [*ports,*lean_ports])
print('Fresh-session replay agrees after failures.')
