"""Build the standalone Report 004 from verified measurements."""
from measure import P, median, stat, batches, shapes, sizes, modes, runs, machines, check
import json
import sys
sys.path.insert(0,str(P.parent))
import dcg_figures as drawings
check()
out=P.parents[1]/'reports'/'004'
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def f(v):return f'{v:.3f}' if v<1 else f'{v:.2f}'
def ratio(x,y):return f'{x/y:.2f}×'
def pair(s,n):
    return [stat(s,n,'full','all'),stat(s,n,'table','paired'),stat(s,n,'table','all'),stat(s,n,'trie','all')]
def topchart():
    a=['<svg viewBox="0 0 760 305" role="img" aria-label="Milliseconds per rename at 5,000 definitions. Shorter bars take less time.">']
    for k,s in enumerate(shapes):
        vs=pair(s,5000)
        y=21+k*151
        a.append(f'<text x="4" y="{y}" style="font-size:17px;font-weight:700">{s.capitalize()} bodies · 5,000 definitions</text>')
        for i,(v,label,c) in enumerate(zip(vs,['Full scan + DCG','Table + DefStatics','Table + DCG','Trie + DCG'],['#89929e','#ce7c26','#10817b','#8961cd'])):
            w=v/max(vs)*484
            z=y+18+28*i
            a.append(f'<text x="4" y="{z+13}" style="font-size:15px">{label}</text><rect x="163" y="{z}" width="{w:.2f}" height="17" rx="3" fill="{c}"/><text x="{171+w:.2f}" y="{z+13}" style="font-size:15px">{v:.2f} ms</text>')
    return ''.join(a)+'</svg>'
def cut(s,n):
    return [s,f'{n:,}',*(f(x) for x in pair(s,n)),ratio(pair(s,n)[0],pair(s,n)[2]),ratio(pair(s,n)[1],pair(s,n)[2])]
def parts(s,n,m):
    return [s,f'{n:,}',m,*[f(stat(s,n,m,k)) for k in ('setup','index','edit','route','direct','ds')]]
def session(s,n,m):
    groups=[batches[r,s,n,m] for r in runs]
    def cost(g,which):
        return g[0]['setup']+g[0]['graph' if which=='all' else 'base']+sum(x[which] for x in g)
    return [s,f'{n:,}',m,*[f(median(g[0][k] for g in groups)) for k in ('setup','graph','base')],*[f(median(cost(g,k) for g in groups)) for k in ('all','paired')],*[ratio(cost(g,'paired'),cost(g,'all')) for g in groups]]
def traces(s):
    return [[s,m,*[f(stat(s,5000,m,k)) for k in ('index','route','direct')],f(100*median([median([r['direct']/r['all'] for r in batches[run,s,5000,m]]) for run in runs]))+'%'] for m in modes]
def observed(s,n,m):
    return [median([r['all'] for r in batches[run,s,n,m]]) for run in runs]
def data_chart():
    # Each pair uses the same zero and scale within one size.
    rows=[]
    for s in shapes:
        for n in sizes:
            t,h=[observed(s,n,m) for m in ['table','trie']]
            rows.append([s,f'{n:,}',*[f(x) for x in t+h],*[ratio(y,x) for x,y in zip(t,h)]])
    return table('Body|Defs|Table A|Table B|Trie A|Trie B|Trie/table A|Trie/table B',rows)
def link(sha):
    return f'<a href="https://github.com/hazelgrove/hazel/commit/{sha}">{sha[:10]}</a>'
def paired_wins():
    return sum(pair(s,n)[1]>pair(s,n)[2] for s in shapes for n in sizes)
def sh(s,m,key):return stat(s,5000,m,key)
def timing(s):
    a,b,c,d=pair(s,5000)
    return f'<b>{s.capitalize()} bodies.</b> Rebuilding took {f(a)} ms per rename. With a table the same graph took {f(c)} ms, compared with {f(b)} ms for the same refactor followed by DefStatics. The trie and graph took {f(d)} ms.'
def position():
    rows=[]
    for s in shapes:
        for label,steps in [('outer',[1]),('tail',[3]),('random',range(4,16))]:
            def pick(k):
                return median([median([r[k] for r in batches[run,s,5000,'table'] if r['step'] in steps]) for run in runs])
            rows.append([s,label,*[f(pick(k)) for k in ['prepare','route','direct','ds','all','paired']]])
    return table('Body|Rename|Prepare|Publish|DCG|DefStatics|Total DCG|Total DefStatics',rows)
