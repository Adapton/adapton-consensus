"""Generate Report 003 from the validated grids and ninety-edit traces."""
import csv
from itertools import accumulate
from math import inf
from statistics import median
from measurements import here, read_grid, sizes, levels

reports = here.parents[1] / "reports"
out = reports / "003"
out.mkdir(exist_ok=True)
grid = {x:read_grid(x) for x in ("ml","rs","sharing")}
names = {"ml":"OCaml", "rs":"Rust"}
labels = {"trie":"Trie", "shallow":"Shallow trie", "direct":"Direct", "shared":"Shared"}
colors = {"trie":"old", "direct":"teal", "shared":"accent"}
arms = {"ml":["trie","direct"], "rs":["trie","direct","shared"]}
series = {}
with (here / "replay.csv").open() as stream:
    for row in csv.DictReader(stream):
        key = row["lang"], row["variant"], int(row["sweep"])
        trace = series.setdefault(key, [])
        j = (len(trace)-1) % 9
        expected = (["same","new","orig"][j%3], [0,1250,2499][j//3], [1,2,2][j%3]) if trace else ("build",-1,5000)
        assert (row["edit"], int(row["index"]), int(row["checks"])) == expected
        assert int(row["chunks"]) == 1222
        trace.append((int(row["graph_ns"])/1e6, int(row["fresh_ns"])/1e6))
assert len(series) == 15 and all(len(t)==91 for t in series.values())

def traces(lang, v):
    return [series[lang,v,i] for i in (1,2,3)]

def savings(trace):
    return list(accumulate(fresh-graph for graph,fresh in trace))

def first(trace):
    return next((i for i,x in enumerate(savings(trace)) if x>0),inf)

def table(head, rows):
    def row(tag, items):
        return '<tr>'+''.join(f'<{tag}>{x}</{tag}>' for x in items)+'</tr>'
    return '<div class="scroll"><table><thead>'+row('th',head)+'</thead><tbody>'+''.join(row('td',r) for r in rows)+'</tbody></table></div>'

def plot():
    parts = ['<svg viewBox="0 0 920 345" role="img" aria-label="Cumulative savings against fresh checks across 90 measured edits in OCaml and Rust">']
    for i,lang in enumerate(names):
        x = lambda j: 62 + 460*i + 362*j/90
        y = lambda ms: 184-ms*.38
        parts.append(f'<text x="{x(0)}" y="20" style="font-weight:700">{names[lang]} · ms saved</text>')
        for ms in range(-300,301,100):
            color = "muted" if ms==0 else "line"
            parts.append(f'<path d="M{x(0)} {y(ms)}H{x(90)}" stroke="var(--{color})"/><text x="{x(0)-7}" y="{y(ms)+4}" text-anchor="end">{ms}</text>')
        for j in (0,15,30,45,60,75,90):
            parts.append(f'<text x="{x(j)}" y="319" text-anchor="middle">{j}</text>')
        parts.append(f'<text x="{x(45)}" y="340" text-anchor="middle">Edits</text>')
        for z,v in enumerate(arms[lang]):
            vals = list(map(median,zip(*(savings(t) for t in traces(lang,v)))))
            assert min(vals)>-300 and max(vals)<360
            pts = " ".join(f"{x(j):.1f},{y(a):.1f}" for j,a in enumerate(vals))
            color = f'var(--{colors[v]})'
            dash = ["none","8 3","2 3"][z]
            parts.append(f'<path d="M{x(z*30)} 42h28" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/><text x="{x(z*30)+33}" y="46">{labels[v]}</text>')
            parts.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="2.7" stroke-dasharray="{dash}" fill="none"/>')
            for j in range(91):
                parts.append(f'<circle cx="{x(j):.1f}" cy="{y(vals[j]):.1f}" r="3" fill="transparent"><title>{labels[v]} · edit {j} · {vals[j]:.2f} ms saved</title></circle>')
    return ''.join(parts)+'</svg>'

def replay_table():
    rows = []
    for l in arms:
        for v in arms[l]:
            t = traces(l,v)
            cuts = [first(r) for r in t]
            totals = [median(sum(pair[i] for pair in r) for r in t) for i in range(2)]
            rows.append([names[l],labels[v],*cuts,f'<b>{median(cuts)}</b>',*[f'{a:.1f}' for a in totals]])
    return table(["Language","Version","Run 1","Run 2","Run 3","Median edit","Graph ms · 90","Fresh ms · 90"],rows)

def grid_table(l,full=False):
    rows = []
    for b in (0,1):
        for n in (sizes if full else [5000]):
            for k in (levels if full else [2]):
                for v, cells in grid[l].items():
                    build,repair,initial,fresh,edits,wins = cells[b,n,k]
                    rows.append([["Small","Large"][b],f"{n:,}",k,labels[v],f"{build:.2f}",f"{repair*1000:.1f}",
                                 f"{initial:.3f}",f"{fresh*1000:.1f}",f"{wins}/3",f"{edits:,}" if edits!=inf else "—"])
    return table(["Body","Defs","K","Version","Build ms","Repair µs","Initial fresh ms","Fresh µs","Wins","Est. edits"],rows)

def section(l):
    return grid_table(l)+f'<details><summary>All sizes and chunk levels · {len(grid[l])*24} rows</summary>'+grid_table(l,True)+'</details>'

def wins(l):
    ref = next(iter(grid[l].values()))
    rows=[]
    for v,d in list(grid[l].items())[1:]:
        rows.append([labels[v],*[f'{sum(d[x][i]<ref[x][i] for x in d)}/24' for i in (0,1)]])
    return table(['Version','Faster build','Faster repair'],rows)

title = "What does a type checker need to remember?"
head=(reports/'001/index.html').read_text().split('<p class="meta">')[0].replace("When does incremental sorting pay?",title)
repo="https://github.com/Adapton/adapton-consensus"
src=repo+"/blob/main/tools/tc3"
page=f'''{head}
<p class="meta"><a href="{repo}">Adapton consensus</a> · <a href="../">Implementation notes</a> · Report 3 · 16 December 2026</p>
<h1>{title}</h1>
<p class="meta">Incremental type checking in OCaml and Rust · From a context per definition to a type per binding</p>
<aside><p><b>Only two definitions changed. Why build thousands of environments?</b> In the standard’s toy programs, names stay fixed across edits. We used that fact to let a variable read the cell holding its binding’s type. On a program of 5,000 large definitions, the median session crossover fell from 67 to 12 edits in OCaml and from 45 to 16 in Rust. Sharing immutable expressions in Rust brought it to four.</p></aside>
<nav><a href="#sessions">90 edits</a> <a href="#ml">OCaml</a> <a href="#rs">Rust</a> <a href="#share">Sharing</a> <a href="#agreement">Agreement</a> <a href="#method">Method</a></nav>
<h2 id="sessions">1. Follow the whole session</h2>
<p><a href="../002/">Report 002</a> found that quick repairs can take a long time to recover a costly first check. Here we ran the editor loop for 90 edits, repeating the nine operations ten times on the same graph. Every line starts below zero because building the graph costs more than one fresh check. Once it rises above zero the graph has saved time overall.</p>
<figure>{plot()}<figcaption>Figure 1. Cumulative fresh time minus cumulative graph time, including the first check. Each point is the median difference across three measured runs. Both panels use 5,000 definitions, large bodies and K = 2. Hover over a point for the measured difference.</figcaption></figure>
{replay_table()}
<p>The first three columns of results give the first edit with a strict cumulative win in each run. The final two columns give median total costs after 90 edits. The Rust trie crossed as early as edit 31 and as late as edit 80. That spread is a reason to keep the individual runs visible.</p>
<h2 id="ml">2. OCaml · remove the unused context</h2>
<p>We began with the pinned OCaml driver. It builds a persistent hash trie for the context after each definition. The versions share most of their structure. Inserting a binding still copies the path from root to leaf, and a projected lookup reads every node on that path. A program with 5,000 definitions uses depth 12. That means 8,191 initial cells and another 65,000 path cells before counting loop steps or checks.</p>
<p><b>First experiment.</b> Subtract three levels. The empty tree shrinks to 1,023 cells and the insertion paths require 50,000 cells. More names now share a leaf. Across the grid the shallower trie often reduced build cost, but the repairs were faster in only ten configurations.</p>
<p><b>Second experiment.</b> Keep the loop, chunk boundaries, named memoized checks and error cells. Change the value at each step from the entire environment to the type of that step’s binding. In this workload each reference has a unique earlier binder. Its name determines the destination cell without searching a context.</p>
<p>When can a use keep pointing to that cell? <a href="../004/#scope">Report 004</a> follows a rename that preserves the target. <a href="../006/#gap">Report 006</a> shows a shadow that changes the target without changing the type.</p>
<pre><code>let binding x : ty cell =
  cell_at (Loop.value_name (Symbol.text "defs") (Symbol.text ("def-" ^ x)))

let direct_check e =
  incr checks;
  let found = Stdlib.List.map (fun x -&gt; (x, get (binding x))) (vars_of e) in
  check (fun x -&gt; Stdlib.List.assoc_opt x found) e</code></pre>
<p>A reference to <code>a1</code> reads the type cell written by its loop step. Changing <code>a1</code> to a Float makes <code>b1</code> report errors. Its Int result stays the same, so <code>b2</code> need not run again. A changed expression must still be checked even when its result will be unchanged.</p>
{wins("ml")}
<p>Counts compare each version with the trie at the same size, shape and K. The next table fixes K at 2. The final column estimates payback from short traces. The 90-edit table above measures it directly.</p>
{section("ml")}
<h2 id="rs">3. Rust · repeat the change</h2>
<p>The Rust version used the same loop destination names and the same sequence of projected trie reads in the baseline. Direct reads improved both build and repair across all 24 configurations here too. The checks themselves did the same amount of logical work. Every type-preserving edit ran one check. A type change or restoration ran two.</p>
{wins("rs")}
{section("rs")}
<h2 id="share">4. Rust · stop copying expression trees</h2>
<p>The direct Rust version still cloned an owned expression when constructing loop inputs and passing arguments to memoization. With a boxed tree, that recursively copies its children. We repeated the direct version alongside a version that owns the same immutable tree through <code>Rc&lt;Exp&gt;</code>. A replacement supplies a new expression. The memo key retains structural equality.</p>
<pre><code>// Owned input
memo(name, direct_check, e.clone())

// Shared input
memo(name, |arg: &amp;Rc&lt;Exp&gt;| direct_check(arg), Rc::clone(e))</code></pre>
<p>This follow-up has its own direct control. At 5,000 large definitions and K = 2, sharing brought the median build from 50.3 to 21.7 ms and the median repair from 44.1 to 22.2 µs. Small bodies left less copying to remove. The sharing comparison includes the cost of wrapping expressions and changes how the fresh path accesses them.</p>
{wins("sharing")}
{section("sharing")}
<h2 id="agreement">5. What still agrees with v4?</h2>
<p>Both drivers retained their existing history commands. We checked all five experiments against the pinned v4 suite before and after each study. The type-checking fixture originated in v2 and remains part of v4. The performance variants deliberately create different dependency graphs. They do not qualify as new standard histories.</p>
<p>After every timed build and repair we read all type codes and error counts and compared them with the local fresh checker. The runner separately compared every output vector with <a href="{repo}/blob/main/tools/typecheck_ref.py">the Python reference</a>. This includes warm-ups and all 1,365 observations in the long sessions.</p>
<aside><p><b>Scope of the optimization.</b> The generator gives each binder a unique stable name. Edits replace closed expressions and preserve binding order. In a language with shadowing, insertion or renaming, a direct read would need a stable binder identity and a dependency on name resolution. Otherwise a new binding can silently change the meaning of a use. Keep the general trie for those workloads until that dependency is represented and tested.</p></aside>
<h2 id="method">6. How to read the results</h2>
<p>We measured 100, 400, 1,000 and 5,000 definitions with small and large bodies at K = 0, 2 and 4. As in Report 002, each pair contributes a literal and its user. The large body adds six conditional terms. Each run edits the first, middle and last pair, preserving the type, changing it and restoring it. All variants use the same generated input and chunk boundaries. The Core rows in Report 002 use the original trie.</p>
<p>Each grid includes a preliminary pass at 100 definitions and three measured sweeps with rotating variant order. Each case starts in a fresh process. The build timer starts after program generation and includes graph setup and the first demand. Repairs time replacement and demand. Plain checks use native hash maps, visit every definition and collect all results. The older bench commands use association lists. Their timings are excluded. Validation and printing happen outside the timers and can affect caches and garbage collection.</p>
<p>For each sweep, take the median of the nine repair times and separately of the nine fresh times. Each table entry is the median across sweeps. Wins count sweeps in which repair was faster than a fresh check. The estimated crossover is the first integer e with build + e × repair below initial fresh + e × fresh. A dash means the median rates predict no recovery. Near ties are unstable. The longer sessions use measured sums instead.</p>
<p>Linux, Xeon Platinum 8573C, OCaml 5.3.0 native and Rust 1.100.1 release. The host was shared. Read differences within a language. These measurements do not estimate memory savings or performance on Hazel programs.</p>
<p><a href="{repo}/tree/main/tools/tc3">Reproduction instructions</a> · <a href="{src}/ml.csv">OCaml</a> · <a href="{src}/rs.csv">Rust</a> · <a href="{src}/sharing.csv">Sharing control</a> · <a href="{src}/replay.csv">90-edit traces</a></p>
<p><a href="#top">Back to top ↑</a> · <a href="../002/">Report 2</a> · <a href="../">All reports</a></p></main></body></html>'''
(out / 'index.html').write_text(page+'\n')
