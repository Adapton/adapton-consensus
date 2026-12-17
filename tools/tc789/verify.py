"""Offline checks for the published HTML and the common DCG vocabulary."""
import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
with sync_playwright() as api:
 browser=api.chromium.launch(executable_path=os.getenv('CHROME','/tmp/chromium'),args=['--no-sandbox'])
 for width in (375,1180):
  p=browser.new_page(viewport=dict(width=width,height=900),color_scheme='dark' if width==375 else 'light')
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  for idx in ['004','005','006','007','008','009','']:
   path=root/'_site/reports'/idx/'index.html'
   p.goto(path.as_uri())
   assert p.evaluate('document.documentElement.scrollWidth')<=width,(idx,width)
   assert not errors,errors
   markers=p.evaluate("""()=>{
    let ids=[...document.querySelectorAll('marker')].map(m=>m.id)
    let bad=[...document.querySelectorAll('[marker-end]')].filter(e=>!ids.includes(e.getAttribute('marker-end').slice(5,-1)))
    return [ids.length,new Set(ids).size,bad.length]
   }""")
   if idx:assert markers[0]==markers[1] and markers[0]>0 and not markers[2],(idx,markers)
   if idx=='007':
    for cap in ['0','8','16','32','64','128']:
     p.select_option('#cap',cap)
     for t in ('1','2'):
      p.select_option('#trial',t)
      for pos in ('1','26','97','168'):
       p.locator('#edit').fill(pos)
       assert 'DefStatics' in p.inner_text('#point') and p.inner_text('#step')==pos
   if idx=='008':
    for size in ('32','64','128','256','512','1024'):
     p.select_option('#size',size)
     assert p.locator('[data-size]:visible').get_attribute('data-size')==size
   if not idx:assert p.locator('article').count()>=9
   print(idx or 'index',width,markers[0])
  p.close()
 browser.close()
