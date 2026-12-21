from pathlib import Path
import sys,subprocess,json,csv,random
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
import rename_ref
versions=[e for e in json.loads((p.parents[1]/'experiments.json').read_text()) if e.get('kind')=='rename']
jobs=[(v['n'],v['seed'],v['k'],v['renames']) for v in versions]+[(n,27,k,12) for n in (256,1024,4096) for k in (0,3,6)]
rng=random.Random(27)
bins={'ml':p.parents[1]/'impl/adapton-ml/_build/default/experiments/typecheck.exe','rs':p.parents[1]/'impl/adapton-rs/experiments/target/release/typecheck'}
with open(p/'rename_times.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['trial','lang','method','n','seed','k','turn','ns','checks'])
 for trial in range(1,6):
  runs=[(lang,m,*job) for job in jobs for lang in bins for m in ['v5','cache']]
  rng.shuffle(runs)
  for lang,m,n,seed,k,steps in runs:
   ex=dict(n=n,seed=seed,k=k,renames=steps)
   terms,targets=rename_ref.generate(ex)
   spec=','.join(terms);edits=','.join(map(str,targets))
   cmd=[bins[lang],'rename',spec,str(k),edits,'-'] if m=='v5' else [p/('rename-'+lang),'cache',str(k),spec,edits]
   lines=subprocess.check_output(cmd,text=True).splitlines()
   outputs=[json.loads(l[4:]) for l in lines if l.startswith('OUT ')]
   want=rename_ref.expected(ex)
   assert outputs==(want if m=='v5' else [a[3::4] for a in want])
   times=[l.split() for l in lines if l.startswith('TIME ')]
   assert len(times)==steps+1
   for j,row in enumerate(times):w.writerow([trial,lang,m,n,seed,k,j,row[2],row[4]])
  print(trial,flush=True)
