"""Repeat the original graph repair panel, varying the mean bindings per leaf."""
import subprocess,random,os,gzip
from pathlib import Path
p=Path(__file__).resolve().parent
rng=random.Random(103)
cases=[(v,s,n,k,b) for s in ['small','large'] for n in [64,256,1024,4096]
       for v,k in [('fine',0),('cache',0),('cache',2),('cache',4),('cache',6)]
       for b in [2,8,32,64]]
os.environ.pop('REFINE',None)
with gzip.open(p/'comparison/lines.csv.gz','wt') as f:
 f.write('mean,trial,mode,shape,n,k,chunks,edit,graph,emit,fresh,checks,gets,puts\n')
 for t in range(1,6):
  rng.shuffle(cases)
  for v,s,n,k,b in cases:
   depth=(n//b).bit_length()-1
   rows=subprocess.check_output([p/'bench',v,s,str(n),str(k)]+(['verify'] if t==1 else []),env=dict(os.environ,TRIE_DEPTH=str(depth)),text=True).splitlines()
   assert len(rows)==31
   f.writelines(f'{b},{t},{r}\n' for r in rows)
  print(t,flush=True)
