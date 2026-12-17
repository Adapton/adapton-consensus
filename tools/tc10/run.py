"""Run serially in fresh processes. First trial also replays with full trie checks."""
import subprocess,random,sys,os
from pathlib import Path
p=Path(__file__).parent.resolve()
rng=random.Random(1017)
cases=[(v,shape,n,k) for shape in ['small','large','chain']
       for n in ([64,256,1024] if shape=='chain' else [64,256,1024,4096])
       for v in ['fine','cache','project'] for k in ([0] if v=='fine' else [0,1,2,3,4,5,6])]
refine = '--refine' in sys.argv
if refine:
 os.environ['REFINE']='yes'
 cases=[(v,shape,n,k) for shape in ['small','large'] for n in [256,1024,4096]
        for v,k in [('fine',0),('cache',0),('cache',3),('cache',6),('cap8',6),('cap16',6),('cap32',6)]]
else:
 os.environ.pop('REFINE',None)
shadow = '--shadow' in sys.argv
if shadow:
 assert refine
 cases=[(v,'shadow',n,k) for n in [256,1024,4096] for v,k in [('cache',0),('cache',2),('cache',4),('cache',6),('cap16',6)]]
with (p/('shadow.csv' if shadow else 'refined.csv' if refine else 'raw.csv')).open('w') as out:
 out.write('trial,mode,shape,n,k,chunks,edit,graph,emit,fresh,checks,gets,puts\n')
 for t in range(1,6):
  rng.shuffle(cases)
  for i,case in enumerate(cases):
   lines=subprocess.check_output([p/'bench',*map(str,case),*(['verify'] if t==1 else [])],text=True).splitlines()
   assert len(lines)==31
   out.writelines(f'{t},{s}\n' for s in lines)
   out.flush()
   if i%15==0:print(t,i,case,flush=True)
