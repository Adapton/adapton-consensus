"""Report 010. Rebuild the comparison from archived runs."""
from cumulative import cumulative, leaf_label
from stats import P,read,med,csv,gzip,defaultdict
from charts import table,label,chart
from math import log2
languages={'ml':'OCaml','rs':'Rust'}
levels=[0,3,5,7,9]
depths=[0,3,5,7,9,11]
shapes={'large':'Distinct names, large expressions','shadow':'Eight recurring names','scope':'Hide and restore a binder'}
def archive(name):
 return P/'comparison'/(name+'.csv.gz')
def heat(d,title):
 body=''
 for i,(metric,name,unit) in enumerate([('first','Initial + output','ms'),('full','Repair + output','µs')]):
  x=65+388*i
  vals={(k,h):v[metric]/(1000 if i==0 else 1) for (k,h),v in d.items()}
  lo=min(vals.values())
  body+=label(x+138,20,name+' ('+unit+')','middle',True)+label(x-32,49,'K ↓')
  for j,h in enumerate(depths):
   u=x+46*j
   body+=label(u+22,49,'D'+str(h))
   for q,k in enumerate(levels):
    v=vals[k,h]
    y=58+35*q
    if j==0:body+=label(x-32,y+22,k)
    c=['#006d64','#398479','#8bbcb4','#cbe1dc','#ece6da','#ecd3b4','#e4b897'][min(6,int(2*log2(v/lo)))]
    t=f'{v:.1f}' if v<10 else str(round(v)) if v<10000 else f'{v/1000:.0f}k'
    body+=f'<rect x="{u}" y="{y}" width="45" height="34" fill="{c}" stroke="{"#edb124" if v==lo else "none"}" stroke-width="3"/><g fill="{"white" if v/lo<2 else "#172e36"}">'+label(u+22,y+22,t,'middle',v==lo)+'</g>'
 return chart(title,240,body)
def measured_payback(data):
 for s,n in {(s,n) for s,n,m,k in data}:
  group=[v for (shape,size,m,k),v in data.items() if s==shape and n==size]
  b=med(v['initialfresh'] for v in group)
  for v in group:
   a=v['fresh']
   v['measured']=0 if v['first']<b else (int((v['first']-b)/(a-v['full']))+1 if a>v['full'] else None)
def curves(grids):
 from charts import speed,series,sizes
 raw=read([archive('lines')],grid=True)
 measured_payback(raw)
 panels={}
 for b in (2,8,32,64):
  panels[b]={(s,n,m,k):raw[s,n,m+'@'+str(b),k] for s in ['small','large'] for n in sizes for m,k,_,_ in series}
 out="""<h3 id="lines">Do all the speedup curves move down?</h3>
<p>Repeat the original OCaml graph-only plot with Fine and four AST levels. This time hold the mean number of distinct bindings per leaf fixed as the program grows. For N distinct names, B gives a mean of 2<sup>B</sup> bindings per leaf in the final map. Set D = log₂(N) − B before construction. For example, at N = 4,096, B5 gives D7 and 32 bindings per leaf on average. Occupancy never triggers a split. Each size and shape uses one fresh baseline pooled across the four panels. Moving down means slower repair. The speedup plots exclude output and setup. Each companion plot shows the initial cost including output. A lower line means slower repair on the first plot and cheaper construction on the second.</p>
<p><b>The tradeoff.</b> At 64 bindings per leaf, 30 of 40 repair points fell below the two-binding baseline. Construction plus output got cheaper at 38 of 40 points. For 4,096 large definitions at K6, first demand fell from 66.6 to 15.3 ms. Graph repair speedup fell from 2.82× to 1.41×. The estimated output-inclusive payback was 29, 22, 11 and 11 edits in order of increasing leaf size. After 50 edits the 32-binding version took a projected 126 ms versus 142 ms for 64.</p>"""
 for b,d in panels.items():
  down=sum(v['editgraph']>panels[2][key]['editgraph'] for key,v in d.items())
  out+=f'<h4>{leaf_label(b)} · {b} bindings per leaf on average'+(f' · {down} of 40 points below baseline' if b!=2 else ' · baseline')+'</h4>'+speed('editgraph',d)+speed('first',d)
 out+='<details><summary>Graph repair times · µs per edit</summary>'+table('Bodies|N|Curve|Fresh|'+'|'.join(map(leaf_label,panels)),[[s,n,name,round(panels[2][s,n,m,k]['fresh'],1),*[round(d[s,n,m,k]['editgraph'],1) for d in panels.values()]] for s in ['small','large'] for n in sizes for m,k,name,_ in series])+'</details>'
 out+='<details><summary>Initial overhead and output-inclusive crossover · all 160 settings</summary>'+table('Bodies|N|Curve|Leaf setting|Build ms|First output ms|Total ms|First / fresh|Repair + output µs|Payback edits',[[s,n,name,leaf_label(b),round(v['build']/1000,3),round(v['output']/1000,3),round(v['first']/1000,3),round(v['first']/v['fresh'],1),round(v['full'],1),v['measured'] if v['measured'] is not None else '—'] for s in ['small','large'] for n in sizes for m,k,name,_ in series for b,d in panels.items() for v in [d[s,n,m,k]]])+'</details>'
 return cumulative(panels,grids),out

