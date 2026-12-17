from pathlib import Path
from statistics import median as med
from math import ceil
import json,html
P=Path(__file__).resolve().parent
R=P.parents[1]/'reports'
css=(R/'006/index.html').read_text().split('<style>')[1].split('</style>')[0]
source='https://github.com/Adapton/adapton-consensus/tree/ee4bbb0eea99895ff6645c7920b79d86dc4bd38d/tools/tc789'
hazel='https://github.com/hazelgrove/hazel'
def f(x):
 if isinstance(x,float):return f'{x:,.3f}' if abs(x)<1 else f'{x:,.2f}'
 return str(x)
def quant(g,p):return sorted(g)[ceil(p*len(g))-1]
def table(header,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+f(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def plot(rows,labels,unit,title):
 colors=['#0e8490','#ce7527','#8662c7']
 height=58+len(rows)*(len(labels)*22+16)
 scale=454/max(x for row in rows for x in row[1:])
 svg=f'<svg viewBox="0 0 780 {height}" role="img" aria-label="{title}"><title>{title}</title>'
 for j,label in enumerate(labels):
  x=10+j*250
  svg+=f'<rect x="{x}" y="7" width="13" height="13" fill="{colors[j]}"/><text x="{x+19}" y="19" style="font-size:15px">{label}</text>'
 for i,(name,*nums) in enumerate(rows):
  y=42+i*(22*len(labels)+16)
  svg+=f'<text x="10" y="{y+13}" style="font-size:16px;font-weight:600">{name}</text>'
  for j,z in enumerate(nums):
   w=z*scale
   svg+=f'<rect x="180" y="{y+j*22}" width="{w:.2f}" height="16" rx="2" fill="{colors[j]}"/><text x="{188+w}" y="{y+13+j*22}" style="font-size:15px">{f(z)} {unit}</text>'
 return svg+'</svg>'
def page(i,title,subtitle,blurb,body):
 page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Adapton consensus</title><style>{css}
figure svg{{min-width:560px}}figure{{overflow-x:auto}}button,select{{color:var(--ink);background:var(--paper);border:1px solid var(--muted);border-radius:5px;padding:6px;font:inherit}}.scroll{{max-width:100%}}pre{{white-space:pre-wrap}}h2{{scroll-margin-top:15px}}
</style></head><body><main id="top">
<p class="meta"><a href="../">Adapton implementation notes</a> · Report {i:03} · 16 December 2026</p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
{body}
<h2 id="sources">Data and reproduction</h2>
<p><a href="{source}">Measurement records, driver scripts and build instructions</a> · <a href="{hazel}/blob/{sha}/experiments/driver.re.txt">Hazel entry point at {sha[:10]}</a>. The experiment uses the modular editor’s per-item DefStatics and adapton-ml from the same js_of_ocaml development build. No consensus driver, version pin or standard changed.</p>
<p><a href="#top">Back to top</a> · <a href="../006/">Sparse traversal</a> · <a href="../007/">Blocks</a> · <a href="../008/">Summaries</a> · <a href="../009/">Browser replay</a></p>
</main></body></html>"""
 (R/f'{i:03}/index.html').write_text(page)
 path=R/'series.json'
 series=[x for x in json.loads(path.read_text()) if x['n']!=i]
 series.append(dict(n=i,title=title,subtitle=subtitle,date='2026-12-16',kind='Implementation report',blurb=blurb))
 path.write_text(json.dumps(sorted(series,key=lambda x:x['n']),ensure_ascii=False,indent=2)+'\n')
import sys
sys.path.insert(0,str(P.parent))
import dcg_figures as draw
sha='a82e5ef5f87b23b824fd944e07eab3e08d86fad9'
