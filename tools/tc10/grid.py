"""Independent AST level and binary trie depth. No cap on chunk length."""
import os,random,subprocess,csv,gzip
from pathlib import Path
p=Path(__file__).resolve().parent
cases=[(s,k,d,'cache') for s in ['large','shadow','scope'] for k in [0,3,5,7,9] for d in [0,3,5,7,9,11]]
cases+=[(s,k,11,m) for s in ['fan','gap','flip'] for k in [3,6] for m in ['cache','local','slots']]
rng=random.Random(181)
with gzip.open(p/'comparison/grid.csv.gz','wt') as f:
 f.write('lang,depth,trial,mode,shape,n,k,chunks,edit,graph,emit,fresh,checks,gets,puts\n')
 for trial in range(1,6):
  rows=[(s,k,d,m,l,b) for s,k,d,m in cases for l,b in [('ml','compare-bench'),('rs','rust-bench')]]
  rng.shuffle(rows)
  for i,(s,k,d,m,l,b) in enumerate(rows):
   if i%20==0:print(trial,i,flush=True)
   a=subprocess.check_output([p/b,m,s,'4096',str(k)],text=True,env=dict(os.environ,TRIE_DEPTH=str(d))).splitlines()
   assert len(a)==31
   f.writelines(f'{l},{d},{trial},{r}\n' for r in a)
