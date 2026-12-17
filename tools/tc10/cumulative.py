"""Linear cumulative cost from measured first demands and median warm edits."""
import json
from statistics import median

def cumulative(panels,grids):
 data={}
 def add(key,rows):
  first=median(v['initialfresh'] for v in rows.values())
  fresh=median(v['editfresh'] for v in rows.values())
  data[key]={'Fresh':[first/1000,fresh/1000],**{k:[v['first']/1000,v['full']/1000] for k,v in rows.items()}}
 for shape in ['large','small']:
  for n in [4096,1024,256,64]:
   add(f'OCaml · {shape} · {n:,}',{f'{name} B{b}':d[shape,n,m,k] for b,d in panels.items() for m,k,name in [('cache',6,'K6'),('cache',4,'K4'),('cache',2,'K2'),('cache',0,'K0'),('fine',0,'Fine')]})
 for l,lang in [('ml','OCaml'),('rs','Rust')]:
  for shape in ['large','shadow','scope']:
   add(f'{lang} · {shape} · 4,096 · depth sweep',{f'K{k} D{h}':g for (s,n,m,k),g in grids[l].items() if s==shape for h in [int(m.split('@')[1])]})
 return """<h3 id="cumulative">Crossover plots · How long has the user waited?</h3>
<p><b>Y = AX + B.</b> At zero edits the user has already waited B milliseconds for the first result, including DCG setup when present. Every edit adds A milliseconds for repair and output, or for one fresh check. The lower line has delivered all answers in less total time. A dot marks equality with fresh checking. The table gives the first whole edit with a strict saving.</p>
<p>Start with K6 and compare leaf sizes. Switch to a fixed leaf size to compare AST levels. B in the equation is an intercept. The curve label B32 means 32 bindings per leaf on average. D labels a fixed trie depth. Each panel uses its own measured first fresh check, pooled over configurations, so the intercept can differ slightly from the steady-state fresh cost assumed in §5. Straight lines project constant median edit costs beyond the 30 observed edits. They exclude user think time.</p>
<p><b>Read the default plot.</b> For 4,096 large definitions in OCaml, fresh checking costs 5.36 + 3.49X ms. At K6, the 64-binding mean starts lower than the 32-binding mean (15.34 versus 18.96 ms), but adds more per edit (2.53 versus 2.14 ms). Both first beat fresh checking at edit 11. By edit 50 the 32-binding mean saves about 16 ms over the 64-binding mean. The table shows more precision. Crossover calculations use the underlying measurements.</p>
<div class="trace" id="cost-panel">
<label>Workload <select id="work"></select></label>
<label>Hold fixed <select id="fixed"></select></label>
<label>Edits shown <select id="horizon"><option>10</option><option selected>50</option><option>100</option><option>500</option><option>2000</option><option>10000</option></select></label>
<div style="overflow:auto"><svg id="cost-chart" role="img" aria-label="Cumulative milliseconds by edits" style="min-width:570px" viewBox="0 0 760 416"></svg></div>
<div class="scroll"><table><thead><tr><th>Method</th><th>B · first ms</th><th>A · ms/edit</th><th>First saving</th><th id="last-cost"></th></tr></thead><tbody id="cost-rows"></tbody></table></div></div>
<script>
(()=>{
const data=DATA, by=id=>document.getElementById(id), work=by('work'), fixed=by('fixed'), horizon=by('horizon')
const colors=['#d65363','#008877','#3288d6','#c27c18','#b65eb3','#8796a6','#79ac36']
const options=(s,a)=>s.replaceChildren(...a.map(k=>new Option(k,k)))
options(work,Object.keys(data))
function plot(){
 const rows=data[work.value],span=+horizon.value
 const keys=['Fresh',...Object.keys(rows).filter(k=>k.split(' ').includes(fixed.value))]
 const total=(k,x)=>rows[k][0]+x*rows[k][1]
 const ymax=Math.max(...keys.map(k=>total(k,span)))*1.06
 const X=x=>78+650*x/span,Y=y=>352-272*y/ymax
 const text=(x,y,s,a='middle')=>`<text x="${x}" y="${y}" text-anchor="${a}">${s}</text>`
 const line=(x,y,u,v,c,w)=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${c}" stroke-width="${w}"/>`
 let svg=text(78,60,'Cumulative time (ms)','start')+text(403,405,'Edits so far'),html=''
 for(let i=0;i<=5;i++){
  const v=ymax*i/5,y=Y(v)
  svg+=line(78,y,728,y,'#8996a670',1)+text(68,y+5,Number(v.toPrecision(3)),'end')+text(X(i*span/5),374,i*span/5)
 }
 const [b,a]=rows.Fresh
 keys.forEach((k,i)=>{
  const [B,A]=rows[k],c=colors[i],x=20+i*105
  svg+=line(x,21,x+18,21,c,3)+text(x+23,26,k,'start')
  svg+=line(X(0),Y(B),X(span),Y(total(k,span)),c,2.6)
  const cross=(B-b)/(a-A)
  if(i && cross>=0 && cross<=span && Number.isFinite(cross))
    svg+=`<circle cx="${X(cross)}" cy="${Y(total(k,cross))}" r="4.5" fill="${c}" stroke="white"><title>${k} · ${cross.toFixed(2)} edits</title></circle>`
  const win=!i?'—':B<b?'0':A<a?Math.floor(cross)+1:'Never'
  html+=`<tr><td style="border-left:4px solid ${c}">${k}</td><td>${B.toFixed(3)}</td><td>${A.toFixed(4)}</td><td>${win}</td><td>${total(k,span).toFixed(2)}</td></tr>`
 })
 by('cost-chart').innerHTML=svg
 by('cost-rows').innerHTML=html
 by('last-cost').textContent='ms at '+span+' edits'
}
function reset(){
 const keys=Object.keys(data[work.value]).slice(1)
 options(fixed,[...new Set(keys.flatMap(k=>k.split(' ')))])
 plot()
}
work.onchange=reset
fixed.onchange=horizon.onchange=plot
reset()
})()
</script>""".replace('DATA',json.dumps(data))
