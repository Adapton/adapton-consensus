"""Record controlled browser key input against a real Hazel function chain."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
source=json.loads(Path('functions.json').read_text())[0]['versions'][0]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME','/tmp/chromium'),args=['--no-sandbox','--js-flags=--expose-gc','--enable-precise-memory-info'])
 out=[]
 for mode in ['ds','dcg','dcg','ds']:
  page=b.new_page()
  page.goto(Path('blank.html').resolve().as_uri())
  for f in [os.environ['HAZEL_BUNDLE'],'blocks.js','engine.js']:page.add_script_tag(url=Path(f).resolve().as_uri())
  page.evaluate('''([src,mode])=>{
    const text=document.createElement('textarea'),status=document.createElement('p')
    text.cols=88;text.rows=30;text.value=src
    document.body.append(text,status)
    const pos=src.indexOf("0",src.indexOf("let nth"))
    let seg=Study.segment(src,false),e=Study.term(seg,false),rows=Study.rows(e)
    let ds=mode==='ds'?Study.calc(e,null):null
    const eng=mode==='dcg'?new Engine(16,rows,Study.tail(e)):null
    globalThis.selectToken=()=>{text.focus();text.setSelectionRange(pos,pos+1)}
    globalThis.audit=()=>{
     const cold=Study.sums(Study.calc(e,null))
     if(ds)compare(Study.sums(ds),cold);else eng.audit(rows,cold)
     return trace
    }
    globalThis.trace=[]
    let keyTime=0
    text.onkeydown=ev=>{keyTime=performance.now()}
    text.oninput=ev=>{
     let start=performance.now(),s=ev.data
     if(s!==text.value[pos])throw Error('selection')
     seg=Study.edit(seg,s==='0'?'2':'0',s,false)
     e=Study.term(seg,false)
     let t=performance.now()
     if(eng){rows[0]=Study.rows(e)[0];eng.patch(0,null);eng.patch(0,rows[0]);eng.repair(0);eng.materialize()}
     else ds=Study.calc(e,ds)
     let stop=performance.now()
     status.textContent='Checked nth with literal '+s
     requestAnimationFrame(()=>requestAnimationFrame(()=>trace.push({key:s,term:t-start,statics:stop-t,frames:performance.now()-keyTime})))
    }
   }''',[source,mode])
  before=page.evaluate('()=>{gc();return performance.memory.usedJSHeapSize}')
  for j,key in enumerate('20'*10):
   page.evaluate('selectToken()')
   page.keyboard.press(key)
   page.wait_for_function('n=>trace.length===n',arg=j+1,timeout=6000)
   data=page.evaluate('audit()')
  after=page.evaluate('()=>{gc();return performance.memory.usedJSHeapSize}')
  out.append(dict(mode=mode,before=before,after=after,events=data))
  print(mode, len(data),flush=True)
  page.close()
 Path('keytrace.json').write_text(json.dumps(dict(version=b.version,runs=out),indent=1))
 b.close()
