"""Sparse DCG schematics for the report series. Use a page-unique prefix."""
from pathlib import Path
import dcg_style as D
def txt(x,y,s,bold=False):
 return f'<text x="{x}" y="{y}" style="font-size:{16 if bold else 14}px;font-weight:{700 if bold else 400}">{s}</text>'
def frame(p,h,title,content):
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 {h}" role="img" aria-label="{title}"><title>{title}</title>'+D.defs(p)+content+'</svg>'
def fig(svg,caption):
 return '<figure style="overflow-x:auto"><div style="min-width:640px;font:14px system-ui;fill:var(--ink,currentColor)">'+svg.replace('class="small"','style-placeholder').replace('style-placeholder style="','style="font-size:14px;').replace('style-placeholder','style="font-size:14px"')+'</div><figcaption>'+caption+'</figcaption></figure>'
def key(p):
 o=txt(20,32,'Nodes and annotations',True)+txt(250,32,'Action',True)+txt(535,32,'Unsignaled',True)+txt(665,32,'Signaled',True)
 o+=D.thunk(38,66,'Thunk',side=True)+D.cell(38,108,'Cell',side=True)+D.thunk(38,150,'Created, still lazy',side=True,state='lazy')
 o+=D.cell(38,192,'Changed cell*',side=True,highlight_edit=True)+D.thunk(38,234,'Thunk under repair',state='repair',side=True)
 for i,(k,s) in enumerate(D.WORDS.items()):
  y=72+i*52
  o+=txt(250,y-2,k+('†' if k=='putForce' else ''),True)+txt(250,y+16,s)
  o+=D.edge(p,535,y,620,y,k)+D.edge(p,665,y,750,y,k,'signaled')
 o+=txt(20,280,'* The outer square marks an edit in the illustration. Only edges carry signal states in the DCG.')
 o+=txt(20,305,'† putForce is a visual contraction of a put followed by a force. DCG edge lists record each separately.')
 return frame(p,325,'DCG key with unsignaled and signaled actions',o)
def lookup(p,mode='shadow'):
 o=''
 for i in range(2):
  x=18+i*385
  o+=txt(x,28,('Before the edit' if not i else {'shadow':'After removing the inner x','rename':'After renaming x to z','wrap':'After editing the module'}[mode]),True)
  repair='repair' if i else None
  o+=D.thunk(x+25,130,'check w' if mode!='wrap' else 'check item',state=repair)
  for j in range(2):
   y=76+108*j
   o+=D.edge(p,x+36,130+(1 if j else -1)*4,x+161,y,'get','signaled' if i and not j and mode=='shadow' else None)
   if mode=='shadow':label=['lookup x = B' if not i else 'lookup x = A','B · Float' if not i else 'A · Int'][j]
   else:label=['lookup x = A' if not i else 'lookup z = A','A · Int'][j]
   o+=D.cell(x+173,y,label,side=True,highlight_edit=i and not j and mode=='shadow')
  o+=txt(x,240,('Same text, new target' if mode=='shadow' else 'New text, same target') if i else 'Two reads in one analysis')
 return fig(frame(p,260,'One analysis reads a lookup and the selected entry',o),'A blue circle is a thunk. Each thin blue arrow reads a green cell. '+('A is the outer binder and B the inner one. The magenta read signals a possible change. The brown ring marks repair. The new dependency now ends at A.' if mode=='shadow' else 'A is the stable binder ID. The spelling changes, so the repaired thunk reads a different lookup cell. Both lookups select the same stable binder A.'))
