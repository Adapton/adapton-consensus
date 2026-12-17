from pages import *
G={}
for path in (P/'curve').glob('*.json'):
 d=json.loads(path.read_text())
 assert len(d['rows'])==24
 for r in d['rows']:
  assert r['calls']==1
  G.setdefault((d['n'],r['i']),[]).append(r)
sizes=[32,64,128,256,512,1024]
assert len(G)==18 and all(len(g)==16 for g in G.values())
def point(n,j):
 g=G[n,j]
 return [n,j,*[med(r[k] for r in g) for k in ('calls','joins','sums','root','suffix','eager')],med(r['root']+r['eager'] for r in g)]
def row(n,j):return [int(v) if i<5 else v for i,v in enumerate(point(n,j))]
def chart(n):
 return plot([[name,*point(n,j)[5:6],point(n,j)[7]] for name,j in [('First',0),('Middle',n//2),('Last literal',n-2)]],['Root repair','All summaries after repair'],'ms',f'Root and backward pass, {n} definitions')
def draw_curve():
 return ''.join(f'<section data-size="{n}"'+('' if n==1024 else ' hidden')+'>'+chart(n)+'</section>' for n in sizes)
header='Defs|Index|Analyses|Joins|Summaries|Root ms|Suffix ms|Backward ms|Full ms'
page(8,'One analysis, 1,024 summaries','What a type checker can answer from a balanced reduction',
'A final integer edit at 1,024 definitions ran one analysis and 22 range joins. Producing every elaborated suffix still rebuilt 1,024 summaries. The experiment separates the work of answering one question from the cost of supplying all answers.',
f'''<aside><p>Changing the last integer in a chain of 1,024 definitions took <b>1.06 ms</b> to repair the root diagnostics. The backward pass then took <b>34.59 ms</b> to produce the editor’s complete set of summaries. A checker can answer some questions early. The remaining work depends on which answers the editor demands.</p></aside>
<figure><label>Definitions <select id="size">{''.join(f'<option {"selected" if n==1024 else ""}>{n}</option>' for n in sizes)}</select></label>
{draw_curve()}
<figcaption>Figure 1. Median phase times by location of the literal. Bars share one scale within each size. The backward pass follows root repair. The additional suffix query is timed separately.</figcaption></figure>
<script>document.getElementById("size").onchange=function(){{for(const el of document.querySelectorAll("[data-size]"))el.hidden=el.dataset.size!==this.value}}</script>
<h2>1. Which dependency changed?</h2>
<p><a href="../007/">Report 007</a> changes the order of definitions. Here we hold order fixed. Each literal has one consumer. We alternate an integer with that integer plus 1,000, keeping the binder ID, and apply the replacement to the same 16-entry block implementation. Its conservative update removes and reinstalls one row, then repairs affected readers.</p>
{draw.cutoff('eight-cut')}
<p>At each size the first, middle and last literal each caused one underlying item analysis. A memoized reader may still be visited to discover that its inputs match. The elaboration records the actual edited program. Every enclosing let that contains the changed integer can therefore have a different elaborated suffix even when the types agree.</p>
<h2>2. Which results compose?</h2>
<p>For consecutive ranges L then R, append the two diagnostic sequences in order. Combine holes with logical OR. A free name in R survives if L does not bind it. This gives a rule for the free-name set.</p>
<pre>free(L · R) = free(L) ∪ (free(R) ∖ bound(L))</pre>
<p>Unused names require more information. Keep pending binder IDs until a use discharges them or a later binder hides them. A hole can suppress an unused warning. We reuse the Hazel harness’s <code>names_cat</code> and its ropes of diagnostic IDs. The measured chains are a test of this implementation, not a proof of associativity for all Hazel programs.</p>
{draw.boundary('eight-suffix','summary')}
<p>The root combines all cached ranges and the final expression. For a suffix, the driver folds the remainder of the selected block, then adds whole right siblings on the way up. It does not build the elaboration or overlay for that query. We compared errors, warnings including unused IDs, free names and the hole flag at both positions with cold DefStatics after every edit.</p>
<h2 id="growth">3. How work grows</h2>
{table(header,[row(n,n-2) for n in sizes])}
<p class="legend">Table 1. Last literal, zero-based index. Each cell is a median of 16 observations. Joins count calls to the range combiner while repairing the tree, excluding the separate tail attachment and the optional query. Full is the paired sum of root and backward time before taking the median.</p>
<p>Across a 32-fold increase in definitions, the last edit goes from 17 to 22 joins. The backward pass goes from 32 to 1,024 summaries. These counts measure different operations. Combining two ranges may traverse lists of names, so a logarithmic number of joins does not establish logarithmic time.</p>
<details><summary>All sizes and edit positions</summary>{table(header,[row(n,j) for n in sizes for j in [0,n//2,n-2]])}</details>
<h2>4. What to demand first</h2>
<p>For a diagnostics panel, demand the root and the selected suffix. For a tool that immediately needs every elaborated item, include the backward pass. At 1,024 definitions the first literal rebuilt two summaries, the middle rebuilt 514 and the last rebuilt 1,024. The extra successor is a conservative parent check inherited from structural updates.</p>
<p>The next test for a real editor is to keep suffix elaborations behind handles and count how many the UI actually opens. <a href="../009/#items">Report 009</a> checks a different limit on reuse, the amount of source placed in a single item.</p>
<h2>5. Validation and limits</h2>
<p>Six sizes, three positions, eight alternating replacements and two position orders give 288 edits. Each size and order starts a separate Node process. Root timing includes the local patch, history updates, memo checks and reduction. Backward timing includes clearing and writing overlay entries. Preparing versions, reconstructing the reference program and running the oracle are excluded. Times are millisecond readings on a shared worker. The very short suffix times are sensitive to clock precision.</p>
<p>After the timed phases we compared every summary’s diagnostic IDs, free names, hole flag and overlay keys plus syntactic root elaboration with a fresh check. All passed. We did not compare every annotation or overlay value. One name per binding and small arithmetic consumers limit the range of programs tested.</p>''')
