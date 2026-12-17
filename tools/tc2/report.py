"""Generate the standalone page with the original nine ports and Core comparison rows."""
from analyze import here, ports, sizes, levels, analyze, inf
import json, math, csv
from statistics import median

reports = here.parents[1] / "reports"
data = {l:analyze(here/"raw"/(l+".csv")) for l in ports}
# Keep the original cohort and its prose totals separate from comparison rows.
import sys
sys.path.insert(0, str(here.parent / "tc3"))
from measurements import read_grid
core = {"ml": "OCaml · Core", "rs": "Rust · Core"}
display = {**ports, **core}
for lang in core:
    data[lang] = read_grid(lang)["trie"]

def fmt(x):
    return "—" if x==inf else f"{x:,}"
def ms(x):
    return f"{x:,.3f}" if x<10 else f"{x:,.1f}"
def best(l,b,n):
    d=data[l]
    return min(levels,key=lambda k:(d[b,n,k][4], d[b,n,k][1]))
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def figure():
    # Horizontal log scale, same reference line for both workloads.
    x=lambda v: 382+73*math.log2(v)
    parts=['<svg viewBox="0 0 900 445" role="img" aria-label="Speed of repair relative to checking from scratch at 1,000 definitions, K zero">']
    for v in [.125,.25,.5,1,2,4,8,16,32,64]:
        parts.append(f'<path d="M{x(v)} 40V416" stroke="var(--{"muted" if v==1 else "line"})"/><text x="{x(v)}" y="436" text-anchor="middle">{v}×</text>')
    for i,(l,name) in enumerate(display.items()):
        y=59+34*i
        parts.append(f'<text x="5" y="{y+4}">{name}</text>')
        for shape,color in enumerate(["accent","teal"]):
            _,r,_,s,_,_=data[l][shape,1000,0]
            a=x(s/r)
            parts.append(f'<rect x="{min(a,382)}" y="{y-9+shape*10}" width="{abs(a-382):.2f}" height="8" rx="2" fill="var(--{color})"><title>{name}, {["small","large"][shape]} · {s/r:.2f}×</title></rect>')
    parts.append('<text x="5" y="21">1,000 definitions · K = 0</text><text x="363" y="21" text-anchor="end">Slower repair</text><text x="400" y="21">Faster repair</text></svg>')
    return ''.join(parts)
def totals(l):
    # Build plus e repairs versus initial check plus e fresh checks.
    k=best(l,1,5000)
    b,r,f,s,c,w=data[l][1,5000,k]
    end=max(15,math.ceil(1.6*c))
    ymax=max(b+r*end,f+s*end)
    y=lambda t:166-134*t/ymax
    x=lambda e:49+330*e/end
    return f'''<figure><b>{display[l]} · K = {k}</b>
    <svg viewBox="0 0 416 204" role="img" aria-label="{display[l]} projected total cost crosses at {c} edits">
    <path d="M49 30V166H380" fill="none" stroke="var(--muted)"/>
    <text x="49" y="19">{ymax/1000:.2f} s</text><text x="40" y="170" text-anchor="end">0</text>
    <path d="M49 {y(b)}L379 {y(b+r*end)}" stroke="var(--teal)" stroke-width="3"/>
    <path d="M49 {y(f)}L379 {y(f+s*end)}" stroke="var(--old)" stroke-width="3" stroke-dasharray="7 3"/>
    <path d="M{x(c)} 166V{y(b+r*c)}" stroke="var(--muted)" stroke-dasharray="3 3"/>
    <circle cx="{x(c)}" cy="{y(b+r*c)}" r="4" fill="var(--ink)"/>
    <text x="49" y="187">0</text><text x="{x(c)}" y="187" text-anchor="middle">{fmt(c)} edits</text>
    <text x="379" y="187" text-anchor="end">{fmt(end)}</text></svg>
    <figcaption>{ms(b)} ms to build. Each edit saves {ms(s-r)} ms at the median rates.</figcaption></figure>'''
def observed(l):
    rows=list(csv.reader(open(here/'raw'/(l+'.csv'))))[60:]
    wins=0
    for j in range(0,len(rows),10):
        a,b=map(sum,zip(*[(float(t),float(s)) for *_,t,s in rows[j:j+10]]))
        wins+=a<b
    return wins

