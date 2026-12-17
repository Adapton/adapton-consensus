"""Static, accessible crossover charts. Every plotted sample also appears in a table."""
from stats import base,ref
from math import log2
from statistics import median
from html import escape

sizes=(64,256,1024,4096)
series=[('fine',0,'Fine','#8996a6'),('cache',0,'K0','#008877'),('cache',2,'K2','#2984cc'),('cache',4,'K4','#b76712'),('cache',6,'K6','#a452a2')]
def label(x,y,t,align='middle',bold=False):
 return f'<text x="{x}" y="{y}" text-anchor="{align}" style="font-size:14px;font-weight:{650 if bold else 450}">{escape(str(t))}</text>'
def chart(title,h,body):
 return f'<figure style="overflow-x:auto"><svg viewBox="0 0 780 {h}" style="min-width:650px;width:100%;fill:var(--ink,currentColor)" role="img" aria-label="{title}"><title>{title}</title>{body}</svg><figcaption>{title}</figcaption></figure>'
def line(x,y,u,v,c,w=1):
 return f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}"/>'
def point(x,y,c,t):
 return f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"><title>{t}</title></circle>'
def speed(key,data=base):
 initial=key=='first'
 metric='graph repair' if key=='editgraph' else 'repair plus output'
 s=''
 for i,(_,_,name,color) in enumerate(series):
  x=110+i*125
  s+=line(x,22,x+26,22,color,3)+label(x+32,27,name,'start',True)
 for j,shape in enumerate(['small','large']):
  x=62+j*388
  s+=label(x+142,58,shape.capitalize()+' bodies',bold=True)
  y=lambda v: 246-18*log2(v) if initial else 222-23*log2(v)
  for tick in [1/32,1/8,1/2,2,8,32,128,512] if initial else [1/32,1/8,1/2,1,2,8,32,64]:
   yy=y(tick)
   s+=line(x,yy,x+286,yy,'#bb5764' if tick==1 else '#92959866',2 if tick==1 else 1)
   s+=label(x-8,yy+5,('1/'+str(int(1/tick)) if tick<1 else str(tick))+('' if initial else '×'),'end',tick==1)
  for i,n in enumerate(sizes):s+=label(x+94*i,365,n)
  for m,k,name,color in series:
   prev=None
   for i,n in enumerate(sizes):
    v=data[shape,n,m,k]['first']/1000 if initial else data[shape,n,m,k]['ratio'+key]
    pos=(x+94*i,y(v))
    if prev:s+=line(*prev,*pos,color,2)
    s+=point(*pos,color,f'{name} · {n} definitions · {v:.2f}'+(' ms' if initial else '×'))
    prev=pos
 if initial:
  s+=label(390,396,'Definitions · construction and first output (ms)',bold=True)
  return chart('Upfront cost in milliseconds. Lower is better. Both axes are logarithmic.',408,s)
 s+=label(390,396,'Definitions · fresh time divided by '+metric+' time',bold=True)
 return chart('Above the red 1× line, '+metric+' beats fresh checking. Both axes are logarithmic. Points are measured sizes. Lines only connect samples.',408,s)
def sessions():
 s=''
 for j,shape in enumerate(['small','large']):
  x=18+j*390
  s+=label(x+172,26,shape.capitalize()+' bodies',bold=True)
  for i,(m,k,name) in enumerate(layouts):
   y=62+38*i
   s+=label(x,y+5,name,'start',True)
   for off,c,metric in [(-7,'#008877','editgraph'),(8,'#b96b18','full')]:
    v=base[shape,4096,m,k]['cross'+metric]
    if v:
     end=x+54+v*(.45 if j==0 else 2.8)
     s+=line(x+54,y+off,min(end,x+278),y+off,c,7)
     s+=label(min(end,x+278)+8,y+off+4,v,'start')
    else:s+=label(x+56,y+off+4,'No crossover','start')
 return chart('Projected edits to repay setup at 4,096 definitions. Upper green bars use repair only. Lower amber bars include all outputs. Scales differ by body size. Bars clip at 498 and 80 edits respectively. Labels give full estimates.',365,s)