def tree(p):
 o=txt(18,27,'One reduction over reserved positions',True)+txt(500,27,'One path to repair',True)
 for a,b,c,d,k,state in [(235,65,110,135,'force',True),(235,65,360,135,'force',False),(110,135,55,217,'get',False),(110,135,165,217,'get',True),(360,135,305,217,'get',False),(360,135,415,217,'get',False)]:
  o+=D.edge(p,a,b+13,c,d-14,k,'signaled' if state else None)
 o+=D.thunk(235,65,'root',side=True,state='repair')+D.thunk(110,135,'left',side=True,state='repair')+D.thunk(360,135,'right',side=True)
 for i,(x,l) in enumerate(zip([55,165,305,415],['0 · x','1 · shadow','2 · y','3 · empty'])):
  o+=D.cell(x,217,l,highlight_edit=i==1)
 for i,s in enumerate(['An insertion fills position 1.','The left thunk reads that cell.','The root demands the left thunk.','The right result can stay cached.']):o+=txt(500,64+i*23,s)
 o+=D.edge(p,500,171,548,171,'get')+txt(561,176,'get · read')+D.edge(p,500,201,548,201,'force')+txt(561,206,'force · demand')+D.edge(p,500,231,548,231,'force','signaled')+txt(561,236,'signaled force')
 return fig(frame(p,268,'Sparse reduction after one gap is filled',o),'Schematic of one reduction. The magenta path marks potentially stale observations. Brown rings mark repair. A matching result can stop propagation. Readers redirected by shadowing can also change other leaves. Actual tree shape depends on the position names.')
def loop(p):
 o=txt(18,28,'Inside one loop step',True)+txt(420,28,'Actions in this view',True)
 o+=D.thunk(56,87)+D.thunk(247,87)+txt(38,65,'step')+txt(212,65,'analyze w')+D.cell(56,218,'entry w')+D.cell(247,218,'lookup x')+D.cell(365,218,'entry x')
 o+=D.edge(p,69,87,234,87,'putForce')+D.edge(p,56,101,56,206,'put')+D.edge(p,247,101,247,206,'get')+D.edge(p,258,96,360,205,'get')
 o+=D.legend(p,420,70,kinds=('putForce','put','get'),step=42)
 return fig(frame(p,270,'Loop step publishes a binding after demanding its analysis',o),'The step names and demands a memoized analysis. The analysis reads two cells. The step publishes the resulting entry for downstream users. Arrows start at the actor. They do not show the direction in which values flow.')
def boundary(p,mode):
 label,one,two,cap={
 'block':('A chunk splits','[ a   b   c   d ]','[ a   b ]   [ x   c   d ]','Position handles move into new leaves. The analysis of d still reads the entry for c. Splitting alone does not require a new binding identity.'),
 'summary':('Demand a suffix','[ a   b ]   [ c   d ]','                [ c   d ]','The query combines cached ranges. The description on the left represents host data, not another set of DCG nodes. A request for every elaborated suffix still has to produce those results.'),
 'browser':('Module as one item','[ scene containing many lets ]','[ one edited scene ]','The browser experiment wraps the scene in one binding. The outer reader sees one entry. Rechecking the body inside that binding can still be expensive.')}[mode]
 o=txt(20,28,label,True)+txt(412,28,'DCG excerpt',True)+txt(22,80,one)+txt(22,143,two)
 o+=D.thunk(454,111,'reader' if mode=='browser' else 'check d')
 for i,l in enumerate(['lookup example','example entry'] if mode=='browser' else ['lookup c','entry c']):
  y=73+76*i
  o+=D.edge(p,466,111,589,y,'get')+D.cell(600,y,l,side=True)
 o+=txt(22,193,'Sequence in the driver')+txt(412,193,'Thunk reads two cells')
 return fig(frame(p,215,label,o),cap)
if __name__=='__main__':
 standard=Path(__file__).resolve().parents[1]/'standard'
 for suffix,paper,ink in [('', 'white', '#232831'), ('-dark', '#0d1117', '#e6edf3')]:
  svg=key('standard-key'+suffix)
  background=f'<rect width="100%" height="100%" fill="{paper}"/>'
  group=f'<g font-family="sans-serif" font-size="14" fill="{ink}">'
  svg=svg.replace('<title>',background+group+'<title>').replace('</svg>','</g></svg>')
  # Standalone SVGs have no page stylesheet to supply the label halo color.
  if suffix:
   svg=svg.replace('var(--paper,#fff)',paper)
  (standard/f'dcg-key{suffix}.svg').write_text(svg+'\n')
