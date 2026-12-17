"""Linear cumulative cost from measured first demands and median warm edits."""
import json
from statistics import median

def leaf_label(mean):
 if mean <= 0 or mean & (mean - 1):
  raise ValueError("Mean leaf size must be a power of two")
 return f'B{mean.bit_length()-1}'

def cumulative(panels,grids):
 data={}
 def add(key,rows):
  first=median(v['initialfresh'] for v in rows.values())
  fresh=median(v['editfresh'] for v in rows.values())
  data[key]={'Fresh':[first/1000,fresh/1000],**{k:[v['first']/1000,v['full']/1000] for k,v in rows.items()}}
 for shape in ['large','small']:
  for n in [4096,1024,256,64]:
   add(f'OCaml · {shape} · {n:,}',{f'{name} {leaf_label(b)}':d[shape,n,m,k] for b,d in panels.items() for m,k,name in [('cache',6,'K6'),('cache',4,'K4'),('cache',2,'K2'),('cache',0,'K0'),('fine',0,'Fine')]})
 for l,lang in [('ml','OCaml'),('rs','Rust')]:
  for shape in ['large','shadow','scope']:
   points=[(int(m.split('@')[1]),k,g) for (s,n,m,k),g in grids[l].items() if s==shape]
   add(f'{lang} · {shape} · 4,096 · depth sweep',
       {f'K{k} D{h}':g for h,k,g in sorted(points)})
 return """<h3 id="cumulative">Crossover plots · How long has the user waited?</h3>
<p><b>Y = AX + B.</b> At zero edits the user has already waited B milliseconds for the first result, including DCG setup when present. Every edit adds A milliseconds for repair and output, or for one fresh check. The lower line has delivered all answers in less total time. A dot marks equality with fresh checking in a group view, or equality between the two selected methods in a pair view. The table gives the first whole edit with a strict saving.</p>
<p>Start with K6 and compare leaf sizes. Switch to a fixed leaf size to compare AST levels. <b>K and B are base-2 exponents.</b> K6 targets 2⁶ = 64 definitions per AST chunk on average. Actual chunk sizes depend on the symbol levels. B5 means 2⁵ = 32 bindings per trie leaf on average. The four leaf settings B1, B3, B5 and B6 correspond to 2, 8, 32 and 64 bindings. In the cost equation, B is the initial time in milliseconds. Each panel uses its own measured first fresh check, pooled over configurations, so the intercept can differ slightly from the steady-state fresh cost assumed in §5. Straight lines project constant median edit costs beyond the 30 observed edits. They exclude user think time.</p>
<p><b>Read the default plot.</b> For 4,096 large definitions in OCaml, fresh checking costs 5.36 + 3.49X ms. At K6, B6 starts lower than B5 (15.34 versus 18.96 ms), but adds more per edit (2.53 versus 2.14 ms). Both first beat fresh checking at edit 11. By edit 50 B5 saves about 16 ms over B6. The table shows more precision. Crossover calculations use the underlying measurements.</p>
<style>
#cost-panel select{max-width:100%}
#cost-panel .controls{display:flex;align-items:center;gap:8px 15px;flex-wrap:wrap;font-size:.91em}
#cost-panel label{min-width:0}
#cost-panel .cross-list{max-height:360px;border-block:1px solid var(--line);margin-top:10px}
#cost-panel .cross-list th{position:sticky;top:0;background:var(--paper);z-index:1}
#cross-rows tr{cursor:pointer}
#cross-rows tr:is(:hover,:focus-within,.chosen){background:color-mix(in srgb,var(--teal) 12%,transparent)}
#cross-rows tr.chosen{box-shadow:inset 4px 0 var(--teal)}
#cross-rows button{background:transparent;border:0;color:var(--link);padding:0;text-align:left;text-decoration:underline;text-underline-offset:3px}
#cost-panel .cross-list td:nth-child(2),#cost-panel .cross-list th:nth-child(2){text-align:left}
#cross-note{color:var(--teal);font-weight:600;margin:.5em 0}
#cost-panel summary{margin-top:12px}
@media(max-width:650px){
 #cost-panel{padding:10px}
 #cost-panel .cross-list td:first-child,#cost-panel .cross-list td:nth-child(2){white-space:normal;min-width:115px}
 #cost-panel .cross-list :is(td,th){font-size:13px;padding:6px}
 #cost-panel .cross-list th{white-space:normal}
 #cost-chart text{font-size:19px}
 #cost-chart.group{min-width:570px}
 #cost-chart.group text{font-size:14px}
}
@media print{#cost-panel .cross-list{max-height:none;overflow:hidden}#cross-rows tr:nth-child(n+11){display:none}}
</style>
<div class="trace" id="cost-panel">
<div class="controls">
<label>Workload <select id="work" aria-describedby="depth-guide"></select></label>
<label>Hold fixed <select id="fixed"></select></label>
<label>Edits shown <select id="horizon"></select></label>
<button type="button" id="group-view" hidden>Show group</button>
</div>
<p id="depth-guide"><b>Depth sweep.</b> Keep the same 4,096 definitions and edits. For each AST level K, try six trie depths D (0, 3, 5, 7, 9 and 11). Each additional bit of a name’s hash doubles the number of possible leaves. D0 puts every name in one leaf. D7 gives 128 possible leaves. With 4,096 distinct names that averages 32 per leaf, but eight recurring names can occupy at most eight leaves. In the B series, we choose D to keep the mean leaf size fixed as the program grows.</p>
<div id="cross-note" aria-live="polite"></div>
<div style="overflow:auto"><svg id="cost-chart" role="img" aria-label="Cumulative milliseconds by edits"  viewBox="0 0 760 416"></svg></div>
<h3>Find a crossover</h3>
<p>Select a row to plot the two methods. Each comparison uses one workload. The right column gives the first whole edit at which the second method costs less. A † marks a crossing beyond the 30 measured edits.</p>
<div class="controls">
<label>Compare <select id="cross-mode"><option value="fresh">Against fresh</option><option value="pairs">Between incremental settings</option><option value="all">All crossings</option><option value="none">No crossing with fresh</option></select></label>
<label>Filter <select id="cross-filter"><option value="">All workloads</option></select></label>
<label>Order <select id="cross-order"><option value="edit">Earliest first</option><option value="work">Workload</option><option value="late">Latest first</option></select></label>
<small id="cross-count" aria-live="polite"></small>
</div>
<div class="scroll cross-list"><table aria-label="Crossover comparisons"><thead><tr><th>Workload</th><th>Earlier → later winner</th><th>Edits at tie</th><th>ms at tie</th><th>First saving</th></tr></thead><tbody id="cross-rows"></tbody></table></div>
<details open><summary>Costs for the plotted methods</summary>
<div class="scroll"><table><thead><tr><th>Method</th><th>B · first ms</th><th>A · ms/edit</th><th>First saving</th><th id="last-cost"></th></tr></thead><tbody id="cost-rows"></tbody></table></div></details></div>
<script>
(()=>{
const data=DATA, by=id=>document.getElementById(id), work=by('work'), fixed=by('fixed'), horizon=by('horizon')
const colors=['#d65363','#008877','#3288d6','#c27c18','#b65eb3','#8796a6','#79ac36']
const options=(s,a)=>s.replaceChildren(...a.map(k=>new Option(k,k)))
const workloads=Object.keys(data), spans=[10,50,100,500,2000,10000]
const mode=by('cross-mode'),filter=by('cross-filter'),order=by('cross-order'),list=by('cross-rows')
const fmt=x=>x.toLocaleString('en-US',{maximumSignificantDigits:6})
const costAt=(w,k,x)=>data[w][k][0]+x*data[w][k][1]
const comparisons=[]
let selected=null, returnGroup, returnSpan
// Each workload has its own fresh baseline. Compare each unordered pair once.
for(const w of workloads){
 filter.add(new Option(w,w))
 const keys=Object.keys(data[w])
 for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){
  let left=keys[i],right=keys[j]
  const [b,a]=data[w][left],[B,A]=data[w][right]
  const x=a===A?NaN:(B-b)/(a-A)
  const valid=Number.isFinite(x)&&x>=0
  if(!valid && i!==0)continue
  if(valid && a<A)[left,right]=[right,left]
  const kind=!valid?'none':i===0?'fresh':'pairs'
  comparisons.push({id:comparisons.length,w,left,right,kind,x:valid?x:null})
 }
}
function browse(){
 const matches=comparisons.filter(r=>(!filter.value||r.w===filter.value)&&
   (mode.value==='all'?r.x!==null:r.kind===mode.value))
 matches.sort((a,b)=>(order.value==='work'&&a.w.localeCompare(b.w))||
   (order.value==='late'?b.x-a.x:a.x-b.x)||a.id-b.id)
 by('cross-count').textContent=matches.length.toLocaleString('en-US')+' rows'
 list.innerHTML=matches.length===0?'<tr><td colspan="5">No matches. Try another workload or comparison.</td></tr>':matches.map(r=>{
  const {w,left,right,x}=r
  const label=x===null?left+' vs '+right:left+' → '+right
  const win=x===null?(data[w][right][0]<data[w][left][0]?'0':'Never'):Math.floor(x)+1
  return `<tr data-id="${r.id}" class="${selected===r?'chosen':''}"><td><button type="button" aria-label="Plot ${w}, ${label}">${w}</button></td><td>${label}</td><td>${x===null?'—':fmt(x)+(x>30?' †':'')}</td><td>${x===null?'—':fmt(costAt(w,left,x))}</td><td>${win}</td></tr>`
 }).join('')
 list.parentElement.parentElement.scrollTop=0
}
function groups(preferred){
 const keys=Object.keys(data[work.value]).slice(1)
 const groups=[...new Set(keys.flatMap(k=>k.split(' ')))]
 options(fixed,groups)
 if(groups.includes(preferred))fixed.value=preferred
}
function selectedGroup(other,r){
 const preferred=fixed.value==='pair'?returnGroup:fixed.value
 const tokens=other.split(' ')
 if(tokens.includes(preferred))return preferred
 return tokens.find(t=>r.right.split(' ').includes(t))||tokens[0]
}
function choose(r){
 selected=r
 work.value=r.w
 const other=r.left==='Fresh'?r.right:r.left
 const group=selectedGroup(other,r)
 groups(group)
 returnGroup=group
 if(!returnSpan)returnSpan=horizon.value
 fixed.add(new Option('Selected pair','pair'))
 fixed.value='pair'
 const span=r.x===null?50:r.x<1?Math.max(0.005,Math.ceil(r.x*1600)/1000):5*Math.ceil(r.x*1.6/5)
 options(horizon,[...new Set([...spans,span])].sort((a,b)=>a-b))
 horizon.value=span
 list.querySelector('.chosen')?.classList.remove('chosen')
 list.querySelector(`tr[data-id="${r.id}"]`).classList.add('chosen')
 plot()
 by('cost-panel').scrollIntoView({block:'start'})
}
list.onclick=e=>{
 const row=e.target.closest('tr[data-id]')
 if(row)choose(comparisons[row.dataset.id])
}
mode.onchange=filter.onchange=order.onchange=browse
function reset(){
 const group=fixed.value==='pair'?returnGroup:fixed.value
 if(selected)horizon.value=returnSpan
 returnSpan=null
 selected=null
 list.querySelector('.chosen')?.classList.remove('chosen')
 groups(group)
 const span=+horizon.value
 options(horizon,spans)
 horizon.value=spans.includes(span)?span:50
 plot()
}
options(work,workloads)

function plot(){
 const rows=data[work.value],span=+horizon.value
 by('group-view').hidden=!selected
 by('cross-note').textContent=!selected?'':selected.x===null?'No crossing with fresh checking':
  `Equal at ${fmt(selected.x)} edits · ${fmt(costAt(selected.w,selected.left,selected.x))} ms${selected.x>30?' · projected beyond 30 edits':''}${selected.x>span?' · outside the displayed range':''}`
 const keys=selected?[selected.left,selected.right]:['Fresh',...Object.keys(rows).filter(k=>k.split(' ').includes(fixed.value))]
 const total=(k,x)=>costAt(work.value,k,x)
 const ymax=Math.max(...keys.map(k=>total(k,span)))*1.06
 const X=x=>78+650*x/span,Y=y=>352-272*y/ymax
 const text=(x,y,s,a='middle')=>`<text x="${x}" y="${y}" text-anchor="${a}">${s}</text>`
 const line=(x,y,u,v,c,w)=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${c}" stroke-width="${w}"/>`
 let svg=text(78,60,'Cumulative time (ms)','start')+text(403,405,'Edits so far'),html=''
 for(let i=0;i<=5;i++){
  const v=ymax*i/5,y=Y(v)
  svg+=line(78,y,728,y,'#8996a670',1)+text(68,y+5,Number(v.toPrecision(3)),'end')+text(X(i*span/5),374,Number((i*span/5).toPrecision(4)))
 }
 const [b,a]=rows[keys[0]]
 keys.forEach((k,i)=>{
  const [B,A]=rows[k],c=k==='Fresh'?colors[0]:selected?colors[i+1]:colors[i],x=20+i*(selected?280:105)
  svg+=line(x,21,x+18,21,c,3)+text(x+23,26,k,'start')
  svg+=line(X(0),Y(B),X(span),Y(total(k,span)),c,2.6)
  const cross=selected?selected.x:(B-b)/(a-A)
  if(i && cross>=0 && cross<=span && Number.isFinite(cross))
    svg+=`<circle cx="${X(cross)}" cy="${Y(total(k,cross))}" r="4.5" fill="${c}" stroke="white"><title>${k} · ${fmt(cross)} edits</title></circle>`
  const win=!i?'—':B<b?'0':A<a?Math.floor(cross)+1:'Never'
  html+=`<tr><td style="border-left:4px solid ${c}">${k}</td><td>${B.toFixed(3)}</td><td>${A.toFixed(4)}</td><td>${win}</td><td>${total(k,span).toFixed(2)}</td></tr>`
 })
 by('cost-chart').classList.toggle('group',!selected)
 by('cost-chart').innerHTML=svg
 by('cost-rows').innerHTML=html
 by('last-cost').textContent='ms at '+span+' edits'
}
work.onchange=reset
fixed.onchange=reset
horizon.onchange=plot
by('group-view').onclick=reset
reset()
browse()
})()
</script>""".replace('DATA',json.dumps(data))