notes={
'hs': 'The driver deduplicates free names before projected reads. Its edit path rebuilds a list and searches chunk boundaries. Time the search separately before attributing a slow repair to graph maintenance.',
'rkt': 'The driver copies steps into a chunk and scans the start and stop lists on replacement. The fresh checker uses a mutable hash. Compare an indexed chunk lookup with the existing scan.',
'mo': 'The WASI runner timestamps pairs of output markers. The fresh context uses open addressing and the same name hash. Check how much of a short interval is marker overhead before comparing tiny programs.',
'ts': 'Node runs the driver with type stripping. Replacement filters all starts and then takes the length. A binary search could remove this allocation. Compare it at K = 0, where the list of starts is longest.',
'py': 'The fresh path uses a dictionary. The incremental path hashes a name and traverses a trie with projected reads. Measure both paths before deciding whether to cache repeated name hashes.',
'scala': 'The edit filters the start indices and takes the last match. At 5,000 small definitions and K = 2 the difference between repair and scratch is only a few microseconds. Small timing changes can move the projected crossover by thousands of edits.',
'swift': 'The benchmark expands the compact driver expressions into an indirect enum. The edit searches backward for the chunk start. Compare early and late edits before optimizing the recursive checker.',
'jl': 'The benchmark uses heterogeneous expression vectors, a typed dictionary for the fresh context and the existing projected trie reads. Inspect allocations and specialization in both paths before generalizing the ratio.',
'ex': 'Replacement maps over all chunks and searches each with List.keyfind. A local change still visits the entire chunk list. The fresh path uses a map and a single traversal. Try retaining a position index and replacing just the affected chunk.'}

title="When does incremental type checking pay?"
subtitle="Nine Adapton ports, two expression sizes and the cost of the first check"
head=(reports/'001/index.html').read_text().split('<p class="meta">')[0].replace("When does incremental sorting pay?",title)
repo="https://github.com/Adapton/adapton-consensus"
src=repo+"/tree/main/tools/tc2"
content=[head,f'''<p class="meta"><a href="{repo}">Adapton consensus</a> · <a href="../">Implementation notes</a> · Report 2 · 16 December 2026</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
<aside><p><b>How long will the editor stay open?</b> At 5,000 definitions, all nine ports made a typical edit faster at K = 0 for both program shapes.
The initial graph can still dominate a working session. For example, Python repaired a large program in {data['py'][1,5000,0][1]:.2f} ms versus {data['py'][1,5000,0][3]:.2f} ms from scratch. Building the graph took {data['py'][1,5000,0][0]/1000:.2f} seconds. Those rates put the first total-time win at edit {data['py'][1,5000,0][4]}.</p></aside>
<nav><a href="#experiment">Workload</a><a href="#repair">Repair</a><a href="#session">Session cost</a><a href="#ports">All measurements</a><a href="#method">Method</a></nav>
<figure>{figure()}<figcaption><b>Figure 1.</b> Time from scratch divided by repair time. <b style="color:var(--accent)">Small</b> definitions are above <b style="color:var(--teal)">large</b> ones in each pair. Each step to the right doubles the ratio. The line at 1× marks equal cost. Compare the two bars within each port.</figcaption></figure>
<h2 id="experiment">1. What changes when one literal changes?</h2>
<p>We took the question and timing design from <a href="https://matthewhammer.org/hazel/reports/098/">Hazel Report 098</a> and ran the <a href="{repo}/blob/main/experiments.json">standard’s toy type checker</a> on the nine ports studied in <a href="../001/">Report 001</a>. These measurements cover checking expressions in memory. They exclude Hazel parsing, elaboration and display.</p>
<pre><code>a0 = 0
b0 = a0 + 0
a1 = 1         → 1 + 1000     → 1.5         → 1
b1 = a1 + b0     Int            Int, 1 error   Int
a2 = 2
b2 = a2 + b1</code></pre>
<p>Each pair adds a literal and its user. The first edit preserves the literal’s type. The second makes it Float. The addition reports an error and still returns Int, so the change stops at its user. The third restores the literal. We repeat these three edits at the first, middle and last pair. Each position starts with the original types.</p>
<p>For the large shape, replace the body of each <code>b</code> with the sum of six terms like this one, with j from 0 through 5.</p>
<pre><code>if aᵢ &gt; j then (aᵢ × (j + 2)) − bᵢ₋₁ else bᵢ₋₁ + j</code></pre>
<p>Both branches are checked. A Float now triggers twelve errors at the user, two per term. Its result is still Int. This raises the cost of each definition while keeping the type change local. The <a href="{repo}/blob/main/tools/typecheck_ref.py">reference checker</a> defines both shapes. Only the small fixture contributes to v4 agreement. A cascading type change would answer a different question.</p>
<h2 id="repair">2. When is a single edit faster?</h2>
<p>Each definition has a memoized check. Projected reads tell the graph which parts of the environment it used. The level tree groups neighboring definitions into chunks. K = 0 gives one step per chunk. Higher K generally rebuilds fewer chunks initially and revisits more steps per edit.</p>
<p>The table fixes K at zero. Entries are scratch time divided by repair time at the listed number of definitions. Bold ratios exceed 1×. A dot marks disagreement among the three sweeps on whether repair won.</p>''']
def ratio(v):
    _,r,_,s,_,w=v
    q=f"{s/r:.2f}×"
    return (f'<b style="color:var(--teal)">{q}</b>' if s>r else q)+(' ·' if w in (1,2) else '')
