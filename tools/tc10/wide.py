"""Compare only cuts determined by an item's level. Positions are diagnostics."""
import subprocess,random
from pathlib import Path
p=Path(__file__).resolve().parent
cases=[(lang,method,shape,k) for lang in ['ml','rs'] for shape in ['small','large','shadow','scope'] for method in ['cache','slots'] for k in [0,3,4,5,6,7,8,9,10]]
rng=random.Random(101018)
with (p/'wide.csv').open('w') as out:
 out.write('lang,trial,mode,shape,n,k,chunks,edit,graph,emit,fresh,checks,gets,puts\n')
 for t in range(1,6):
  rng.shuffle(cases)
  for i,(lang,method,shape,k) in enumerate(cases):
   lines=subprocess.check_output([p/('compare-bench' if lang=='ml' else 'rust-bench'),method,shape,'4096',str(k)],text=True).splitlines()
   assert len(lines)==31
   out.writelines(f'{lang},{t},{s}\n' for s in lines)
   if i%24==0:print(t,i,lang,method,shape,k,flush=True)
