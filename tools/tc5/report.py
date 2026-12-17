"""Build Report 005 with Python 3.12, using only the checked-in log extracts."""
from measure import P, groups, shapes, sizes, trials, samples, ms, pick, check, median, machines
import json
import sys
sys.path.insert(0,str(P.parent))
import dcg_figures as drawings
check()
out=P.parents[1]/'reports'/'005'
def f(x):
    return f'{x:,.3f}' if x<1 else f'{x:,.2f}'
def ratio(a,b):return f'{a/b:.2f}×'
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def pair(s,n,w):return ms(s,n,'total',w),ms(s,n,'baseline',w)
def overview():
    svg=['<svg viewBox="0 0 760 335" role="img" aria-label="Timing for edits that preserve order and structural edits in 5,000 definitions">']
    for i,(s,w) in enumerate((s,w) for w in (False,True) for s in shapes):
        y=47+71*i
        a,b=pair(s,5000,w)
        svg.append(f'<text x="4" y="{y+10}" style="font-weight:700;font-size:16px">{s.capitalize()} bodies</text><text x="4" y="{y+31}" style="font-size:15px">{"Structural" if w else "Fixed order"}</text>')
        for j,(v,c) in enumerate(zip([a,b],['#11847f','#ca7529'])):
            width=v/max(a,b)*395
            z=y-5+24*j
            svg.append(f'<rect x="132" y="{z}" width="{width:.3f}" height="17" rx="3" fill="{c}"/><text x="{140+width}" y="{z+14}" style="font-size:15px">{f(v)} ms</text>')
        svg.append(f'<text x="754" y="{y+18}" text-anchor="end" style="font-size:18px;font-weight:bold">{ratio(b,a)}</text>')
    svg.append('<rect x="132" y="3" width="14" height="14" fill="#11847f"/><text x="154" y="15" style="font-size:15px">Histories + DCG</text><rect x="328" y="3" width="14" height="14" fill="#ca7529"/><text x="350" y="15" style="font-size:15px">DefStatics</text><text x="754" y="15" text-anchor="end">DS / histories</text></svg>')
    return ''.join(svg)
def bysize(s,n):
    row=[s,f'{n:,}']
    for w in (False,True):
        a,b=pair(s,n,w)
        row += [f(a),f(b),ratio(b,a)]
    return row
def phases(s,n,w):
    return [s,f'{n:,}', 'Structural' if w else 'Fixed',*[f(ms(s,n,k,w)) for k in ['syntax','index','layout','direct','ds','scan']]]
def cost(s,n,t):
    g=pick(s,n,t)
    return g[0]['setup']+g[0]['graph']+sum(r['total'] for r in g),g[0]['base']+sum(r['baseline'] for r in g)
def session(s,n):
    pairs=[cost(s,n,t) for t in trials]
    return [s,f'{n:,}',*[f(ms(s,n,k)) for k in ('setup','graph','base')],*[f(median(v)) for v in zip(*pairs)],*[ratio(b,a) for a,b in pairs]]
def step(s,j):
    rows=[pick(s,5000,t)[j] for t in trials]
    return [s,j+1,rows[0]['kind'],*[f(median(r[k] for r in rows)) for k in ('touched','puts','checked','index','layout','total','baseline')]]
def rates(w):
    return sum(pair(s,n,w)[0]<pair(s,n,w)[1] for n in sizes for s in shapes)
def mean_part(s,k,w):
    return median(median(100*r[k]/r['total'] for r in pick(s,5000,t,w)) for t in trials)
def title_row(s):
    a,b=pair(s,5000,False)
    c,d=pair(s,5000,True)
    return f'<b>{s.capitalize()} bodies.</b> At 5,000 definitions, fixed-order edits took {f(a)} ms with histories and {f(b)} ms with DefStatics. Structural edits took {f(c)} and {f(d)} ms respectively.'
