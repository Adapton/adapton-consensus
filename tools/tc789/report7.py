from stats import *
def explorer():
 d={f'{t}:{c}':[[round(r[k],3) for k in ['total','paired','reset','splits','merges','rank','insert','calls']] for r in runs[128,0,t,c]['rows']] for c in caps for t in (1,2)}
 return (P/'explorer.html').read_text().replace('DATAHERE',json.dumps(d,separators=(',',':')))
def overview():
 return plot([[str(c or 'Sparse'),val(c,128,0,'total','burst'),val(c,128,0,'paired','burst')] for c in caps],['DCG','Warm DefStatics'],'ms','Repeated insertion in one gap, 128 small definitions')
def tables(fn,header):
 return ''.join(f'<h3>{title(n,b)}</h3>'+table(header,[fn(c,n,b) for c in caps]) for n in sizes for b in (0,1))
def splits(c,n,b):
 g=[r for t in (1,2) for r in runs[n,b,t,c]['rows'] if r['phase']=='burst']
 seq=[r for r in g if r['splits'] or r['reset']]
 normal=[r for r in g if not (r['splits'] or r['reset'])]
 return [c or 'Sparse',len(seq),med(r['total'] for r in seq) if seq else '—',med(r['total'] for r in normal) if normal else '—',max(r['total'] for r in g)]
def fastest(n,b):
 return min(caps[1:],key=lambda c:session(c,n,b))
cases=[(n,b) for n in sizes for b in (0,1)]
def compact(n,b):
 c=fastest(n,b)
 return [n,'Large' if b else 'Small',c,session(c,n,b),session(c,n,b,True),session(0,n,b),session(0,n,b,True)]
def data_table(header,method):return table(header,[method(n,b) for n,b in cases])
def average_rebuild(n,b):
 return sum(values(0,n,b,'reset','burst'))/2
