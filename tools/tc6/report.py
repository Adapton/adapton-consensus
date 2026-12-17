"""Build Report 006 with Python 3.12, using only the checked-in log extracts."""
from measure import P, groups, shapes, sizes, trials, samples, ms, pick, check, median, machines
import json
import sys
sys.path.insert(0,str(P.parent))
import dcg_figures as drawings
check()
out=P.parents[1]/'reports'/'006'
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
    svg.append('<rect x="132" y="3" width="14" height="14" fill="#11847f"/><text x="154" y="15" style="font-size:15px">Sparse DCG</text><rect x="328" y="3" width="14" height="14" fill="#ca7529"/><text x="350" y="15" style="font-size:15px">DefStatics</text><text x="754" y="15" text-anchor="end">DS / sparse</text></svg>')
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
title='Keeping the traversal tree across scope changes'
subtitle='Sparse positions, retained summaries and the cost of editing a let chain'
css=(out.parent/'004/index.html').read_text().split('<style>')[1].split('</style>')[0]
data=dict(samples=samples,machines=machines)
timed=[r for r in samples if r['size']>24]
stress=[r for r in samples if r['size']==24]
source='https://github.com/Adapton/adapton-consensus/tree/main/tools/tc6'
hazel='https://github.com/hazelgrove/hazel'
import runpy
prior=runpy.run_path(str(P.parent/'tc5'/'measure.py'))
prior['check']()
def signature(r):
    return tuple(r[k] for k in ('trial','body','size','step','kind','structural','puts','touched'))
assert sorted(map(signature,samples))==sorted(map(signature,prior['samples']))
old=prior['ms']
def comparison(s,n):
    a=old(s,n,'total',True)
    b=ms(s,n,'total',True)
    return [s,f'{n:,}',f(a),f(b),ratio(a,b),f(old(s,n,'layout',True)),f(ms(s,n,'layout',True)),f(old(s,n,'graph')),f(ms(s,n,'graph'))]
def deletion(s):
    def d(fn,k): return f(fn(s,5000,k,'drop'))
    return f'<b>{s.capitalize()} bodies.</b> The deletion took {d(old,"total")} ms with a rebuilt tree and {d(ms,"total")} ms with reserved positions. Warm DefStatics took {d(ms,"baseline")} ms in the new run.'
def winner(w):
    return sum(ms(s,n,'total',w)<old(s,n,'total',w) for s in shapes for n in sizes)
def sessions():
    return sum(a<b for s in shapes for n in sizes for a,b in [tuple(map(median,zip(*(cost(s,n,t) for t in trials))))])