def comparison():
 out="""<h2 id="grid">8. How coarse should each layer be?</h2>
<p><b>General-chunked</b> runs the ordinary checker with the cached trie. Two local decisions determine how much work shares one dependency. A loop boundary commits all pending paths together. Inside that batch a leaf is the smallest map that can be read or rewritten independently.</p>
<ul><li><b>AST level K.</b> Start at the first stable symbol and wherever the symbol’s whole level reaches K. Larger K means coarser traversal. The five levels below averaged 1, 7.9, 30.3, 132.1 and 409.6 definitions per chunk on this input.</li>
<li><b>Trie depth D.</b> Branch on D hash bits, then keep all remaining key–type pairs together in an ordinary OCaml list or Rust vector inside one DCG leaf. Smaller D means coarser leaves. D0 uses a single map. D11 is the driver default here. No leaf occupancy test or traversal count determines either cut.</li></ul>
<p>For example, at D7 the 4,096 distinct names average 32 per leaf across 128 leaves. At D11 they average two. With only eight live names most leaves are empty. Coarser leaves shorten paths and reduce allocations, but OCaml scans pairs, Rust binary-searches its sorted vector and a replacement can copy unrelated entries. Two keys sharing a leaf can also invalidate one another’s readers.</p>
<p>We crossed all five levels with six depths on 4,096 definitions. Each cell summarizes five separately launched trials in shuffled order, each with one construction and 30 repairs. We take the median edit within each trial, then the median across trials. Every output vector of types and error counts was checked against fresh checking outside the timed region. Input generation and edits to source text are excluded. Symbols persist at fixed positions. These runs do not test moves.</p>
<p><b>Read across</b> to split the trie more finely. <b>Read down</b> to batch more AST work. Lower is better. Each panel uses its own scale, with the minimum outlined in gold. Deep orange starts at eight times the minimum. A suffix k means thousands. Expand the tables for crossover estimates using measured first demands.</p>"""
 grids={l:read([archive('grid')],l,True) for l in languages}
 for g in grids.values():measured_payback({k:v for k,v in g.items() if k[2].startswith('cache@')})
 matched={l:read([archive('matched' if l=='ml' else 'rust')]) for l in languages}
 wide={l:read([archive('wide')],l) for l in languages}
 short={l:read([archive('local')],l) for l in languages}
 rows=[]
 figures=''
 for s,name in shapes.items():
  figures+=f'<h3>{name}</h3>'
  for l,lang in languages.items():
   d={(k,h):grids[l][s,4096,'cache@'+str(h),k] for k in levels for h in depths}
   a,b=[min(d,key=lambda p:d[p][m]) for m in ('first','full')]
   def cell(p):return f'K{p[0]} D{p[1]}'
   rows.append([lang,s,cell(a),round(d[a]['first']/1000,2),cell(b),round(d[b]['full'],1),round(d[b[0],11]['full'],1),round(d[b]['fresh'],1),d[b]['measured'] if d[b]['measured'] is not None else '—'])
   figures+=heat(d,lang+' · '+name)+f'<details><summary>{lang} · all 30 settings, costs and payback</summary>'+table('K|D|First ms|Graph µs|With output µs|Fresh µs|Edits to repay|Checks per edit|Initial puts',[[k,h,round(v['first']/1000,2),round(v['editgraph'],1),round(v['full'],1),round(v['fresh'],1),v['measured'] if v['measured'] is not None else '—',int(v['editchecks']),int(v['puts'])] for (k,h),v in d.items()])+'</details>'
 out+='<p><b>Coarser leaves help when names repeat.</b> In both languages the lowest observed repair time for the eight-name and scope workloads used a single leaf. For large expressions with distinct names the fastest repair used D11. K and D answer different questions. K controls how far to replay. D controls which bindings share a dependency and how many branches each path visits. A shallow trie can save setup even when a deeper one repairs faster.</p>'
 out+=table('Port|Input|Best build|ms|Best repair|µs|Same K at D11 µs|Fresh µs|Payback edits',rows)
 out+='<p>Build and repair minima are selected separately. Payback includes the construction cost of the repair setting. A dash means the median repair did not beat fresh checking. Closely spaced minima are descriptive, with no claim of significance.</p>'+figures
 combined,lines=curves(grids)
 out=out.replace("<p><b>General-chunked",combined+"<p><b>General-chunked")+lines
 out+="""<h3 id="matched">When does bespoke win?</h3>
<p>In a separate matched run at the default depth, <b>bespoke</b> resolves each use to a chunk and offset. The checker reads that slot directly. Initial resolution is timed. Literal edits leave the plan intact. A spelling edit triggers a new plan and a comparison with the old one. Both approaches use the same local cuts, cached result handles and full output demand.</p>
<p>For K0, K3 and K6 we paired small and large expressions, eight recurring names, and changes in scope at 256, 1,024 and 4,096 definitions. We also changed the head of a dependent chain at 256 and 1,024. Bespoke built faster in all 84 pairs and repaired faster in 83. The exception was OCaml scope at K6 and 4,096 definitions. The baseline from <a href="../003/">Report 003</a> uses a direct named destination per definition and requires unique names in this comparison.</p>"""
 pairs=[]
 for l,d in matched.items():
  for (s,n,m,k),v in sorted(d.items()):
   if m!='cache':continue
   b=d[s,n,'slots',k]
   direct=d.get((s,n,'direct',k))
   pairs.append([languages[l],s,n,k,round(b['first']/1000,2),round(v['first']/1000,2),round(b['full'],1),round(v['full'],1),round(direct['full'],1) if direct else '—'])
 assert len(pairs)==84
 out+='<details><summary>84 matched pairs · first check and repair including output</summary>'+table('Port|Shape|N|K|Bespoke ms|General-chunked ms|Bespoke µs|General-chunked µs|Direct µs',pairs)+'</details>'
 out+='<p>Can much larger chunks reverse the ranking? At D11 a separate sweep extended K to 10. For 4,096 definitions K10 left six chunks. The largest held 1,576 definitions. The ten edited positions landed in chunks averaging 1,073 definitions. This explains why a large expression can be expensive to replay even with few DCG operations.</p>'
 out+='<details><summary>Wider levels · repair plus output in µs at D11</summary>'+table('Port|Input|K|Mean length|General-chunked|Bespoke|Fresh',[[languages[l],s,k,round(v['avg'],1),round(v['full'],1),round(d[s,n,'slots',k]['full'],1),round(v['fresh'],1)] for l,d in wide.items() for (s,n,m,k),v in sorted(d.items()) if m=='cache'])+'</details>'
 out+='<p>For scope edits we hide a binder, restore it with a different type, then restore the original type. The <b>local bespoke</b> variant walks forward for each affected spelling until the next writer, searching backward for the new target of each relevant use. It skips spellings absent from all expressions. At K8 this changes the conclusion one would draw from rebuilding the entire plan.</p>'
 out+=table('Scope · µs|K|General-chunked D11|Bespoke rebuild|Local bespoke',[[languages[l],k,*[round(d['scope',4096,m,k]['full'],1) for m in ('cache','slots','local')]] for l,d in short.items() for k in [3,6,8,10]])
 out+="""<h3 id="adversary">An adversarial editor can reverse the result</h3>
<pre><code>A   x = 0
    u = 0
B   x = 1        ← toggle just this binder between x and u
    y = x        ← repeat this definition 4,093 times</code></pre>
<p><b>Fan.</b> All 4,093 uses switch from B to A or back. Both binders are Int. A and B share the first chunk at both levels. Its outgoing type map stays the same. General-chunked can stop propagation there. The slot plans encode which declaration won, so they pay to redirect those reads. A separate binding-identity demand would expose all 4,093 changes. This timing covers types and errors only.</p>
<p><b>Gap.</b> Replace all but the last reader with <code>y = 0</code>. Finding that one reader still takes the local scan across the intervening definitions. <b>Flip.</b> Instead keep all readers and give B a Float literal. Now each reader’s type really changes. This also serves as a two-target proxy in which the type distinguishes A from B.</p>"""
 out+=table('Port|Edit|K|General-chunked µs|Rebuild µs|Local µs|General checks',[[languages[l],s,k,*[round(d[s,4096,m+'@11',k]['full'],1) for m in ('cache','slots','local')],int(d[s,4096,'cache@11',k]['editchecks'])] for l,d in grids.items() for s in ('fan','gap','flip') for k in [3,6]])
 out+='<p>These are counterexamples for the tested implementations. With many readers the repeated backward searches can do quadratic work. A single forward rebuild avoids that cost. A shared indirection for all readers of the interval could avoid rewriting individual routes when the target changes. A per-name index could skip the gap. Neither improvement is measured here. See the history approach in <a href="../005/">Report 005</a>.</p>'
 times=defaultdict(list)
 with gzip.open(archive('rename_times'),'rt') as f:
  for r in csv.DictReader(f):
   if int(r['turn']):times[r['lang'],int(r['n']),int(r['k']),r['method']].append(int(r['ns'])/1000)
 out+='<h3>A rename that preserves resolution</h3><p>The v5 refactor rewrites the binder and its uses together. The targets stay put. Changed spellings can travel through many successive trie versions. We replayed both standard fixtures and generated larger traces with seed 27 and twelve renames. The table pools repair times across five runs and excludes rewriting and output. We verified the complete v5 witness and the type/error projection for general-chunked. These checks do not establish full witness agreement.</p>'
 out+=table('Port|N|K|v5 bespoke µs|General-chunked µs',[[languages[l],n,k,*[round(med(times[l,n,k,m]),1) for m in ['v5','cache']]] for l,n,k,m0 in sorted(times) if m0=='v5'])
 out+='<p><b>Decision.</b> Keep both controls. A replacement standard should first specify what an editor can observe, including target identities where demanded, then distinguish that test from agreement on a particular graph history. Preserve the v5 fixtures while testing candidates across ports. The two thresholds here are experimental.</p>'
 out+='<p><a href="https://github.com/Adapton/adapton-consensus/tree/main/tools/tc10/comparison">Compressed observations</a> · <a href="https://github.com/Adapton/adapton-consensus/tree/main/tools/tc10#two-thresholds-and-bespoke-controls">Reproduction commands</a></p>'
 return out