layouts=[('fine',0,'Fine')]+[('cache',k,'K'+str(k)) for k in range(7)]
def table(names,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in names.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def detail(data,shape,n):
 rows=[]
 for m,k,name in ([('cache',k,'K'+str(k)) for k in (0,2,4,6)]+[('cap16',6,'K6 cap 16')] if shape=='shadow' else layouts+[('project',i,'Projected K'+str(i)) for i in range(7)] if data is base else [('fine',0,'Fine'),('cache',0,'K0'),('cache',3,'K3'),('cache',6,'K6')]+[('cap'+str(i),6,'K6 cap '+str(i)) for i in (8,16,32)]):
  v=data[shape,n,m,k]
  rows.append([name,round(v['avg'],1),round(v['first']/1000,2),round(v['output']/1000,3),*[round(v[f],1) for f in ('editgraph','full','fresh')],*[round(v['ratio'+f],2) for f in ('editgraph','full')],*[v['cross'+f] or '—' for f in ('editgraph','full')],v['editchecks'],int(v['puts']) if m!='fine' else '—'])
 return table('Layout|Mean size|First ms|Of which output ms|Repair µs|With output µs|Fresh µs|Repair ×|With output ×|Edits|With output edits|Checks|Initial trie puts',rows)
def details(data):
 return ''.join(f'<details><summary>{s.capitalize()} bodies · {n:,} definitions</summary>{detail(data,s,n)}</details>' for s,n in sorted({(s,n) for s,n,_,_ in data}))

def growth():
 s=''
 for j,shape in enumerate(['small','large']):
  x=14+389*j
  s+=label(x+165,25,shape.capitalize()+' bodies',bold=True)
  for i,(m,k,name) in enumerate(layouts):
   v=base[shape,4096,m,k]
   y=58+i*34
   a=x+48
   b=a+v['first']/1000*1.24
   s+=label(x,y+5,name,'start',True)+line(a,y,b,y,'#008877',13)+label(b+6,y+5,round(v['first']/1000,1),'start')
 return chart('First check including all outputs, milliseconds at 4,096 definitions. Shorter is better. The same scale applies to both panels.',322,s)

def results():
 from stats import shadow
 def compact(data,shape,options):
  rows=[]
  for m,k,name in options:
   v=data[shape,4096,m,k]
   rows.append([name,round(v['avg'],1),round(v['first']/1000,2),int(v['puts']) if m!='fine' else '—',round(v['editgraph'],1),round(v['full'],1),round(v['fresh'],1),round(v['ratiofull'],2),v['crossfull'] or '—'])
  return table('Layout|Mean size|First ms|Trie puts|Repair µs|With output µs|Fresh µs|With output ×|Payback edits',rows)
 opts=[('fine',0,'Fine'),('cache',0,'K0'),('cache',3,'K3'),('cache',6,'K6')]+[('cap'+str(i),6,'K6 cap '+str(i)) for i in (8,16,32)]
 sh=[('cache',i,'K'+str(i)) for i in (0,2,4,6)]+[('cap16',6,'K6 cap 16')]
 return f"""
<h2 id="measure">5. Does a cheaper build preserve fast repair?</h2>
<p><b>Only over part of the range.</b> At 4,096 large definitions, going from singleton chunks to K6 cut the first check from 184.8 to 47.7 ms. Median graph repair rose from 60 to 971 µs. Both still beat a fresh check of 2,881 µs. With small definitions the fresh pass took just 445 µs. K6 repair alone took 1,138 µs.</p>
<p>The OCaml prototype groups consecutive definitions by their stable symbol levels. It runs the existing loop over those groups with one outer step per group. Each step reads its predecessor, checks its definitions in order, then publishes a trie and one vector of static results. A private mutable hash table holds the pending bindings. A lazy local tree caches input nodes by path. The type checker consumes the current context synchronously, so no local snapshot escapes. The closure above remains an evaluation example to test later.</p>
<p><b>Fine</b> uses the original trie, projected lookups, a memo per definition and one loop destination per definition. We put the complete type/error code in its existing error cell for fair output retrieval. <b>K0</b> runs the new algorithm with exactly one definition per chunk. K1 through K6 raise the level threshold. At 4,096 definitions the mean sizes are 2.0, 4.0, 7.9, 15.9, 30.3 and 67.1. These are means, not upper bounds.</p>
{growth()}
<p>Across the 4,096-definition large case, K0 to K6 reduced initial input-node gets from 88,727 to 22,799 and trie puts from 49,152 to 22,296. K6 has only 61 loop chunks. It still pays for every distinct output path. The build trend has reversals. For example, K3 took 108.4 ms after K2 took 103.0 ms.</p>
<h3 id="repair">Where does a single edit win?</h3>
<p>Each point divides the time for a fresh hash-table check by the time to replace the input and demand the graph. The first plot stops once results are maintained in the graph. The second also retrieves a flat array of every type and error code. Fresh checking always produces that array.</p>
{speed('editgraph')}
<p>For small bodies, K0 first wins at the sampled size of 1,024 definitions. K4 first wins at 4,096. K6 never wins over the sampled range. With large bodies K0 wins from 64 onward and K6 first wins at 4,096. At fixed K the ratio generally improves with program size. At fixed size larger chunks tend to lose repair speed because one edit reruns more checks.</p>
{speed('full')}
<p>Retrieving every result changes the picture. For 4,096 large definitions, K3 repairs and returns the array in 482 µs, about 6× faster than fresh. For small bodies none of the main sweep’s layouts beat fresh once output is included. The best cached ratio there was 0.94×. The next experiment changes how output handles are prepared.</p>
<h3 id="payback">How many edits repay the first check?</h3>
<p>For each layout solve <code>build + e × repair &lt; (1 + e) × fresh</code> for the smallest whole number of edits e. The output-inclusive calculation adds retrieval to both build and repair. These are projections from medians, not measured sessions of that length. A tiny margin can give an unstable estimate.</p>
{sessions()}
<p>At 4,096 large definitions, K5 has a projected 24-edit payback including output versus 162 for K0. K6 builds faster still but needs 25 edits. The Fine estimate of 1,078 depends on a small difference between 2,694 and 2,881 µs. It is particularly sensitive to timing noise.</p>
<h2 id="refine">6. Historical control · What did a length cap cost?</h2>
<p>We tried two changes in a separate sweep. First, each implementation saves handles for its result cells at construction, charging that work to setup. Second, we split a K6 chunk early when it reaches 8, 16 or 32 definitions. The extra loop cut also commits the pending changes. Compare caps with uncapped K6 within this sweep. Comparing a cap directly with the first sweep mixes two changes.</p>
<h3>Small bodies · 4,096 definitions</h3>{compact(ref,'small',opts)}
<h3>Large bodies · 4,096 definitions</h3>{compact(ref,'large',opts)}
<p><b>Singleton check.</b> For large bodies the refined Fine and K0 graph repairs took 56 and 57 µs respectively, and 622 and 628 µs with output. For small bodies they took 48 and 41 µs, or 549 and 615 µs with output. The two designs have similar costs here. Five trials cannot establish performance equivalence.</p>
<p><b>The long-chunk case.</b> For small bodies K6 with a cap of 16 cut the median output-inclusive edit from 1,040 to 257 µs. For a change from Int to Float the median number of definitions checked fell from 178 to 16. Setup increased from 44 to 70 ms. The cap helped here even though it gave up some batching. On 1,024 small definitions the same cap still lost to fresh checking.</p>
<h3 id="replacement">What if most writes replace a binding?</h3>
<p>Repeat the small program with only four pairs of spellings. Use the original unique position symbols to keep all cuts fixed. The context now has eight live keys at the end. Keep trie depth tied to program size for comparability. This deliberately overallocates the initial empty trie for eight keys.</p>
{compact(shadow,'shadow',sh)}
<p>At 4,096 definitions K6 now wins by 3.96× including output. A chunk collapses repeated assignments of the same name into one final update. The initial trie puts fall from 49,152 to 3,857. A 16-item cap <em>hurts</em> here, raising edit time from 93 to 180 µs. This experiment changes name locality and sharing together. It tests repeated replacement, not arbitrary moves or deletion.</p>
<h3>Two more counterexamples</h3>
<p><b>Long dependency chain.</b> Make each consumer inherit its predecessor’s type and edit the first literal. At 1,024 definitions the Fine run rechecks 513 definitions when its type changes. K6 rechecks all 1,024. Median repair across the edit mix took 12.93 ms and 5.20 ms respectively, both far above an 80 µs fresh check. Batching can reduce overhead without recovering locality.</p>
<p><b>Projected reads.</b> Keep the batch and auxiliary map, but use the library’s projected lookup for misses during checking. Use the local tree only for write-back. Shared caching beat this control on first check in 42 of 56 local configurations and on repair in 39 of 56. For 4,096 small definitions at K3 the projected control repaired in 194 µs versus 240 µs cached. Whole-node dependencies and the cost of local bookkeeping deserve separate tests.</p>
<h2 id="data">7. Measurements and reproduction</h2>
<p>OCaml 5.3.0, native code, Adapton performance mode, Intel Xeon Platinum 8573C, shared host. Five randomized serial sweeps per experiment, one process per configuration and trial. These 1,110 runs produced 33,300 timed edits. All outputs agreed with a fresh checker at setup and after each edit. We replayed one trial of every configuration to compare final trie size and all live types at every step. The loop and trie come from the <a href="https://github.com/Adapton/adapton-ml/tree/be22adc835a7b253c8af45ea3886483bf2b586eb">pinned OCaml library</a>. The experimental driver leaves the consensus histories unchanged.</p>
<p>Programs alternate literals and consumers. A small consumer adds its literal to the preceding result. A large one repeats six conditional arithmetic terms. At ten deterministic positions we replace the literal with an Int expression, change it to Float and restore it. The chain always edits position zero. No edits move definitions. Input generation, serialization and comparison are outside the timers. We time graph work, output retrieval and fresh checking in that order, including allocation and any GC pauses. A fresh check uses a mutable hash table. All three paths use the same typing rules.</p>
<p>Take the median of the 30 edits within each trial, then the median of five trials. For combined times add the phases before taking medians. Pool the identical fresh checker across layouts by taking the median of their estimates at each size and shape within a sweep. Short wall-clock intervals, fixed phase order and shared-host variation limit precision. The ratios characterize these workloads, not asymptotic guarantees.</p>
<p>First includes construction, initial demand and output. The checks column counts definitions rechecked per edit. Trie puts count initial batch writes only. Fine does not instrument path counts. A dash in an edits column means no projected payback. Expand a row group for every tested K.</p>
<h3>Main sweep</h3>{details(base)}
<h3>Refinement</h3>{details(ref)}
<h3>Repeated replacements</h3>{''.join(f'<details><summary>Eight keys · {n:,} definitions</summary>'+detail(shadow,'shadow',n)+'</details>' for n in (256,1024,4096))}
<p><a href="https://github.com/Adapton/adapton-consensus/tree/main/tools/tc10">Source, raw trials and commands</a> · <a href="../003/#ml">Earlier direct-read experiments</a></p>
"""