for b,label in enumerate(["Small","Large"]):
    content.append(f'<h3>{label} bodies</h3>'+table(["Port",*map(fmt,sizes)],[[f'<a href="#{l}">{name}</a>']+[ratio(data[l][b,n,0]) for n in sizes] for l,name in display.items()]))
wins=sum(observed(l) for l in ports)
content.append(f'''<p>At 1,000 definitions with K = 0, {sum(d[0,1000,0][1]<d[0,1000,0][3] for d in (data[l] for l in ports))} of nine small cases favored repair. With larger bodies the count rose to {sum(d[1,1000,0][1]<d[1,1000,0][3] for d in (data[l] for l in ports))}. These are sampled sizes. The first winning size only bounds the transition.</p>
<h2 id="session">3. How many edits repay the graph?</h2>
<p>Across the 648 measured sessions, Adapton spent less total time in <b>{wins}</b> through edit nine. This counts each actual build and all nine repairs against the corresponding ten fresh checks. The rest of this section projects beyond that short trace.</p>
<pre><code>graph(e) = build + e × median repair
plain(e) = first fresh check + e × median fresh recheck</code></pre>
<p>The crossover is the first whole e with graph(e) &lt; plain(e). A dash means the repair rate cannot recover the initial cost. Close slopes make the estimate unstable. The table picks the earliest projected win across K = 0, 2, 4 separately for each shape. Choosing K on these data is optimistic.</p>''')
def choice(l,b):
    k=best(l,b,5000)
    build,r,f,s,c,w=data[l][b,5000,k]
    return [k,ms(build),ms(r),ms(s),fmt(c)]
content.append(table(['5,000 defs','Small K','Build ms','Repair ms','Fresh ms','Edits','Large K','Build ms','Repair ms','Fresh ms','Edits'],[[name,*choice(l,0),*choice(l,1)] for l,name in display.items()]))
content.append('''<h3>Large bodies · 5,000 definitions</h3><p><b style="color:var(--teal)">Solid lines</b> include the graph build. <b style="color:var(--old)">Dashed lines</b> pay for a fresh check every time. Each panel uses its own linear scales. The dot marks the first projected win.</p><div class="plots">'''+''.join(totals(l) for l in display)+'</div>')
content.append('''<h2 id="ports">4. Inside each port</h2><p>Open any table to see all 24 configurations. Times are milliseconds. Wins count sweeps in which a median repair beat a median fresh check. The proposed follow-up tests come from reading the drivers. They have not been isolated by profiling.</p>''')
for l,name in display.items():
    rows=[]
    for (b,n,k),(build,r,f,s,c,w) in data[l].items():
        rows.append([['Small','Large'][b],fmt(n),k,ms(build),ms(r),ms(f),ms(s),ratio(data[l][b,n,k]),f"{w}/3",fmt(c)])
    if l in core:
        content.append(f'<details id="{l}"><summary>{name}</summary>'+table(['Body','Defs','K','Build','Repair','First fresh','Fresh','Ratio','Wins','Edits'],rows)+'</details>')
        continue
    content.append(f'<h3 id="{l}">{name}</h3><p>{notes[l]}</p><details><summary>{name} measurements and projected crossovers</summary>'+table(['Body','Defs','K','Build','Repair','First fresh','Fresh','Ratio','Wins','Edits'],rows)+f'</details><p class="meta"><a href="{src}/raw/{l}.csv">Samples</a> · <a href="{src}/patches/{l}.patch">Driver changes</a> · <a href="#top">Top ↑</a></p>')
