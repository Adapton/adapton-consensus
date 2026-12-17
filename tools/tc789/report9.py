from stats9 import *
extra=json.loads((P/'functions-results.json').read_text())
keys=json.loads((P/'keytrace.json').read_text())
assert keys['version']==extra['version']==b['version']
results.update(extra['results'])
projects=['Flight','Darkness','Cat walk','LevelWalk','Petri','Aspects','Wind']
micro=['Nested','Pattern','Hole','Capture']
assert set(results)==set(projects+micro+['Functions']+[x+' wrapped' for x in projects+['Functions']])
for k,r in results.items():
 assert len(r['data'])==(4 if k.startswith('LevelWalk') else 12)
assert [a['mode'] for a in keys['runs']]==['ds','dcg','dcg','ds']
assert all(''.join(e['key'] for e in a['events'])=='20'*10 for a in keys['runs'])
def keyboard(m):
 runs=[r for r in keys['runs'] if r['mode']==m]
 g=sum([r['events'] for r in runs],[])
 return ['DefStatics' if m=='ds' else 'Blocks',*[fn([v[k] for v in g]) for k in ['term','statics','frames'] for fn in [med,lambda a:quant(a,.95)]],*[round((a['after']-a['before'])/1048576,2) for a in runs]]
def body(k):
 a=phases(k)
 return [k.replace(' wrapped',' · one item'),*a[1:]]
header='Case|Edits|Input ms|Warm DS|Cold DS|DCG|Heap Δ MiB'
def chart():
 return plot([[label,phases(k)[3],phases(k)[5]] for label,k in [('Nine functions','Functions'),('One binding','Functions wrapped')]],['Warm DefStatics','DCG · block size 16'],'ms','Petri-net helper functions with two different boundaries')
links=[]
for x in json.loads((P/'corpus.json').read_text())+json.loads((P/'functions.json').read_text()):
 if 'file' in x:
  rev=x.get('commit') or x['history'][-1]
  links.append(f'<a href="https://github.com/matthewhammer/hazeljs-examples/blob/{rev}/{x["file"]}">{x["name"]}</a>')