def render():
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Adapton consensus</title>
<style>{css}
#detail{{min-height:4em;margin:8px 0}}#step{{accent-color:var(--teal)}}#operation{{max-width:100%}}
</style></head><body><main id="top">
<p class="meta"><a href="https://github.com/Adapton/adapton-consensus">Adapton consensus</a> · <a href="../">Implementation notes</a> · Report 006 · 16 December 2026</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
<aside><p><b>Can we delete a declaration without rebuilding the checker’s traversal tree?</b> We gave each definition a spare position beside it and kept three reduction trees alive across edits. At 5,000 definitions, the median structural edit for a small body went from {f(old('small',5000,'total',True))} ms in <a href="../005/">Report 005</a> to {f(ms('small',5000,'total',True))} ms here. Warm DefStatics took {f(ms('small',5000,'baseline',True))} ms on the same inputs in this run. Structural edits improved at every measured size relative to the previous run, while fixed-order edits usually took longer.</p></aside>
<nav><a href="#results">Timings</a><a href="#tree">Design</a><a href="#cost">Rebuild costs</a><a href="#session">Sessions</a><a href="#limitations">Limitations</a><a href="#method">Validation</a></nav>
<h2 id="gap">Why leave a gap?</h2>
<p>Start with <code>let x = 1 in let y = x in y</code>. Reserve two positions per definition and use only the even ones. Insert <code>let x = 2</code> just before <code>y</code>. The new binding fills slot 1. The check of <code>y</code> stays at slot 2, but its read must switch to the nearer <code>x</code>.</p>
{drawings.gap('intro6')}
<p>Here “sparse” describes occupancy. Even an empty position has a place in the demanded computation graph (DCG). It passes the environment along and contributes no diagnostics. We chose 50% initial occupancy for this experiment. The <a href="../007/">next report</a> explores what to do when a gap fills up.</p>
<h2 id="results">1. What changes when the tree stays in place?</h2>
<p>In Report 005, a per-name history found the readers of a deleted binding. Even when only one reader needed a new target, we reconstructed the full loop, its reductions and the overlay of editor information. Here the same histories drive a loop whose positions survive insertions, deletions and moves. We replayed the same edits and ran warm DefStatics alongside it.</p>
<figure>{overview()}<figcaption>Figure 1. Elapsed milliseconds per edit at 5,000 definitions, including reconstruction of the shared syntax. Each pair has its own scale starting at zero. Ratios above one favor the sparse traversal.</figcaption></figure>
<p>Across the ten combinations of size and body, sparse traversal finished sooner than DefStatics in {rates(True)} structural comparisons and {rates(False)} fixed-order comparisons. Each trial includes seven structural edits and twenty fixed-order edits. A fixed order can still hide substantial work when a renamed binder leaves many uses unresolved.</p>
{table('Body|Defs|Fixed · DCG|Fixed · DS|DS/DCG|Structural · DCG|Structural · DS|DS/DCG',[bysize(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 1. Elapsed milliseconds for identical edits. DS is warm DefStatics. Each trial supplies a median of paired phase sums. The two trial medians receive equal weight. The ratios divide the displayed costs before rounding. These distributions contain different edits, so a ratio compares two implementations within an edit class.</p>
<p>For small bodies the first sampled structural win over DefStatics occurs at 400 definitions. At 100 definitions, the sparse traversal takes {f(ms("small",100,"total",True))} ms and DefStatics takes {f(ms("small",100,"baseline",True))} ms. These are sampled sizes. The measurements do not locate an exact crossover.</p>
<h2 id="tree">2. Leave room for a shadow</h2>
{drawings.tree('sparse6')}
<p>Consider <code>let x = 1 in let y = x in let z = y in z</code>. Insert <code>let x = 1.5</code> just before <code>y</code>. The read of <code>x</code> in <code>y</code> changes target. The read of <code>y</code> in <code>z</code> still resolves to the same binder, but its type can change through the demanded computation graph (DCG).</p>
{table('Operation|Slot 0|Slot 1|Slot 2|Slot 3|Slot 4|Target in y',[['Initial','x = 1','·','y = x','·','z = y','0'],['Insert','x = 1','<b>x = 1.5</b>','y = x','·','z = y','1'],['Move','x = 1','·','y = x','<b>x = 1.5</b>','z = y','0'],['Delete','x = 1','·','y = x','·','z = y','0']])}
<p class="legend">Illustration. Dots mark vacant positions. Moving the shadow past y restores its old lookup. The example shows the order of the leaves, independent of tree shape.</p>
<p><b>Separate position from identity.</b> The loop and the reductions for errors, warnings and names each have 2N positions for N initial definitions. At setup only even positions are occupied. A vacant step forwards the accumulator and contributes the empty value to every reduction. Filling a gap replaces one loop input. A move replaces two. The analysis memo travels with the binder, while the three output cells belong to the position.</p>
<p><b>Repair the boundary.</b> We unregister displaced binders before registering replacements, so a swap cannot erase a newly installed mapping. We discard the vacated summary and its overlay keys. The next live item may have a new parent, so the dirty range extends through it. After demanding the loop and reductions, the checker walks backward from the furthest dirty item, skips gaps and recomputes summaries toward the root. An unaffected suffix retains its summaries and overlay entries.</p>
<p><b>What remains linear?</b> The backward pass can still reach every definition. Rebuilding the syntax also walks the grid. This is a bounded way to splice the logical sequence. Once the desired gap is full, a general editor would need to make space or rebalance a subtree. See <a href="#limitations">Limitations</a> for the scope, memory and ordering problems this leaves open.</p>
<p><a href="../008/#growth">Report 008</a> isolates that backward walk. At 1,024 definitions, changing the last integer needed one analysis and 22 range joins for root diagnostics, then 1,024 summaries for the complete result.</p>
<h2 id="cost">3. Where did the rebuild time go?</h2>
{drawings.loop('step6')}
<p>In step 12 the editor removes a literal binding near the middle of the program. One reader loses its target. {deletion('small')} {deletion('large')}</p>
{table('Body|Defs|005 total|006 total|005 / 006|005 layout|006 patch|005 graph setup|006 graph setup',[comparison(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 2. Structural edits in milliseconds. Each total includes syntax, history maintenance and the graph. The two setup columns are one-time costs excluded from the edit totals. The graph setup includes the initial summaries.</p>
<p>Report 005 charged layout for remapping, loop construction, reduction setup and restoring the overlay. Report 006 charges patch time for clearing displaced entries, finding successors, registering binders and replacing loop inputs. Demanding reductions and updating overlay entries during the backward pass are included in total time. The patch column alone cannot measure the savings.</p>
<p><b>The cost of spare positions.</b> At 5,000 small definitions the initial graph took {f(ms("small",5000,"graph"))} ms to build, up from {f(old("small",5000,"graph"))} ms. The median fixed-order edit also rose from {f(old("small",5000,"total",False))} to {f(ms("small",5000,"total",False))} ms. Maintaining twice as many positions and removing old overlay keys both add work. A controlled experiment would need to vary each separately to attribute the slowdown.</p>
<p>Structural medians fell in {winner(True)} of ten cases relative to Report 005. Only {winner(False)} fixed-order median fell. The two reports ran on separate CI workers. We matched operation labels, steps, read visits and route writes across both datasets. Worker variation, allocation and garbage collection can still affect the comparison. The paired DefStatics runs in Table 1 give the closer control.</p>
{(P/'edits.html').read_text()}
<details><summary>Inspect the phase medians for all ten programs</summary>
{table('Body|Defs|Order|Syntax|History|Patch*|DCG incl. patch|DS|Audit scan',[phases(s,n,w) for s in shapes for n in sizes for w in [False,True]])}
<p>Milliseconds. Patch is part of DCG time. The independent audit runs outside both timers. Medians of phases need not sum to the median total.</p></details>
<h2 id="session">4. Does the first check pay for itself?</h2>
<p>We charge for creating the index, allocating the spare positions, running the first check and replaying the entire sequence. DefStatics pays for its own first check and the same 27 edits. Each receives the shared syntax charge once per edit. Sparse traversal finished sooner in {sessions()} of ten comparisons of median session totals.</p>
{table('Body|Defs|Index build|Graph build|DS build|DCG session|DS session|DS/DCG trial 1|DS/DCG trial 2',[session(s,n) for s in shapes for n in sizes])}
<p class="legend">Table 3. Milliseconds for setup and complete sessions. Each ratio uses one trial. The input generator and initial flattening into the grid are excluded from both paths.</p>
<p>For small bodies, the per-edit advantage at 400 definitions is too small to recover the initial cost over this sequence. At 1,000 definitions both trials still favor DefStatics for the full session. At 2,000 both favor sparse traversal. At 5,000 the sparse graph itself costs less to build than the initial DefStatics check in both trials, so the session advantage also reflects first-check performance.</p>
<h3>Next experiment</h3>
<p>Try small chunks with local spare capacity. Concentrate insertions in a single gap until a chunk must split, then measure the first split, repeated splits and peak live memory alongside uniform edits. Keep a dense rebuild as the fallback and charge for every moved history entry. For edits near the tail, count summaries recomputed during the backward walk to separate that cost from tree maintenance.</p>
<p><b>What we tried.</b> <a href="../007/#insert">Report 007</a> lets you step through splits and repeated insertions at five capacities. Its <a href="../007/#memory">memory table</a> gives setup heap change, peak process memory and position moves. Peak live graph memory, a dense fallback and the cost per moved history entry remain open. <a href="../008/#growth">Report 008</a> counts the backward work after tail edits.</p>
<h2 id="limitations">5. Limitations</h2>
<p>The experiment gives every definition a single name in one nonrecursive chain. It tests shadowing, missing names, replacements, deletions and moves where space is available. The following example takes that design beyond the measured workload. It illustrates three separate problems an editor must solve.</p>
<pre><code>let x = 1 in                    /* A */
let y = (let x = 1.5 in x) in  /* Y, with inner binder B */
let z = x in                    /* Z */
z</code></pre>
<h3 id="scoped-histories">Which x is visible?</h3>
<p>Read from left to right. The last declaration of <code>x</code> before the use in <code>z</code> is B. A single ordered list of writes would therefore give <code>z</code> type Float. But B stops being visible at the closing parenthesis. The correct answers are Float for <code>y</code> and Int for <code>z</code>.</p>
{drawings.scope_limits('limits6scope')}
<p>One possible extension gives each lexical region its own <a href="../005/#history">per-name history</a>. Look for a preceding binding in the current region. If none exists, continue in the parent at the point where the child was entered. A lookup that falls through must also remember the absence of a local binding, so inserting one can redirect the read. Moving a subtree can change that parent lookup even if the subtree’s text stays identical.</p>
<p><b>Test the boundary.</b> Replace B’s value with <code>2</code>. Both results now have type Int, but the two uses must still point to different declarations. Delete B’s binding while keeping its body and the inner use must switch to A. Check the targets as well as the diagnostics. Recursive groups, imports and patterns that bind several names need additional visibility rules.</p>
<h3 id="reclamation">What can disappear when a use is deleted?</h3>
<p>Return to the original program and change <code>(let x = 1.5 in x)</code> to <code>(let x = 1.5 in 0)</code>. The inner binding survives. The read disappears. A route is the named cell that tells a particular expression which binding its read of <code>x</code> selected.</p>
{drawings.scope_limits('limits6retire',True)}
<p>Removing the reader from the ordered index stops future updates to that reader. It does not establish that the cell can be freed. A cached computation may still refer to it until repair replaces its old dependencies. An editor that retains old graphs for undo may need it longer. Conversely, an unresolved <em>live</em> read still needs a route so a later insertion can satisfy it.</p>
<p><b>Test the lifetime.</b> Repeatedly insert and remove fresh uses, repair the graph and expire old undo snapshots. Count indexed reads, reachable route cells and retained bytes separately. With the live program and undo window held fixed, look for growth across cycles. The <a href="../007/#memory">process memory measurements in Report 007</a> cannot establish this property.</p>
<h3 id="order">Where does the next insertion go?</h3>
<p>Keep just the outer positions A, Y and Z in view. Insert <code>let t = x</code> immediately before Y. Then insert <code>let u = t</code> between T and Y. Putting U in the next empty slot would move it past Y. That would change which declarations Y could see.</p>
{drawings.full_gap('limits6gap')}
<p>A repair can redistribute nearby entries or split a chunk. Preserve each binding’s identity while updating the order used for predecessor searches, position summaries and the boundary of the backward walk. Reusing an old slot number as the binder ID would make a move look like a change of declaration.</p>
<p><b>Test the cost.</b> <a href="../007/#insert">Report 007</a> concentrates insertions at one rank and compares local chunk splits with rebuilding a sparse grid. Its cuts depend on edit history. Whether cuts based on stable symbol levels, as in MergeSort, improve reuse remains open. Even a cheap split can leave a long <a href="../008/#growth">backward pass</a> if the editor requests every summary.</p>
<h2 id="method">6. Validation and reproduction</h2>
<p><b>Programs.</b> We start from <a href="../004/">Report 004</a>’s generated literal and consumer pairs. Every eighth consumer reads <code>a0</code> in place of its own literal. Small bodies add two values. Large bodies combine six conditionals. The first five steps insert a float shadow, move it, insert an integer shadow and remove both. Then come unbinding, recovery, capture, release, a use redirected to a missing name and back, deleting and restoring a literal, and breaking and restoring the tail reference. Six seeded choices of literal binding are each renamed to <code>a0</code> and undone. Labels in the plot are one-based. Raw step numbers start at zero.</p>
<p><b>Timing.</b> The {len(timed)} timed edits comprise two trials per shape and size. Each trial uses seed <code>[97, trial, number of pairs]</code>. The order of the two checkers alternates at each step and flips across trials. Both run in one Node process per input with Hazel’s js_of_ocaml test build, K = 0, no coverage instrumentation. Timed syntax rebuilding reconstructs the let spine from a supplied patch. Generating the patch, parsing, rendering, printing and checking the answer are excluded. DefStatics receives its previous result. The DCG total includes the index, loop, root reductions and eager per-item summaries. Two trials do not establish a stable ordering for close timings.</p>
<p><b>Validation.</b> After every change a separate scan builds an environment in lexical order and checks the route of each distinct spelling read by each active item, including the tail. We compare each summary’s error IDs, warning and unused IDs, free names, hole flag and overlay IDs. The root elaboration uses syntactic <code>Exp.fast_equal</code>. Cold DefStatics supplies the reference at 100 and 400 definitions and at steps 8 and 20 for larger inputs. Otherwise warm DefStatics supplies it, with a cold fallback on disagreement. The cold checkpoints compare warm summary fields too. Across the timed trials, {sum(r["cold"] for r in timed)} of {len(timed)} edits have scheduled cold checks. This is not a comparison of every node annotation, dependency edge or overlay value.</p>
<p>The separate 24-definition stress tests start with the same 27 steps, then retain 120 additional seeded edits per sequence, mixing insertions, deletions, swaps, use changes and declaration changes without a reset. All {len(stress)} stress steps use a cold reference. Timing tables exclude these small correctness tests.</p>
<p>We checked the number of active summaries against DefStatics on every step. The stress sequences also compare the complete set of keys in the retained overlay with the union of the fresh summaries’ keys. We tested the first 147-step sequence separately before adding that last check and running the full matrix. Only the latter run contributes measurements.</p>
<p><a href="{source}">Raw records and reproduction instructions</a> · <a href="{hazel}/actions/runs/49959740793">Final matrix</a> · <a href="{hazel}/blob/46b8ce2738c3ee8d268252f95dd44352013855af/test/Test_StaticsAdapton.re">Hazel experiment</a> · <a href="../005/">Report 005</a> · <a href="#top">Back to top</a></p>
</main><script id="data" type="application/json">{json.dumps(data,separators=(',',':'))}</script></body></html>'''
(out/'index.html').write_text(render())
