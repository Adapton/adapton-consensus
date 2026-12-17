from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,os
cases=json.loads(Path(os.getenv('CASES','corpus.json')).read_text())
cases+=[dict(t,wrap=True,name=t['name']+' wrapped') for t in cases if 'file' in t]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME','/tmp/chromium'),args=['--no-sandbox','--js-flags=--expose-gc','--enable-precise-memory-info'])
 out={}
 for t in cases:
  if sys.argv[1:] and t['name'] not in sys.argv[1:]:continue
  pg=b.new_page()
  pg.goto(Path('blank.html').resolve().as_uri())
  pg.on('pageerror',lambda e:print('error',str(e)[:300],flush=True))
  for f in (os.environ['HAZEL_BUNDLE'],'blocks.js','engine.js','browser.js'):pg.add_script_tag(url=Path(f).resolve().as_uri())
  try:
   r=pg.evaluate('''t=>{
    function gcsize(){gc();return performance.memory.usedJSHeapSize}
    try{
     let before=gcsize(),data=replay(t),after=gcsize()
     return {before,after,data}
    }catch(e){return {failure:String(e).slice(0,200),stack:e.stack?.slice(0,300)}}
   }''',t)
  except Exception as e:r={'failure':str(e)[:300]}
  print(t['name'],str(r)[:345],flush=True)
  out[t['name']]=r
  pg.close()
  Path(os.getenv('OUTPUT','final-browser.json')).write_text(json.dumps(dict(version=b.version,results=out),indent=1))
 b.close()