content.append(f'''<h2 id="method">5. What the timings include</h2>
<p>Three measured sweeps followed six warm-up cases per port. Each configuration starts with a new graph. The build includes establishing the graph and demanding the final context. Repairs include locating and replacing the edited step and forcing the root. The fresh path checks every definition in order using a native map or table and collects the results. After timing, each driver compares all type codes and error counts with the incremental result. Reading every graph entry for this validation is outside the timer. These are local consistency checks, not a rerun of v4 event histories.</p>
<p>For each sweep we take the median of the nine repairs and separately of their nine fresh checks. The table takes the median of each quantity across sweeps, including the three builds and initial fresh checks. Actual session counts use sums of the measured times. Of the {wins} observed wins, {observed("mo")} were Motoko and {observed("jl")} Julia. A single fast run is weak evidence. No port won every short session.</p>
<p>The Linux host reported an Intel Xeon Platinum 8573C. Some runs overlapped and some restarted under memory pressure. Times include runtime pauses. Validation can warm caches between samples. Drivers differ in expression representation, environment data structure and how much input preparation occurs inside the build. Haskell uses a pure state computation with explicit demand at timing boundaries. Node strips TypeScript types. Wasmtime uses host markers. These are within-port measurements on a shared host. Rerun close results in isolation before tuning.</p>
<h3>Why Motoko needs a separate reading</h3>
<p>The initial WASI driver was killed at 5,000 large definitions even after an isolated retry. Its graph recorded projected reads for repeated occurrences of a name. Following the Haskell driver, we reused each lookup within one definition check and reran the large grid. At 1,000 large definitions and K = 0, median build time went from 657 to 324 ms. Several run conditions changed, so the difference cannot be attributed solely to the lookup change.</p>
<p>The large Motoko graph now resolves a repeated name once per definition. The fresh checker still hashes each occurrence. That asymmetry favors the graph. A matched lookup policy is the next control before interpreting the short payback. The small cases retain the original driver. See the <a href="{src}/mo-original.csv">original samples</a> and <a href="{src}/patches/mo-unique.patch">revised adapter</a>.</p>
<h3>Reproduce the study</h3>
<p>The <a href="{src}">benchmark directory</a> includes pinned revisions, driver patches, raw samples and the analysis. All additions are benchmark-only. The port libraries and the standard fixture stay unchanged. Arithmetic operators with identical typing rules share a node in the adapters. Some drivers retain only a literal’s type. The experiment exercises the two generated program shapes, with no general claim about arbitrary input programs.</p>
<pre><code>python3 tools/tc2/analyze.py &gt; summary.csv
python3 tools/tc2/report.py
python3 tools/make_report_site.py _site</code></pre>
<p><a href="#top">Back to top ↑</a> · <a href="../001/">Report 1 · Incremental sorting</a> · <a href="../">All reports</a></p></main></body></html>''')
# The original session totals refer only to the nine-port study.
with (here.parent / "rename.csv").open() as stream:
    renames = [r for r in csv.DictReader(stream) if int(r["edit"])]
assert len(renames)==648 and all(r["clients"]==r["checks"] for r in renames)
panels=[]
for k in levels:
    rows=[]
    for n in sizes:
        for lang in ("OCaml","Rust"):
            sample=[r for r in renames if (r["port"],int(r["defs"]),int(r["k"]))==(lang,n,k)]
            assert len(sample)==27
            def time_us(*keys):
                times = [sum(int(r[key + "_ns"]) for key in keys) for r in sample]
                return f"{median(times)/1000:.1f}"
            rows.append([lang,fmt(n),median(int(r["checks"]) for r in sample),
                         time_us("rewrite"),time_us("graph"),time_us("fresh"),
                         time_us("rewrite","graph"),time_us("rewrite","fresh")])
    t=table(["Port","Defs","Rechecked","Rewrite","DCG","Fresh","Rewrite + DCG","Rewrite + fresh"],rows)
    panels.append(f'<details{" open" if k==2 else ""}><summary>K = {k} · median µs per rename</summary>{t}</details>')
rename_figure=f"""<figure id="rename"><b>Renaming a binding and every use</b>
<pre><code>slot 0    x1 = 1.5          →    x9 = 1.5
slot 1    x2 = x1 + x1      →    x2 = x9 + x9
          Int, 2 errors          Int, 2 errors</code></pre>
{''.join(panels)}
<figcaption><b>Figure 2.</b> The <a href="../003/">direct reads in Report 003</a> survive a capture-free rename when a stable slot identifies the binder. The cell holds its current spelling and static result. After one batch of replacements, a single demand checks that each use still names its binder. In all 648 edits the checker revisited exactly the definitions using the renamed binding. Two uses in one body cost one check. Each row covers nine random renames on each of three seeded programs. The source scan and rewrite are shared costs. Totals are medians of paired sums. Initial builds, output checks and printing are excluded. <a href="../005/#history">Shadowing and capture</a> require independent name resolution. <a href="{repo}/blob/main/tools/rename.csv">Samples</a> · <a href="{repo}/blob/main/RENAME.md">Experiment</a></figcaption></figure>"""
content.insert(next(i for i,part in enumerate(content) if part.startswith('<h2 id="method"')),rename_figure)
out=reports/'002'
out.mkdir(exist_ok=True)
(out/'index.html').write_text('\n'.join(content)+'\n')