assert all(average_rebuild(n,b)==36 for n,b in cases)
page(7,'What happens when the next gap is full?','Editable chunks, repeated insertions and the cost of making room',
'Repeated insertion at one location exhausted the sparse traversal’s gaps. We compared a global rebuild with five chunk capacities, timed the slowest edits and checked every result against cold DefStatics.',
f'''<aside><p>Start with 128 small definitions. Insert 72 bindings at the same position. The sparse checker ran out of space <b>36 times</b>. Its median insertion took {f(val(0,128,0,"total","burst"))} ms. With 16-entry chunks the median was {f(val(16,128,0,"total","burst"))} ms. Paired DefStatics took {f(val(16,128,0,"paired","burst"))} ms in the chunk runs.</p></aside>
<figure>{overview()}<figcaption>Figure 1. Starting from 128 small definitions, median milliseconds over 72 consecutive insertions in each of two trials. Each layout has its own paired DefStatics measurements. Both paths include building the same syntax spine.</figcaption></figure>
<h2>1. The missing case in the sparse traversal</h2>
<p><a href="../006/">Report 006</a> reserved every other position. The experiment supplied edits wherever a slot was available. Here the writer chooses an exact rank. For the sparse baseline we use the first position after the preceding item. When that position is occupied, we flatten the sequence, restore one spare slot per definition, republish the lookups and rebuild the graph. This fallback is new. The earlier report never timed an overflowing gap.</p>
{draw.tree('seven-sparse')}
<p>The alternative is a height-balanced AVL tree with subtree sizes and arrays of definitions at the leaves. Each chunk keeps its identity until it is removed. A split retains the left chunk and allocates a right one. Adjacent sibling leaves merge on deletion when their contents fit. A handle follows its definition across chunk boundaries. Parent links and offsets give its current rank.</p>
<p><b>Are chunk boundaries local?</b> With capacity four, inserting X between B and C in a full chunk gives [A B] [X C D]. A later deletion of X can reunite sibling leaves. The decision uses local sizes. Finding the rank and restoring AVL balance still visit the path to the root.</p>
<p>MergeSort instead cuts at stable symbols whose level reaches K, with special treatment for sticky symbols. Here capacity is a hard limit. Two edit histories can leave the same sequence with different cuts. We did not vary initial occupancy independently or test symbol-based chunking in this study.</p>
{draw.boundary('seven-split','block')}
<p>The JavaScript driver owns the chunks and per-name sets of readers and writers. After a change it scans the affected spelling’s bucket to find preceding writes. A matching binding cell lets an Adapton analysis stay cached. The driver explicitly schedules potential readers in lexical order. This arrangement avoids relabeling untouched histories, although a common spelling or a long chain of affected readers can still be expensive.</p>
<h2 id="insert">2. Watch the next insertion</h2>
<p>First we pick 12 seeded random ranks and insert and remove a binding at each. Next we insert 72 definitions without moving the rank. Finally we delete 72 at that same rank. Each seventeenth added binding shadows the first literal name, including the first added binding. The other new names are fresh.</p>
{explorer()}
{table('Capacity|Overflow or split edits|Event median|Other insert median|Slowest insert',[splits(c,128,0) for c in caps])}
<p class="legend">Table 1. Milliseconds for the concentrated insertions only, both trials together, 128 small definitions. A sparse overflow reconstructs the whole graph. A split is local. These are observed maxima, with allocation and scheduling pauses included. They are not worst-case bounds.</p>
<h2>3. Which capacity should an editor use?</h2>
{data_table('Defs|Body|Best capacity|Chunks ms|Paired DS|Sparse ms|Paired DS',compact)}
<p class="legend">Table 2. Mean of two complete sessions including the first check. The third column is the chunk capacity selected after measurement. Each DS column refers to the warm DefStatics baseline measured in that layout’s processes.</p>
<p>Eight entries gave the shortest mean session in three workloads. The exception was 128 small definitions, where 64 entries won. For 512 large definitions the eight-entry graph added {f(memory(8,512,1)[2])} MiB of heap at setup, compared with {f(memory(0,512,1)[2])} MiB for the sparse graph.</p>
<p>Small leaves bound the number of entries copied during a split. Larger leaves can avoid internal joins but must fold more entries when one contribution changes. The ordering of close measurements can reflect different worker load and garbage collection. Use the two trials as a screening test for a follow-up with the actual distribution of editor changes.</p>
<p><a href="../009/#items">Report 009</a> changes what counts as one item in the first place. It also measures <a href="../009/#keys">keypress latency</a> in a browser harness.</p>
<details open><summary>All sizes and shapes, milliseconds</summary>{tables(summary,'Capacity|Random|Burst|Delete|p95|Maximum|Session|DS session')}</details>
<p>Random includes each insertion and its undo. Burst and delete are the two retained runs. The phase columns pool the two trials and take medians. The 95th percentile uses nearest rank across all 336 edits per configuration. Session times sum all edits within one process before averaging.</p>
<h2 id="memory">4. What does keeping the graph cost?</h2>
<details open><summary>Setup, memory and layout events</summary>{tables(memory,'Capacity|Setup ms|Heap Δ MiB|Peak RSS MiB|Splits|Merges|Rebuilds|Most moves')}</details>
<p>Heap change is the difference after explicit collections before and after DCG setup, with input syntax already allocated. Peak resident memory covers the entire Node process including the compiler output, parser, both checkers and validation. It cannot isolate the checker’s peak. Splits, merges and rebuilds are counts per trial averaged over two trials. Moves count changed chunk or offset assignments within an edit, including assigning a new handle. Sparse has no chunk handles.</p>
<h2>5. What this comparison controls</h2>
<p>We ran {len(runs)} processes and checked {168*len(runs):,} edits. Each used Node 24.24.0 on a shared Intel Xeon Platinum 8573C environment. Small consumers add two operands. Large consumers combine six conditionals. Graph setup includes the first summaries. An edit includes syntax reconstruction, history updates, repair, three aggregate results and eager per-item summaries. A separate suffix query and validation are outside the timing. Both checkers receive the supplied patch, and their order alternates by edit and trial.</p>
<p>The sparse loop uses Report 006’s Adapton loop and reduction functions. The chunk variant also changes scheduling, the host representation and aggregate maintenance. These runs compare complete implementations. They cannot attribute the difference solely to chunk capacity. Some processes ran concurrently. Each comparator shares a process with the version it measures.</p>
<p>After every edit we checked lexical targets and compared diagnostics, free names, holes, overlay keys and syntactic root elaboration with fresh DefStatics. The chunk runs also checked tree order, balance, root diagnostics and one middle suffix. At the end the original definition identities had to return in order. <a href="../008/">Report 008</a> separates the cost of those range answers from the cost of all the summaries.</p>''')
