"""Check complete traces before using their phase measurements."""
from pages import *
from collections import defaultdict
fields='phase rank insert reset syntax dcg ds repair eager query joins moves splits merges sums calls heap'.split()
runs={}
for file in sorted((P/'raw').glob('*.json')):
 d=json.loads(file.read_text())
 key=tuple(d[k] for k in ('n','big','trial','cap'))
 assert key not in runs
 runs[key]=d
 d['rows']=[dict(zip(fields,r,strict=True)) for r in d['rows']]
 for r in d['rows']:
  r['total']=r['syntax']+r['dcg'];r['paired']=r['syntax']+r['ds']
 assert [r['phase'] for r in d['rows']]==['random']*24+['burst']*72+['delete']*72
caps=[0,8,16,32,64,128]
sizes=sorted(set(x[0] for x in runs))
assert sizes==[128,512] and len(runs)==len(sizes)*24
for n in sizes:
 for b in range(2):
  for t in (1,2):
   assert len({tuple((r['rank'],r['insert']) for r in runs[n,b,t,c]['rows']) for c in caps})==1
for (n,b,t,c),d in runs.items():
 g=d['rows']
 assert all(r['rank']>=0 and r['total']>=0 and r['paired']>=0 for r in g)
 assert sum(r['insert'] for r in g)==84
 assert all(r['rank']==n//2 for r in g[24:])
 assert sum(r['reset'] for r in g[24:96])==(0 if c else 36)
 if c:assert sum(r['splits'] for r in g)>0 and sum(r['merges'] for r in g)>0
def values(c,n,b,k,phase=None):
 return [r[k] for t in (1,2) for r in runs[n,b,t,c]['rows'] if not phase or r['phase']==phase]
def val(c,n,b,k,ph=None):return med(values(c,n,b,k,ph))
def session(c,n,b,ds=False):
 return med(runs[n,b,t,c]['base' if ds else 'setup']+sum(r['paired' if ds else 'total'] for r in runs[n,b,t,c]['rows']) for t in (1,2))
def summary(c,n,b):
 g=values(c,n,b,'total')
 return [c or 'Sparse',*[val(c,n,b,'total',ph) for ph in ('random','burst','delete')],quant(g,.95),max(g),session(c,n,b),session(c,n,b,True)]
def memory(c,n,b):
 def m(k):return med(runs[n,b,t,c][k] for t in (1,2))
 return [c or 'Sparse',m('setup'),m('bytes')/1048576,m('peak')/1024,*[sum(values(c,n,b,k))/2 for k in ('splits','merges','reset')],max(values(c,n,b,'moves'))]
def title(n,b):return f'{n} definitions · '+('large' if b else 'small')+' bodies'
if __name__=='__main__':
 for n in sizes:
  for b in (0,1):
   print(title(n,b))
   for c in caps:print(*map(f,summary(c,n,b)),[f(x) for x in memory(c,n,b)[1:]])