title='When a use changes its binding'
subtitle='Per-name operation histories for scope-changing edits in Hazel'
css=(out.parent/'004/index.html').read_text().split('<style>')[1].split('</style>')[0]
data=dict(samples=samples,machines=machines)
timed=[r for r in samples if r['size']>24]
stress=[r for r in samples if r['size']==24]
source='https://github.com/Adapton/adapton-consensus/tree/main/tools/tc5'
hazel='https://github.com/hazelgrove/hazel'
def render():
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Adapton consensus</title>
<style>{css}
.history{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);align-items:center;gap:18px}}.history pre{{border:none;padding:0}}.history td,.history th{{padding:5px}}
#detail{{min-height:4em;margin:8px 0}}#step{{accent-color:var(--teal)}}#operation{{max-width:100%}}
@media(max-width:760px){{.history{{grid-template-columns:minmax(0,1fr)}}}}
</style></head><body><main id="top">
<p class="meta"><a href="https://github.com/Adapton/adapton-consensus">Adapton consensus</a> · <a href="../">Implementation notes</a> · Report 005 · 16 December 2026</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
<aside><p><b>Can a checker keep its cached work when an unedited variable starts referring to a different declaration?</b> We gave each spelling its own ordered history of reads and writes, then compared Adapton with the modular editor’s DefStatics. The answer depends on whether the edit also changes the sequence of items.</p></aside>
<nav><a href="#results">Results</a><a href="#history">Try a shadow</a><a href="#failure">A failed swap</a><a href="#time">Costs</a><a href="#session">Sessions</a><a href="#method">Checks and data</a></nav>
<h2 id="results">1. Two kinds of scope change</h2>
<p><a href="../004/">Report 004</a> renamed a declaration and every occurrence together. Each use kept its original target. Here an editor can remove a declaration, insert a shadow, move it across existing uses, change only a binder, or introduce an unresolved reference. An occurrence can switch targets even when its spelling and type stay identical. An editor that uses the wrong target may still show the right type today and then miss tomorrow’s change to that target.</p>
<figure>{overview()}<figcaption>Figure 1. Median milliseconds per edit including the shared syntax reconstruction. The bars in a pair use a common zero and scale. Scales vary by pair. A ratio above one favors histories with the demanded computation graph (DCG).</figcaption></figure>
<div class="split"><p>{title_row('small')}</p><p>{title_row('large')}</p></div>
<p>Histories finished sooner in {rates(False)} of ten comparisons with a fixed item order, and {rates(True)} of ten for structural changes. Each size has 20 fixed-order edits and seven structural edits per trial. The former include changes that redirect many reads. The latter insert, delete or move a definition. Both paths produce all item summaries and the elaborated program.</p>
{table('Body|Defs|Fixed · DCG|Fixed · DS|DS/DCG|Structural · DCG|Structural · DS|DS/DCG',[bysize(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 1. Elapsed milliseconds for identical edits. DS is warm DefStatics. Each trial supplies a median of paired phase sums. The two trial medians receive equal weight. The ratios divide the displayed costs before rounding. These distributions contain different edits, so a ratio compares two implementations within an edit class.</p>
<h2 id="history">2. Follow one spelling</h2>
{drawings.lookup('shadow5')}
<p>The useful idea from <a href="https://www.cs.cmu.edu/~guyb/papers/ABLT10.pdf">Acar, Blelloch, Ley-Wild, Tangwongsan and Türkoğlu’s <cite>Traceable Data Types for Self-Adjusting Computation</cite></a> (§3.2, PLDI 2010) is to give each dictionary key a history of its own. Here lexical order plays the role of time. A declaration writes a stable binder ID. A lookup reads the latest preceding write or an explicit absent value. Recording an unsuccessful lookup lets a later insertion repair it.</p>
{(P/'history.html').read_text()}
<p>Two balanced maps per spelling index the writes and the reading items. One item that uses a name repeatedly needs only one resolution cell for that name. A change to a write at position <code>i</code> can affect readers after it through the next write at <code>k</code>, including the right-hand side at <code>k</code>. For these nonrecursive lets the new binding takes effect only after its own right-hand side.</p>
<pre><code>remove obsolete reads and writes
install the new writes
for each affected read in (i, k]:
    target = last write strictly before the read, or absent
    if target changed: publish its new identity
install new reads with their current targets
demand the graph once for the entire batch</code></pre>
<p>Removing a shadow can reveal an older declaration. Installing a new one can capture previously unresolved uses. A move can visit the same reader twice, so the visit counter is not a count of distinct occurrences. Changed definitions reinstall their reads even if the selected identity stayed the same. A cell write can match and leave the graph clean. An item analysis reads its resolution first and, when present, the chosen binding’s context entry second.</p>
<p>The index avoids a traversal of unrelated spellings. With <i>w</i> writes and <i>r</i> reading items for one name, locating an interval uses logarithmic tree operations. Each visited reader pays a predecessor lookup in the writes. A name used everywhere may still redirect a linear number of edges. This implementation also rescans the locally edited right-hand sides.</p>
'''
def report_tail():
    return f'''
<h2 id="failure">3. The swap that broke the experiment</h2>
<p>The first attempt used a declaration’s ID to name both its analysis and its place in the traversal tree. A swap preserved the length of the array, so the harness treated it as two replacements at the old indices. In the <a href="{hazel}/actions/runs/49950455773/job/153960752306">first large stress test</a>, the first exchange disagreed with a fresh check. Later, the engine reported a traversal node forcing itself.</p>
<p>The fix separates three identities. A <b>binder ID</b> travels with the declaration. A <b>traversal position</b> determines order and names the loop and reduction nodes. A <b>read</b> belongs to an expression and a spelling. A swap changes which binder occupies a position and therefore requires the structural path. The benchmark uses gapped integer positions so existing labels survive the insertions it issues.</p>
<p>We found a second problem in the random test generator. Suppose A and B exchange places, B is deleted and the editor restores the original occupant of that position. Now two live declarations can have A’s identity. We changed the generator to save the actual deleted row and checked uniqueness before repairing each stress edit. The timing stream never exchanges the rows in that pool. In the corrected stress runs, the extra 480 operations included 80 exchanges, 96 deletions, 96 restorations, 112 use edits and 96 binder edits.</p>
<h2 id="time">4. Finding a reader and rebuilding the loop are different costs</h2>
<p>After the index publishes changed targets, a fixed-order edit replaces the affected loop inputs. Adapton repairs the demanded graph, including definitions whose text did not change. An insertion, deletion or move also requires the prototype to recreate the loop topology and reductions, remap cached item and summary arrays by binder ID, and restore the overlay for the retained suffix. It reuses named analysis results. Rebuilding the containers still visits the chain.</p>
{(P/'edits.html').read_text()}
<h3>One reader, two possible prices</h3>
<p>At 5,000 small definitions, step 12 deletes a literal binding near the middle. Across the two trials the history work took {f(ms('small',5000,'index','drop'))} ms. The measured layout work took {f(ms('small',5000,'layout','drop'))} ms. Step 6 instead removed the name of the first binding without deleting its slot. It visited {ms('small',5000,'touched','unbind'):g} readers and paid no layout charge. The one-reader deletion cost {f(ms('small',5000,'total','drop'))} ms overall, versus {f(ms('small',5000,'total','unbind'))} ms to make those reads unbound. DefStatics took {f(ms('small',5000,'baseline','drop'))} and {f(ms('small',5000,'baseline','unbind'))} ms respectively. The relative order reverses because the two checkers pay for different work.</p>
{table('Body|Edit|Operation|Visits|Writes|Analyses|Index ms|Layout ms|Total DCG|Total DS',[step(s,j) for s in shapes for j in (0,1,2,5,7,9,11,13)])}
<p class="legend">Table 2. Selected scripted edits, averaged over two trials at 5,000 definitions. Visits count reads processed, writes include matching cell writes, and analyses count definition checks excluding the tail. The sameType insertion introduces an integer binding with a distinct identity. On the move the old and new intervals can overlap. Retarget changes just a right-hand side. Tail changes the name used by the final expression.</p>
<details><summary>Phase costs at every size</summary>
{table('Body|Defs|Order|Syntax|History|Layout*|DCG incl. layout|DS|Audit scan',[phases(s,n,w) for s in shapes for n in sizes for w in [False,True]])}
<p>Milliseconds. The history phase includes updating both maps and publishing resolutions. Layout is a <b>subset</b> of graph time. It covers the loop construction and remapping plus the aggregate setup and overlay restoration. It excludes the loop demand and final eager summary pass. The audit scan independently resolves and checks all active routes outside the clock. It does more than a pure lookup pass. Phase medians need not sum to a median total.</p></details>
<p>At the largest size, the median layout fraction of a structural edit was {mean_part('small','layout',True):.1f}% for small bodies and {mean_part('large','layout',True):.1f}% for large bodies. The history index itself accounted for {mean_part('small','index',True):.1f}% and {mean_part('large','index',True):.1f}% respectively. An index improvement alone cannot remove the fixed cost of rebuilding the loop.</p>
<h2 id="session">5. What happens over a whole session?</h2>
<p>Here each checker pays once for its own setup, then for all 27 changes in order. Each path is charged the same syntax reconstruction. The initial program generator and flattening into the test grid are shared and excluded. Unlike the per-edit medians, these totals include every long pause.</p>
{table('Body|Defs|Index build|Graph build|DS build|DCG session|DS session|DS/DCG trial 1|DS/DCG trial 2',[session(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 3. Milliseconds including the initial check. Graph setup excludes the separate index build shown at left. Ratios compare complete sessions within the same process. The large-program first check can drive the whole-session result even where individual structural edits favor DefStatics.</p>
<h3>What to optimize next</h3>
<p>Keep the per-name histories for changes in resolution. The next experiment should splice the affected part of the order tree, retain summaries by stable identity and update the overlay only where parent or child links changed. Charge for label maintenance when a gap fills. Compare that version to this one on the same patches, including the single-reader deletion. A second question is whether the editor can demand diagnostics before it needs every enclosing elaboration.</p>
<p><a href="../006/#cost">Report 006</a> repeats these edits with spare positions and retained summaries. <a href="../007/#insert">Report 007</a> fills a gap repeatedly. <a href="../008/#growth">Report 008</a> times root diagnostics separately from producing all elaborations.</p>
<h2 id="method">6. Validation, limits and reproduction</h2>
<p><b>Scope.</b> The implementation accepts batches of replacements, insertions, deletions and moves at available positions in a nonrecursive let chain. Each binding is a single variable. The experiment includes missing names, shadowing and use changes. It does not cover arbitrary Hazel syntax, recursive groups, nested lexical regions, imports, or pattern destructuring. A real editor would need scoped histories, reclamation of unused routes and an order-maintenance strategy beyond the reserved gaps.</p>
<p><b>Programs.</b> We start from <a href="../004/">Report 004</a>’s generated literal and consumer pairs. Every eighth consumer reads <code>a0</code> in place of its own literal. Small bodies add two values. Large bodies combine six conditionals. The first five steps insert a float shadow, move it, insert an integer shadow and remove both. Then come unbinding, recovery, capture, release, a use redirected to a missing name and back, deleting and restoring a literal, and breaking and restoring the tail reference. Six seeded choices of literal binding are each renamed to <code>a0</code> and undone. Labels in the plot are one-based. Raw step numbers start at zero.</p>
<p><b>Timing.</b> The {len(timed)} timed edits comprise two trials per shape and size. Each trial uses seed <code>[97, trial, number of pairs]</code>. The order of the two checkers alternates at each step and flips across trials. Both run in one Node process per input with Hazel’s js_of_ocaml test build, K = 0, no coverage instrumentation. Timed syntax rebuilding reconstructs the let spine from a supplied patch. Generating the patch, parsing, rendering, printing and checking the answer are excluded. DefStatics receives its previous result. The DCG total includes the index, loop, root reductions and eager per-item summaries. Two trials do not establish a stable ordering for close timings.</p>
<p><b>Validation.</b> After every change a separate scan builds an environment in lexical order and checks the route of each distinct spelling read by each active item, including the tail. We compare each summary’s error IDs, warning and unused IDs, free names, hole flag and overlay IDs. The root elaboration uses syntactic <code>Exp.fast_equal</code>. Cold DefStatics supplies the reference at 100 and 400 definitions and at steps 8 and 20 for larger inputs. Otherwise warm DefStatics supplies it, with a cold fallback on disagreement. The cold checkpoints compare warm summary fields too. Across the timed trials, {sum(r["cold"] for r in timed)} of {len(timed)} edits have scheduled cold checks. This is not a comparison of every node annotation, dependency edge or overlay value.</p>
<p>The separate 24-definition stress tests start with the same 27 steps, then retain 120 additional seeded edits per sequence, mixing insertions, deletions, swaps, use changes and declaration changes without a reset. All {len(stress)} stress steps use a cold reference. Timing tables exclude these small correctness tests.</p>
<p><b>Source.</b> <a href="{source}">Raw observations, code and reproduction commands</a> · <a href="{hazel}/actions/runs/49951908505">Timing and stress jobs</a> · <a href="{hazel}/blob/32c1fb02788a9942cf746d19a30ed615dee03891/test/Test_StaticsAdapton.re">Harness at 32c1fb0278</a>. The entire matrix was rerun after correcting the generator. Earlier runs are excluded. A job in development stopped during console output, so the final workflow writes to a file and verifies the expected number of successful records before archiving each sample. The page embeds all accepted samples and machine models in <code>script#data</code>. This study changes no consensus history or version.</p>
<p><a href="#top">Back to the top</a> · <a href="../004/">Report 004</a> · <a href="../">Implementation notes</a></p>
</main><script id="data" type="application/json">{json.dumps(data,separators=(',',':'))}</script></body></html>'''
(out/'index.html').write_text(render()+report_tail())
