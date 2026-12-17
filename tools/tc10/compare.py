import sys
rust = "--rust" in sys.argv
import subprocess,random
from pathlib import Path
p=Path(__file__).parent.resolve()
rng=random.Random(2710)
with (p/('rust.csv' if rust else 'matched.csv')).open('w') as out:
 out.write('trial,mode,shape,n,k,chunks,edit,graph,emit,fresh,checks,gets,puts\n')
 cases=[]
 for shape in ['small','large','shadow','scope','chain']:
  methods=[('cache',0),('cache',3),('cache',6),('cap16',6),('slots',0),('slots',3),('slots',6),('slots16',6)]
  if shape=='scope':methods+=[('local16',6)]
  if shape not in ('shadow','scope'):methods+=[('direct',k) for k in (0,3,6)]
  for n in ([256,1024] if shape=='chain' else [256,1024,4096]):
   cases += [(m,shape,n,k) for m,k in methods]
 for t in range(1,6):
  rng.shuffle(cases)
  for i,case in enumerate(cases):
   lines=subprocess.check_output([p/('rust-bench' if rust else 'compare-bench'),*map(str,case)],text=True).splitlines()
   assert len(lines)==31
   out.writelines(f'{t},{s}\n' for s in lines)
   out.flush()
   if i%25==0:print(t,i,case,flush=True)