page(9,'Which parts of a Hazel edit can the browser reuse?','Project snapshots, token edits and a recorded keyboard replay in Chromium',
'On nine Petri-net functions, the block checker took 7.40 ms for a token edit. Wrapping them in one binding raised that to 121.05 ms. A second test records 80 keyboard events and separates checking from the wait for frames.',
f'''<aside><p>In the Petri-net example, <b>the way we expose functions to the checker matters more than which checker we use</b>. With nine separately visible functions, warm DefStatics took 4.80 ms and the block checker took 7.40 ms. With the same chain inside one binding, they took 110.10 and 121.05 ms.</p></aside>
<figure>{chart()}<figcaption>Figure 1. Median checking time over 12 token edits in each representation. Both checkers receive the same term within one run. The extra enclosing let changes the program shape for both.</figcaption></figure>
<h2 id="items">1. How much code lives inside one item?</h2>
<p>We took the nine definitions in <code>petri-net/rules/Common.hz</code>, converted member separators to nested lets and ended the expression with <code>fire</code>. We replaced the first zero in <code>nth</code> with two, then undid the edit, six times. A second page bound the same expression to <code>example</code> and returned it. Both pages used Hazel’s actual per-item statics.</p>
{draw.boundary('nine-boundary','browser')}
{table(header,[body(k) for k in ['Functions','Functions wrapped']])}
<p class="legend">Table 1. Input includes the token edit and incremental term construction. DS means DefStatics. The cold check starts from scratch. DCG means the block driver in <a href="../007/">Report 007</a>. Heap change is for the page as a whole. The module’s external names may be unresolved in isolation.</p>
<p>With nine visible items the driver can reuse the other eight. With one item the memo boundary surrounds the whole chain. Merely choosing smaller blocks cannot subdivide the contents of a single item. The enclosing expression also changes how Hazel computes statics, so this is a comparison of two integration choices.</p>
<h2 id="keys">2. What happens after a keypress?</h2>
<p>We recorded a second experiment in a textarea containing the nine-function chain. Playwright selects the digit and presses 2, then 0, ten times per page. Each input calls Hazel’s token editor and checker and updates a status line. We ran four new pages in the order DefStatics, blocks, blocks, DefStatics. A fresh check runs outside the timers after every event.</p>
{table('Checker|Term p50|Term p95|Check p50|Check p95|Frames p50|Frames p95|Heap 1|Heap 2',[keyboard(m) for m in ('ds','dcg')])}
<p class="legend">Table 2. Milliseconds across 40 keypresses per checker. The 95th percentile uses nearest rank. The two heap columns show changes in MiB from just after setup through the final validation, with forced garbage collection at both boundaries.</p>
<p>Median checking took 4.00 ms with DefStatics and 7.55 ms with blocks. Median time from keydown to the second animation-frame callback was 23.85 and 24.85 ms. Frame scheduling can hide part of the difference. This proxy does not measure physical display time or the full Hazel editor’s rendering cost. The <a href="{source}/keytrace.json">recording</a> is automated. It contains the actual keys and phase timings.</p>
<h2>3. What project history can tell us</h2>
<p>We replayed changes to Gnome World’s flight rule, underground lighting and cat steering from adjacent Git revisions. For each pair we alternated the historical revision and its parent six times. The LevelWalk sequence instead follows five successive committed versions of the <code>steer</code> definition in order. Its four transitions include the cat edit, so they are not independent evidence. Source history preserves text and order, but it cannot recover typing cadence or stable editor IDs.</p>
{table(header,[body(k) for k in projects])}
<p class="legend">Table 3. Project source placed in an isolated Scene module, followed by a zero. The dash marks a module input outside the direct driver’s single-variable let interface. The first four rows rebuild a segment from text. Petri, Aspects and Wind change one existing token while keeping its ID. We exclude initial page load and the first check.</p>
<p>Reconstructing the steering snapshots took seconds per edit. Checking them took tens of milliseconds. A full-text replay can therefore obscure differences between checkers. We narrowed the steering replay to the changed function after a pilot with the full file proved expensive. The other cases use the indicated source file. Each is isolated from the project’s imports and runtime.</p>
<details open><summary>What if each project is wrapped in a single value binding?</summary>
{table(header,[body(k+' wrapped') for k in projects])}
<p>Table 4. Both checkers run on the extra enclosing let. Every snapshot replaces that binding while the final reference retains its identity. Each DCG comparison belongs with the warm DS column on this table. Comparing it directly with the unwrapped module would confound representation and checker.</p></details>
<h2>4. Where are the scope boundaries?</h2>
{table(header,[body(k) for k in micro])}
<p>Table 5. Scripted token edits to four small expressions. Nested shadows an outer name inside a function. Pattern matches a list and uses an outer value on one branch. Hole leaves a missing right operand. Capture has two declarations of x, with uses on either side of the shadow. These tests change a literal. They exercise Hazel’s own handling of nested scopes inside a definition, without introducing a separate DCG node for every local binder.</p>
{draw.lookup('nine-shadow')}
<p>The illustration explains why moving a local declaration would be a stronger test. The literal edits above leave those targets fixed. The <a href="{source}/candidate.md">proposed scope trace</a> makes a changed binder identity observable even when its type stays the same.</p>
<h2>5. How to interpret the numbers</h2>
<p>Headless Chromium {b["version"]} ran the same compiled checker as <a href="../008/">Report 008</a>. Every case starts in a fresh page. For the paired trials the first checker alternates on each edit. Each number is a median, including the first edit. The cold oracle follows both timings. We checked diagnostic IDs, unused and warning IDs, free names, holes, overlay keys and syntactic root elaboration. Every directed lookup in the block driver also passed a fresh lexical scan at the top level. We did not compare all annotations or establish that these isolated modules type-check without errors.</p>
<p>There were {sum(len(x["data"]) for x in results.values())} replay steps and 80 keyboard events. Timings come from a shared machine. In the replay tables we sampled used JavaScript heap before the initial check and after the final step, retaining the final checker state and forcing collection. This includes shared caches, test data and runtime noise. A negative change can occur when unrelated memory is reclaimed. It is not a per-checker memory saving.</p>
<p><b>Next test.</b> Preserve editor IDs and expose member boundaries in the modular editor itself. Replay the same changes with imports resolved, measure the UI’s actual demands for elaborations and compare a module-level cache with per-member analyses.</p>
<p>Project files at the tested revisions in matthewhammer/hazeljs-examples · {' · '.join(links)}. The exact history and wrapper transformations are in <a href="{source}/corpus.py">corpus.py</a>.</p>''')