def cutoff(p):
 o=txt(18,28,'A literal changes, the exported type stays Int',True)
 o+=D.thunk(56,120,'check a',state='repair')+D.cell(265,120,'entry a · Int')+D.thunk(501,120,'check b')+D.cell(690,120,'lookup a')
 o+=D.edge(p,72,120,251,120,'put')+D.edge(p,487,120,279,120,'get')+D.edge(p,515,120,676,120,'get')
 o+=txt(100,99,'put · same entry')+txt(323,99,'get · unchanged')+txt(529,99,'get · same ID')
 o+=txt(18,191,'A summary can still contain the new literal even when the next type check is reusable.')
 return fig(frame(p,213,'Stable binding read after changing a literal',o),'Simplified dependencies for let a = 1 followed by let b = a + 2. The repair ring is on the producer. The thin double head marks publication. Both reads point back to cells. The entry stayed equal, so neither read is marked as signaled. In the driver, publication happens immediately after the memo returns.').replace('check a','step a')

def gap(p):
 o=''
 for i,title in enumerate(['Before · two definitions','After · the same four cells']):
  x=390*i
  o+=txt(x+16,26,title,True)
  for j,label in enumerate(['x = 1','x = 2' if i else 'empty','y = x','empty']):
   u=x+45+94*j
   o+=txt(u-19,60,'slot '+str(j))+txt(u-19,81,label)+D.cell(u,105,'',highlight_edit=i and j==1)
  target=x+(139 if i else 45)
  o+=D.edge(p,x+222,179,target+5,119,'get')
  o+=D.thunk(x+233,186,'check y',side=True,state='repair' if i else None)
  o+=txt(x+17,226,'y reads slot '+('1' if i else '0')+' and still has type Int.')
 return fig(frame(p,245,'A shadow changes which x the check of y reads',o),'A simplified DCG. Squares show binding cells and circles show checks. The get arrow points from the check to the binding it reads. Magenta marks the changed input and the brown ring marks repair. The lookup index and intermediate calls are omitted.')

def scope_limits(p, removed=False):
 # Each analysis reads the route cell and the selected binding directly.
 o=''
 for i,(reader,binder,ty) in enumerate([('y','B','Float'),('z','A','Int')]):
  x=20+386*i
  inactive=removed and i==0
  o+=txt(x,28,('After replacing the inner read' if inactive else
               'Inside the parentheses' if i==0 else 'Outside the parentheses'),True)
  if not inactive:
   for y in (77,164):
    o+=D.edge(p,x+53,120,x+181,y,'get')
  o+=D.thunk(x+40,120,'check '+reader,state='repair' if inactive else None)
  o+=D.cell(x+194,77,'route ('+reader+', x) = '+binder,side=True)
  o+=D.cell(x+194,164,binder+' · '+ty,side=True)
  o+=txt(x,213,'No read of x remains in y.' if inactive else
         'The local x is visible here.' if i==0 else 'The local x is out of scope.')
 title='Removing a use leaves a possible stale route' if removed else 'Two reads of x have different visible binders'
 caption=('After repair, the brown-ringed check reads neither of its old cells. The old route is drawn to show what might remain allocated. The declaration B still exists. The two reads on the right remain live.' if removed else
          'Each blue circle is a check. Its thin get arrows read two green cells, one naming the target and one holding the target’s type. The route labels abbreviate expression IDs. Only dependencies on x are shown.')
 return fig(frame(p,237,title,o),caption)

def full_gap(p):
 o=txt(16,28,'Outer chain · six positions',True)
 for i,(label,slots) in enumerate([('Start',['A','·','Y','·','Z','·']),
                                   ('Insert T',['A','T','Y','·','Z','·']),
                                   ('Need U before Y',['A','T','Y','·','Z','·'])]):
  y=75+68*i
  o+=txt(16,y+4,label,True)
  for j,name in enumerate(slots):
   x=213+98*j
   o+=f'<rect x="{x-34}" y="{y-19}" width="68" height="38" rx="6" fill="currentColor" fill-opacity="{0.04 if name=="·" else 0.13}" stroke="currentColor" stroke-opacity=".45"/>'
   o+=txt(x-5,y+5,name,True)
 o+='<path d="M360 183 V235" stroke="#be4b24" stroke-width="3"/>'
 o+=txt(258,257,'No position between T and Y',True)
 return fig(frame(p,275,'Two insertions at the same boundary exhaust the gap',o),
            'These rectangles are sequence positions, separate from the DCG. Dots mark vacancies. Two positions remain free after T arrives, both too late for U.')
