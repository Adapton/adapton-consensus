"""Rebuild Report 010 with python3 tools/tc10/report.py. Reads the checked-in trials."""
from pathlib import Path
from charts import results
from broader import comparison
import json, sys
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import dcg_style as D
from dcg_figures import txt, frame, fig
reports = here.parents[1]/'reports'
css = (reports/"006/index.html").read_text().split("<style>")[1].split("</style>")[0]

def graph():
    p='batch10'
    o=txt(20,28,'Previous chunk',True)+txt(305,28,'Loop chunk A',True)+txt(569,28,'Next context',True)
    for i,label in enumerate(['root /','branch /0','bucket /00','bucket /01']):
        y=73+52*i
        o+=D.edge(p,360,145,172,y,'get')+D.cell(160,y)+txt(24,y+5,label)
        o+=D.edge(p,388,145,555,y,'put')+D.cell(568,y)+txt(591,y+5,'A · '+label)
    o+=D.thunk(374,145,'chunk A')
    o+=D.edge(p,24,285,84,285,'get')+txt(98,290,'get · read input once')
    o+=D.edge(p,400,285,460,285,'put')+txt(475,290,'put · publish changed node')
    return fig(frame(p,314,'One chunk reads and writes the four nodes on two overlapping paths',o),
        'Figure 1. The circle is the chunk computation. Each square is a named trie cell. Blue arrows point to inputs, teal double heads to outputs. The untouched /1 subtree is shared. Step A first reads three nodes. Exit fetches the last bucket and publishes the four changed paths. Cache hits add no edges.')

def argument():
    p='arguments10'
    o=''
    for i,kind in enumerate(['Int','Float']):
        x=14+384*i
        o+=txt(x,26,'Before the edit' if not i else 'After the edit',True)
        o+=txt(x,60,'Same step and destination names')
        o+=D.edge(p,x+45,124,x+160,124,'put')
        o+=D.edge(p,x+299,124,x+186,124,'get','signaled' if i else None)
        o+=D.thunk(x+32,124,'step A')+D.cell(x+173,124,'A · /00',state='changed' if i else None)
        o+=D.thunk(x+312,124,'step B',state='repair' if i else None)
        o+=txt(x+131,96,'x · '+kind,True)
        o+=txt(x+80,108,'put')+txt(x+219,108,'signaled get' if i else 'get')
    return fig(frame(p,184,'A named trie bucket keeps its identity as x changes type',o),
        'A puts a bucket under its own name and path. B gets that bucket. When x changes type, the magenta read signals B and the brown ring marks repair. The incoming root pointer and intervening branches are omitted.')

def cuts():
    o=''
    for j,(label,starts) in enumerate([('Level cuts · K = 2',[0,4]),('Trie publication',[0,4]),('Level cuts · K = 1',[0,2,4])]):
        y=94+j*58
        o+=txt(12,y+5,label,True)
        for a,b in zip(starts,starts[1:]+[7]):
            o+=f'<rect x="{182+82*a}" y="{y-20}" width="{82*(b-a)-6}" height="40" rx="7" fill="{["#148979","#c58039","#7a62ad"][j]}" fill-opacity=".14" stroke="{["#148979","#c58039","#7a62ad"][j]}"/>'
        for i,item in enumerate('ABCDEFG'):
            x=213+82*i
            o+=txt(x,y+5,item,True)
            if j==0:o+=txt(x,43,str([0,0,1,0,3,0,0][i]))
    return fig(frame('cuts10',254,'Seven AST items with two loop chunks and two possible flush schedules',txt(12,43,'Symbol level',True)+o),
        'Figure 2. These bands show order, not DCG actions. The first item starts a chunk. E starts the next because its level reaches K. Lowering K to 1 adds a cut at C. Publication moves with the split.')

title='How many times should a chunk read a trie node?'
subtitle='Chunk-local caching in hash_trie and loop for incremental typing and evaluation'
blurb='Read a trie node when an AST step first needs it, cache it through the rest of the chunk and write each changed path once at exit. Explore AST level and trie depth together in OCaml and Rust, including edits that redirect thousands of reads.'
body=(here/'body.html').read_text().replace('<!--results-->',results()).replace('<!--comparison-->',comparison()).replace('<!--graph-->',graph()).replace('<!--cuts-->',cuts()).replace('<!--argument-->',argument())
wip=True
status=' · <span class="wip">work in progress</span>' if wip else ''
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Adapton consensus</title><style>{css}
svg g[fill] > text{{fill:inherit}}
#cost-panel label{{display:inline-block;margin:4px 8px 5px 0}}#cost-panel select{{max-width:100%;font:inherit;padding:3px}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere}}h2{{scroll-margin-top:12px}}
.trace{{padding:1em;border:1px solid var(--muted);border-radius:10px;margin:1.3em 0}}
.trace button{{background:var(--paper);color:var(--ink);border:1px solid var(--muted);border-radius:6px;padding:.5em .8em;font:inherit;cursor:pointer}}
.trace button:disabled{{opacity:.5;cursor:default}}.trace input{{width:100%;accent-color:var(--teal)}}.trace p{{margin:.65em 0}}
.trace code{{overflow-wrap:anywhere}}.columns{{display:grid;grid-template-columns:1fr 1fr;gap:1em}}
@media(max-width:620px){{.columns{{grid-template-columns:1fr;gap:0}}}}
.wip{{color:#b45309;font-weight:600}}@media(prefers-color-scheme:dark){{.wip{{color:#f2cc60}}}}
</style></head><body><main id="top">
<p class="meta"><a href="../">Adapton implementation notes</a> · Report 010 · 17 December 2026 · Implementation study{status}</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
{body}
</main></body></html>'''
(reports/'010/index.html').write_text(page)
path=reports/'series.json'
entries=json.loads(path.read_text())
entry=dict(n=10,wip=wip,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',blurb=blurb)
if any(e['n']==10 for e in entries):
    entries=[entry if e['n']==10 else e for e in entries]
else:
    entries.append(entry)
path.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
