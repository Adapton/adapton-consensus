"""Alternate block orders across trials. One Node process per sequence."""
import subprocess, json, os, sys, pathlib, time
P=pathlib.Path('raw')
P.mkdir(exist_ok=True)
sizes=[int(x) for x in sys.argv[1:]] or [128,512]
for n in sizes:
 for trial in (1,2):
  for big in (0,1):
   order=[0,8,16,32,64,128]
   if (big+trial)%2==0:order.reverse()
   for cap in order:
    f=P/f'{n}-{big}-{trial}-{cap}.json'
    if f.exists():continue
    t=time.monotonic()
    r=subprocess.run(['node','--expose-gc','--stack-size=4096','run.js',str(n),str(trial),str(cap),str(big)],capture_output=True,text=True)
    if r.returncode:print(f,r.stdout[-180:],r.stderr[-1000:],flush=True);sys.exit(1)
    v=json.loads(r.stdout.strip().splitlines()[-1])
    assert len(v['rows'])==168
    f.write_text(json.dumps(v,separators=(',',':'))+'\n')
    print(f,round(time.monotonic()-t,2),flush=True)