title='How much of a type checker should change after a rename?'
subtitle='Binding identities, scope and the cost of keeping an index'
css=(out.parent/'003/index.html').read_text().split('<style>')[1].split('</style>')[0]
partrows=[parts(s,n,m) for s in shapes for n in sizes for m in modes]
paper='https://www.cs.cmu.edu/~guyb/papers/ABLT10.pdf'
source='https://github.com/Adapton/adapton-consensus/tree/main/tools/tc4'
raw=dict(machines=machines,records=[dict(run=k[0],body=k[1],definitions=k[2],mode=k[3],**r) for k,rs in sorted(batches.items()) for r in rs])
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Adapton consensus</title>
<style>{css}
#settings,#totals{{display:flex;flex-wrap:wrap;gap:10px 18px;font-size:.91em;margin:12px 0}}select{{background:var(--paper);color:var(--ink);padding:5px 8px;border:1px solid var(--muted);border-radius:5px;font:inherit}}h2,h3{{scroll-margin-top:10px}}nav{{max-width:860px}}.legend{{font-size:.9em;color:var(--muted)}}.split{{display:grid;grid-template-columns:1fr 1fr;gap:15px}}.split p{{margin:0}}figure svg{{max-width:850px}}details{{margin:18px 0}}summary{{font-weight:600}}@media(max-width:650px){{.split{{grid-template-columns:1fr}}figure svg{{min-width:570px}}figure{{overflow-x:auto}}}}
</style></head><body><main id="top">
<p class="meta"><a href="https://github.com/Adapton/adapton-consensus">Adapton consensus</a> · <a href="../">Implementation notes</a> · Report 004 · 16 December 2026</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
<aside><p><b>Keep the binding’s identity. Index the uses that need new text.</b> A capture-free rename changes the spelling at both ends of a dependency while preserving its target. In Hazel’s generated programs, a hash table can locate these edits and check their scope. A persistent Adapton hash trie can do the same job, with extra construction cost. Both let the checker keep reading a binding’s result directly.</p></aside>
<nav><a href="#results">Measurements</a><a href="#design">Design choices</a><a href="#scope">Shadowing</a><a href="#cost">Setup and repair</a><a href="#tdt">Related work</a><a href="#method">Method and data</a></nav>
<h2 id="results">1. Include the refactor in the clock</h2>
<p>Suppose we rename one binding, rewrite every use and then demand the whole program’s type-checking results. Can finding the uses erase the savings from the demanded computation graph (DCG)? We tested three ways to prepare the edit in the real Hazel checker. Its modular editor cache, <code>DefStatics</code>, provides a second incremental checker for comparison.</p>
<figure>{topchart()}<figcaption>Figure 1. Median milliseconds from choosing a binder to repaired outputs, excluding initial setup. Each panel starts at zero and has its own scale. The two table bars share the exact same edit preparation. The full scan includes the validation prototype’s whole-program rewrite and change discovery.</figcaption></figure>
<div class="split"><p>{timing('small')}</p><p>{timing('large')}</p></div>
<p>The table with the DCG had a lower combined median than the table with DefStatics in {paired_wins()} of ten size and shape pairs. At 5,000 definitions the table with direct reads was {ratio(pair('small',5000)[1],pair('small',5000)[2])} as fast as the paired DefStatics path for small bodies and {ratio(pair('large',5000)[1],pair('large',5000)[2])} as fast for large bodies. The table and trie feed the same kind of direct binding cell. The trie here stores a single current spelling index. Earlier experiments built a separate environment version at every binding.</p>
{table('Body|Defs|Full + DCG|Table + DefStatics|Table + DCG|Trie + DCG|Full / table DCG|DefStatics / DCG',[cut(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 1. Milliseconds per edit. Each ratio uses the two totals named in the heading. Values above one favor the table with the DCG. A total is the median of paired sums. The medians of its parts need not add to it.</p>
<details><summary>Compare the two runs separately</summary>{data_chart()}<p>Milliseconds per edit. Run B reverses which index goes first. A ratio above one means the trie took longer overall. These end-to-end times include much more than the index operation.</p></details>
<h2 id="design">2. Three decisions that look like one</h2>
<p><a href="../002/">Report 002</a> compared a fresh traversal with graph repair across language ports. <a href="../003/">Report 003</a> followed the initial cost across 90 edits. For 5,000 large definitions in the toy checker, switching from context versions to direct binding reads moved the median first win from edit 67 to 12 in OCaml and from 45 to 16 in Rust. Sharing Rust expressions moved it to four. That last change reduced copying without changing which definitions had to run.</p>
{table('Question|State to retain|What changes it',[
['Which binding does this use mean?', 'Scope and use → binder ID', 'Capture, insertion, deletion, rebinding'],
['Which tokens need rewriting?', 'Binder ID → consuming items', 'Adding or removing a reference'],
['Does the consumer need checking?', 'Binding entry and analysis dependencies', 'Changed input or observed binding entry'],
['Which results must be ready?', 'Item summaries and the elaborated program', 'Changed diagnostics, names or syntax']])}
<p>In the <a href="../002/#rename">v5 rename study</a> a stable slot sufficed for the generated programs. Its 648 edits showed that two occurrences in one body could share a check. A spelling alone fails as soon as two live bindings share it. <a href="https://matthewhammer.org/hazel/reports/102/#validation">Hazel Report 102</a> introduced an extra cell for resolution and validated 125 repairs and nine rejected captures. It rebuilt the lexical index on each change. This experiment replaces that scan.</p>
<h2 id="scope">3. A rename can preserve the edge, or redirect it</h2>
{drawings.lookup('rename4','rename')}
<pre><code>let x = 1 in          // binding A
let y = x + x in      // both uses select A
let x = 1.5 in        // binding B
let w = x + y in w    // the first operand selects B</code></pre>
<p>Rename A to <code>outer</code>. The two occurrences in the definition of <code>y</code> change together. The use in <code>w</code> still selects B. Rename B to <code>y</code> and the old reference to <code>y</code> in <code>w</code> would be captured. Reject that edit. Change only B’s declaration to <code>z</code> and the unedited use of <code>x</code> now selects A. That last edit requires actual resolution repair. The fast path measured here handles the first case, tests for the second and leaves the third to a general resolver.</p>
<p>For the fixed chain of nonrecursive lets, group binder positions by spelling in decreasing order. Store each binder’s consuming item positions once, also in decreasing order. The body of a definition is checked before its own binder becomes visible. The tail is an extra position. These facts give a short capture test for a proposed new spelling.</p>
<pre><code>j = binder to rename
for k in binders[new spelling]:
    if k &lt; j and lastUse(k) &gt; j: reject   // would hide an older use
    if k &gt; j and lastUse(j) &gt; k: reject   // a later binder would hide us
    if k == j: return unchanged
move j between spelling buckets
rewrite the binder and the items in uses[j]
publish their new spelling-to-ID routes, then demand the graph once</code></pre>
<p>An unused binder’s last position is its own. An occurrence at position <code>k</code> still sees the previous binding, hence the strict inequality. Because a successful refactor preserves every occurrence’s target, inverse use lists stay valid. The implementation visits only the selected right-hand sides to rewrite names. It still copies the immutable let spine back to the root.</p>
<p>All generated references resolve locally. A language with free or built-in names also needs to guard those uses against capture. A general editor needs a fallback for new uses, removed declarations, recursive groups, nested scopes, pattern binders and changes in item order. A list per spelling works cheaply here. The prototype scans the old and new buckets and sorts the destination. Many repeated shadows could make that expensive.</p>
<h2 id="cost">4. Where the time goes</h2>
{table('Body|Directory|Index|Publish|DCG|DCG share',[x for s in shapes for x in traces(s)])}
<p class="legend">Table 2. At 5,000 definitions, milliseconds for directory updates, publishing routes and the subsequent DCG repair. The last column is the median fraction of total time spent in graph repair. In full mode the index column measures only a branch. Building the resolution information is charged to the rewrite and publication phases.</p>
<p>The full route pass re-walks all variables and writes resolution cells even when the resulting entry stays equal. With an inverse list, each consumer needs only the new spelling and the stable ID. Repeated references share a route. The table changes two buckets in place. <code>Adapton.Hash_trie</code> creates named versions along two hash paths. Both directories are used outside the analysis thunk. The DCG observes route cells and binding entries directly, so this workload earns no extra dependency precision from tracing the directory’s internal paths.</p>
<p><b>The trie preserves the repair gain.</b> For 5,000 large definitions, its two bucket changes and lookup took {f(sh('large','trie','index'))} ms in total, compared with {f(sh('large','table','index'))} ms for the table. Neither reached one millisecond. In both shapes the two runs disagree on which indexed refactor finished faster overall at this size. A small difference in lookup cost is easily hidden by the rest of the check.</p>
<h3>What the editor asks to see</h3>
{position()}
<p class="legend">Table 3. Table-backed renames at 5,000 definitions, in ms. Outer and tail are single targeted edits per run. Random covers twelve seeded edits per run. The two totals share preparation. Only the DCG publishes routes.</p>
<p>A tail rename can change every enclosing summary even if its consumer list has a single entry. Hazel constructs the grafted elaboration and each item’s summary eagerly. In <a href="https://matthewhammer.org/hazel/reports/102/#position">Report 102</a>, changing the last integer rebuilt 4,999 summaries while reanalyzing one item. If a caller wants just diagnostics, a separate reduction can defer this work. Such a design must also measure what happens when the caller later requests the full program.</p>
<h3>What a short session costs</h3>
{(P/'explorer.html').read_text()}
{table('Body|Defs|Index|Index build|Graph build|DS build|16 + DCG|16 + DS|DS/DCG A|DS/DCG B',[session(s,n,m) for s in shapes for n in (100,1000,5000) for m in ('table','trie')])}
<p class="legend">Table 4. Milliseconds. Session totals include one directory build, one checker build and all sixteen measured edits in order. The initial flattening of the common input is excluded. Graph setup includes the original initial route pass. The added directory build makes another pass. Totals include pauses, so the two run ratios matter.</p>
<p><b>Building the directory is where the choice mattered.</b> At 5,000 definitions the trie added {f(sh('small','trie','setup')-sh('small','table','setup'))} ms of index construction over the table for small bodies and {f(sh('large','trie','setup')-sh('large','table','setup'))} ms for large ones. The large trie builds themselves ranged from {f(min(batches[run,'large',5000,'trie'][0]['setup'] for run in runs))} to {f(max(batches[run,'large',5000,'trie'][0]['setup'] for run in runs))} ms. With a single current directory, the table is the simpler starting point. The separate time for building DefStatics is substantial on the large program. The session advantage includes that initial difference.</p>
<details><summary>Every size and phase, in milliseconds</summary>{table('Body|Defs|Mode|Index build|Index edit|Rewrite|Publish|DCG|DefStatics',partrows)}</details>
'''
page+=f'''
<h2 id="tdt">5. Related work · Traceable Data Types</h2>
<p>Umut A. Acar, Guy Blelloch, Ruy Ley-Wild, Kanat Tangwongsan and Duru Türkoğlu, <a href="{paper}"><cite>Traceable Data Types for Self-Adjusting Computation</cite></a>, PLDI 2010, especially §§2–3 and 6. <a href="https://doi.org/10.1145/1806596.1806650">DOI</a>.</p>
<p>The paper asks which earlier answers a collection must revise when operations are inserted into or removed from its history. A heap may rearrange many pointers while returning the same minimum. A client cares about that returned minimum. Their trace records operations at the collection interface and identifies the earliest answer made inconsistent by a revision.</p>
<div class="scroll"><table><thead><tr><th>Collection</th><th>What the paper tracks</th><th>Possible use in a checker</th></tr></thead><tbody>
<tr><td>Dictionary</td><td>Hash table of per-key, time-ordered reads and writes</td><td>Look up a spelling at a source position</td></tr>
<tr><td>FIFO queue</td><td>Queue operations in breadth-first search</td><td>Schedule pending dependents when order matters</td></tr>
<tr><td>Priority queue</td><td>History by time and key, plus pending insertion changes</td><td>Process the earliest invalid item first</td></tr>
<tr><td>Accumulator</td><td>Combine a contribution and undo it on revocation</td><td>Maintain counts of diagnostics by severity</td></tr>
</tbody></table></div>
<p>The dictionary is the closest fit. A write is a binding, a read is a use, and the answer is a binding identity. Treat lexical order as the clock for a linear chain. An insertion can affect reads up to the next write of that spelling. A shadow in an unrelated name’s history has no work to do. A failed lookup also needs a dependency if a later insertion could resolve it.</p>
<p>Our implementation specializes this idea. It stores ordered binder positions and inverse use lists, with no general trace of operation invocations or revocations. For arbitrary insertions, a next experiment would use order-maintenance labels and a balanced history per spelling. On removing a binding, revisit its readers up to the next shadow. On inserting one, find the readers it now covers. Only publish changed routes. Empty histories and retired route cells should be reclaimed. The prototype uses fresh names for trie versions and does not measure long-session retention.</p>
<p><a href="../005/#history">Report 005</a> builds the per-name histories and follows one reader through a scope change. Its <a href="../005/#failure">swap example</a> shows why removing old registrations must precede installing new ones.</p>
<p>The paper sketches the priority queue and reports a FIFO implementation without giving its internals. Queue scheduling cannot by itself remove a demand for every enclosing summary. A counter is useful for the number of errors, but it cannot recover error locations or an elaborated tree. Those distinctions suggest separating demands before changing how work is queued.</p>
<h2 id="decision">6. Choosing the representation</h2>
<ul><li><b>Stable targets and one current document.</b> Start with direct binding cells, a table keyed by spelling and reverse uses. Expose the selected binding to the DCG. Make capture testing part of the refactor.</li>
<li><b>Edits that can rebind an unchanged use.</b> Track resolution independently of the value. Even equal types do not establish the same binding. Compare repaired resolutions with a fresh lexical pass.</li>
<li><b>Several live environments.</b> Test a persistent trie when snapshots, forks or historical lookup are required. This experiment reads only the latest directory, so any benefit from sharing across live snapshots is still unmeasured.</li>
<li><b>Full editor output.</b> Measure summary construction and how much of the AST must be copied. A faster lookup cannot eliminate either cost. Report construction, edit latency and session totals together.</li></ul>
<h2 id="method">7. How to reproduce the comparison</h2>
<p>These are performance experiments in Hazel, separate from the v5 consensus histories. The earlier OCaml and Rust numbers refer to the standard’s toy checker. The new measurements are from Hazel’s Reason code compiled by js_of_ocaml and run under Node on GitHub-hosted Linux runners. The baseline is the modular editor’s per-item DefStatics in the same process. No dev-branch baseline is mixed into these results.</p>
<p>Run A {link('5bcd93ffb4aa0a0cbd06d105733cc33a3d191832')} and run B {link('68df0e1a62c46abad476dcd96c0acf5fd41ea05f')}. <a href="https://github.com/hazelgrove/hazel/actions/runs/49931267134">Workflow A</a> · <a href="https://github.com/hazelgrove/hazel/actions/runs/49931624864">Workflow B</a> · <a href="{source}">Logs and generator</a>. Each size starts in a fresh process. The three implementations share a generated program and run sequentially with a fresh graph each. A begins with the table for small bodies and the trie for large, with the full scan second. B reverses the order. Within an edit we alternate which checker goes first.</p>
<p>Programs alternate integer literals with consumers that refer to the current literal and previous result. Large bodies repeat six conditional expressions. Each of the ten programs receives four targeted renames creating a shadow, renaming its outer and inner binders, then changing the last binding used by the tail. Twelve more choose binders using seed <code>[173, number of pairs]</code> and fresh spellings. There are 160 edit events across the ten workloads, replayed for three strategies and two runs. Positions can repeat. Every run uses chunk level K = 0.</p>
<p>For each indexed edit, the independently scanned rewrite must match the new expression under <code>Exp.fast_equal</code>. A capture attempt is rejected at initialization. After every edit the harness checks all warm DefStatics summaries against the DCG for diagnostic IDs, free names, holes and overlay IDs, plus the root elaboration under syntactic equality. At steps 3 and 11 (zero-based), cold DefStatics also checks the summary fields. These checks are outside the timers. The earlier <a href="https://matthewhammer.org/hazel/reports/102/#validation">shadowing validation</a> covers node types and binder-only rebinding separately.</p>
<p>Each total adds the timed phases of one edit. For the DCG this includes bucket updates, rewriting, route publication, the definition loop, forcing three aggregates and the eager summary pass. For DefStatics it includes the same bucket updates and rewriting, then <code>calc</code> with the previous result. Full mode follows the earlier reference algorithm, including binding-edge comparisons and a scan for changed items. Its gap measures a whole refactor strategy. The narrower route column separates publishing all resolutions from updating only affected ones.</p>
<p>We take a median within each run and then the mean of the two middle values across runs. Session rows sum each actual sequence before combining runs. The measurements include runtime pauses. They exclude parsing, rendering, text-buffer mutation, output verification and process startup. One synthetic program per shape and size and two runs cannot characterize arbitrary editing workloads. Runner CPU models varied across jobs. The embedded records identify the job for each sample and the machine model for each job. Prefer the paired timings and per-run ranges over small rankings.</p>
<p><a href="#top">Back to the top</a> · <a href="../003/">Report 003</a> · <a href="../">All reports</a></p>
</main><script id="measurements" type="application/json">{json.dumps(raw,separators=(',',':'))}</script></body></html>'''

(out/'index.html').write_text(page)
