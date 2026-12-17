import json, pathlib,subprocess
for n in [32,64,128,256,512,1024]:
 for t in (1,2):
  p=pathlib.Path(f'curve/{n}-{t}.json')
  p.parent.mkdir(exist_ok=True)
  if p.exists():continue
  r=subprocess.run(['node','--stack-size=4096','summary.js',str(n),str(t)],capture_output=True,text=True)
  if r.returncode:print(r.stderr[-800:]);exit(1)
  d=json.loads(r.stdout.strip().splitlines()[-1])
  assert len(d['rows'])==24
  p.write_text(json.dumps(d,separators=(',',':'))+'\n')
  print(p,flush=True)
