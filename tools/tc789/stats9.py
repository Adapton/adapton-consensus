from pages import *
b=json.loads((P/'final-browser.json').read_text())
results=b['results']
def series(k,metric):
 return [r[metric] for r in results[k]['data']]
def phases(k):
 x=results[k]
 g=x['data']
 return [k.removesuffix(' wrapped'),len(g),med(series(k,'parse')),med(series(k,'warm')),med(series(k,'cold')),med(series(k,'dcg')) if g[0]['dcg']!=None else '—',(x['after']-x['before'])/1048576]
if __name__=='__main__':
 for k,x in results.items():print(*[f(t) for t in phases(k)] if 'data' in x else [k,str(x)[:180]])
