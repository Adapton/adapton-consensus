"""Paired edit times in microseconds. Aggregate within trial, then across trials."""
from pathlib import Path
from statistics import median as med
from collections import defaultdict
from math import floor
import csv,gzip
P=Path(__file__).parent
def read(files,lang=None,grid=False):
 runs=defaultdict(list)
 for file in files:
  with (gzip.open(file,'rt') if file.suffix=='.gz' else file.open()) as f:
   for r in csv.DictReader(f):
    if lang and r['lang']!=lang:continue
    if grid:r['mode']+='@'+r.get('depth',r.get('mean'))
    key=(r['shape'],int(r['n']),r['mode'],int(r['k']),int(r['trial']))
    runs[key].append({k:float(r[k]) for k in ('edit','chunks','graph','emit','fresh','checks','gets','puts')})
 d={}
 for (*key,t),rows in runs.items():
  assert [r['edit'] for r in rows]==list(range(-1,30))
  a,*ed=rows
  assert a['checks']==key[1] and a['chunks']>=1
  if key[2].split('@')[0]=='cache':assert all(r['gets']>=r['puts'] for r in rows)
  val=dict(initialfresh=a['fresh'],build=a['graph'],first=a['graph']+a['emit'],output=a['emit'],avg=key[1]/a['chunks'],gets=a['gets'],puts=a['puts'])
  for k in ('graph','emit','fresh','checks','gets','puts'):
   val['edit'+k]=med(r[k] for r in ed)
  val['full']=med(r['graph']+r['emit'] for r in ed)
  val['change']=med(r['graph'] for r in ed if r['edit']%3==1)
  val['changedefs']=med(r['checks'] for r in ed if r['edit']%3==1)
  val['same']=med(r['graph'] for r in ed if r['edit']%3==0)
  d[(*key,t)]=val
 result={}
 for key in sorted({k[:-1] for k in d}):
  trials=[d[(*key,t)] for t in range(1,6)]
  v={k:med(r[k] for r in trials) for k in trials[0]}
  result[key]=v
 for (shape,n,m,k),v in result.items():
  # Pool the identical fresh implementation across layouts.
  f=v['fresh']=med(r['editfresh'] for (s,size,_,_),r in result.items() if s==shape and n==size)
  for cost,init in [('editgraph','build'),('full','first')]:
   v['ratio'+cost]=f/v[cost]
   v['cross'+cost]=max(0,floor((v[init]-f)/(f-v[cost]))+1) if v[cost]<f else None
 return result
if (P/'raw.csv').exists():files=[P/'raw.csv']
else:files=sorted(P.glob('trial-*.csv'))
base=read(files)
assert len(base)==165
ref=read([P/'refined.csv'])
assert len(ref)==42
if __name__=='__main__':
 for data in [base,ref]:
  for (s,n,m,k),v in data.items():
   if n!=(1024 if s=='chain' else 4096) or (m=='project' and k not in (0,3,6)) or (s=='chain' and k not in (0,3,6)):continue
   print(s,m,k,*[round(v[f],2) if v[f]!=None else '-' for f in ('avg','first','editgraph','full','fresh','ratioeditgraph','crosseditgraph','crossfull','changedefs')])
shadow=read([P/'shadow.csv'])
assert len(shadow)==15
